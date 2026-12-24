"""Live measurement, on-disk receipts and framing checks for this specific 180 s route.
Budget data never grants permission to run a film. Only the separate roll command does.
"""
from core import ROOT,WORK,MIB,read,frame_ok,digest,file_hash
from pathlib import Path
import math,re

FILM=WORK.parent/'library'/'film'
JOBS=WORK/'tour'
SHOT='shots/Yugyouji_MagicLibrary_GrandTour.blend'
WORKER=ROOT/'builders/kami/negative180.py'
CPU_WORKER=WORKER.with_name('cpu_grandtour.py')
PROOFS=FILM/'CPU_proof'
KEYS=(491,843,1724,2875,3905)
FRAMES=4320
SETTINGS=dict(w=1920,bits=8,spp=56,noise=.027,minimum=10,motion=True,composite=True,gpu_denoise=True)
def receipt(sample):
    if not re.fullmatch(r'\d{8}-\d{6}-[a-f0-9]{6}',sample):raise ValueError('样本编号无效')
    return read(JOBS/sample/'summary.json',{})
def expected(unit):
    x={k:unit[k] for k in ('source','build','w','bits','spp','noise','minimum',
         'motion','composite','gpu_denoise','worker','mat','driver','gpu')}
    return digest(dict(x,mode='cycles'))
def route_ok(route,source):
    return (route.get('frames')==FRAMES and route.get('duration')==180 and not route.get('control',True)
           and route.get('source')==source and route.get('segments_intersecting')==[] and route.get('close')==[]
           and route.get('length_m',0)>180 and 0<route.get('max_pan_deg_s',99)<40)
def three_zones(frames):
    return (len(set(frames))==len(frames)==3 and min(frames)>=1 and max(frames)<=FRAMES
            and min(frames)<760 and 1656<=sorted(frames)[1]<=2113 and max(frames)>3820)
def matches(fn,q,f,w=1920):
    if not 1<=f<=FRAMES or not frame_ok(fn,digest([q['recipe'],f]),w,w*9//16):return False
    return read(fn.with_suffix('.json'),{}).get('source')==q['source']


def cpu_spec(base):
    spec = dict(base, backend='CPU', gpu_denoise=False, worker=file_hash(CPU_WORKER))
    spec['recipe'] = digest([base['recipe'], 'cycles-cpu-oidn', spec['worker']])
    return spec


def cpu_approved(base):
    """A reviewed overlap with the current OptiX negative is required for CPU shots."""
    ok = read(PROOFS/'accepted.json', {})
    if not ok or not CPU_WORKER.is_file():
        return None
    spec = cpu_spec(base)
    if (ok.get('gpu_recipe') != base['recipe'] or ok.get('cpu_recipe') != spec['recipe']
            or ok.get('source') != base['source'] or not ok.get('visual_check')):
        return None
    cpu, gpu = PROOFS/'1249.png', FILM/'roll_frames_v1'/'1249.png'
    if not (matches(cpu,spec,1249) and matches(gpu,base,1249)
            and ok.get('cpu_sha256') == file_hash(cpu) and ok.get('gpu_sha256') == file_hash(gpu)):
        raise ValueError('CPU overlap proof or reference no longer matches the approval')
    job = receipt(read(cpu.with_suffix('.json'))['job'])
    if (job.get('spec',{}).get('recipe') != spec['recipe'] or job['runtime']['returncode']
            or job['runtime'].get('stop') or not job['runtime'].get('trace_devices')):
        raise ValueError('Missing successful CPU test')
    return spec


def roll_match(path, base, frame):
    meta = read(path.with_suffix('.json'), {})
    if meta.get('backend') == 'CPU':
        alt = base.get('cpu_recipe')
        if not alt or alt != meta.get('recipe'):
            return False
        return matches(path, dict(base,recipe=alt), frame)
    return matches(path, base, frame)
def sample_verified(spec,result,settings):
    return (bool(spec.get('fingerprint')) and spec['source']==spec['fingerprint']==result['fingerprint']
            and spec.get('build')==result.get('build') and spec['mode']=='study' and spec['length']==FRAMES
            and Path(spec['file']).resolve()==(ROOT/SHOT).resolve() and spec.get('worker')==file_hash(WORKER)
            and all(spec.get(k)==v for k,v in settings.items()) and spec['recipe']==expected(spec))
def keys_checked(result):
    settings=dict(SETTINGS,w=2560,spp=256,bits=16,minimum=16,noise=.012,motion=False)
    for f in KEYS:
        path=FILM/'key_light'/f'{f:04d}.png'
        d=read(path.with_suffix('.json'),{})
        rec=receipt(d.get('job',''))
        spec=rec.get('spec',{})
        if (not sample_verified(spec,result,settings) or not matches(path,spec,f,2560)
             or rec['runtime'].get('returncode')!=0 or rec['runtime'].get('stop')
             or not any('(OptiX)' in x for x in rec['runtime'].get('trace_devices',[]))):
            raise ValueError('大图样片需重验 '+str(f))
def tour_envelope(cost,sample,result,cfg,sim_ram=0,sim_gpu=0):
    if not (result.get('file')==SHOT and (cost['width'],cost['height'],cost['count'])==(1920,1080,FRAMES)
            and cost['output_bpp']>=3 and cost['cache_mib']>=2304):
        raise ValueError('仅限本次 1080p RGB 序列，需预留独立封装空间')
    data=receipt(sample)
    h=data.get('host',{});spec=data.get('spec',{});rt=data.get('runtime',{})
    if not (sample_verified(spec,result,SETTINGS) and three_zones(spec.get('frames',[]))
            and not rt.get('returncode',1) and not rt.get('stop') and len(rt.get('cycles_time_s',[]))==3
            and all(h.get(k) and h[k]==result['host'].get(k) for k in ('gpu','driver','blender'))
            and spec['gpu']==h['gpu'] and spec['driver']==h['driver']
            and any('(OptiX)' in x for x in rt.get('trace_devices',[]))
            and rt.get('rss_peak_mib',0)>0 and rt.get('board_delta_mib',0)>0
            and all(rt.get('min_'+k+'_free_mib',0)>=cfg[k+'_reserve_mib'] for k in ('ram','gpu','commit'))):
        raise ValueError('需要同版本、同显卡与驱动、同配方的三处 OptiX 实测和安全余量')
    if not route_ok(read(FILM/'checked'/(spec['source']+'.json'),{}),spec['source']):
        raise ValueError('需先验证全程机位净空与速度')
    if Path(spec['output']).resolve()!=(FILM/'negative').resolve():raise ValueError('样本不在本镜底片目录')
    sizes=[]
    for f in spec['frames']:
        image=FILM/'negative'/f'{f:04d}.png'
        if not matches(image,spec,f) or read(image.with_suffix('.json'))['job']!=sample:
            raise ValueError('样帧已改或损坏 '+str(f))
        sizes.append(image.stat().st_size)
    # floor is deliberately higher than a single observed working set.
    ram=math.ceil(max(rt['rss_peak_mib']*1.25, h['ram_free_mib']-rt['min_ram_free_mib']+394,2800))+sim_ram
    gpu=math.ceil(max(rt['board_delta_mib']*1.31,3200))+sim_gpu
    com=max(math.ceil(rt['private_commit_peak_mib']*1.35),ram+gpu+780)
    return dict(cost,ram_mib=ram,gpu_mib=gpu,commit_mib=com,batch_max=120,
         recipe=spec['recipe'],typical_sequence_mib=round(sum(sizes)*FRAMES/(3*MIB)),
         measured_worst_frame_s=max(rt['cycles_time_s']),sample=sample,
         method='OptiX · 3 measured views, RSS +25%, VRAM +31%, RAM/VRAM/disk rechecked per batch')
def verify_receipts(folder,spec,sequence):
    seen=set();eyes=set();bad=[]
    for f in sequence:
        path=folder/f'{f:04d}.png'
        if not matches(path,spec,f):
            bad.append(f)
            continue
        d=read(path.with_suffix('.json'))
        if d['sha256'] in seen:raise ValueError('重复画面 '+str(f))
        seen.add(d['sha256']);eyes.add(tuple(d['eye'])+(d['lens'],))
    if len(eyes)<len(seen)*.995:raise ValueError('相机存在大量相同姿态')
    return bad
