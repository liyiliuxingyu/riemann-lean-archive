#!/usr/bin/env python3
"""Join verified PR #1 stages without replacing data or silently resolving conflicts."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.dont_write_bytecode = True
from check_series import HERE, TOOLCHAIN, rollup
from verify_artifact import check, decode, digest, unique_rows

SLICE = HERE.parent / 'candidate-slice'
sys.path.insert(0, str(SLICE))
from verify_checkpoint import verify_files
from slice import SCHEMA, read_map


def inventory(folder):
    return {p.name: digest(p.read_bytes()) for p in folder.iterdir()}


def roundtrip(stage, lake, scratch, expected):
    """Only exercise Lake's cache transport; no compiler or external packages are invoked."""
    env = dict(os.environ, LAKE_CACHE_DIR=str(scratch/'cache'))
    env.pop('LAKE_ARTIFACT_CACHE', None)
    check(subprocess.check_output([lake.with_name('lean'), '--githash'], text=True).strip() == TOOLCHAIN,
          'wrong Lean toolchain')
    check(TOOLCHAIN[:7] in subprocess.check_output([lake, '--version'], text=True), 'wrong Lake version')
    (scratch/'lakefile.toml').write_text('name = "tree"\n')
    def run(args):
        subprocess.run([lake, 'cache', *args], check=True, cwd=scratch, env=env)
    run(['unstage', stage])
    outputs = scratch/'cache/outputs/tree'
    observed = {p.stem: decode(p.read_bytes())['data'] for p in outputs.glob('*.json')}
    check(observed == expected, 'Lake cached mappings differ')
    run(['stage', stage/'outputs.jsonl', scratch/'restaged'])
    check(inventory(scratch/'restaged') == inventory(stage), 'Lake restaged bytes differ')


def assemble(stage, count):
    mapping, hashes, keys = {}, {}, {}
    registrations = 0

    def merge(raw_map, fetch, modules):
        nonlocal registrations
        schema, *rows = map(decode, raw_map.splitlines())
        check(schema == SCHEMA, 'map schema')
        local = unique_rows(rows)
        for name, (key, blob) in modules.items():
            check(keys.setdefault(name, (key, blob)) == (key, blob), 'inconsistent module ' + name)
        check({k for k, _ in modules.values()} == {k for k, v in local.items() if v.endswith('.ltar')},
              'unidentified archive')
        for key, filename in local.items():
            check(Path(filename).name == filename and filename not in {'.', '..'}, 'bad filename')
            data = fetch(filename)
            sha = digest(data)
            check(mapping.setdefault(key, filename) == filename, 'dependency key collision ' + key)
            if filename in hashes:
                check(hashes[filename] == sha, 'conflicting file ' + filename)
            else:
                with (stage / filename).open('xb') as out:
                    out.write(data)
                hashes[filename] = sha
            registrations += 1

    original = SLICE / 'checkpoint'
    small = verify_files(original)
    merge((original/'stage/outputs.jsonl').read_bytes(), lambda name: (original/'stage'/name).read_bytes(),
          {n: (r['products']['depHash'], r['git_blob']) for n, r in small['modules'].items()})
    for i in range(count):
        folder = HERE / f'evidence-{i:04}'
        for path in sorted(folder.glob('checkpoint-*.zip')):
            with ZipFile(path) as z:
                products = decode(z.read('products.json'))
                merge(z.read('stage/outputs.jsonl'), lambda name: z.read('stage/' + name),
                      {n: (r['depHash'], r['git_blob']) for n, r in products.items()})
    check(len(set(mapping.values())) == len(mapping) == len(keys) + 1, 'expected one shared package artifact')
    lines = [json.dumps(SCHEMA)] + [json.dumps(pair, separators=(',', ':')) for pair in sorted(mapping.items())]
    path = stage / 'outputs.jsonl'
    path.write_bytes(('\n'.join(lines) + '\n').encode())
    check(read_map(path) == mapping, 'map readback')
    hashes[path.name] = digest(path.read_bytes())
    check(inventory(stage) == hashes, 'archive readback')
    sums = ''.join(f'{sha}  {name}\n' for name, sha in sorted(hashes.items())).encode()
    return mapping, dict(candidate=small['candidate'], lean=TOOLCHAIN, project_modules=len(keys),
                         input_registrations=registrations, unique_mappings=len(mapping),
                         duplicated_registrations=registrations-len(mapping), stage_files=len(hashes),
                         stage_bytes=sum(p.stat().st_size for p in stage.iterdir()),
                         outputs_sha256=hashes[path.name], sorted_inventory_sha256=digest(sums))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, help='create a new reusable stage directory')
    parser.add_argument('--lake', type=Path, help='also exercise a fresh Lake cache and verify re-export')
    args = parser.parse_args()
    summary = rollup()
    check(summary == decode((HERE/'series.json').read_bytes()), 'series summary')
    if args.out:
        check(not os.path.lexists(args.out), 'output already exists')
        args.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out.parent if args.out else None) as path:
        root = Path(path).resolve()
        stage = root/'stage'
        stage.mkdir()
        mapping, report = assemble(stage, len(summary['batches']))
        check(report['project_modules'] == summary['totals']['unique_modules'] + 10, 'project count')
        if args.lake:
            roundtrip(stage, args.lake.resolve(), root, mapping)
        report['isolated_lake_roundtrip'] = bool(args.lake)
        if args.out:
            stage.rename(args.out)
        print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
