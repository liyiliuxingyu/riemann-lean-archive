#!/usr/bin/env python3
"""Round-trip the newly added PR #1 GammaFactor module with the original project configuration."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from probe import CANDIDATE, CONFIG, LEAN_COMMIT, OBJECTS, blob, module_path, read_map, sha

TARGET = 'Formalism.GammaFactorNonvanishing.GammaFactor'
DEPENDENCY = 'Mathlib.NumberTheory.LSeries.DirichletContinuation'
REL = Path('src') / module_path(TARGET).with_suffix('.lean')
GAMMA_BLOB = 'fc18eda5b69aa26f060f93b716a0fa6b6a6768f5'


def collect(project):
    module = module_path(TARGET)
    lib = project / '.lake/build/lib/lean' / module
    ir = project / '.lake/build/ir' / module
    trace = json.loads(lib.with_suffix('.trace').read_text())
    return {'depHash': trace['depHash'], 'facets': {
        ext: sha(path.with_suffix('.' + ext))
        for ext, path in [('olean', lib), ('ilean', lib), ('c', ir)]}}


def probe(project, work, receipt):
    work.mkdir(parents=True, exist_ok=False)
    if subprocess.check_output(['lean', '--githash'], text=True).strip() != LEAN_COMMIT:
        raise ValueError('Unexpected compiler')
    git_blobs = {name: OBJECTS[name] for name in CONFIG} | {str(REL): GAMMA_BLOB}
    for rel, expected in git_blobs.items():
        if blob(project / rel) != expected:
            raise ValueError('Unexpected input: ' + rel)
    deps = {dep['name']: dep['rev'] for dep in json.loads((project / 'lake-manifest.json').read_text())['packages']}
    for name, commit in deps.items():
        actual = subprocess.check_output(['git', '-C', project / '.lake/packages' / name,
                                          'rev-parse', 'HEAD'], text=True).strip()
        if commit != actual:
            raise ValueError('Unexpected package revision: ' + name)
    a, b = work / 'job-a', work / 'job-b'
    for dst in (a, b):
        for rel in git_blobs:
            (dst / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(project / rel, dst / rel)
        (dst / '.lake').mkdir()
        (dst / '.lake/packages').symlink_to(project / '.lake/packages')
    results = []
    def lake(dst, case, args, expected=0):
        env = dict(os.environ, LAKE_CACHE_DIR=str(dst / '.lake/cache'), LAKE_RESTORE_ARTIFACTS='true',
                   LEAN_NUM_THREADS='2', RUST_MIN_STACK='67108864')
        # Lake's default reads the cache but does not populate it for external packages.
        env.pop('LAKE_ARTIFACT_CACHE', None)
        start = time.monotonic()
        proc = subprocess.run(['lake', *args], cwd=dst, env=env, text=True, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
        (work / (case + '.log')).write_text(proc.stdout)
        results.append({'case': case, 'args': args, 'exit': proc.returncode,
                        'seconds': round(time.monotonic() - start, 3)})
        if proc.returncode != expected:
            raise RuntimeError(f'{case}: exit {proc.returncode}\n{proc.stdout[-2200:]}')
        return proc.stdout
    external = lake(a, 'external-prerequisite', ['--no-build', '--rehash', 'build', '+' + DEPENDENCY])
    map_file, checkpoint = work / 'map.jsonl', work / 'checkpoint'
    build = lake(a, 'build', ['--rehash', '-v', 'build', '+' + TARGET + ':ltar', '-o', str(map_file)])
    if not re.search(r'Built ' + re.escape(TARGET) + r'(?: |$)', build, re.MULTILINE):
        raise RuntimeError('Did not observe elaboration of the changed source')
    generated = collect(a)
    mapping = read_map(map_file)
    if not re.fullmatch(r'[0-9a-f]{16}\.ltar', mapping[generated['depHash']]):
        raise ValueError('Unexpected mapping from target trace to archive')
    archive = a / '.lake/build/ir' / module_path(TARGET).with_suffix('.ltar')
    name = mapping[generated['depHash']]
    # Only cache the authentic archive created by the command above. Keep the shared external builds read-only.
    artifacts = a / '.lake/cache/artifacts'
    artifacts.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(archive, artifacts / name)
    # -o also records an external ProofWidgets package-lock.json artifact. The original
    # external checkout and its verified build are supplied in both jobs.
    root_mapping = {generated['depHash']: name}
    root_map_file = work / 'module-map.jsonl'
    root_map_file.write_text('"2026-03-17"\n' + json.dumps([generated['depHash'], name]) + '\n')
    lake(a, 'stage', ['cache', 'stage', str(root_map_file), str(checkpoint)])
    if sha(archive) != sha(checkpoint / name) or read_map(checkpoint / 'outputs.jsonl') != root_mapping:
        raise RuntimeError('Staged checkpoint differs from build output')
    files = {p.name: {'bytes': p.stat().st_size, 'sha256': sha(p)} for p in sorted(checkpoint.iterdir())}
    shutil.rmtree(a / '.lake/build')
    shutil.rmtree(a / '.lake/cache')
    request = ['--no-build', '--rehash', '-v', 'build', '+' + TARGET]
    lake(b, 'cold-negative', request, 3)
    lake(b, 'unstage', ['cache', 'unstage', str(checkpoint)])
    restored = lake(b, 'no-build-restore', request)
    if 'Unpacked ' + TARGET not in restored or collect(b) != generated:
        raise RuntimeError('Restored root products differ or did not originate in snapshot')
    out = {'candidate': CANDIDATE, 'lean_commit': LEAN_COMMIT, 'module': TARGET,
           'candidate_change': 'added by PR #1', 'input_git_blobs': git_blobs,
           'external_git_checkouts': deps, 'external_prerequisite_log': external.strip(),
           'cache_write_mode': 'Only the freshly built candidate LTAR was copied into the local staging cache.',
           'complete_lake_output_map': mapping, 'root_subset_staged': root_mapping, 'identical_before_and_after': generated,
           'checkpoint_files': files, 'old_build_dir_and_cache_removed': True,
           'fresh_absolute_job_dir': True, 'build_and_restore_lines': [
               line for log in (build, restored) for line in log.splitlines()
               if re.search(r'\] (Built|Unpacked) ' + re.escape(TARGET) + r'(?: |$)', line)],
           'command_results': results}
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(out, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ['candidate_project', 'new_workspace', 'receipt']:
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    probe(args.candidate_project.resolve(), args.new_workspace.resolve(), args.receipt.resolve())
