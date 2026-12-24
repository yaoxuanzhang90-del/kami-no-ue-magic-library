import bpy
from math import degrees
print('FILE',bpy.data.filepath)
scene=bpy.context.scene; cam=bpy.data.objects.get('CAM_OneTake_Main')
for fr in (1,85,169,253,313,331,332,333,2040):
 scene.frame_set(fr)
 print('FRAME',fr,'SEC',round((fr-1)/24,4),'LOC',tuple(round(v,3) for v in cam.location),'ROT',tuple(round(degrees(v),2) for v in cam.rotation_euler),'LENS',round(cam.data.lens,2),'FOCUS',round(cam.data.dof.focus_distance,2))
chair=bpy.data.objects.get('Yoruko · private reading chair') or bpy.data.objects.get('Velvet fireside chair')
print('CHAIR',chair.name,tuple(round(v,3) for v in chair.location),[s.material.name if s.material else None for s in chair.material_slots],dict(chair.items()))
act=cam.animation_data.action
for layer in act.layers:
 for strip in layer.strips:
  for bag in strip.channelbags:
   for fc in bag.fcurves:
    pts=[p for p in fc.keyframe_points if p.co.x<=331]
    print('FC',fc.data_path,fc.array_index,'N',len(fc.keyframe_points),'EARLY',len(pts),'FIRST',round(fc.keyframe_points[0].co.x,2),'HANDOFF',[(round(p.co.x,2),round(p.co.y,3)) for p in fc.keyframe_points if 328<=p.co.x<=334])
