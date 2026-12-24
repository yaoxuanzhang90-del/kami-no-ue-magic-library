"""Small calibration fixture. Blender background only. Generates new files in an empty test directory."""
import sys
from pathlib import Path
import math
import bpy
from mathutils import Vector

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
if any(out.iterdir()):
    raise RuntimeError("Use a new empty fixture directory")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.preferences.filepaths.file_preview_type = 'NONE'
S = bpy.context.scene
S.name = "Calibration"
S.render.engine = 'CYCLES'
S.cycles.samples = 32
S.cycles.seed = 7
S.cycles.use_denoising = True
S.render.resolution_x = 960
S.render.resolution_y = 640
S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGB'
S.render.fps = 24
S.frame_start, S.frame_end = 1, 3
S.world = bpy.data.worlds.new("Fill")
if not S.world.node_tree:
    S.world.use_nodes = True
S.world.node_tree.nodes.get('Background').inputs[0].default_value = (0.23, 0.32, 0.46, 1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value = 0.32
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'

def material(name, rgb, rough, metallic=0):
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs['Base Color'].default_value = m.diffuse_color
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    return m

swatches = [
    material("Porcelain", (0.72, 0.78, 0.77), 0.26),
    material("Patina", (0.023, 0.26, 0.28), 0.24, 0.21),
    material("Ochre", (0.85, 0.38, 0.089), 0.3, 0.57),
    material("Ultramarine", (0.03, 0.087, 0.196), 0.22, 0.24),
    material("Clay", (0.67, 0.129, 0.055), 0.43)
]
floor = material("Slate", (0.084, 0.114, 0.16), 0.54)

def prototype(name):
    obj = bpy.context.object
    mesh = obj.data
    mesh.name = name
    mesh.materials.append(swatches[0])
    for face in mesh.polygons:
        face.use_smooth = name != 'Radius' or face.area < 0.09
    mesh.update()
    bpy.data.objects.remove(obj, do_unlink=True)
    return mesh

bpy.ops.mesh.primitive_uv_sphere_add(segments=80, ring_count=40, radius=0.485)
ball = prototype("Ball")
bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=32, major_radius=0.338, minor_radius=0.16)
ring = prototype("Ring")
bpy.ops.mesh.primitive_cube_add(size=0.86)
box = bpy.context.object
bevel = box.modifiers.new("Roundover", 'BEVEL')
bevel.width, bevel.segments = 0.145, 16
bpy.ops.object.modifier_apply(modifier=bevel.name)
rounded = prototype("Radius")
meshes = [ball, ring, rounded]
library = out / "gauges.blend"
bpy.data.libraries.write(str(library), set(meshes + swatches), fake_user=True, compress=True)

def new(name, data, location):
    ob = bpy.data.objects.new(name, data)
    S.collection.objects.link(ob)
    ob.location = location
    return ob

def point(o, target=(0, 0, 0.24)):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()

bpy.ops.mesh.primitive_plane_add(size=100)
bpy.context.object.name = 'Datum'
bpy.context.object.data.materials.append(floor)
cam = new("Ortho", bpy.data.cameras.new("Ortho"), (2.65, -13, 22.5))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 10.15
point(cam)
S.camera = cam
for name, xyz, energy, size, color in [
    ("Softbox", (-3, -3.8, 6.5), 810, 4.5, (1.0, 0.91, 0.79)),
    ("Edge", (2.5, 5, 4.8), 680, 3.5, (0.72, 0.85, 1.0)),
    ("Strip", (5.4, -0.5, 2), 110, 2, (1.0, 0.83, 0.60))
]:
    lamp = new(name, bpy.data.lights.new(name, 'AREA'), xyz)
    lamp.data.energy, lamp.data.size, lamp.data.color = energy, size, color
    point(lamp)
pieces = []
for row in range(4):
    for col in range(6):
        kind = (col + row * 2) % 3
        color = (2 * col + row * 3 + row // 2) % 5
        o = new(f"Gauge_{row}_{col}", meshes[kind].copy(),
                ((col - 2.5) * 1.30, (row - 1.5) * 1.49, [0.485, 0.16, 0.43][kind]))
        o.material_slots[0].link = 'OBJECT'
        o.material_slots[0].material = swatches[color]
        if kind == 2:
            o.rotation_euler.z = math.radians(9)
        pieces.append((o, kind, color))

def save(name):
    path = out / (name + '.blend')
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=True)

save("independent")
with bpy.data.libraries.load(str(library), link=True) as (src, dst):
    dst.meshes = [m.name for m in meshes]
    dst.materials = [m.name for m in swatches]
for o, kind, color in pieces:
    o.data = dst.meshes[kind]
    o.material_slots[0].link = 'OBJECT'
    o.material_slots[0].material = dst.materials[color]
for lib in bpy.data.libraries:
    lib.filepath = "//gauges.blend"
# These local starter meshes belong solely to this synthetic fixture, in a new empty file.
for scratch in list(bpy.data.meshes):
    if not scratch.library and not scratch.users:
        bpy.data.meshes.remove(scratch)
save("shared")
print("CALIBRATION_OK", len(pieces), str(out))
