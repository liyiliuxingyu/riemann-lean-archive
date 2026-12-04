#!/usr/bin/env python3
"""Re-elaborate both unmodified CritLine source files against unchanged baseline import artifacts."""

import argparse
import gzip
import hashlib
import json
import os
import shutil
from pathlib import Path
import subprocess
import tempfile
import tomllib

from check import (ALLOWED_AXIOMS, CRITICAL, GAMMA, HERE, PINS, external_environment,
                   lean_options, module_path, run_logged, save)

MANIFEST_URL = 'https://rh-cache.taucetiproject.org/bootstrap/e50d09817ad81469f737e8f637561e6ccf86c670/modules.jsonl.gz'
MANIFEST_SHA = '292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04'
MIT_URL = 'https://math.mit.edu/~drew/grh/project-oleans.sha256'
MIT_SHA = '375cbee2fc3fc0f5088ef2e6dc9a5ac5530924310dc62422ec65aac9dc4c1d25'
STORE = 'https://rh-cache.taucetiproject.org/artifacts/leanprover-community/riemann-hypothesis/'
PLAN_GZIP_SHA256 = "82491b09b4fc3546333092e9619ae3769493bafddd13b74c33d62ad0ad02b3f1"
PLAN_JSON_SHA256 = '370f6052473405c339c4073eb107a3e8a3a89b86b944c06592af91ad87ad77cf'
EXPORTS = ['Formalism.VW.gammaFactor_ne_zero', 'Formalism.VW.critLine', 'Formalism.VW.rh_of_every']
ANALYTIC = 'Mathlib.NumberTheory.LSeries.DirichletContinuation'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def get_manifest(root, name, url, sha):
    path = root / name
    subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location', '--retry', '3',
                    '--output', path, url], check=True)
    if digest(path) != sha:
        raise ValueError('Manifest SHA-256 mismatch: ' + name)
    return path


def load_plan(locked):
    if digest(locked) != PLAN_GZIP_SHA256:
        raise ValueError('Compressed project closure list checksum mismatch')
    raw = gzip.decompress(locked.read_bytes())
    if hashlib.sha256(raw).hexdigest() != PLAN_JSON_SHA256:
        raise ValueError('Uncompressed project closure list checksum mismatch')
    return json.loads(raw)


def restore(root, only_targets=False):
    report = root / 'report'
    report.mkdir(parents=True, exist_ok=True)
    plan = load_plan(HERE / 'critline-closures.json.gz')
    names = plan['baseline-topo']
    if (len(names), len(plan['candidate-topo']), len(plan['candidate-affected'])) != (14301, 14302, 5966):
        raise ValueError('Unexpected source impact scope')
    if only_targets:
        names = names[-3:]
    manifest = get_manifest(root, 'original-modules.jsonl.gz', MANIFEST_URL, MANIFEST_SHA)
    mit = get_manifest(root, 'project-oleans.sha256', MIT_URL, MIT_SHA)
    with gzip.open(manifest, 'rt') as f:
        header = json.loads(next(f))
        rows = {a[0]: a for a in map(json.loads, f)}
    if (header['source_tree'], header['toolchain'], len(rows)) != (
            '24df20b62d9976ccd20da819bc20b16f808f0fdd', 'leanprover/lean4:v4.33.1', 175187):
        raise ValueError('Unexpected cache identity')
    checksums = {path.removeprefix('./'): value for value, path in (line.split() for line in mit.read_text().splitlines())}
    outputs = root / 'frozen'
    outputs.mkdir(exist_ok=True)
    evidence_path = report / 'frozen-olean-digests.jsonl'
    journal = evidence_path.open('w')
    matches = 0
    with journal, tempfile.TemporaryDirectory(dir=root) as tempdir:
        tmp = Path(tempdir)
        for start in range(0, len(names), 192):
            jobs = []
            downloads = []
            chunk = names[start:start+192]
            for name in chunk:
                _, dep, filename, sha = rows[name]
                downloads += [f'url = "{STORE}{filename[:-5]}.art"', f'output = "{tmp/filename}"']
                parent = module_path(name).parent
                lib = outputs / parent
                ir = tmp / 'ir' / parent
                lib.mkdir(parents=True, exist_ok=True)
                ir.mkdir(parents=True, exist_ok=True)
                jobs.append(dict(file=str(tmp / filename), hash=dep, base=[str(lib), str(ir)]))
            config = tmp / 'curl.conf'
            config.write_text('\n'.join(downloads) + '\n')
            subprocess.run(['curl','--disable','--silent','--show-error','--fail','--location','--parallel',
                            '--parallel-max','32','--retry','3','--retry-all-errors','--max-time','120',
                            '--user-agent','RiemannHypothesisCache/1.0','--config',config], check=True)
            for name in chunk:
                _, _, filename, sha = rows[name]
                if digest(tmp / filename) != sha:
                    raise ValueError('Wrong LTAR: ' + name)
            # Rayon decompresses nested Lean expressions on Rust worker-thread stacks.
            stack_bytes = max(64 * 1024 * 1024, int(os.environ.get('RUST_MIN_STACK', '0')))
            subprocess.run(['leantar','--jobs','2','-f','-x','-j','-'], input=json.dumps(jobs),
                           text=True, check=True, env={**os.environ, 'RUST_MIN_STACK': str(stack_bytes)})
            for name in chunk:
                _, _, filename, sha = rows[name]
                rel = module_path(name).with_suffix('.olean')
                obj = outputs / rel
                actual = digest(obj)
                published = checksums[rel.as_posix()]
                if only_targets and actual != published:
                    raise ValueError('Kernel-replay input differs from the MIT olean: ' + name)
                matches += int(actual == published)
                journal.write(json.dumps([name, sha, actual, published, actual == published]) + '\n')
                for path in [tmp / filename, obj.with_suffix('.ilean'), obj.with_suffix('.trace'),
                             (tmp / 'ir' / rel).with_suffix('.c')]:
                    path.unlink(missing_ok=True)
            journal.flush()
            print('Restored and hashed', start+len(chunk), 'of', len(names), flush=True)
    save(report / 'frozen-summary.json', {'manifest_sha256':MANIFEST_SHA, 'mit_manifest_sha256':MIT_SHA,
         'modules':len(names), 'mit_identical':matches, 'mit_different':len(names)-matches,
         'frozen_project_oleans_directory':str(outputs), 'source_affected_candidate_project_modules':5966})
    return outputs


def run(root):
    frozen = restore(root)
    external, env_report = external_environment(root)
    report = root / 'report'
    apis = {}
    for version in ['baseline', 'candidate']:
        project = root / version
        src = project / 'src'
        out = project / 'critical-out'
        # Lean resolves a top-level module directory from a single search root.
        # Hard-link the verified dependencies so fresh and frozen modules share it.
        shutil.copytree(frozen, out, copy_function=os.link)
        cfg = tomllib.loads((project / 'lakefile.toml').read_text())
        flags = [*cfg['moreLeanArgs'], *lean_options(cfg['leanOptions'])]
        env = dict(os.environ, LEAN_PATH=os.pathsep.join(map(str,[out, *external])))
        fresh = [CRITICAL] if version == 'baseline' else [GAMMA, CRITICAL]
        for name in fresh:
            rel = module_path(name)
            obj = out / rel.with_suffix('.olean')
            obj.parent.mkdir(parents=True, exist_ok=True)
            # Compile a new inode. A write through a frozen hard link would change
            # the baseline evidence and the starting point of the other build.
            obj.unlink(missing_ok=True)
            run_logged(['lean','-j2',*flags,'--root='+str(src),'-o',obj,src / rel],
                       report / (version+'-critline.log'), cwd=src, env=env)
        r = subprocess.run(['lean','-j1','--run',HERE / 'Probe.lean',CRITICAL,*EXPORTS],
                           env=env, capture_output=True, text=True)
        (report / (version+'-critline-probe.stderr')).write_text(r.stderr)
        r.check_returncode()
        entries = [json.loads(line) for line in r.stdout.splitlines()]
        if [e['declaration'] for e in entries] != EXPORTS:
            raise ValueError('Wrong declarations from ' + version)
        if any(not e['is_theorem'] or not set(e['axioms']) <= ALLOWED_AXIOMS for e in entries):
            raise ValueError('Unexpected declaration kind or axioms')
        save(report / (version+'-critline-api.json'), entries)
        apis[version] = entries
        env_report['versions'][version] = {'commit':PINS['versions'][version]['commit'],'fresh_source_modules':fresh}
    for a,b in zip(apis['baseline'],apis['candidate'],strict=True):
        for key in ['type_expr_bound_name_hygiene_erased','level_parameters']:
            if a[key] != b[key]:
                raise ValueError('Changed '+key+': '+a['declaration'])
    env_report.update(scope='Both CritLine source files re-elaborated. Candidate uses its freshly compiled GammaFactor; every other imported project module is frozen at baseline.',
        candidate_transitive_source_modules_that_may_require_recompilation=5966,
        complete_candidate_source_closure_rebuilt=False,
        compared_types=EXPORTS,baseline_axioms=[e['axioms'] for e in apis['baseline']],
        candidate_axioms=[e['axioms'] for e in apis['candidate']])
    save(report / 'critline-comparison.json',env_report)


def kernel_replay(root):
    frozen = restore(root, only_targets=True)
    external, records = external_environment(root, required={ANALYTIC})
    project = root / 'candidate'
    src = project / 'src'
    report = root / 'report'
    cfg = tomllib.loads((project / 'lakefile.toml').read_text())
    flags = [*cfg['moreLeanArgs'], *lean_options(cfg['leanOptions'])]
    out = project / 'replay-out'
    obj = out / module_path(GAMMA).with_suffix('.olean')
    obj.parent.mkdir(parents=True)
    env = dict(os.environ, LEAN_PATH=os.pathsep.join(external), GRH_REPLAY_EXTERNAL=ANALYTIC)
    run_logged(['lean','-j1',*flags,'--root='+str(src),'-o',obj,src / module_path(GAMMA)],
               report / 'candidate-replay-helper.log',cwd=src,env=env)
    sources = ['Development.AutomorphicArithmetic.CharacterBoxes.EveryCharacter',
               'Formalism.GammaFactorNonvanishing.RhOfRight', CRITICAL]
    artifacts = [frozen / module_path(name).with_suffix('.olean') for name in sources]
    command = ['lean','-j1','--run',HERE / 'Replay.lean',*artifacts,obj]
    with (report / 'kernel-replay.jsonl').open('w') as outlog, (report / 'kernel-replay.stderr').open('w') as errlog:
        subprocess.run(command,env=env,stdout=outlog,stderr=errlog,check=True)
    cases = [json.loads(s) for s in (report / 'kernel-replay.jsonl').read_text().splitlines()]
    if len(cases) != 2 or any([r['name'] for r in c['theorems']] != EXPORTS for c in cases):
        raise ValueError('Incomplete kernel replay')
    if cases[0]['theorems'] != cases[1]['theorems']:
        raise ValueError('Changed theorem type, universe parameters or axioms')
    records.update(external_root=ANALYTIC, fresh_candidate_module=GAMMA, fresh_olean_sha256=digest(obj),
                   complete_candidate_source_closure_rebuilt=False,
                   frozen_project_modules=sources, compared_declarations=EXPORTS)
    save(report / 'kernel-replay-summary.json',records)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('workspace',type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--target-artifacts-only',action='store_true',help='Restore the three independently manifested frozen kernel-replay inputs')
    mode.add_argument('--kernel-replay',action='store_true',help='Kernel-check the real frozen proof terms and repeat with the newly compiled candidate GammaFactor')
    args=p.parse_args()
    if args.target_artifacts_only:
        restore(args.workspace.resolve(),only_targets=True)
    elif args.kernel_replay:
        kernel_replay(args.workspace.resolve())
    else:
        run(args.workspace.resolve())
