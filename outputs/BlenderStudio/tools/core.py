"""Pure policies shared by system Python and Blender. All sizes are binary MiB."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import math
import os
import re
import shutil
import struct
import uuid
import zlib

ROOT = Path(__file__).resolve().parents[1]
WORK = ((ROOT.parents[1] / 'work/BlenderStudio') if ROOT.parent.name == 'outputs'
        and (ROOT.parents[1] / 'work').is_dir() else ROOT / 'work')
MIB = 1024**2


def read(path, default=None):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.is_file() else default


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('.' + path.name + '.' + uuid.uuid4().hex + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    os.replace(tmp, path)


def now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_hash(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def label(name):
    slug = re.sub(r'[^\w.-]+', '_', Path(name).stem)[:28]
    return slug + '-' + digest(str(name))[:10]


def file_record(path, root=ROOT):
    src = Path(path).resolve(strict=True)
    before = src.stat()
    h = file_hash(src)
    stat = src.stat()
    if (stat.st_size, stat.st_mtime_ns) != (before.st_size, before.st_mtime_ns):
        raise RuntimeError('DEPENDENCY_CHANGED · 文件在读取时改变 ' + str(src))
    return {'path': src.relative_to(root).as_posix() if src.is_relative_to(root) else str(src),
            'size': stat.st_size, 'sha256': h, 'mtime_ns': stat.st_mtime_ns}


def identity(records):
    return digest(sorted((r['path'], r['sha256']) for r in records))


def parse_frames(value, limit):
    parts = value.split(',')
    if any(not f.strip().isdigit() for f in parts):
        raise ValueError('请输入用逗号分隔的非负整数帧号')
    frames = list(dict.fromkeys(int(f) for f in parts))
    if not 1 <= len(frames) <= min(3, limit) or max(frames) > 1048574:
        raise ValueError('SAMPLE_LIMIT · 此入口每次最多验证 3 个样本帧。')
    return frames


def estimate(metrics, width, height, count=1, *, device='OPTIX', cache_mib=0, snapshot_mib=0,
             output_bpp=5, previous=None, sim_ram_mib=0, sim_gpu_mib=0):
    """Conservative planning envelope. The load phase and render phase are checked separately."""
    mp = width * height / MIB
    geom = (metrics.get('unique_triangles', 0) * 160 + metrics.get('expanded_triangles', 0) * 24
            + metrics.get('modifier_extra_triangles', 0) * 160 + metrics.get('hair_points', 0) * 64
            + metrics.get('objects', 0) * 8192) / MIB
    geom += max(0, metrics.get('evaluated_visible_triangles',0)-metrics.get('expanded_triangles',0)
                -metrics.get('modifier_extra_triangles',0))*96/MIB
    tex = metrics.get('texture_mib', 0)
    base = {'NONE': 440, 'CPU': 850, 'DISPLAY': 1250}.get(device, 1370)
    ram = base + metrics.get('blend_mib', 0) * 2 + 1.35 * (geom + tex) + mp * 155 + sim_ram_mib
    vram = (1300 + 1.4 * (geom + tex) + mp * 135) if device not in ('CPU', 'NONE') else 0
    vram += sim_gpu_mib
    commit = ram + vram + 200
    if previous:
        ram = max(ram, previous.get('rss_peak_mib', 0) * 1.25)
        commit = max(commit, previous.get('private_commit_peak_mib', 0) * 1.25)
        if vram:
            vram = max(vram, (previous.get('board_delta_mib') or 0) * 1.3)
    commit = max(commit, ram + vram + 200)
    output = mp * output_bpp * count
    return {'ram_mib': math.ceil(ram), 'commit_mib': math.ceil(commit), 'gpu_mib': math.ceil(vram), 'disk_mib': math.ceil(
            256 + snapshot_mib + 1.25 * (output + cache_mib) + mp * output_bpp * 2),
            'image_sequence_mib': math.ceil(output), 'cache_mib': cache_mib,
            'snapshot_mib': math.ceil(snapshot_mib), 'width': width, 'height': height,
            'count': count, 'output_bpp': output_bpp, 'concurrent_jobs': 1}


def rehearsal_envelope(cost, data, result, cfg, sim_ram=0, sim_gpu=0):
    """Measured working set for the bounded, texture-aware Workbench worker only.
    Maintain all system reserves and disk estimates. A stale or unverified sample cannot qualify.
    """
    spec=data.get('spec',{})
    host=data.get('host',{})
    run=data.get('runtime',{})
    frames=spec.get('frames',[])
    w,h=cost['width'],cost['height']
    if not (spec.get('engine')=='WORKBENCH' and spec.get('mode')=='inspect' and
        spec.get('edition')=='garden' and run.get('returncode')==0 and not run.get('stop')
        and spec.get('fingerprint') and spec['fingerprint']==result.get('fingerprint')
        and host.get('gpu')==result['host']['gpu'] and host.get('driver')==result['host']['driver']
        and host.get('blender')==result['host']['blender']
        and w==spec.get('width')==1280 and h==720 and len(frames)==len(set(frames))==3
        and max(frames)-min(frames)>1200 and run.get('rss_peak_mib',0)>0
        and (run.get('board_delta_mib') or 0)>0 and run.get('min_ram_free_mib',0)>=cfg['ram_reserve_mib']
        and run.get('min_gpu_free_mib',0)>=cfg['gpu_reserve_mib']):
        raise ValueError('实测预演计划要求同版已验证的内外景样本、显卡、驱动和安全余量')
    worker=ROOT/'builders/kami'
    for fr in frames:
        image=Path(spec['output'])/f'{fr:04d}.png'
        signature=digest([spec['fingerprint'],spec['engine'],'inspect',w,spec['spp'],
                          spec['no_atmos'],file_hash(worker/'plates.py'),fr,file_hash(worker/'wbtext.py')])
        if not frame_ok(image,signature,w,h):
            raise ValueError('预演样片或渲染代码已变，请重新试样')
    ram=math.ceil(max(run['rss_peak_mib'],host['ram_free_mib']-run['min_ram_free_mib'])*1.35)+sim_ram
    gpu=math.ceil(max(1536,run['board_delta_mib']*1.6))+sim_gpu
    commit=max(math.ceil(run['private_commit_peak_mib']*1.4),ram+gpu+1100)
    return dict(cost,ram_mib=ram,commit_mib=commit,gpu_mib=gpu,batch_max=240,
                method='WORKBENCH · measured 3 view peak + 35% RSS, 60% VRAM, gated per batch')


def gate(h, cost, cfg, disk_free_mib, *, check_busy=True):
    errors = []
    for resource, reserve in [('ram', cfg['ram_reserve_mib']), ('commit', cfg['commit_reserve_mib']),
                              ('gpu', cfg['gpu_reserve_mib']), ('disk', cfg['disk_reserve_gib'] * 1024)]:
        need = cost[resource + '_mib']
        if not need and resource == 'gpu':
            continue
        free = disk_free_mib if resource == 'disk' else h.get(resource + '_free_mib')
        if free is None:
            errors.append(f'{resource.upper()}_UNKNOWN · 无法检测余量')
        elif free < need + reserve:
            errors.append(f'{resource.upper()}_BUDGET · 可用 {free} MiB，预估新增 {need}，需预留 {reserve}')
    if check_busy:
        if h.get('other_blender_pids'):
            errors.append('BLENDER_BUSY · 另一个 Blender 已打开，后台任务暂缓。不会关闭已有窗口。')
        if (h.get('cpu_busy_percent') or 0) >= 90 or (cost['gpu_mib'] and h.get('gpu_busy_percent', 0) >= 85):
            errors.append('SYSTEM_BUSY · 当前系统负载过高，请错峰重测')
    return errors


# Ignore small absolute variation. Compare only measurements from like-for-like work.
GROWTH = {
    'objects': (25, '定位增长最多的集合及实例'),
    'unique_triangles': (20000, '检查新网格、应用细分和重复数据'),
    'expanded_triangles': (40000, '检查实例密度及新增分区'),
    'modifier_extra_triangles': (100000, '排查渲染细分与阵列倍率'),
    'texture_mib': (32, '按解码体积排查贴图与 UDIM'),
    'blend_mib': (4, '检查内嵌资源、孤立数据和烘焙'),
    'dependency_mib': (32, '对照改动的外链与缓存'),
    'load_s': (0.25, '同条件复测加载，检查外链与依赖图'),
    'render_s': (0.5, '同帧复测并核对材质、采样和灯光'),
    'rss_peak_mib': (128, '检查常驻贴图与几何体'),
    'board_delta_mib': (192, '排除外部显卡负载后检查显存'),
}


def comparison(previous, current, ratio):
    diff, risk = {}, []
    for key, value in current.items():
        old = previous.get(key)
        if not all(type(v) in (int, float) for v in (value, old)):
            continue
        if old == value:
            continue
        change = value - old
        diff[key] = {'from': old, 'to': value, 'delta': round(change, 4),
                     'percent': round(change / old * 100, 1) if old else None}
        if key in GROWTH and change >= GROWTH[key][0] and value > old * ratio:
            risk.append(f'GROWTH · {key} {old} → {value}，{GROWTH[key][1]}')
    return diff, risk


def png_ok(path, w, h):
    """Check dimensions, chunk integrity, complete IEND and absence of trailing bytes."""
    try:
        if not path.is_file() or path.stat().st_size > w*h*10 + MIB:
            return False
        with path.open('rb') as f:
            if f.read(8) != b'\x89PNG\r\n\x1a\n':
                return False
            header = data = False
            while True:
                length, kind = struct.unpack('>I4s', f.read(8))
                if length > w*h*10 + MIB:
                    return False
                payload = f.read(length)
                crc, = struct.unpack('>I', f.read(4))
                if len(payload) != length or zlib.crc32(payload, zlib.crc32(kind)) != crc:
                    return False
                if not header:
                    if kind != b'IHDR' or length != 13 or struct.unpack('>II', payload[:8]) != (w,h):
                        return False
                    header = True
                if kind == b'IDAT' and length:
                    data = True
                if kind == b'IEND':
                    return data and length == 0 and not f.read(1)
    except (OSError, struct.error):
        return False


def frame_ok(path, key, width, height):
    try:
        side = read(path.with_suffix('.json'), {})
        return (not side.get('rejected') and side.get('key') == key and side.get('frame') == int(path.stem)
                and png_ok(path, width, height) and side.get('sha256') == file_hash(path))
    except (ValueError, AttributeError, OSError):
        return False
