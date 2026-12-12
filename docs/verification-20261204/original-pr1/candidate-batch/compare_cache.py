#!/usr/bin/env python3
"""Compare each archived candidate .olean with a pinned public baseline using Lean 4.33.1."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.dont_write_bytecode = True
from verify_artifact import check, decode, digest, closure
from verify_unpacked import LEANTAR_SHA256

HERE = Path(__file__).resolve().parent
TOOLCHAIN = '819816b2e0a3bf405af45ae5c7af2491d8f5bee6'
COMPARATOR = '8f1d8c0f1f15b7ca7aef5a522473e6cdf1bea45ed937c631dfeb6c2388bb64e5'
PUBLIC = '292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04'
MIT = '375cbee2fc3fc0f5088ef2e6dc9a5ac5530924310dc62422ec65aac9dc4c1d25'
URL = 'https://rh-cache.taucetiproject.org/artifacts/leanprover-community/riemann-hypothesis/'


def load_references(folder, names):
    public = folder / 'modules.jsonl.gz'
    mit = folder / 'project-oleans.sha256'
    check(digest(public.read_bytes()) == PUBLIC and digest(mit.read_bytes()) == MIT, 'baseline manifests')
    with gzip.open(public, 'rt') as f:
        header = decode(next(f))
        check(header['modules'] == 175187 and header['toolchain'] == 'leanprover/lean4:v4.33.1', 'cache header')
        refs = {n: (key, arc, sha) for n, key, arc, sha in map(decode, f) if n in names}
    official = {}
    for line in mit.read_text().splitlines():
        value, path = line.split()
        name = path.removeprefix('./').removesuffix('.olean').replace('/', '.')
        if name in names:
            official[name] = value
    check(refs.keys() == official.keys() == names, 'incomplete public index')
    return refs, official


def prepare_comparator(path):
    # Reuse the exact two-file comparison and only amortize interpreter startup.
    source = (HERE.parent / 'import-sample' / 'Compare.lean').read_bytes()
    check(digest(source) == COMPARATOR, 'unrecognized comparator')
    program = source.decode().replace('unsafe def main (args', 'unsafe def comparePair (args')
    program += """
unsafe def main (args : List String) : IO Unit := do
  let paths := args.toArray
  unless paths.size % 2 == 0 do throw <| IO.userError "unpaired files"
  for i in [:paths.size / 2] do
    comparePair [paths[2*i]!, paths[2*i+1]!]
"""
    path.write_text(program)
    return digest(path.read_bytes())


def baseline(cache, ref):
    key, arc, sha = ref
    src = cache / 'base' / arc
    if not src.exists():
        src.parent.mkdir(exist_ok=True)
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '90', '--retry', '3',
                                        URL + arc.removesuffix('.ltar') + '.art'])
        check(digest(data) == sha, 'baseline download ' + arc)
        src.write_bytes(data)
    check(digest(src.read_bytes()) == sha, 'baseline archive ' + arc)
    return src, key


def compare_group(group, folder, refs, official, cache, lean, leantar, program):
    jobs, payloads, paths = [], [], []
    for i, (n, cp, record, data) in enumerate(group):
        work = folder / str(i)
        work.mkdir()
        archive = work / record['archive']
        archive.write_bytes(data)
        old = baseline(cache, refs[n])
        for side, (file, key) in [('baseline', old), ('candidate', (archive, record['depHash']))]:
            target = work / side
            target.mkdir()
            jobs.append(dict(file=str(file), hash=key, base=[str(target), str(target)]))
            paths.append(target / (n.rsplit('.', 1)[-1] + '.olean'))
    env = dict(os.environ, RUST_MIN_STACK='67108864', LEAN_NUM_THREADS='2')
    subprocess.run([leantar, '--jobs', '2', '-f', '-x', '-j', '-'], cwd=folder,
                   input=json.dumps(jobs), text=True, check=True, env=env)
    for i, (n, cp, record, data) in enumerate(group):
        old, new = [digest(p.read_bytes()) for p in paths[2*i:2*i+2]]
        check(new == record['facets']['olean']['sha256'], 'candidate .olean ' + n)
        payloads.append(dict(module=n, checkpoint=cp, changed=record['changed'], baseline_olean=old,
                             candidate_olean=new, mit_olean=official[n], baseline_ltar_sha256=refs[n][2]))
    raw = subprocess.check_output([lean, '--run', program, *paths], cwd=folder, env=env, text=True)
    for row, line in zip(payloads, raw.splitlines(), strict=True):
        row['comparison'] = decode(line)
    return payloads


def compare(batch, cache, dest, lean, leantar):
    check(subprocess.check_output([lean, '--githash'], text=True).strip() == TOOLCHAIN, 'Lean commit')
    check(digest(leantar.read_bytes()) == LEANTAR_SHA256, 'leantar digest')
    plan = decode((HERE / ('batch.json' if batch == '0000' else f'batch-{batch}.json')).read_bytes())
    targets = plan['targets']
    refs, official = load_references(cache, set(plan['modules']))
    folder = HERE / ('evidence-' + batch)
    sums = {k: v for v, k in (s.split('  ') for s in (folder/'SHA256SUMS').read_text().splitlines())}
    with ThreadPoolExecutor(max_workers=4) as p:
        list(p.map(lambda ref: baseline(cache, ref), refs.values()))
    rows = []
    with TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        program = root / 'Pairs.lean'
        prepare_comparator(program)
        for start in range(0, len(targets), 16):
            cp = f"checkpoint-{plan['start']+start:04}"
            z = folder / (cp + '.zip')
            check(digest(z.read_bytes()) == sums[z.name], cp + ' digest')
            with ZipFile(z) as src, TemporaryDirectory(dir=root) as tmp:
                products = decode(src.read('products.json'))
                check(products.keys() == closure(plan, targets[start:start+16]), cp + ' modules')
                group = [(n, cp, r, src.read('stage/' + r['archive'])) for n, r in sorted(products.items())]
                rows.extend(compare_group(group, Path(tmp), refs, official, cache, lean, leantar, program))
    raw = b''.join((json.dumps(r, sort_keys=True, separators=(',', ':'))+'\n').encode() for r in rows)
    with dest.open('wb') as f, gzip.GzipFile(filename='', mode='wb', mtime=0, fileobj=f) as stream:
        stream.write(raw)
    print(batch, len(rows), 'comparisons', digest(raw))
    print(Counter(k for r in rows for k, v in r['comparison'].items()
                  if isinstance(v, list) and v and k != 'exported_axiom_records'))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--batch', required=True, choices=[f'{i:04}' for i in range(13)])
    p.add_argument('--cache', type=Path, required=True, help='public manifests and reusable base/ directory')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--bin', type=Path, required=True, help='Lean 4.33.1 bin directory')
    a = p.parse_args()
    compare(a.batch, a.cache.resolve(), a.out, a.bin.resolve()/'lean', a.bin.resolve()/'leantar')
