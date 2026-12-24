import bpy
from mathutils import Vector
print('FILE',bpy.data.filepath)
print('SCENES',[(s.name,s.frame_start,s.frame_end,s.render.engine,s.camera.name if s.camera else None) for s in bpy.data.scenes])
for cam in bpy.data.cameras:
    print('CAMDATA',cam.name,cam.lens,cam.sensor_width,cam.dof.use_dof)
for o in bpy.data.objects:
    n=o.name.lower()
    if any(k in n for k in ('chair','seat','yoruko','夜子','bedroom','private','camera','cam_')):
        print('OBJ',o.name,o.type,tuple(round(v,4) for v in o.location),o.parent.name if o.parent else None, [m.name if m else None for m in getattr(o,'material_slots',[])])
print('COLLECTIONS')
for c in bpy.data.collections:
    print('COL',c.name,len(c.objects))
cam=bpy.data.objects.get('CAM_OneTake_Main')
if cam:
    print('CAM',cam.name,'loc',tuple(cam.location),'rot',tuple(cam.rotation_euler),'data',cam.data.name)
    if cam.animation_data and cam.animation_data.action:
        print('ACTION',cam.animation_data.action.name)
        for fc in cam.animation_data.action.fcurves:
            print('FC',fc.data_path,fc.array_index,len(fc.keyframe_points),[(round(k.co.x,2),round(k.co.y,3)) for k in fc.keyframe_points[:5]],[(round(k.co.x,2),round(k.co.y,3)) for k in fc.keyframe_points[-5:]])
    if cam.data.animation_data and cam.data.animation_data.action:
        print('DATAACTION',cam.data.animation_data.action.name)
