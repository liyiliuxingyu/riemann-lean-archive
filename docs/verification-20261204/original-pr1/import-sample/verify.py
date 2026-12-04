#!/usr/bin/env python3
"""Rebuild eight fixed duplicate-import source pairs with the original Lake configuration."""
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
MANIFEST_SHA = '292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04'
MIT_SHA = '375cbee2fc3fc0f5088ef2e6dc9a5ac5530924310dc62422ec65aac9dc4c1d25'
CACHE_URL = 'https://rh-cache.taucetiproject.org/artifacts/leanprover-community/riemann-hypothesis/'
LEAN = '819816b2e0a3bf405af45ae5c7af2491d8f5bee6'
PROJECT = 'project/lean/original/'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return digest(path.read_bytes())


def rel(name):
    return Path(*name.split('.'))


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def source(git, rev, path, pinned):
    spec = rev + ':' + path
    if git is None:
        oid = pinned
        local = None
    else:
        oid = subprocess.check_output([*git, 'rev-parse', spec], text=True).strip()
        if oid != pinned:
            raise ValueError('Git object differs from the fixed source manifest: ' + path)
        local = subprocess.run([*git, 'cat-file', '-p', oid], env=dict(os.environ, GIT_NO_LAZY_FETCH='1'),
                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    if local is not None and local.returncode == 0:
        data = local.stdout
    else:
        url = f'https://raw.githubusercontent.com/liyiliuxingyu/riemann-lean-archive/{rev}/{path}'
        data = subprocess.check_output(['curl', '-fsSL', '--retry', '3', '--max-time', '90', url])
    if hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest() != oid:
        raise ValueError('Invalid Git blob: ' + path)
    return data, oid


def prepare(work, git_dir, locked_project, manifest, mit):
    sample = json.loads((HERE / 'sample.json').read_text())
    pins = json.loads((HERE/'source-pins.json').read_text())
    if any(sample[side] != pins[side] for side in ('baseline','candidate')):
        raise ValueError('Unexpected source commits')
    git = None if git_dir is None else ['git', '--git-dir=' + str(git_dir)]
    if sha(manifest) != MANIFEST_SHA or sha(mit) != MIT_SHA:
        raise ValueError('Invalid baseline reference manifest')
    if subprocess.check_output(['lean', '--githash'], text=True).strip() != LEAN:
        raise ValueError('Unexpected Lean compiler')
    work.mkdir(parents=True, exist_ok=False)
    deps = {r['name']: r['git_blob'] for t in sample['selected'] for r in t['unchanged_project_prerequisites']}
    source_info = {}
    for side in ('baseline', 'candidate'):
        dst = work / side
        rev = sample[side]
        source_info[side] = {}
        files = [(PROJECT + f, None) for f in ['lakefile.toml','lake-manifest.json','lean-toolchain']]
        files += [(PROJECT + 'src/' + str(rel(name).with_suffix('.lean')), None) for name in deps]
        hash_key = 'before_sha256' if side == 'baseline' else 'after_sha256'
        files += [(t['path'], t[hash_key]) for t in sample['selected']]
        for path, expected in files:
            pinned = pins['git_blobs'][side][path.removeprefix(PROJECT)]
            data, oid = source(git, rev, path, pinned)
            target = dst / path.removeprefix(PROJECT)
            target.parent.mkdir(parents=True, exist_ok=True)
            if expected and digest(data) != expected:
                raise ValueError('Source digest mismatch: ' + path)
            target.write_bytes(data)
            source_info[side][path.removeprefix(PROJECT)] = oid
        packages = locked_project / '.lake/packages'
        for dependency in json.loads((dst / 'lake-manifest.json').read_text())['packages']:
            checkout = packages / dependency['name']
            actual = subprocess.check_output(['git','-C',checkout,'rev-parse','HEAD'],text=True).strip()
            if actual != dependency['rev']:
                raise ValueError('Unexpected checkout: ' + str(checkout))
        (dst / '.lake').mkdir()
        (dst / '.lake/packages').symlink_to(packages)
    with gzip.open(manifest, 'rt') as f:
        next(f)
        records = {r[0]: r for r in map(json.loads, f) if r[0] in deps}
    suffix = {str(rel(n).with_suffix('.olean')): n for n in deps}
    official = {}
    for line in mit.read_text().splitlines():
        val, path = line.split(); name = suffix.get(path.removeprefix('./'))
        if name:
            official[name] = val
    if set(official) != deps.keys() or records.keys() != deps.keys():
        raise ValueError('Missing baseline cache entry')
    stage = work / 'unchanged-stage'; stage.mkdir()
    with (stage / 'outputs.jsonl').open('w') as out:
        print(json.dumps('2026-03-17'), file=out)
        for name in sorted(deps):
            _, input_hash, archive, expected = records[name]
            subprocess.run(['curl', '-fsSL', '--retry','3',CACHE_URL + archive.removesuffix('.ltar') + '.art',
                            '-o', stage / archive],check=True)
            if sha(stage / archive) != expected:
                raise ValueError('Invalid archive for ' + name)
            print(json.dumps([input_hash, archive], separators=(',',':')), file=out)
    dump(work / 'inputs.json', {'source_git_blobs': source_info, 'source_sample_sha256': sha(HERE/'sample.json'),
        'prerequisite_archives': records, 'independent_mit_sha256': official,
        'reference_manifest_sha256': MANIFEST_SHA, 'mit_manifest_sha256': MIT_SHA,
        'compiler_commit': LEAN, 'baseline': sample['baseline'], 'candidate': sample['candidate']})


def run(work, receipt):
    sample = json.loads((HERE / 'sample.json').read_text())
    if subprocess.check_output(['lean', '--githash'], text=True).strip() != LEAN:
        raise ValueError('Unexpected Lean compiler')
    inputs = json.loads((work / 'inputs.json').read_text())
    if inputs['source_sample_sha256'] != sha(HERE / 'sample.json'):
        raise ValueError('Prepared input selection mismatch')
    logdir = work/'logs'; logdir.mkdir(exist_ok=True)
    env = dict(os.environ, LAKE_RESTORE_ARTIFACTS='true', LEAN_NUM_THREADS='1', RUST_MIN_STACK='67108864')
    env.pop('LAKE_ARTIFACT_CACHE',None)
    def command(side, label, cmd):
        start = time.monotonic(); dst = work / side
        log_file = logdir/(side+'-'+label+'.log')
        print(side, label, 'starting', flush=True)
        with log_file.open('w') as log_stream:
            proc = subprocess.run(cmd, cwd=dst, env=dict(env,LAKE_CACHE_DIR=str(dst/'.lake/cache')),
                                  stdout=log_stream,stderr=subprocess.STDOUT)
        log = log_file.read_text()
        seconds = round(time.monotonic()-start,3)
        print(side, label, proc.returncode, seconds, flush=True)
        if proc.returncode:
            raise RuntimeError(f'{side}/{label}: exit {proc.returncode}\n{log[-2600:]}')
        return log, seconds
    def output(side, name):
        return work/side/'.lake/build/lib/lean'/rel(name).with_suffix('.olean')
    report = dict(inputs, prerequisite_verification={}, pairs=[], all_pairs_built_and_compared=False)
    names = sorted(inputs['prerequisite_archives'])
    stock, independent = work / 'unchanged-stage', work / 'independent-stage'
    independent.mkdir()
    old = work / 'baseline-cache-inspection'
    jobs = []
    for name in names:
        _, dep, archive, _ = inputs['prerequisite_archives'][name]
        lib, ir = (old/k/rel(name).parent for k in ('lib','ir'))
        lib.mkdir(parents=True, exist_ok=True)
        ir.mkdir(parents=True, exist_ok=True)
        jobs.append({'file':str(stock/archive), 'hash':dep, 'base':[str(lib),str(ir)]})
    subprocess.run(['leantar','--jobs','1','-f','-x','-j','-'], cwd=old, env=env,
                   input=json.dumps(jobs), text=True, check=True)
    stock_oleans = {n:old/'lib'/rel(n).with_suffix('.olean') for n in names}
    stock_sha = {n:sha(f) for n,f in stock_oleans.items()}
    identical = [n for n in names if stock_sha[n] == inputs['independent_mit_sha256'][n]]
    rebuild = [n for n in names if n not in identical]
    report['prerequisite_cache_olean_sha256'] = stock_sha
    report['prerequisite_archive_matches_mit'] = identical
    report['prerequisites_rebuilt_locally'] = {}
    def stage_map(path, rows):
        with (path/'outputs.jsonl').open('w') as f:
            print(json.dumps('2026-03-17'),file=f)
            for key,value in rows:
                print(json.dumps([key,value],separators=(',',':')),file=f)
    for n in identical:
        archive = inputs['prerequisite_archives'][n][2]
        shutil.copyfile(stock/archive,independent/archive)
    stage_map(independent, [inputs['prerequisite_archives'][n][1:3] for n in identical])
    local_stages = []
    baseline_sha = {}
    for side in ('baseline','candidate'):
        command(side,'stage',['lake','cache','unstage',str(independent)])
        if side=='baseline':
            for i,n in enumerate(rebuild):
                # Rebuild a prerequisite when its third-party archive differs from MIT's hash.
                mapping = work / f'fresh-prereq-{i}.jsonl'
                cmd = ['lake','--rehash','-v','build','+'+n+':ltar','-o',str(mapping)]
                log,seconds = command(side,f'fresh-prereq-{i}',cmd)
                if not re.search(r'\] Built '+re.escape(n)+r'(?: |$)',log):
                    raise ValueError('Missing fresh source build of ' + n)
                f = output(side,n)
                trace = json.loads(f.with_suffix('.trace').read_text())
                entries = dict(json.loads(l) for l in mapping.read_text().splitlines()[1:])
                key = trace['depHash']
                archive = entries[key]
                if not re.fullmatch(r'[a-f0-9]{16}\.ltar', archive):
                    raise ValueError('Unexpected native Lake archive ' + archive)
                stage = work / f'local-prereq-stage-{i}'
                stage.mkdir()
                shutil.copyfile(work/side/'.lake/build/ir'/rel(n).with_suffix('.ltar'),stage/archive)
                stage_map(stage, [(key,archive)])
                local_stages.append(stage)
                raw,_ = command(side,f'prereq-interface-{i}',['lean','--run',str(HERE/'Compare.lean'),
                                    str(stock_oleans[n]),str(f)])
                report['prerequisites_rebuilt_locally'][n] = {'build_exit':0,'build_seconds':seconds,'command':cmd,
                    'source_input':key,'native_output':archive,'native_archive_sha256':sha(stage/archive),
                    'local_olean_sha256':sha(f),'original_third_party_to_local_comparison':json.loads(raw)}
        else:
            for i,stage in enumerate(local_stages):
                command(side,f'local-stage-{i}',['lake','cache','unstage',str(stage)])
        cmd = ['lake','--no-build','--rehash','-v','build',*['+'+name for name in names]]
        log,seconds = command(side,'dependencies',cmd)
        hashes = {n:sha(output(side,n)) for n in names}
        if any(hashes[n] != inputs['independent_mit_sha256'][n] for n in identical):
            raise ValueError('Previously verified MIT digest changed')
        if side=='baseline':
            baseline_sha = hashes
        elif hashes != baseline_sha:
            raise ValueError('The two sides received different prerequisite bytes')
        for n in names:
            trace = json.loads(output(side,n).with_suffix('.trace').read_text())
            expected_input = (report['prerequisites_rebuilt_locally'][n]['source_input']
                              if n in rebuild else inputs['prerequisite_archives'][n][1])
            if trace['depHash'] != expected_input:
                raise ValueError('Mismatched prerequisite Lake dependency hash: '+n)
        report['prerequisite_verification'][side] = {'exit':0,'seconds':seconds,'command':cmd,
                'unpacked_count':sum('Unpacked '+n in log for n in names),
                'verified_prerequisite_olean_sha256':hashes,'last_line':log.splitlines()[-1]}
    dump(receipt,report)
    for n,target in enumerate(sample['selected'],1):
        name=target['module']; row={'module':name,'builds':{}}
        for side in ('baseline','candidate'):
            cmd=['lake','--rehash','-v','build','+'+name]
            log, seconds = command(side,str(n),cmd)
            native=[l for l in log.splitlines() if re.search(r'\] Built ' + re.escape(name) + r'(?: |$)',l)]
            if len(native) != 1:
                raise ValueError('No fresh source elaboration for ' + name)
            f=output(side,name); trace=json.loads(f.with_suffix('.trace').read_text())
            row['builds'][side]={'exit':0,'seconds':seconds,'command':cmd,'lake_log_entry':native[0],
                                 'depHash':trace['depHash'],'olean_sha256':sha(f)}
        cmd=['lean','--run',str(HERE/'Compare.lean'),str(output('baseline',name)),str(output('candidate',name))]
        compare,elapsed=command('candidate',str(n)+'-comparison',cmd)
        row['declarations']=json.loads(compare);row['comparison_seconds']=elapsed
        report['pairs'].append(row);dump(receipt,report)
        print(f'{n}/{len(sample["selected"])} {name}',flush=True)
    report['all_pairs_built_and_compared'] = len(report['pairs'])==len(sample['selected'])
    deltas = ['baseline_only_names', 'candidate_only_names','raw_type_different',
              'bound_name_hygiene_erased_type_different','universe_parameters_different',
              'constant_info_kind_different','raw_value_expr_different','baseline_missing_axiom_records',
              'candidate_missing_axiom_records','exported_axioms_different']
    report['summary'] = {'compiled_source_files':2 * len(report['pairs']),
        'declarations_per_side':{key:sum(r['declarations'][key+'_count'] for r in report['pairs']) for key in ('baseline','candidate')},
        'paired_values':sum(r['declarations']['declarations_with_values_on_both_sides'] for r in report['pairs']),
        'count_by_comparison':{key:sum(len(r['declarations'][key]) for r in report['pairs']) for key in deltas}}
    report['strict_compiled_declaration_comparison_passed'] = not any(report['summary']['count_by_comparison'].values())
    dump(receipt,report)
    if not report['strict_compiled_declaration_comparison_passed']:
        raise RuntimeError('Some serialized declaration fields or exported axiom records differ; see the per-declaration receipt')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_subparsers(dest='mode',required=True)
    pre=modes.add_parser('prepare')
    for n in ('work','git_dir','locked_project','manifest','mit'):
        pre.add_argument(n,type=Path)
    fixed=modes.add_parser('prepare-fixed')
    for n in ('work','locked_project','manifest','mit'):
        fixed.add_argument(n,type=Path)
    go=modes.add_parser('run');go.add_argument('work',type=Path);go.add_argument('receipt',type=Path)
    a=p.parse_args();d=vars(a);mode=d.pop('mode');d={k:v.resolve() for k,v in d.items()}
    if mode=='run':run(**d)
    elif mode=='prepare':prepare(**d)
    else:prepare(git_dir=None,**d)
