"""Explicit spatial working sets for a new scene. Only requested libraries are opened."""
from collections import defaultdict
import bpy

from core import ROOT, read


def link_cells(active, destination, *, neighbors=False, index=ROOT/'assets/world/index.json'):
    """Load chosen collection assets once, then instance them at registered world-space origins."""
    catalog = read(index)['cells']
    wanted = set(active)
    if neighbors:
        wanted.update(n for key in list(wanted) for n in catalog[key].get('neighbors', []))
    groups, collections = defaultdict(set), {}
    for key in sorted(wanted):
        info = catalog[key]
        file = (index.parent/info['library']).resolve()
        if not file.is_relative_to(ROOT/'assets') or file.suffix.lower() != '.blend' or not file.is_file():
            raise ValueError(f'CELL_LIBRARY · {key} · {file}')
        if bpy.data.objects.get('Cell.' + key):
            raise ValueError('DUPLICATE_CELL · ' + key)
        groups[file].add(info['collection'])
    for file, names in groups.items():
        names = sorted(names)
        with bpy.data.libraries.load(str(file), link=True) as (source, target):
            if not set(names).issubset(source.collections):
                raise ValueError(f'MISSING_COLLECTION · {file} · {set(names)-set(source.collections)}')
            # Blender rewrites the provided list in place, replacing names with datablocks.
            target.collections = names.copy()
        for name, col in zip(names, target.collections):
            if col is None:
                raise RuntimeError('MISSING_COLLECTION · ' + name)
            col.library.filepath = bpy.path.relpath(str(file), start=str(destination.resolve().parent))
            collections[file,name] = col
    placed = []
    for key in sorted(wanted):
        info = catalog[key]
        obj = bpy.data.objects.new('Cell.'+key,None)
        obj.instance_type = 'COLLECTION'
        obj.instance_collection = collections[(index.parent/info['library']).resolve(),info['collection']]
        obj.location = info['location']
        obj.rotation_euler = info.get('rotation_rad',[0,0,0])
        bpy.context.scene.collection.objects.link(obj)
        placed.append(obj)
    return placed
