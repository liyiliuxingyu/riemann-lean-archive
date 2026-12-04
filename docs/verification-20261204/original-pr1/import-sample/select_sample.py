#!/usr/bin/env python3
"""Choose a fixed, directory-diverse sample of duplicate-import-only modules with small, unchanged prerequisite closures."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess

BASE = 'b32465bf0a42b702d7834fbb5f983fe413fa5aa6'
CANDIDATE = '550ee3100e5b5460da2d373a80a5fffe2c2377f2'
SRC = 'project/lean/original/src/'
AUDIT = 'audits/lean_simplification_20261125/duplicate_import_changes.jsonl'
INDEX = 'project/lean/dependencies/'
INDEX_SHA = '1321696d0bd1141923163735d6479916ba1bf4061e2e78c7427fa0e3fe36c431'
MANIFEST_SHA = 'f09043aadcaca61b53b775be7895bc789aad9b09fe82780c144b6654e3bd8e08'
EXCLUDE = '''Development.AbelianVarietyTheory.Definitions.Foundations.RayPrimes
Development.AbelianVarietyTheory.Proofs.IwasawaDecomposition.DirichletLZeroSymmetry
Development.AutomorphicArithmetic.CharacterBoxes.ClaimStrip
Development.AutomorphicArithmetic.CharacterBoxes.HalfPlane
Formalism.GL3MeanSquares.PrimeCountAsymptoticInProgressions
Formalism.GL3MeanSquares.SmoothedRemainderRealIntegralFormula
Formalism.GammaFactorNonvanishing.GammaFactor
Formalism.LandauZeroFreeBounds.Statement
ReciprocityTheory.GaloisValuations.ContinuousConstSMulQuotient
ReciprocityTheory.GaloisValuations.SeparatedDvrSecondCohomologyMem'''.splitlines()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def eligible_inputs(git_dir):
    git = ['git', '--git-dir=' + str(git_dir)]
    def show(rev, path):
        return subprocess.check_output([*git, 'show', rev + ':' + path])
    def tree(rev):
        return subprocess.check_output([*git, 'rev-parse', rev + ':' + INDEX.rstrip('/')]).strip()
    if tree(BASE) != tree(CANDIDATE):
        raise ValueError('Dependency index differs between snapshots')
    audit = show(CANDIDATE, AUDIT)
    if sha(audit) != MANIFEST_SHA:
        raise ValueError('Unexpected duplicate-import change manifest')
    changes = {row['path'][len(SRC):-5].replace('/', '.'): row for row in map(json.loads, audit.splitlines())}
    dependencies = defaultdict(set)
    external = defaultdict(set)
    index_sha = hashlib.sha256()
    index = json.loads(show(BASE, INDEX + 'manifest.json'))
    for part in index['parts']:
        process = subprocess.Popen([*git, 'show', BASE + ':' + INDEX + part['file']], stdout=subprocess.PIPE)
        part_hash = hashlib.sha256()
        for line in process.stdout:
            index_sha.update(line)
            part_hash.update(line)
            row = json.loads(line)
            dest = dependencies if row['in_bundle'] else external
            dest[row['source']].add(row['target'])
        if process.wait() or part_hash.hexdigest() != part['sha256']:
            raise ValueError('Invalid index part ' + part['file'])
    if index_sha.hexdigest() != INDEX_SHA or len(changes) != 19897:
        raise ValueError('Unexpected references')
    proofs = json.loads(show(CANDIDATE, 'audits/lean_simplification_20261125/proof_changes.json'))['files']
    changed_names = set(changes) | {r['path'][len(SRC):-5].replace('/', '.') for r in proofs}
    excluded_prerequisites = changed_names | set(EXCLUDE)
    closures = {}
    for name in sorted(changes):
        if name in EXCLUDE:
            continue
        prior = set()
        todo = list(dependencies.get(name, ()))
        while todo and len(prior) < 4:
            dep = todo.pop()
            if dep not in prior:
                prior.add(dep)
                todo.extend(dependencies.get(dep, ()))
        if len(prior) <= 3 and not prior.intersection(excluded_prerequisites):
            closures[name] = sorted(prior)
    return closures, changes, dependencies, external


def selection(git_dir):
    closures, changes, dependencies, external = eligible_inputs(git_dir)
    git = ['git', '--git-dir=' + str(git_dir)]
    def show(rev, path):
        return subprocess.check_output([*git, 'show', rev + ':' + path])
    # All selected project prerequisites must have invariant source and transitive sources on both sides.
    pool = list(closures)
    def rank(name):
        return sha(name.encode())
    # One qualifier per top-level directory, then visit increasingly specific source directories.
    ordered = sorted(pool, key=lambda n: (len(closures[n]), rank(n), n))
    chosen = []
    for depth in range(1, max(n.count(".") for n in pool) + 1):
        seen = {tuple(n.split('.')[:-1][:depth]) for n in chosen}
        for n in ordered:
            key = tuple(n.split('.')[:-1][:depth])
            if key not in seen and len(chosen) < 8:
                chosen.append(n)
                seen.add(key)
    if len(chosen) != 8:
        raise ValueError(f'Insufficient qualifying directories: {len(pool)}, {chosen}')
    targets = []
    for n in chosen:
        r = changes[n]
        old, new = (show(rev, r['path']) for rev in (BASE, CANDIDATE))
        lines = old.splitlines(keepends=True)
        removed = set(r['removed_lines'])
        if sha(old) != r['before_sha256'] or sha(new) != r['after_sha256']:
            raise ValueError('Unexpected source digest: ' + n)
        if b''.join(line for i, line in enumerate(lines, 1) if i not in removed) != new:
            raise ValueError('Additional changes: ' + n)
        removed_lines = [lines[i-1].decode().strip() for i in sorted(removed)]
        remaining = {l.strip() for l in new.decode().splitlines()}
        if not removed_lines or any(not x.startswith('import ') or x not in remaining for x in removed_lines):
            raise ValueError('Unexpected removed import: ' + n)
        prereqs = []
        for dep in closures[n]:
            path = SRC + dep.replace('.', '/') + '.lean'
            blobs = [subprocess.check_output([*git, 'rev-parse', rev + ':' + path]).decode().strip() for rev in (BASE,CANDIDATE)]
            if blobs[0] != blobs[1]:
                raise ValueError('Changed prerequisite: ' + dep)
            prereqs.append({'name': dep, 'git_blob': blobs[0], 'project_imports': sorted(dependencies.get(dep, ()))})
        targets.append(dict(module=n, **r, removed_source=removed_lines, unchanged_project_prerequisites=prereqs,
                            direct_external_imports=sorted(external.get(n, ())),
                            closure_external_imports=sorted(set().union(*(external.get(m,set()) for m in [n,*closures[n]])))))
    return {'baseline': BASE, 'candidate': CANDIDATE, 'dependency_index_sha256': INDEX_SHA,
            'manifest_sha256': MANIFEST_SHA, 'source_change_population': len(changes),
            'excluded_modules_from_other_run': EXCLUDE, 'eligible_with_up_to_three_unchanged_project_prerequisites': len(pool),
            'eligible_counts_by_project_closure_including_self': dict(sorted(Counter(1+len(closures[n]) for n in pool).items())),
            'eligible_top_level_counts': dict(sorted(Counter(n.split('.')[0] for n in pool).items())),
            'selected': targets}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('git_dir', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(selection(args.git_dir), indent=2) + '\n')
