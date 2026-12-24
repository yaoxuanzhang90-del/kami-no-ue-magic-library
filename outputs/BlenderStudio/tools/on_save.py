"""Session-local save_post observer. Loaded explicitly by studio.py build, never installed globally."""
import sys
from pathlib import Path
import bpy
from bpy.app.handlers import persistent

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import ROOT, comparison, label, now, read, write
from audit import inspect_scene

job = Path(sys.argv[sys.argv.index('--') + 1])
cfg = read(ROOT / 'settings.json')
seen = {}


@persistent
def saved(*args):
    path = Path(bpy.data.filepath).resolve()
    result = {'time': now(), 'file': str(path)}
    try:
        name = path.relative_to(ROOT).as_posix()
        if name.split('/')[0] not in ('assets','lighting','animation','cameras','scenes','shots','post'):
            raise ValueError('OUTSIDE_BUILD · 保存目标不属于制作目录')
        folder = ROOT / 'reports' / label(name)
        last = read(folder/'last.json', {})
        baseline = seen.get(name) or (read(folder/last['report'])['metrics'] if last else {})
        result.update(inspect_scene(path, cfg, asset=name.split('/')[0] not in ('scenes','shots'), fast=True))
        delta, alerts = comparison(baseline, result['metrics'], cfg['warn']['growth_ratio'])
        result.update(file=name, delta=delta)
        result['warnings'].extend(alerts)
        if not result['errors']:
            seen[name] = result['metrics']
    except Exception as exc:
        result['errors'] = [f'SAVE_AUDIT · {exc}']
    write(job/f"save-{len(list(job.glob('save-*.json')))+1:04d}.json", result)
    print('SAVE AUDIT',result['file'],result['errors'][:3],flush=True)


bpy.app.handlers.save_post.append(saved)
bpy.context.preferences.filepaths.file_preview_type = 'NONE'
