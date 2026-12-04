#!/usr/bin/env python3
"""Verify and restore a published candidate checkpoint in a separate original-project environment."""
import argparse
import gzip
import json
import os
from pathlib import Path
import subprocess
import time

from slice import PINS, digest, event, mirror, module_list, module_products, read_map, save_json, verify_project


def verify_files(checkpoint):
    receipt = json.loads((checkpoint / 'receipt.json').read_text())
    candidate = PINS['versions']['candidate']
    if not receipt['passed'] or receipt['candidate'] != candidate['commit'] or receipt['lean_commit'] != PINS['lean_commit']:
        raise ValueError('Checkpoint is incomplete or belongs to a different candidate')
    if receipt['config_and_source_git_blobs'] != candidate['files'] or receipt['external_git_revisions'] != PINS['packages']:
        raise ValueError('Checkpoint input pins differ')
    stage = checkpoint / 'stage'
    files = receipt['stage_files']
    sums = {filename: checksum for checksum, filename in
            (line.split() for line in (checkpoint / 'SHA256SUMS').read_text().splitlines())}
    if set(files) != {p.name for p in stage.iterdir()} or set(sums) != set(files):
        raise ValueError('Stage file inventory differs')
    for name, record in files.items():
        path = stage / name
        expected = sums[name]
        if record['bytes'] != path.stat().st_size or record['sha256'] != expected or digest(path) != expected:
            raise ValueError(f'Invalid stage bytes: {name}')
    mapping = read_map(stage / 'outputs.jsonl')
    if mapping != read_map(checkpoint / 'full.jsonl') or set(mapping.values()) != set(files) - {'outputs.jsonl'}:
        raise ValueError('Map and archives are inconsistent')
    aliases = json.loads((checkpoint / 'http-artifacts.json').read_text())
    if {r['lake_filename'] for r in aliases.values()} != set(mapping.values()):
        raise ValueError('Wire representation does not cover every native artifact')
    for name, record in aliases.items():
        # A compact publication stores each byte stream once under its native Lake name.
        wire = checkpoint / 'http-artifacts' / name
        native = stage / record['lake_filename']
        if wire.parent.is_dir() and (not wire.is_file() or digest(wire) != record['sha256']):
            raise ValueError(f'Mismatched wire artifact: {name}')
        if record['sha256'] != sums[native.name] or record['bytes'] != native.stat().st_size:
            raise ValueError(f'Mismatched native/wire descriptor: {name}')
    for name, row in receipt['modules'].items():
        source_log = next(c['log'] for c in receipt['commands'] if c['label'].endswith('-build-' + name))
        if name != PINS['seed']['module']:
            with gzip.open(checkpoint / source_log, 'rt') as stream:
                if not event(stream.read(), 'Built', name):
                    raise ValueError('Missing native source build evidence: ' + name)
        if (mapping[row['products']['depHash']] != row['archive'] or row['archive_sha256'] != sums[row['archive']]):
            raise ValueError('Trace to archive mismatch: ' + name)
        trace_file = checkpoint / 'traces' / Path(*name.split('.')).with_suffix('.trace')
        trace = json.loads(trace_file.read_text())
        if (digest(trace_file) != row['trace_sha256'] or trace['depHash'] != row['products']['depHash']
                or trace['outputs'] != row['products']['trace_outputs']):
            raise ValueError('Native trace differs from receipt: ' + name)
    return receipt


def run(project, checkpoint, work, output):
    verify_project(project)
    receipt = verify_files(checkpoint)
    order, deps = module_list(project)
    if order != receipt['ordered_modules'] or deps != receipt['project_imports'] or set(order) != set(receipt['modules']):
        raise ValueError('Expected ten fixed source modules and their actual dependency graph')
    work.mkdir(parents=True, exist_ok=False)
    target = work / 'project'
    mirror(project, target)
    output.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, LAKE_CACHE_DIR=str(target / '.lake/cache'), LAKE_RESTORE_ARTIFACTS='true',
               RUST_MIN_STACK='67108864', LEAN_NUM_THREADS='2')
    env.pop('LAKE_ARTIFACT_CACHE', None)
    commands = []
    def lake(name, args, expected):
        start = time.monotonic()
        result = subprocess.run(['lake', *args], cwd=target, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        seconds = round(time.monotonic() - start, 3)
        with gzip.open(output / (name + '.log.gz'), 'wt') as file:
            file.write(result.stdout)
        commands.append({'step':name, 'exit':result.returncode, 'seconds':seconds})
        if result.returncode != expected:
            raise ValueError(f'{name} exited {result.returncode}: {result.stdout[-2000:]}')
        return result.stdout
    request = ['--no-build', '--rehash', '-v', 'build', *('+' + name for name in order)]
    lake('cold', request, 3)
    lake('unstage', ['cache', 'unstage', str(checkpoint / 'stage')], 0)
    log = lake('restore', request, 0)
    restored = {}
    for name in order:
        value = module_products(target, name)
        if value != receipt['modules'][name]['products'] or not event(log, 'Unpacked', name):
            raise ValueError(f'Unpacked products do not match the publishing environment: {name}')
        restored[name] = value
    save_json(output / 'verified.json', {'receipt_sha256':digest(checkpoint / 'receipt.json'),
              'native_map_sha256':digest(checkpoint / 'stage/outputs.jsonl'),
              'candidate':receipt['candidate'], 'commands':commands, 'modules':restored,
              'all_source_build_logs_and_thirty_restored_facets_verified':True})
    print('Verified stage hashes, source-build logs, and all 30 restored module facets.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('project','checkpoint','work','output'):
        parser.add_argument('--' + key, type=Path, required=True)
    args = parser.parse_args()
    run(*(getattr(args, key).resolve() for key in ('project','checkpoint','work','output')))
