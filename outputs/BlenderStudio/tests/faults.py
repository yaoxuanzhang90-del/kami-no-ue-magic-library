"""Run only as an integration fixture in the newly created disposable test project."""
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
assert (root / 'test-only.txt').is_file() and root.name.startswith('lab-')
mode = (root / 'test-only.txt').read_text().strip()
bpy.ops.wm.read_factory_settings(use_empty=False)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.preferences.filepaths.file_preview_type = 'NONE'
s = bpy.context.scene
box = bpy.data.objects['Cube']
if mode == 'growth':
    for j in range(42):
        copy = box.copy()
        copy.location.x = 4 + j * 3
        s.collection.objects.link(copy)
    sub = box.modifiers.new('Cost probe','SUBSURF')
    sub.levels, sub.render_levels = 1, 4
    fabric = box.modifiers.new('Bake probe','CLOTH')
    test = bpy.data.images.new('Wide', width=8192,height=4)
    node = box.active_material.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = test
    c = bpy.data.collections.new('Reusable')
    c.objects.link(box)
    inst = bpy.data.objects.new('Instance',None)
    s.collection.objects.link(inst)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = c
elif mode == 'missing':
    s.camera = None
    img = bpy.data.images.load(str(root/'available.png'))
    img.filepath = '//gone.png'
    node = box.active_material.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
elif mode == 'file':
    img = bpy.data.images.load(str(root/'available.png'))
    node = box.active_material.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
elif mode == 'output':
    effect = s.compositor_effects.new('Side effect')
    effect.node_group = bpy.data.node_groups.new('Forbidden file write','CompositorNodeTree')
    effect.node_group.nodes.new('CompositorNodeOutputFile')
elif mode == 'cells':
    from assembly import link_cells
    from core import write
    block = bpy.data.collections.new('CellAsset')
    block.objects.link(box)
    for name in ('west','east'):
        bpy.data.libraries.write(str(root/f'assets/world/cells/{name}.blend'),{block},fake_user=True,compress=True)
    write(root/'assets/world/index.json',{'cells':{
        'A':dict(library='cells/west.blend',collection='CellAsset',location=[0,0,0],neighbors=['B']),
        'B':dict(library='cells/west.blend',collection='CellAsset',location=[4,0,0]),
        'C':dict(library='cells/east.blend',collection='CellAsset',location=[8,0,0])}})
    bpy.ops.wm.read_factory_settings(use_empty=False)
    placed=link_cells(['A'],root/'shots/test.blend',neighbors=True)
    assert len(placed)==2 and placed[0].instance_collection == placed[1].instance_collection
    assert len(bpy.data.libraries)==1
else:
    assert mode == 'base'
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'shots/test.blend'),compress=True)
