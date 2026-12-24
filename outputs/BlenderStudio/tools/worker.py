"""Trusted Blender-side entry point. Read-only on source .blend files."""
from pathlib import Path
import os
import shutil
import sys
import time
import traceback
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import (MIB, ROOT, digest, estimate, file_hash, file_record, frame_ok, gate, identity, label,
                  now, png_ok, read, write)
from host import GPU, ram
from vault import new_bytes

JOB = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
req = read(JOB / 'request.json')
cfg = req['config']
report = dict(errors=[], warnings=[], frames=[], metrics={}, blender=bpy.app.version_string,
              build=bpy.app.build_hash.decode('ascii'))


def save():
    write(JOB / 'result.json', report)


def devices():
    addon = bpy.context.preferences.addons.get('cycles')
    if not addon:
        return {'enabled': False}
    prefs = addon.preferences
    result = {'enabled': True, 'initial_backend': prefs.compute_device_type,
              'scene_device': bpy.context.scene.cycles.device, 'engine': bpy.context.scene.render.engine}
    for backend in ('OPTIX', 'CUDA'):
        result[backend] = [{'name': dev.name, 'supported': bool(getattr(dev, 'meets_driver_requirement', True))}
                           for dev in prefs.get_devices_for_type(backend) if dev.type == backend]
    return result


def setup(s, spec, w, h):
    r = s.render
    r.engine = spec['engine']
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.threads_mode, r.threads = 'FIXED', cfg['threads']
    r.use_persistent_data = False
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA' if r.film_transparent else 'RGB'
    r.image_settings.color_depth = '8'
    r.use_file_extension = True
    r.use_border = r.use_crop_to_border = False
    r.use_overwrite = True
    r.use_placeholder = False
    r.use_stamp = False
    r.use_compositor_frames_cache = False
    r.use_render_cache = False
    report['device'] = spec['device']
    if spec['engine'] == 'CYCLES':
        c = s.cycles
        c.samples = spec['samples']
        c.use_adaptive_sampling = False
        c.use_denoising = True
        c.denoiser = 'OPENIMAGEDENOISE'
        c.denoising_use_gpu = False
        if spec['device'] == 'CPU':
            c.device = 'CPU'
            r.compositor_device = 'CPU'
        else:
            prefs = bpy.context.preferences.addons['cycles'].preferences
            prefs.compute_device_type = spec['device']
            active = []
            for d in prefs.get_devices_for_type(spec['device']):
                d.use = (d.type == spec['device'] and not active and getattr(d, 'meets_driver_requirement', True)
                         and d.name == req['host']['gpu'])
                if d.use:
                    active.append(d.name)
            if not active or not prefs.has_active_device():
                raise RuntimeError('GPU_UNAVAILABLE · 指定设备不可用，未自动切换渲染方案')
            c.device = 'GPU'
            report['device_names'] = active
    elif spec['engine'] == 'BLENDER_EEVEE':
        s.eevee.taa_render_samples = spec['samples']
    elif spec['engine'] == 'BLENDER_WORKBENCH':
        s.display.render_aa = 'FXAA'
        s.display.shading.color_type = 'MATERIAL'
        s.display.shading.light = 'STUDIO'
        s.display.shading.show_cavity = True
    else:
        raise RuntimeError('不支持的预览引擎')


def fresh_gate(cost, gpu):
    from host import peak_rss
    # Do not count the memory of this already-loaded Blender twice.
    class This:
        _handle = -1
    rss, commit = peak_rss(This())
    live = {**ram(), **gpu.read()}
    live['ram_free_mib'] = min(req['host']['ram_free_mib'], live['ram_free_mib'] + rss)
    live['commit_free_mib'] = min(req['host']['commit_free_mib'], live['commit_free_mib'] + commit)
    if gpu.dev:
        live['gpu_free_mib'] = min(req['host']['gpu_free_mib'], live['gpu_free_mib'])
    return gate(live, cost, cfg, shutil.disk_usage(ROOT).free // MIB, check_busy=False)


def load_and_inspect():
    from audit import inspect_scene
    src = ROOT / req['file']
    initial = file_record(src)
    start = time.perf_counter()
    state = bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
    if 'FINISHED' not in state or Path(bpy.data.filepath).resolve() != src.resolve():
        raise RuntimeError('OPEN_FAILED · 无法重新打开指定工程')
    elapsed = time.perf_counter() - start
    data = inspect_scene(src, cfg, asset=req['asset'])
    files = [initial] + [file_record(Path(p)) for p in data.pop('paths') if Path(p) != src]
    data['metrics']['load_s'] = round(elapsed, 4)
    data['metrics']['bundle_mib'] = round(sum(r['size'] for r in files) / MIB, 4)
    if any(Path(r['path']).is_absolute() for r in files):
        data['warnings'].append('EXTERNAL · 项目外依赖只记录指纹，迁移前先归库并重新链接')
    report.update(data, files=files, fingerprint=identity(files))
    save()


def samples():
    from audit import nodes
    s = bpy.context.scene
    r = s.render
    frames, spec = req['frames'], req['spec']
    if req['asset']:
        raise RuntimeError('ASSET_ONLY · 先把资产链接到有机位的校验场景')
    if not frames or len(frames) > min(3, cfg['preview_limit']) or any(
            f < s.frame_start or f > s.frame_end for f in frames):
        raise RuntimeError('FRAME_RANGE · 请选择时间轴内的 1 至 3 帧')
    if r.use_multiview:
        raise RuntimeError('MULTIVIEW · 请先定义单视图小样，不允许隐式输出多个文件')
    if r.use_compositing and any(n.bl_idname == 'CompositorNodeOutputFile' for sc in bpy.data.scenes
                                 for effect in sc.compositor_effects if effect.enable_for_render
                                 for n in nodes(effect.node_group)):
        raise RuntimeError('OUTPUT_NODE · 有独立写盘节点，请为其建立隔离的小样输出分支')
    scale = min(1.0, spec['width']/r.resolution_x, 1080/r.resolution_y)
    w, h = max(4,round(r.resolution_x * scale)), max(4,round(r.resolution_y * scale))
    if max(w,h) > 1920 or w*h > 1920*1080:
        raise RuntimeError('SAMPLE_LIMIT · 超出小样尺寸上限')
    preset = req['preset']
    key = digest([report['fingerprint'], spec, w, h, report['build'], req['host']['driver'],
                  req['host']['gpu'], req['recipe']])
    folder = ROOT / 'renders' / 'preview' / label(req['file']) / (preset + '-' + key[:16])
    if report['dynamic']:
        folder = folder / JOB.name
    if not folder.resolve().is_relative_to(ROOT / 'renders/preview'):
        raise RuntimeError('OUTPUT_PATH · 预览输出目录无效')
    missing = []
    for f in frames:
        path = folder / f'{f:06d}.png'
        if not report['dynamic'] and frame_ok(path, key, w, h):
            report['frames'].append(dict(frame=f, state='reused', path=path.relative_to(ROOT).as_posix()))
        else:
            missing.append(f)
    report.update(key=key, preset=preset, settings=spec, missing=missing, dimensions=[w,h],
                  output=folder.relative_to(ROOT).as_posix())
    remaining = len(missing)
    cost = estimate(report['metrics'], w, h, remaining, device=spec['device'] if remaining else 'NONE',
                    snapshot_mib=new_bytes(report['files']) / MIB,
                    previous=req.get('previous_peak') if remaining else None)
    report['estimate'] = cost
    save()
    if req['command'] == 'holes' or not remaining:
        return
    gpu = GPU()
    if spec['device'] != 'CPU' and req['host'].get('gpu_busy_percent',0) >= 85:
        report['errors'].append('GPU_BUSY · 其他任务占用显卡，暂缓小样')
    report['errors'].extend(fresh_gate(cost, gpu))
    if report['errors']:
        return
    setup(s, spec, w, h)
    folder.mkdir(parents=True, exist_ok=True)
    for f in missing:
        if report['frames'] and any(i['state']=='rendered' for i in report['frames']):
            if ram()['ram_free_mib'] < cfg['ram_reserve_mib'] or (
                    spec['device'] != 'CPU' and gpu.read().get('gpu_free_mib',0) < cfg['gpu_reserve_mib']):
                raise RuntimeError('HOLD · 余量过低，保留已验帧，下一帧暂缓')
            if shutil.disk_usage(ROOT).free < (cfg['disk_reserve_gib'] * 1024 + cost['disk_mib']) * MIB:
                raise RuntimeError('DISK_BUDGET · 本次剩余帧写盘余量不足')
        path = folder / f'{f:06d}.png'
        tmp = folder / ('.' + path.stem + '-' + JOB.name + '.partial.png')
        start = time.perf_counter()
        s.frame_set(f)
        if not s.camera or s.camera.type != 'CAMERA':
            raise RuntimeError('NO_CAMERA · 该帧摄影机无效')
        r.filepath = str(tmp)
        status = bpy.ops.render.render(write_still=True)
        elapsed = round(time.perf_counter()-start,4)
        if 'FINISHED' not in status or not png_ok(tmp, w, h):
            raise RuntimeError(f'BAD_FRAME · 第 {f} 帧未写出完整 PNG')
        for src in report['files']:
            stat = (ROOT/src['path']).stat()
            if (stat.st_size,stat.st_mtime_ns) != (src['size'],src['mtime_ns']):
                raise RuntimeError('SOURCE_CHANGED · 生成期间依赖发生变化，本帧暂不登记')
        # Only cache paths owned by this recipe; never overwrite the input or a final output.
        sha = file_hash(tmp)
        os.replace(tmp, path)
        write(path.with_suffix('.json'), dict(frame=f, sha256=sha, key=key, seconds=elapsed, written=now()))
        report['frames'].append(dict(frame=f, state='rendered', seconds=elapsed, sha256=sha,
                                     path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size))
        save()
    times = [i['seconds'] for i in report['frames'] if i['state']=='rendered']
    if times:
        report['metrics']['render_s'] = round(sum(times)/len(times),4)


try:
    if req['command'] == 'doctor':
        report['cycles'] = devices()
    else:
        load_and_inspect()
        if not report['errors'] and req['command'] in ('preview', 'holes'):
            samples()
except Exception as exc:
    report['errors'].append(f'{type(exc).__name__} · {exc}')
    traceback.print_exc()
finally:
    save()
