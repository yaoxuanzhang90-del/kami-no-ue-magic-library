"""Fresh, isolated integration lab. Only synthetic lab frames are intentionally damaged."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from core import ROOT, WORK, file_hash, label, now, read, write
from host import single_job

WORK.mkdir(parents=True, exist_ok=True)
lab = Path(tempfile.mkdtemp(prefix='lab-',dir=WORK))
print('隔离测试',lab,flush=True)
for name in ('settings.json','studio.py'):
    shutil.copyfile(ROOT/name,lab/name)
shutil.copytree(ROOT/'tools',lab/'tools',ignore=shutil.ignore_patterns('__pycache__'))
(lab/'validation').mkdir()
for name in ('shared.blend','gauges.blend'):
    shutil.copyfile(ROOT/'validation'/name,lab/'validation'/name)
checks=[]


def ok(name, valid, **stats):
    if not valid:
        raise AssertionError((name,stats))
    checks.append({'case':name,'result':'pass',**stats})
    print('PASS',name,stats,flush=True)
    write(lab/'evidence.json',dict(updated=now(),passed=len(checks),cases=checks))


def call(*args, code=0):
    cmd=[sys.executable,'-B',lab/'studio.py',*args]
    p=subprocess.run(cmd,cwd=lab,capture_output=True,encoding='utf-8',errors='replace',
                     env=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONUTF8='1'))
    if p.returncode != code:
        raise RuntimeError(f'{cmd} expected {code}, got {p.returncode}\n{p.stdout}\n{p.stderr}')
    return p.stdout + p.stderr


def report(file, last=False):
    folder = lab/'reports'/label(file)
    if last:
        return read(folder/read(folder/'last.json')['report'])
    return read(max((folder/'history').glob('*.json'),key=lambda p:p.stat().st_mtime_ns))


shot, test = 'validation/shared.blend', 'shots/test.blend'
call('init')
call('doctor')
with single_job():
    ok('concurrent_block','BUSY' in call('check',shot,code=2))
ok('preview_cap','SAMPLE_LIMIT' in call('preview',shot,'--frames','1,2,3,4',code=2))
shutil.copyfile(ROOT/'tests/faults.py',lab/'builders/faults.py')


def build(mode,code=0):
    (lab/'test-only.txt').write_text(mode,encoding='ascii')
    call('build','builders/faults.py',code=code)
    return report(test)


base=build('base')
b=read(max((lab/'reports/build').glob('*.json'),key=lambda p:p.stat().st_mtime_ns))
ok('save_post_and_reopen',base['status']=='PASS' and len(b['saves'])==1 and not b['saves'][0]['errors']
   and len(base['files'])==1, objects=base['metrics']['objects'])
grown=build('growth')
m=grown['metrics']
ok('growth_alert',grown['status']=='REVIEW' and grown['delta']['objects']['delta']==43
   and any('GROWTH' in i for i in grown['warnings']),objects=m['objects'])
ok('modifiers_and_simulation',m['uncached_simulations']==1 and len(grown['modifiers'])==2,
   extra_triangles=m['modifier_extra_triangles'])
ok('texture_and_instances',m['max_texture_edge']==8192 and m['collection_instances']==1
   and m['evaluated_instances']>=1 and m['shared_placements']==42, max_edge=m['max_texture_edge'])
args = [shot,'--frames','1,2,3','--preset','layout']
orig=file_hash(lab/shot)
call('preview',*args)
first=report(shot)
files={i['frame']:lab/i['path'] for i in first['frames']}
ok('three_smoke_frames',len(files)==3 and all(i['state']=='rendered' for i in first['frames']))
stamp=files[1].stat().st_mtime_ns
shutil.copyfile(files[1],lab/'available.png')
call('preview',*args)
second=report(shot)
ok('unchanged_skipped',first['version']==second['version'] and all(i['state']=='reused' for i in second['frames'])
   and 'render_s' not in second['metrics'])
assert all(p.resolve().is_relative_to(lab/'renders/preview') for p in files.values())
files[2].write_bytes(files[2].read_bytes()[:-18])
files[3].unlink()
call('holes',*args,code=3)
missing=report(shot)['missing']
ok('corrupt_and_missing',missing==[2,3],missing=missing)
call('preview',*args)
fixed=report(shot)
rebuilt=[i['frame'] for i in fixed['frames'] if i['state']=='rendered']
call('holes',*args)
ok('selective_resume',rebuilt==[2,3] and files[1].stat().st_mtime_ns==stamp and not report(shot)['missing'],
   rendered=rebuilt, preserved=[1])
ok('source_preserved',file_hash(lab/shot)==orig)
fail=build('missing',2)
ok('missing_input_and_camera',fail['status']=='BLOCKED' and 'NO_CAMERA' in str(fail['errors'])
   and 'MISSING_RESOURCE' in str(fail['errors']) and report(test,True)['version']==grown['version'])
build('output')
call('preview',test,code=2)
ok('compositor_side_effect_prevented','OUTPUT_NODE' in str(report(test)['errors']) and not report(test)['frames'])
f=build('file')
ok('real_external_texture',f['metrics']['max_texture_edge']==800 and len(f['files'])==2)
shutil.copyfile(files[2],lab/'available.png')
# Workbench may produce identical frames. The alternate input must differ in bytes.
if file_hash(lab/'available.png')==f['files'][1]['sha256']:
    from test_rules import make_png
    (lab/'available.png').write_bytes(make_png())
call('sync')
g=report(test)
ok('asset_dependency_invalidation',g['version']!=f['version'] and g['changed_inputs']==['available.png'])
call('sync')
ok('incremental_sync',report(test)['id']==g['id'])
cells=build('cells')
ok('partition_loading',cells['metrics']['collection_instances']==2 and cells['metrics']['linked_files']==1
   and any(i['path'].endswith('west.blend') for i in cells['files'])
   and not any(i['path'].endswith('east.blend') for i in cells['files']),
   active=2,loaded_libraries=1,total_cells=3)
call('plan',shot,'--size','3840','2160','--count','2400','--cache-mib','1048576',code=2)
plan=report(shot)
ok('disk_shortfall_prevented','DISK_BUDGET' in str(plan['errors']) and not plan['frames'])
call('recover',first['version'][:16])
branch='recovery/'+first['version'][:16]+'/'+shot
call('check',branch)
ok('restore_and_reload',report(branch)['status']=='PASS' and file_hash(lab/branch)==orig
   and report(branch)['metrics']['linked_files']==1)
ok('never_overwrite_recovery','RECOVERY_EXISTS' in call('recover',first['version'][:16],code=2))
shutil.copyfile(lab/shot,lab/'shots/disconnected.blend')
call('check','shots/disconnected.blend',code=2)
ok('missing_library','MISSING_' in str(report('shots/disconnected.blend')['errors']))
call('preview',shot,'--frames','4',code=2)
ok('out_of_range','FRAME_RANGE' in str(report(shot)['errors']))
evidence=WORK/(lab.name+'-evidence.json')
shutil.copyfile(lab/'evidence.json',evidence)
if (lab.resolve().parent==WORK.resolve() and lab.name.startswith('lab-')
        and (lab/'test-only.txt').is_file() and not lab.is_symlink() and not lab.is_junction()):
    shutil.rmtree(lab)
print('ALL TESTS PASSED',len(checks),evidence)
