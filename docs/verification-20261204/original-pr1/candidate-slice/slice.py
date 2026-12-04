#!/usr/bin/env python3
"""Stage the fixed ten-module candidate closure and restore it in another clean Lake project."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time


HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'slice-inputs.json').read_text())
SCHEMA = '2026-03-17'
PACKAGE_LOCK = Path('proofwidgets/widget/package-lock.json')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def git_blob(path):
    data = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def save_json(path, data):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(path)


def read_map(path):
    header, *rows = [json.loads(line) for line in path.read_text().splitlines()]
    if header != SCHEMA or len(dict(rows)) != len(rows):
        raise ValueError(f'Invalid Lake map: {path}')
    for key, name in rows:
        if not re.fullmatch(r'[0-9a-f]{16}', key) or not re.fullmatch(r'[0-9a-f]{16}\.(ltar|art)', name):
            raise ValueError(f'Unexpected Lake mapping: {key} -> {name}')
    return dict(rows)


def module_path(name):
    return Path(*name.split('.'))


def module_list(project):
    names = {'.'.join(Path(path).with_suffix('').parts[1:]) for path in
             PINS['versions']['candidate']['files'] if path.startswith('src/')}
    dependencies = {}
    for name in names:
        source = project / 'src' / module_path(name).with_suffix('.lean')
        imports = re.findall(r'(?m)^import\s+([\w.]+)', source.read_text())
        dependencies[name] = [i for i in imports if i in names]
        if any(i not in names and i.split('.')[0] != 'Mathlib' for i in imports):
            raise ValueError(f'Unexpected external import: {name}')
    ordered = []
    while len(ordered) < len(names):
        ready = sorted(n for n in names if n not in ordered and set(dependencies[n]) <= set(ordered))
        if not ready:
            raise ValueError('Invalid dependency ordering')
        ordered.extend(ready)
    gamma = PINS['seed']['module']
    ordered.remove(gamma)
    return [gamma, *ordered], dependencies


def verify_project(project):
    for path, oid in PINS['versions']['candidate']['files'].items():
        if git_blob(project / path) != oid:
            raise ValueError(f'Wrong candidate blob: {path}')
    if subprocess.check_output(['lean', '--githash'], text=True).strip() != PINS['lean_commit']:
        raise ValueError('Wrong Lean commit')
    revisions = {}
    for package, expected in PINS['packages'].items():
        package_dir = project / '.lake/packages' / package
        actual = subprocess.check_output(['git', '-C', package_dir, 'rev-parse', 'HEAD'], text=True).strip()
        if actual != expected:
            raise ValueError(f'Wrong dependency commit: {package}')
        revisions[package] = actual
    return revisions


def mirror(project, destination):
    for path in PINS['versions']['candidate']['files']:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(project / path, target)
    (destination / '.lake').mkdir()
    (destination / '.lake/packages').symlink_to((project / '.lake/packages').resolve())


def module_products(checkout, name):
    relative = module_path(name)
    library = checkout / '.lake/build/lib/lean' / relative
    generated = checkout / '.lake/build/ir' / relative
    trace = json.loads(library.with_suffix('.trace').read_text())
    if trace.get('synthetic'):
        raise ValueError(f'Synthetic trace: {name}')
    facets = {'olean': library.with_suffix('.olean'), 'ilean': library.with_suffix('.ilean'),
              'c': generated.with_suffix('.c')}
    return {'depHash': trace['depHash'], 'trace_outputs': trace['outputs'],
            'facets': {ext: {'bytes': path.stat().st_size, 'sha256': digest(path)}
                       for ext, path in facets.items()}}


def event(log, action, module):
    return re.search(r'\] ' + action + ' ' + re.escape(module) + r'(?:\s|$)', log, re.MULTILINE) is not None


def run(project, work, output, seed):
    revisions = verify_project(project)
    expected_seed = PINS['seed']['files']
    if {f.name: digest(f) for f in seed.iterdir() if f.is_file()} != expected_seed:
        raise ValueError('Incorrect GammaFactor seed')
    work.mkdir(parents=True, exist_ok=False)
    output.mkdir(parents=True, exist_ok=False)
    logs = output / 'logs'
    logs.mkdir()
    first, restored = work / 'source-build', work / 'restore-at-different-path'
    mirror(project, first)
    mirror(project, restored)
    modules, dependencies = module_list(first)
    receipt = {'repository': PINS['repository'], 'baseline': PINS['versions']['baseline']['commit'],
               'candidate': PINS['versions']['candidate']['commit'], 'lean_commit': PINS['lean_commit'],
               'external_git_revisions': revisions, 'config_and_source_git_blobs': PINS['versions']['candidate']['files'],
               'project_imports': dependencies, 'ordered_modules': modules, 'seed_files': expected_seed,
               'commands': [], 'modules': {}, 'passed': False}
    observed = output / 'receipt.json'

    def lake(checkout, label, args, expected=0):
        env = dict(os.environ, LAKE_CACHE_DIR=str(checkout / '.lake/cache'), LAKE_RESTORE_ARTIFACTS='true',
                   LEAN_NUM_THREADS='2', RUST_MIN_STACK='67108864')
        env.pop('LAKE_ARTIFACT_CACHE', None)
        start = time.monotonic()
        proc = subprocess.run(['lake', *map(str, args)], cwd=checkout, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        log = proc.stdout
        path = logs / (label + '.log.gz')
        with gzip.open(path, 'wt') as file:
            file.write(log)
        elapsed = round(time.monotonic() - start, 3)
        receipt['commands'].append({'label': label, 'exit': proc.returncode, 'seconds': elapsed,
                                    'arguments': list(map(str, args)), 'log': str(path.relative_to(output))})
        save_json(observed, receipt)
        print(label, proc.returncode, elapsed, flush=True)
        if proc.returncode != expected:
            raise RuntimeError(f'{label} exited {proc.returncode}:\n{log[-2800:]}')
        return log

    no_build = ['--no-build', '--rehash', '-v', 'build']
    lake(first, 'external-mathlib', ['--no-build', '--rehash', 'build', '+Mathlib'])
    gamma = PINS['seed']['module']
    lake(first, 'seed-unstage', ['cache', 'unstage', seed])
    seeded = lake(first, 'seed-no-build', [*no_build, '+' + gamma])
    if not event(seeded, 'Unpacked', gamma):
        raise ValueError('Expected the pinned seed to restore GammaFactor')
    private_artifacts = first / '.lake/cache/artifacts'
    private_artifacts.mkdir(exist_ok=True, parents=True)
    map_dir = work / 'maps'
    map_dir.mkdir()
    for i, name in enumerate(modules):
        per_target_map = map_dir / (str(i) + '.jsonl')
        log = lake(first, f'{i:02}-build-{name}', ['--rehash', '-v', 'build', '+' + name + ':ltar', '-o', per_target_map])
        if name != gamma and not event(log, 'Built', name):
            raise ValueError(f'No native compilation from candidate source: {name}')
        products = module_products(first, name)
        archive = first / '.lake/build/ir' / module_path(name).with_suffix('.ltar')
        filename = read_map(per_target_map)[products['depHash']]
        if filename != archive.with_suffix('.ltar.hash').read_text().strip() + '.ltar':
            raise ValueError(f'Lake archive filename mismatch: {name}')
        if name == gamma and digest(archive) != expected_seed[filename]:
            raise ValueError('Repacking GammaFactor did not reproduce the seed')
        shutil.copyfile(archive, private_artifacts / filename)
        trace_path = first / '.lake/build/lib/lean' / module_path(name).with_suffix('.trace')
        target_trace = output / 'traces' / module_path(name).with_suffix('.trace')
        target_trace.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(trace_path, target_trace)
        receipt['modules'][name] = {'source': 'native seed restore' if name == gamma else 'native candidate source build',
                                    'git_blob': PINS['versions']['candidate']['files']['src/' + str(module_path(name).with_suffix('.lean'))],
                                    'archive': filename, 'archive_sha256': digest(archive), 'archive_bytes': archive.stat().st_size,
                                    'trace_sha256': digest(target_trace), 'products': products}
        save_json(observed, receipt)

    full = output / 'full.jsonl'
    all_targets = ['+' + n + ':ltar' for n in modules]
    lake(first, 'complete-map', ['--rehash', 'build', *all_targets, '-o', full])
    mapping = read_map(full)
    roots = {r['products']['depHash']: r['archive'] for r in receipt['modules'].values()}
    if len(roots) != len(modules) or any(mapping.get(k) != v for k, v in roots.items()):
        raise ValueError('Full Lake map does not contain each native module archive')
    # ProofWidgets records its package-lock.json as a generic native Lake artifact.
    lock = first / '.lake/packages' / PACKAGE_LOCK
    lock_trace = json.loads(lock.with_suffix('.json.trace').read_text())
    generic = {k: v for k, v in mapping.items() if k not in roots}
    if generic != {lock_trace['depHash']: lock_trace['outputs']}:
        raise ValueError(f'Unexpected non-project entries in complete Lake map: {generic}')
    if lock.with_suffix('.json.hash').read_text().strip() + '.art' != lock_trace['outputs']:
        raise ValueError('Invalid content hash on external artifact')
    shutil.copyfile(lock, private_artifacts / lock_trace['outputs'])
    stage = output / 'stage'
    lake(first, 'stage-full', ['cache', 'stage', full, stage])
    if mapping != read_map(stage / 'outputs.jsonl') or set(p.name for p in stage.iterdir()) != {'outputs.jsonl', *mapping.values()}:
        raise ValueError('Native staged map or file inventory differs')
    receipt['stage_files'] = {f.name: {'bytes': f.stat().st_size, 'sha256': digest(f)} for f in sorted(stage.iterdir())}
    if any(receipt['stage_files'][row['archive']]['sha256'] != row['archive_sha256'] for row in receipt['modules'].values()):
        raise ValueError('Staged module archive changed')
    receipt['external_generic_artifact'] = {'map': generic, 'package_path': str(PACKAGE_LOCK), 'sha256': digest(lock)}
    (output / 'SHA256SUMS').write_text(''.join(f"{record['sha256']}  {name}\n" for name, record in receipt['stage_files'].items()))
    # The public cache transport uses a uniform .art suffix; Lake's own stage keeps .ltar suffixes.
    transport = output / 'http-artifacts'
    transport.mkdir()
    aliases = {}
    for name in sorted(mapping.values()):
        wire_name = Path(name).stem + '.art'
        if wire_name in aliases:
            raise ValueError('Name collision in .art transport mapping')
        os.link(stage / name, transport / wire_name)
        aliases[wire_name] = {'lake_filename': name, **receipt['stage_files'][name]}
    save_json(output / 'http-artifacts.json', aliases)
    shutil.rmtree(first / '.lake/build')
    shutil.rmtree(first / '.lake/cache')
    if (restored / '.lake/build').exists() or (restored / '.lake/cache').exists():
        raise ValueError('Restore target is not cold')
    request = [*no_build, *('+' + n for n in modules)]
    lake(restored, 'cold-negative', request, 3)
    lake(restored, 'unstage-complete', ['cache', 'unstage', stage])
    log = lake(restored, 'restore-all', request)
    for name in modules:
        if not event(log, 'Unpacked', name) or module_products(restored, name) != receipt['modules'][name]['products']:
            raise ValueError(f'Missing native restoration or changed output for {name}')
    receipt['source_build_directory_and_project_cache_removed'] = True
    receipt['all_ten_observed_unpacked_in_distinct_clean_project'] = True
    receipt['stage_total_bytes'] = sum(v['bytes'] for v in receipt['stage_files'].values())
    receipt['passed'] = True
    save_json(observed, receipt)
    print(f"Verified {len(modules)} native project archives and {len(generic)} generic artifact.", flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ['project', 'work', 'output', 'seed']:
        parser.add_argument('--' + arg, required=True, type=Path)
    args = parser.parse_args()
    run(*(getattr(args, name).resolve() for name in ['project', 'work', 'output', 'seed']))
