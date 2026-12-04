#!/usr/bin/env python3
"""Exercise Lake's native checkpoint/restore on real source blobs from PR #1's candidate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

CANDIDATE='550ee3100e5b5460da2d373a80a5fffe2c2377f2'
LEAN_COMMIT='819816b2e0a3bf405af45ae5c7af2491d8f5bee6'
FIRST='Formalism.LocalToGlobal.NumberFieldFamilies.OwnStruct'
SECOND='BuildAid.D1'
CONFIG=['lakefile.toml','lake-manifest.json','lean-toolchain']
OBJECTS={'lakefile.toml':'07e85dc8afcf28b4885a8f092154c8b74c8cf800','lake-manifest.json':'b4d1ec31575a26b2159ec3a262b482bc051f3f6f','lean-toolchain':'a8afa7d1b02d96f0671eba854a8dc4b416beb473'}
OBJECTS['src/Formalism/LocalToGlobal/NumberFieldFamilies/OwnStruct.lean']='388acb2e0d01f4e82a7b2f0d0c9d821c5aa02a32'
OBJECTS['src/BuildAid/D1.lean']='e29bf840ddd71faecd715cde3855fda9452fbde1'


def module_path(name):
    return Path(*name.split('.'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blob(path):
    data=path.read_bytes()
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()


def read_map(path):
    entries=[json.loads(line) for line in path.read_text().splitlines()]
    if entries[0]!='2026-03-17' or len(dict(entries[1:]))!=len(entries)-1:
        raise ValueError('Invalid Lake cache map')
    return dict(entries[1:])


def run(project, workdir, outputs):
    workdir.mkdir(parents=True,exist_ok=False)
    logdir=workdir/'logs'
    logdir.mkdir()
    observations=[]
    def lake(checkout, cache, title, arguments, expected=0):
        env=dict(os.environ,LAKE_CACHE_DIR=str(cache),LAKE_ARTIFACT_CACHE='true',
                 LAKE_RESTORE_ARTIFACTS='true',RUST_MIN_STACK='67108864',LEAN_NUM_THREADS='2')
        start=time.monotonic()
        proc=subprocess.run(['lake',*arguments],cwd=checkout,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (logdir/(title+'.log')).write_text(proc.stdout)
        observations.append({'case':title,'exit':proc.returncode,'seconds':round(time.monotonic()-start,3),'args':arguments})
        if proc.returncode!=expected:
            raise RuntimeError(f'{title} exited {proc.returncode}: {proc.stdout[-3000:]}')
    def mirror(name):
        dst=workdir/name
        paths=CONFIG+[str(Path('src')/module_path(m).with_suffix('.lean')) for m in (FIRST,SECOND)]
        for rel in paths:
            target=dst/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            if blob(project/rel)!=OBJECTS[rel]:
                raise ValueError('Unexpected candidate file: '+rel)
            shutil.copyfile(project/rel,target)
        (dst/'.lake').mkdir()
        (dst/'.lake/packages').symlink_to(project/'.lake/packages')
        return dst
    def data(checkout, name):
        path=module_path(name)
        lib=checkout/'.lake/build/lib/lean'/path
        ir=checkout/'.lake/build/ir'/path
        trace=json.loads(lib.with_suffix('.trace').read_text())
        return {'depHash':trace['depHash'],'facets':{ext:sha(base.with_suffix('.'+ext)) for base,ext in [(lib,'olean'),(lib,'ilean'),(ir,'c')]}}
    def inventory(layer):
        return {p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(layer.iterdir())}

    if subprocess.check_output(['lean','--githash'],text=True).strip()!=LEAN_COMMIT:
        raise ValueError('Unexpected Lean binary')
    for dep in json.loads((project/'lake-manifest.json').read_text())['packages']:
        actual=subprocess.check_output(['git','-C',project/'.lake/packages'/dep['name'],'rev-parse','HEAD'],text=True).strip()
        if actual!=dep['rev']:
            raise ValueError('Incorrect dependency checkout: '+dep['name'])
    a,b,c=mirror('job1'),mirror('job2'),mirror('job3')
    c1,c2,c3=[workdir/('cache'+str(i)) for i in range(1,4)]
    stage1,stage2=workdir/'checkpoint-1',workdir/'checkpoint-2'
    m1,m2,md=workdir/'map1.jsonl',workdir/'map2.jsonl',workdir/'delta.jsonl'
    lake(a,c1,'first-build',['--rehash','-v','build','+'+FIRST+':ltar','-o',str(m1)])
    d1=data(a,FIRST)
    lake(a,c1,'first-stage',['cache','stage',str(m1),str(stage1)])
    i1=inventory(stage1)
    shutil.rmtree(a/'.lake/build')
    shutil.rmtree(c1)
    lake(b,c2,'first-cold-negative',['--no-build','--rehash','build','+'+FIRST],3)
    lake(b,c2,'first-unstage',['cache','unstage',str(stage1)])
    lake(b,c2,'first-restore',['--no-build','--rehash','-v','build','+'+FIRST])
    assert d1==data(b,FIRST)
    f=b/'src'/module_path(FIRST).with_suffix('.lean')
    original=f.read_bytes()
    f.write_bytes(original+b'\n-- ephemeral negative control\n')
    try:
        lake(b,c2,'changed-source-negative',['--no-build','--rehash','build','+'+FIRST],3)
    finally:
        f.write_bytes(original)
    lake(b,c2,'second-build',['--rehash','-v','build','+'+FIRST+':ltar','+'+SECOND+':ltar','-o',str(m2)])
    d2=data(b,SECOND)
    before,after=read_map(m1),read_map(m2)
    assert len(before)==1 and len(after)==2 and before.items()<=after.items()
    delta={k:v for k,v in after.items() if (k,v) not in before.items()}
    md.write_text('"2026-03-17"\n'+''.join(json.dumps([k,v])+'\n' for k,v in sorted(delta.items())))
    lake(b,c2,'delta-stage',['cache','stage',str(md),str(stage2)])
    i2=inventory(stage2)
    assert len(i1)==len(i2)==2
    shutil.rmtree(b/'.lake/build')
    shutil.rmtree(c2)
    lake(c,c3,'layer-one',['cache','unstage',str(stage1)])
    lake(c,c3,'layer-two',['cache','unstage',str(stage2)])
    lake(c,c3,'both-no-build-rehash',['--no-build','--rehash','-v','build','+'+FIRST,'+'+SECOND])
    assert d1==data(c,FIRST) and d2==data(c,SECOND)
    assert inventory(stage1)==i1 and inventory(stage2)==i2
    out={'candidate':CANDIDATE,'toolchain_git':LEAN_COMMIT,'package_name':'tree',
         'tested_source_files_also_unchanged_since_baseline':True,'input_git_blobs':OBJECTS,
         'package_checkouts_shared_across_all_three_jobs':True,'original_project_build_and_cache_removed_twice':True,
         'earlier_target_also_requested_in_second_map':True,'candidate_contract_checked':'--no-build --rehash',
         'native_artifacts_equal_byte_for_byte':{FIRST:d1,SECOND:d2},
         'first_checkpoint':i1,'second_increment_only':i2,'command_results':observations}
    outputs.parent.mkdir(parents=True,exist_ok=True)
    outputs.write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate_project',type=Path)
    p.add_argument('new_workspace',type=Path)
    p.add_argument('json_output',type=Path)
    a=p.parse_args()
    run(a.candidate_project.resolve(),a.new_workspace.resolve(),a.json_output.resolve())
