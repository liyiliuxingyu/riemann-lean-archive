#!/usr/bin/env python3
"""Regenerate the CritLine lists from the baseline import index and both immutable Git trees."""

import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from check import CRITICAL, PINS, module_path


def main(git_dir, output):
    git = ['git', '--git-dir', str(git_dir)]
    base = PINS['versions']['baseline']['commit']
    head = PINS['versions']['candidate']['commit']
    index = 'project/lean/dependencies/'
    source = 'project/lean/original/src/'
    def show(commit, path):
        return subprocess.check_output([*git, 'show', commit + ':' + path])
    index_info = json.loads(show(base, index + 'manifest.json'))
    graph = defaultdict(set)
    total_hash = hashlib.sha256()
    total_rows = 0
    for part in index_info['parts']:
        proc = subprocess.Popen([*git,'show',base + ':' + index + part['file']],stdout=subprocess.PIPE)
        h = hashlib.sha256()
        rows = 0
        for line in proc.stdout:
            h.update(line)
            total_hash.update(line)
            rows += 1
            row = json.loads(line)
            if row['in_bundle']:
                graph[sys.intern(row['source'])].add(sys.intern(row['target']))
        if proc.wait() or h.hexdigest()!=part['sha256'] or rows!=part['line_count']:
            raise ValueError('Dependency index mismatch')
        total_rows += rows
    if total_hash.hexdigest()!=index_info['original']['sha256'] or total_rows!=909822:
        raise ValueError('Incomplete dependency index')
    proof_files = set(PINS['versions']['candidate']['project_closure_sizes'])
    paths = subprocess.check_output([*git,'diff','--name-only','-z',base,head,'--',source]).decode().split('\0')
    changed = {p.removeprefix(source).removesuffix('.lean').replace('/','.') for p in paths if p}
    if len(changed) != 19902:
        raise ValueError('Unexpected complete PR change count')
    def walk():
        affected = {}
        order = []
        def visit(name):
            if name in affected:
                return affected[name]
            hit = name in changed
            for dep in sorted(graph[name]):
                hit = visit(dep) or hit
            affected[name] = hit
            order.append(name)
            return hit
        visit(CRITICAL)
        return order, [n for n in order if affected[n]]
    baseline, _ = walk()
    for name in proof_files:
        text=show(head, source + module_path(name).as_posix()).decode()
        deps = {line.removeprefix('import ').strip() for line in text.splitlines() if line.startswith('import ')}
        graph[name] = {d for d in deps if d != 'Mathlib' and not d.startswith('Mathlib.')}
    candidate, invalid = walk()
    if (len(baseline),len(candidate),len(invalid)) != (14301,14302,5966):
        raise ValueError('Unexpected source closure')
    plan = {'baseline-topo':baseline, 'candidate-topo':candidate, 'candidate-affected':invalid}
    data = json.dumps(plan, ensure_ascii=False, separators=(',',':')).encode()
    output.write_bytes(gzip.compress(data,compresslevel=9,mtime=0))
    print('Plan gzip SHA-256:', hashlib.sha256(output.read_bytes()).hexdigest())
    print('Plan decompressed SHA-256:',hashlib.sha256(data).hexdigest())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('git_dir',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    main(a.git_dir,a.output)
