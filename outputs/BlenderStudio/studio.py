"""BlenderStudio · bounded inspections and still proofs. No full-film renderer."""
import argparse
import datetime as dt
import os
from pathlib import Path
import shutil
import sys
import uuid

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / 'tools'))
from core import (ROOT, WORK, MIB, comparison, digest, estimate, file_hash, gate, label, now, parse_frames,
                  read, write)
from host import GPU, find_blender, run_job, single_job, system_info
from vault import changed, new_bytes, recover, snapshot

CFG = read(ROOT / 'settings.json')
LIBS = ('assets', 'lighting', 'animation', 'cameras', 'post')
ENTRIES = LIBS + ('scenes', 'shots')
LAYOUT = ('builders','source', 'assets/models', 'assets/materials', 'assets/textures', 'assets/rigs',
          'assets/world/cells', 'lighting', 'animation/actions', 'cameras', 'scenes', 'shots',
          'cache/sim', 'cache/geo', 'renders/preview', 'renders/approved', 'post', 'sound',
          'reports', 'versions/objects', 'versions/manifests', 'recovery', 'validation')
REPORTS = ROOT / 'reports'
ENTRY = ROOT / 'tools/worker.py'


def init():
    for path in LAYOUT:
        (ROOT / path).mkdir(exist_ok=True, parents=True)
    WORK.mkdir(exist_ok=True, parents=True)


def arguments():
    p = argparse.ArgumentParser(description='项目体检、按需归档和最多 3 帧的小样。所有路径相对于项目。')
    sub = p.add_subparsers(dest='command', required=True)
    for key in ('init', 'doctor', 'sync'):
        sub.add_parser(key)
    sub.add_parser('recover').add_argument('id')
    build_cmd = sub.add_parser('build', help='运行已审阅的项目生成脚本，监听保存并复查变更')
    build_cmd.add_argument('script')
    build_cmd.add_argument('--ram-mib', type=int, default=768)
    build_cmd.add_argument('--gpu-mib', type=int, default=0)
    build_cmd.add_argument('--disk-mib', type=int, default=256)
    for key in ('check', 'preview', 'plan', 'holes'):
        q = sub.add_parser(key)
        q.add_argument('file')
        if key == 'check':
            q.add_argument('--asset', action='store_true')
        else:
            q.add_argument('--preset', choices=list(CFG['presets']), default='proof')
        if key in ('preview', 'holes'):
            q.add_argument('--frames', default='1')
        if key == 'plan':
            q.add_argument('--size', type=int, nargs=2, required=True, metavar=('WIDTH','HEIGHT'))
            q.add_argument('--count', type=int, required=True)
            q.add_argument('--bpp', type=int, default=16)
            q.add_argument('--bench-sample',help='同母版、同画幅、同配方的 Workbench 受监控三帧样本目录名，仅用于本次分批预演')
            q.add_argument('--tour-sample',help='三分钟长镜头的 OptiX 三帧实测编号，仅作资源规划')
            for arg in ('cache-mib', 'sim-ram-mib', 'sim-gpu-mib'):
                q.add_argument('--'+arg, type=int, default=0)
    return p.parse_args()


def entry_name(filename):
    src = (ROOT / filename).resolve()
    if not src.is_relative_to(ROOT) or src.suffix.lower() != '.blend' or not src.is_file():
        raise ValueError('请选择本项目内的有效 .blend 工程')
    rel = src.relative_to(ROOT)
    if rel.parts[0].lower() in ('versions', 'cache', 'work', 'renders', 'source'):
        raise ValueError('请使用可编辑工程副本。原件区、缓存、版本仓和输出区不作为工作工程。')
    return rel.as_posix()


def latest(directory, stream='last'):
    value = read(directory / (stream + '.json'), {})
    return read(directory / value['report'], {}) if value else {}


def job_id():
    return dt.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]


def prefs_for(exe):
    for version in sorted(exe.parent.iterdir(), reverse=True):
        if version.is_dir() and (version/'scripts').is_dir() and version.name.replace('.', '').isdigit():
            p = Path(os.environ['APPDATA']) / 'Blender Foundation/Blender' / version.name / 'config/userpref.blend'
            if p.is_file():
                return p
    return None


def storage():
    sizes = {}
    for base, dirs, files in os.walk(ROOT,followlinks=False):
        p = Path(base)
        dirs[:] = [d for d in dirs if d not in ('.git','__pycache__','work')
                   and not (p/d).is_symlink() and not (p/d).is_junction()]
        key = p.relative_to(ROOT).parts[0] if p != ROOT else 'root'
        for name in files:
            try:
                if not (p/name).is_symlink():
                    sizes[key] = sizes.get(key,0)+(p/name).stat().st_size
            except FileNotFoundError:
                continue
    return {'total_mib':round(sum(sizes.values())/MIB,3),
            'by_folder_mib':{k:round(v/MIB,3) for k,v in sizes.items()}}


def run(args):
    command = args.command
    is_doctor = command == 'doctor'
    filename = entry_name(args.file) if not is_doctor else None
    folder = REPORTS / (label(filename) if filename else 'machine')
    prior = latest(folder)
    runid = job_id()
    job = WORK / 'jobs' / runid
    job.mkdir(parents=True)
    preset = getattr(args, 'preset', None)
    spec = CFG['presets'].get(preset)
    asset = getattr(args, 'asset', False) or bool(filename and filename.split('/')[0] in LIBS)
    frames = parse_frames(args.frames, CFG['preview_limit']) if command in ('preview', 'holes') else []
    before = latest(folder, 'render-' + preset) if preset else {}
    gpu, exe = GPU(), find_blender(CFG)
    host = system_info(gpu, exe)
    wants_gpu = command == 'preview' and spec['device'] != 'CPU'
    req = dict(command=command, host=host, config=CFG, file=filename, asset=asset, frames=frames,
               preset=preset, spec=spec, previous_peak=before.get('runtime'),
               recipe=digest([file_hash(ENTRY), file_hash(ROOT / 'tools/audit.py'), CFG['threads']]))
    # Pre-open protection for unmeasured or substantially expanded files.
    size = (ROOT / filename).stat().st_size / MIB if filename else 0
    load = estimate({'blend_mib': size * 2}, 0, 0, 0, device='NONE')
    if prior.get('metrics'):
        load['ram_mib'] = max(load['ram_mib'], round(0.85 * prior['metrics'].get('texture_mib',0) + 440))
    errors = gate(host, load, CFG, shutil.disk_usage(ROOT).free // MIB)
    if wants_gpu and not host['gpu']:
        errors.append('GPU_UNKNOWN · 未获取目标显卡余量')
    write(job/'request.json', req)
    result = dict(errors=errors, warnings=[], metrics={}, frames=[])
    runtime = {}
    if not errors:
        prefs = prefs_for(exe) if is_doctor else None
        cli = [exe, '-b', '--disable-autoexec', '-t', str(CFG['threads']), '--python-exit-code', '8']
        if not prefs:
            cli += ['--factory-startup']
        if command == 'preview' and spec['engine'] == 'CYCLES':
            cli += ['--debug-cycles']
        cli += ['--python', ENTRY, '--', job]
        runtime = run_job(cli, job, gpu, CFG, host, ROOT, track_gpu=wants_gpu, prefs=prefs)
        data = read(job/'result.json')
        if data:
            result = data
        if is_doctor:
            result['preference_source'] = 'temporary copy of userpref.blend' if prefs else 'factory startup'
        if 'stop' in runtime:
            result['errors'].append(runtime['stop'])
        if runtime['returncode'] or not data:
            result['errors'].append(f"BLENDER_EXIT · code {runtime['returncode']} · {job/'blender.log'}")
        if command == 'preview' and not result['errors'] and len(result['frames']) != len(frames):
            result['errors'].append('INCOMPLETE · 返回的帧数不完整')
        if result.get('device') == 'OPTIX' and any(f['state']=='rendered' for f in result['frames']):
            if not any('(OptiX)' in dev for dev in runtime.get('trace_devices', [])):
                result['errors'].append('DEVICE_UNVERIFIED · 无法在渲染日志中确认 OptiX')
    result.update(id=runid, timestamp=now(), file=filename, command=command, host=host, runtime=runtime,
                  load_estimate=load, previous=prior.get('id'), asset=asset)
    if is_doctor or command == 'plan':
        result['storage']=storage()
    if filename:
        process_result(result, args, before, prior)
    ok = not result['errors']
    result['status'] = 'BLOCKED' if not ok else ('REVIEW' if result['warnings'] else 'PASS')
    if command == 'holes' and ok and result.get('missing'):
        result['status'] = 'MISSING'
    relative = 'history/' + runid + '.json'
    write(folder / relative, result)
    if ok and command not in ('plan', 'holes'):
        pointer = {'report':relative}
        write(folder / 'last.json', pointer)
        if result['metrics'].get('render_s'):
            write(folder / ('render-' + preset + '.json'), pointer)
    show(result, folder / relative)
    return 2 if not ok else (3 if result['status'] == 'MISSING' else 0)


def process_result(result, args, before, prior):
    command, stats = args.command, result['metrics']
    files, host = result.get('files',[]), result['host']
    runtime = result['runtime']
    if files:
        if changed(files):
            result['errors'].append('SOURCE_CHANGED · 运行时源文件或依赖已改变，禁止发布本次结果')
        if any(k in str(result['errors']) for k in ('SOURCE_CHANGED','DEVICE_UNVERIFIED')):
            for frame in result['frames']:
                if frame['state']=='rendered':
                    path=(ROOT/frame['path']).with_suffix('.json')
                    data=read(path,{})
                    if data.get('key')==result.get('key'):
                        write(path,dict(data,rejected=True))
        if not result['errors'] and command in ('check','preview'):
            needed = new_bytes(files)
            if shutil.disk_usage(ROOT).free < needed + (CFG['disk_reserve_gib']*1024 + 128)*MIB:
                result['errors'].append('DISK_BUDGET · 归档后余量不足')
            else:
                result['version'] = snapshot(files)
    if stats and command == 'plan':
        if min(args.count,*args.size,args.bpp) < 1 or min(args.cache_mib,args.sim_ram_mib,args.sim_gpu_mib)<0:
            raise ValueError('尺寸、帧数、字节数必须为正，缓存和模拟预算不能为负')
        cost = estimate(stats,*args.size,args.count,output_bpp=args.bpp, device=CFG['presets'][args.preset]['device'],
                        cache_mib=args.cache_mib, sim_ram_mib=args.sim_ram_mib, sim_gpu_mib=args.sim_gpu_mib,
                        previous=before.get('runtime'), snapshot_mib=new_bytes(files)/MIB)
        if getattr(args,'bench_sample',None):
            from core import rehearsal_envelope
            sample=args.bench_sample
            if not sample.replace('-','').isalnum() or args.preset!='layout' or args.bpp<4:
                raise ValueError('仅允许同画幅 Workbench 布局测量')
            result['unmeasured_estimate']=cost
            result['bench_sample']=sample
            cost=rehearsal_envelope(cost,read(WORK/'library'/sample/'summary.json',{}),result,CFG,
                                    args.sim_ram_mib,args.sim_gpu_mib)
        if getattr(args,'tour_sample',None):
            from tour_policy import tour_envelope
            if args.preset!='proof' or args.bench_sample:
                raise ValueError('Cycles 实测计划不能混入预演预算')
            result['unmeasured_estimate']=cost
            cost=tour_envelope(cost,args.tour_sample,result,CFG,args.sim_ram_mib,args.sim_gpu_mib)
            result['tour_sample']=args.tour_sample
        result['estimate'] = cost
        result['errors'] += gate(host,cost,CFG,shutil.disk_usage(ROOT).free//MIB)
        if result.get('simulations') and not (args.cache_mib and args.sim_ram_mib):
            result['warnings'].append('SIM_ESTIMATE · 补测模拟内存和缓存，当前估算不含完整模拟开销')
        if before and before.get('dimensions') == args.size and before.get('fingerprint') == result.get('fingerprint'):
            result['same_profile_seconds'] = round(before['metrics']['render_s'] * args.count, 1)
    old = dict(prior.get('metrics', {}))
    if prior and files:
        current = {i['path']:i['sha256'] for i in files}
        previous = {i['path']:i['sha256'] for i in prior.get('files', [])}
        result['changed_inputs'] = sorted(k for k in set(current)|set(previous) if current.get(k)!=previous.get(k))
    if stats:
        old.pop('render_s',None)
        base_perf = {}
        if 'render_s' in stats:
            def sample_frames(r):
                return [item['frame'] for item in r['frames'] if item['state']=='rendered']
            if (before and result.get('dimensions') == before.get('dimensions')
                    and result['settings'] == before.get('settings')
                    and result['build']==before.get('build') and sample_frames(result)==sample_frames(before)):
                base_perf = before
                old['render_s'] = before['metrics']['render_s']
        elif prior and 'render_s' not in prior['metrics']:
            base_perf = prior
        result['previous_runtime'] = base_perf.get('id')
        for key in ('rss_peak_mib', 'private_commit_peak_mib', 'board_delta_mib'):
            stats[key] = runtime.get(key)
            old[key] = base_perf.get('runtime',{}).get(key)
        diff, alerts = comparison(old,stats,CFG['warn']['growth_ratio'])
        result['delta'] = diff
        result['warnings'].extend(alerts)


def show(result, path):
    print(result['status'],result['file'] or 'Blender',result.get('blender',''),result['id'])
    if not result['file']:
        h = result['host']
        print(h['cpu'], h['gpu'], h['driver'], h['disks'])
        print('可用内存',h['ram_free_mib'],'MiB / 可用显存',h.get('gpu_free_mib'),'MiB')
        print('Cycles',result.get('cycles'))
    if result['metrics']:
        stats = result['metrics']
        print('物体 / 原始三角面 / 展开三角面 / 多余几何副本 / 加载秒 / 峰值内存 MiB',
              *(stats.get(k) for k in ('objects','unique_triangles','expanded_triangles','duplicate_meshes',
                                        'load_s','rss_peak_mib')))
    if result.get('version'):
        print('版本',result['version'][:16])
    if 'estimate' in result:
        print('预计峰值与空间需求',result['estimate'])
    if result['command']=='holes':
        print('待补',result.get('missing'))
    for frame in result['frames']:
        print(frame['state'],frame['path'],frame.get('seconds',''))
    for issue in (result['errors'] + result['warnings'])[:12]:
        print('·',issue)
    print('报告',path.relative_to(ROOT))


def sync():
    updated, skipped, result = 0, 0, 0
    dirty = {}
    for directory in ENTRIES:
        for file in sorted((ROOT/directory).rglob('*.blend')):
            name = entry_name(file)
            previous = latest(REPORTS/label(name))
            def modified(rec):
                k = (rec['path'],rec['sha256'])
                if k not in dirty:
                    dirty[k] = bool(changed([rec]))
                return dirty[k]
            if previous and not previous.get('dynamic') and not any(modified(i) for i in previous['files']):
                skipped += 1
                continue
            result = max(result,run(argparse.Namespace(command='check',file=name)))
            updated += 1
            if result:
                break
        if result:
            break
    print('已检查',updated,'依赖未变跳过',skipped)
    return result


def build(args):
    script = (ROOT / args.script).resolve(strict=True)
    if script.suffix != '.py' or not script.is_relative_to(ROOT / 'builders'):
        raise ValueError('只运行 builders 目录中已审阅的生成脚本')
    if min(args.ram_mib, args.gpu_mib, args.disk_mib) < 0:
        raise ValueError('预算必须非负')
    gpu, exe = GPU(), find_blender(CFG)
    host = system_info(gpu, exe)
    # An explicitly budgeted layout rebuild may use the measured small-scene floor.
    # The default remains 768 MiB and the system reserve is always enforced.
    budget = dict(ram_mib=max(512,args.ram_mib), gpu_mib=args.gpu_mib,
                  disk_mib=max(256,args.disk_mib), commit_mib=max(1024,args.ram_mib+args.gpu_mib+256))
    errors = gate(host,budget,CFG,shutil.disk_usage(ROOT).free//MIB)
    if errors:
        raise RuntimeError(' | '.join(errors))
    job = WORK/'jobs'/job_id()
    job.mkdir(parents=True)
    cmd = [exe,'-b','--factory-startup','--disable-autoexec','-t',str(CFG['threads']),
           '--python-exit-code','8','--python',ROOT/'tools/on_save.py','--python',script,'--',job]
    runtime = run_job(cmd,job,gpu,CFG,host,ROOT,track_gpu=True)
    saves = [read(p) for p in sorted(job.glob('save-*.json'))]
    write(REPORTS/'build'/f'{job.name}.json',dict(runtime=runtime, host=host, budget=budget,
          script=script.relative_to(ROOT).as_posix(), sha256=file_hash(script), saves=saves))
    if runtime['returncode']:
        raise RuntimeError(str(runtime.get('stop','BUILD_ERROR')) + ' · ' + str(job/'blender.log'))
    print('保存事件',len(saves),'· 自动复查变更和依赖')
    status = sync()
    # The latest save of each file determines validity. Intermediate drafts stay in the audit trail.
    final = {i['file']:i for i in saves}
    if any(i['errors'] for i in final.values()):
        print('BLOCKED · 保存检查发现错误', [i['errors'][:3] for i in final.values() if i['errors']])
        return 2
    return status


def main():
    args = arguments()
    init()
    if args.command == 'init':
        print(ROOT)
        return 0
    with single_job():
        if args.command == 'recover':
            print('恢复到新目录',recover(args.id,CFG['disk_reserve_gib']*1024))
            return 0
        if args.command == 'sync':
            return sync()
        if args.command == 'build':
            return build(args)
        return run(args)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError) as exc:
        print('BLOCKED ·', exc, file=sys.stderr)
        sys.exit(2)
