"""Apply the user's spatial notes to their existing original master. Never overwrite its assets."""
import bpy, sys, math, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D/'kami'),str(D)]
ROOT=D.parent
source=ROOT/'shots/Yugyouji_MagicLibrary_Master.blend'
dest=source.with_name(source.stem+'_Garden.blend')
def checksum(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
assert checksum(source)=='2055b81045e3a3650b8cee2a40f419fb529541da45c516e090de9828058dafc5','Source changed: review before rebasing'
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
from geo import *
import path85, rosewalk, living
from modify_master_spatial import fcurve_map
GROUPS.update({c.name:c for c in bpy.data.collections})
MATS.update({m.name:m for m in bpy.data.materials})
TOPO.update({m.name:m for m in bpy.data.meshes})
cam=S.camera
assert cam.name=='CAM_OneTake_Main'
old=path85.SCORE
path85.SCORE=[
 (0,-7.563,-23.31,16.45,-15.1,-67.65,34.52,18.81,6.3),
 (1.6,-7.12,-22.164,15.15,-15.724,-61.3,33.64,18.5,6.2),
 (3.6,-6.07,-19.24,11.75,-17.72,-37.15,26.68,18.5,5.7),
 (5.84,-4.46,-15.82,7.118,-16.46,-9.1,18.98,17.3,5.0),
 (7.59,-2.796,-12.537,4.098,-12.3,3.02,19.88,13.2,4.43),
 (9.12,-1.422,-9.386,2.483,-7.92,6.81,26.9,9.6,4),
 *old[4:11],
 (20.8,1.76,9.339,2.33,29,0,23.5,5,3.5),
 (22.45,.55,11.786,1.91,10,1.2,24.5,3.6,3.6),
 *old[13:27],
 (51.02,-13.043,29.03,1.589,92.7,.02,26.9,5.841,3.24),
 (51.72,-14.182,29.03,1.55,87.0,-.2,26.75,5.4,3.1),
 (53.14,-16.602,28.932,1.48,39,-1.85,23.7,4.7,3.3),
 (54.23,-18.346,28.907,1.435,1,-3.25,22.2,5.23,3.81),
 (54.76,-19.036,28.97,1.399,-10.5,-3.52,22.64,5.087,3.8),
 (55.39,-19.804,28.985,1.427,15.6,-2.86,23.8,5.028,3.41),
 (56.87,-22.005,28.947,1.53,75.7,-.68,25.81,5.2,3.34),
 (58.52,-24.676,29.033,1.573,129,-2.55,23.54,5.856,3.23),
 (59.11,-25.593,29.193,1.585,129.4,-3.68,23.2,4.792,3.21),
 (60.72,-27.719,29.37,1.548,75.6,-2.416,23.34,5.1,3.1),
 (62.14,-29.47,29.543,1.446,22.5,-2.87,22.7,4.652,3.16),
 (62.56,-29.911,29.557,1.437,21,-3.119,23.14,4.447,3.15),
 *[i for i in old if i[0]>=64.06]]
path85.times=[p[0] for p in path85.SCORE]
assert path85.times==sorted(set(path85.times)),path85.times
path85.raw_pose.cache_clear()
path85.pose_at.cache_clear()
curves=fcurve_map(cam.animation_data.action)
assert len(curves)==9,curves.keys()
def score(t):
    x,y,z,yaw,pitch,lens,fd,ap=path85.pose_at(t)
    return {'location':(x,y,z),'rotation_euler':(radians(90+pitch),0,radians(yaw)),
            'lens':(lens,),'dof.focus_distance':(fd,),'dof.aperture_fstop':(ap,)}
def active(t):return t<=13.51 or 18.91<=t<=24.72 or 48.31<=t<=65.80
for (name,channel),fc in curves.items():
    for k in fc.keyframe_points:
        t=(k.co.x-1)/24
        if active(t):
            k.co.y=score(t)[name][channel]
            k.interpolation='BEZIER'
            k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    fc.update()
for label,isTarget in [('RIG_Camera_Path_Spline',False),('RIG_Camera_Target_Spline',True)]:
    obj0=bpy.data.objects[label]
    for i,p in enumerate(obj0.data.splines[0].points):
        if not active(i/8):continue
        x,y,z,a,b,f,d,s=path85.pose_at(i/8)
        if isTarget:
            u,v=radians(a),radians(b)
            x-=sin(u)*cos(v)*d;y+=cos(u)*cos(v)*d;z+=sin(v)*d
        p.co=(x,y,z,1)
    obj0.data.update_tag()
for marker in S.timeline_markers:
    if marker.frame==1:marker.name='I   •   Garden from above'
    if marker.frame==937:marker.name='IV   •   Reading alcove'
    if marker.frame==1225:marker.name='V   •   Gallery to Yoruko’s room'
for f,label in [(153,'House revealed'),(1309,'Yoruko · bedside chair'),(1496,'Tea & conversation')]:
    S.timeline_markers.new(label,frame=f)
S.frame_set(1)
print('ROSE WALK',flush=True)
rosewalk.construct()
print('ROOMS',flush=True)
living.edit()
# Set the quill back into the gap between the second and third bindings.
for ob in GROUPS['07   |   Grimoire vault'].objects:
    if ob.name.startswith('Goose quill'):
        fc=fcurve_map(ob.animation_data.action)['rotation_euler',1]
        for k in fc.keyframe_points:
            k.co.y-=.313
            k.handle_left.y-=.313
            k.handle_right.y-=.313
        fc.update()
        ob.location.y-=.018
    if ob.name.startswith('Glass / ink'):ob.location.y-=.018
S['source_master']=source.name
S['source_sha256']=checksum(source)
S['edition']='Garden · West wing · 85 s / 24 fps'
S['original_works']='Architecture and camera study. No characters, overlays, reference stills or audio embedded.'
S.render.filepath='//../renders/preview/Camera_Test_'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
S.frame_set(1)
for o in S.objects:o.select_set(False)
bpy.context.view_layer.objects.active=cam
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=9
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.shading.show_specular_highlight=False
            space.shading.show_cavity=True
            space.clip_end=400
print('SAVING',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)
