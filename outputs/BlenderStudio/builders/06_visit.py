"""Read-only extract. Run via studio.py build. No save, no render and no change to user settings."""
import sys
import hashlib
import json
import os
from pathlib import Path
import bpy
import numpy as np
from mathutils import Euler, Vector, Matrix

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'shots/Yugyouji_MagicLibrary_GrandTour.blend'
OUT = ROOT / 'work/visit/raw'
OUT.mkdir(parents=True, exist_ok=True)
with MODEL.open('rb') as f:
    fingerprint = hashlib.file_digest(f, 'sha256').hexdigest()
assert fingerprint == '4f88c1d9990a036cb817bf01223b9824d9c694fd8856b57ddccd4110b3114211'
bpy.ops.wm.open_mainfile(filepath=str(MODEL), load_ui=False, use_scripts=False)
scene = bpy.context.scene
scene.frame_set(4040)
dep = bpy.context.evaluated_depsgraph_get()
scope = os.environ.get('VISIT_ZONE','03')
material_names = {}
meshes = {}
objects = []
lights = []
books = []
def flat(m):
    return [round(x,7) for row in m[:3] for x in row]
def prop(data, attr, width, dtype=np.float32):
    a = np.empty(len(data) * width, dtype=dtype)
    data.foreach_get(attr, a)
    return a.reshape(-1,width)
def mat(m):
    if m.name in material_names:
        return m.name
    info = dict(color=list(m.diffuse_color[:3]), metal=m.metallic, rough=m.roughness)
    if m.node_tree:
        ns = m.node_tree.nodes
        for node in ns:
            if node.type=='BSDF_PRINCIPLED':
                s = node.inputs
                info.update(glow=s['Emission Strength'].default_value,
                            emission=list(s['Emission Color'].default_value[:3]),
                            trans=s['Transmission Weight'].default_value)
                if s[0].is_linked:
                    c = s[0].links[0].from_node
                    if c.type=='MIX_RGB' and c.blend_type=='MULTIPLY':
                        info['multiply']=list(c.inputs[2].default_value[:3])
            if node.type=='MAPPING':
                info['scale']=list(node.inputs['Scale'].default_value)
                info['rot']=node.inputs['Rotation'].default_value.z
            if node.type=='TEX_IMAGE' and node.image:
                f=Path(node.image.filepath).name
                if not ('Rough' in f or 'Displacement' in f):
                    info.update(file=f, box=node.projection=='BOX')
    material_names[m.name] = info
    return m.name
def export_mesh(m):
    if m.name in meshes:
        return
    key = hashlib.sha256(m.name.encode()).hexdigest()[:14]
    m.calc_loop_triangles()
    dst = OUT / (key + '.npz')
    data = dict(p=prop(m.vertices,'co',3), v=prop(m.loops,'vertex_index',1,np.int32).ravel(),
                n=prop(m.corner_normals,'vector',3), t=prop(m.loop_triangles,'loops',3,np.int32),
                s=prop(m.loop_triangles,'material_index',1,np.int32).ravel())
    if m.uv_layers.active:
        data['uv']=prop(m.uv_layers.active.uv,'vector',2)
    assert len(data['v'])==len(data['n'])
    if not dst.exists() or os.getenv('VISIT_REWRITE'):
        with dst.with_suffix('.part').open('wb') as f:
            np.savez(f,**data)
        dst.with_suffix('.part').replace(dst)
    meshes[m.name] = dict(key=key, slots=[mat(x) for x in m.materials], triangles=len(m.loop_triangles))
def visit(o):
    if o.hide_render:
        return
    col = o.users_collection[0].name.split()[0]
    if scope!='all' and col not in scope.split(','):
        return
    ob = o.evaluated_get(dep)
    m = ob.matrix_world.copy()
    if o.type=='LIGHT':
        d=ob.data
        lights.append(dict(name=o.name, pos=list(m.translation), color=list(d.color), energy=d.energy, kind=d.type))
    if o.type!='MESH':
        return
    if o.get('volumes'):
        src=o.data
        a=src.attributes
        for i,point in enumerate(src.vertices):
            edition=a['edition'].data[i].value
            tr=Matrix.LocRotScale(point.co,Euler(a['inclination'].data[i].vector),a['trim'].data[i].vector)
            books.append([col,edition,flat(m@tr)])
        return
    if not ob.data.polygons:
        return
    export_mesh(ob.data)
    objects.append(dict(col=col,name=o.name,mesh=ob.data.name,tr=flat(m)))
for o in scene.objects:
    visit(o)
if books:
    for j in range(20):
        export_mesh(bpy.data.objects['Binding · %02d'%j].data)
result = dict(source=fingerprint,frame=scene.frame_current,scope=scope,materials=material_names,lights=lights,
              meshes=meshes,objects=objects,books=books)
file = OUT / (scope+'.json')
file.with_suffix('.part').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf8')
file.with_suffix('.part').replace(file)
print('EXTRACT',scope,len(objects),len(books),len(meshes),len(lights))
