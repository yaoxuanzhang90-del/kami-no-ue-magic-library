"""Non-destructive revision, based directly on the garden master."""
import sys,hashlib
from pathlib import Path
import bpy
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D/'kami'),str(D)]
ROOT=D.parent
source=ROOT/'shots/Yugyouji_MagicLibrary_Master_Garden.blend'
dest=source.with_name('Yugyouji_MagicLibrary_GrandTour.blend')
with source.open('rb') as fd:source_hash=hashlib.file_digest(fd,'sha256').hexdigest()
assert source_hash=='2d0c2849a2416a3ea138a9fc7bbe16cde61c9dc9a6e2ba8f63288daF8709ACD1'.lower()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
from geo import *
GROUPS.update({c.name:c for c in bpy.data.collections})
MATS.update({m.name:m for m in bpy.data.materials})
TOPO.update({m.name:m for m in bpy.data.meshes})
import tour180
tour180.configure()
import grounds180
grounds180.landscape()
import south180
south180.install()
import magic180
magic180.install()
import polish180
polish180.augment()
import cove180
cove180.install()
# Additional physical modules
S['source_master']=source.name
S['source_sha256']=source_hash
S['edition']='Grand Tour  /  180 s  /  24 fps'
S['command']='Single continuous three-dimensional route.  Sound and titles are independent.'
S.render.filepath='//../renders/preview/GrandTour_'
S.render.use_motion_blur=True;S.render.motion_blur_shutter=.4
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.cycles.use_animated_seed=False;S.cycles.seed=237
S.cycles.sample_clamp_indirect=8
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
S.frame_set(1)
print('TOUR',S.frame_start,S.frame_end,S.camera.location,len(S.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
