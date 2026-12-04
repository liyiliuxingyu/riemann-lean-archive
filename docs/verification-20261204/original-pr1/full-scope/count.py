#!/usr/bin/env python3
"""Compare all changed Lean source blobs and reproduce Main and CritLine import-graph scopes."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BASE = 'b32465bf0a42b702d7834fbb5f983fe413fa5aa6'
HEAD = '550ee3100e5b5460da2d373a80a5fffe2c2377f2'
PROJECT = 'project/lean/original/'
SOURCE = PROJECT + 'src/'
INDEX = 'project/lean/dependencies/'
AUDIT = 'audits/lean_simplification_20261125/'
TARGETS = ('Main', 'Formalism.GammaFactorNonvanishing.CritLine')
PLAIN = re.compile(rb"(?m)^import[ \t]+([^\s]+?)[ \t]*\r?$")


def module(path):
    assert path.startswith(SOURCE) and path.endswith('.lean'), path
    return sys.intern(path[len(SOURCE):-5].replace('/', '.'))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def names_sha(names):
    return sha(''.join(n+'\n' for n in sorted(names)).encode())


def reach(graph, starts):
    result = set(starts)
    todo = list(result)
    while todo:
        for nxt in graph.get(todo.pop(), ()):
            if nxt not in result:
                result.add(nxt)
                todo.append(nxt)
    return result


def build_report(git_dir):
    git = ['git', '--git-dir='+str(git_dir)]
    def call(*args):
        return subprocess.check_output([*git,*args])
    def show(rev, path):
        return call('show',rev+':'+path)
    def tree(rev, path):
        return call('rev-parse',rev+':'+path).decode().strip()
    def inventory(rev):
        return {module(p) for p in call('ls-tree','-r','--name-only','-z',rev,'--',SOURCE).decode().split('\0') if p}

    old_inventory, new_inventory = inventory(BASE), inventory(HEAD)
    chunks = call('diff','--raw','-z','--abbrev=40','--no-renames',BASE,HEAD,'--',SOURCE).split(b'\0')
    changes = {}
    for raw, path in zip(chunks[:-1:2], chunks[1::2], strict=True):
        mode_a, mode_b, a, b, status = raw.decode().split()
        assert status in ('M','A') and mode_b=='100644' and mode_a in (':100644',':000000')
        changes[module(path.decode())] = (a if status=='M' else None,b)

    dup_bytes = show(HEAD,AUDIT+'duplicate_import_changes.jsonl')
    dup = {module(r['path']):r for r in map(json.loads,dup_bytes.splitlines())}
    pf_bytes = show(HEAD,AUDIT+'proof_changes.json')
    pf = {module(r['path']):r for r in json.loads(pf_bytes)['files']}
    assert not set(pf)&set(dup) and set(changes)==set(dup)|set(pf)
    meta = json.loads(show(BASE,INDEX+'manifest.json'))
    assert tree(BASE,INDEX.rstrip('/'))==tree(HEAD,INDEX.rstrip('/'))
    graph = defaultdict(set)
    combined = hashlib.sha256()
    counted = size = 0
    for part in meta['parts']:
        proc = subprocess.Popen([*git,'show',BASE+':'+INDEX+part['file']],stdout=subprocess.PIPE)
        part_hash = hashlib.sha256()
        lines = nbytes = 0
        for line in proc.stdout:
            combined.update(line)
            part_hash.update(line)
            row = json.loads(line)
            if row['in_bundle']:
                graph[sys.intern(row['source'])].add(sys.intern(row['target']))
            lines += 1
            nbytes += len(line)
        assert proc.wait()==0 and lines==part['line_count'] and nbytes==part['bytes'] and part_hash.hexdigest()==part['sha256']
        counted += lines
        size += nbytes
    assert (counted,size,combined.hexdigest())==(meta['original']['line_count'],meta['original']['bytes'],meta['original']['sha256'])
    assert all(a in old_inventory and deps<=old_inventory for a,deps in graph.items())

    def scopes(inventory):
        parents = defaultdict(set)
        for consumer, deps in graph.items():
            for dependency in deps:
                parents[dependency].add(consumer)
        proof_impacted = reach(parents,set(pf)&inventory)
        dup_impacted = reach(parents,set(dup)&inventory)
        all_impacted = proof_impacted|dup_impacted
        scopes = {}
        safe_sets = {}
        for target in TARGETS:
            closure = reach(graph,{target})
            assert closure<=inventory
            direct = set(changes)&closure
            affected = all_impacted&closure
            unchanged = closure-affected
            safe_sets[target] = unchanged
            scopes[target] = {
                'closure_including_target':len(closure), 'closure_sha256':names_sha(closure),
                'direct_changed_sources':len(direct), 'direct_changed_names_sha256':names_sha(direct),
                'direct_duplicate_cleanup':len(set(dup)&closure),
                'direct_proof_files':sorted(set(pf)&closure),
                'reverse_affected_including_direct':len(affected), 'reverse_affected_names_sha256':names_sha(affected),
                'indirect_only':len(affected-direct), 'unaffected_source_and_transitive_imports':len(unchanged),
                'unaffected_names_sha256':names_sha(unchanged),
                'reverse_affected_by_proof_files':len(proof_impacted&closure),
                'reverse_affected_by_duplicate_cleanup':len(dup_impacted&closure),
                'reverse_affected_by_both':len(proof_impacted&dup_impacted&closure)}
        return scopes,safe_sets

    baseline, old_safe = scopes(old_inventory)
    # Read from both Git snapshots, validate the declared edits, and reconstruct each changed local header.
    with tempfile.TemporaryFile() as requests:
        for a,b in changes.values():
            for oid in [a,b]:
                if oid:
                    requests.write((oid+'\n').encode())
        requests.seek(0)
        proc = subprocess.Popen([*git,'cat-file','--batch'],stdin=requests,stdout=subprocess.PIPE)
        def read_blob(oid, digest):
            if oid is None:
                assert digest is None
                return None
            stored, kind, length = proc.stdout.readline().split()
            assert stored.decode()==oid and kind==b'blob'
            data = proc.stdout.read(int(length))
            assert proc.stdout.read(1)==b'\n' and sha(data)==digest
            return data
        changed_header_sets = []
        for name,(oid_a,oid_b) in changes.items():
            record = dup.get(name,pf.get(name))
            before = read_blob(oid_a,record['before_sha256'])
            after = read_blob(oid_b,record['after_sha256'])
            old_imports = {sys.intern(s.decode()) for s in PLAIN.findall(before or b'')}
            new_imports = {sys.intern(s.decode()) for s in PLAIN.findall(after)}
            assert old_imports&old_inventory == graph.get(name,set()), name
            if name in dup:
                lines = before.splitlines(keepends=True)
                removed = set(record['removed_lines'])
                assert b''.join(line for i,line in enumerate(lines,1) if i not in removed)==after
                assert old_imports==new_imports,name
            if old_imports != new_imports:
                changed_header_sets.append(name)
            graph[name]=new_imports&new_inventory
        assert proc.wait()==0
    candidate, new_safe = scopes(new_inventory)
    assert old_safe==new_safe
    config = {}
    for f in ['lean-toolchain','lakefile.toml','lake-manifest.json']:
        assert tree(BASE,PROJECT+f)==tree(HEAD,PROJECT+f)
        config[f]=tree(BASE,PROJECT+f)
    return {
        'baseline_git':BASE,'candidate_git':HEAD,'original_project_config_identical_git_blobs':config,
        'source_trees':{'baseline':tree(BASE,SOURCE.rstrip('/')),'candidate':tree(HEAD,SOURCE.rstrip('/'))},
        'source_module_counts':{'baseline':len(old_inventory),'candidate':len(new_inventory)},
        'verified_import_index':{'parts':len(meta['parts']),'rows':counted,'bytes':size,'sha256':combined.hexdigest()},
        'changes':{'modified':sum(a is not None for a,b in changes.values()),'added':sorted(new_inventory-old_inventory),
          'deleted':sorted(old_inventory-new_inventory),'duplicate_cleanup':len(dup),
          'proof_manifest_files':sorted(pf),'unique_explicit_header_import_set_changed':sorted(changed_header_sets),
          'input_manifests_sha256':{'duplicate_import_changes.jsonl':sha(dup_bytes),'proof_changes.json':sha(pf_bytes)}},
        'baseline':baseline,'candidate':candidate,'actual_candidate_lake_trace_hits_measured':False,
        'digest_convention':'SHA-256 of sorted UTF-8 Lean module names, one LF after each name.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('git_dir',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.write_text(json.dumps(build_report(args.git_dir),indent=2,ensure_ascii=False)+'\n')
