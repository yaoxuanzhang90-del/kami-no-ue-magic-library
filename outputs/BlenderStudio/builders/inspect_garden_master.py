import bpy, json
from math import degrees
s=bpy.context.scene; c=s.camera
print('FILE',bpy.data.filepath,'FRAMES',s.frame_start,s.frame_end,'FPS',s.render.fps,'RES',s.render.resolution_x,s.render.resolution_y,'ENGINE',s.render.engine)
print('CAM',c.name,c.data.name,c.data.lens,c.location)
print('COLLECTIONS')
for x in bpy.data.collections:
 print(x.name,len(x.objects))
print('OBJECTS SELECT')
for o in bpy.data.objects:
 n=o.name.lower()
 if any(k in n for k in ('room','bed','corridor','hall','gallery','garden','estate','door','chair','roof','floor','upper','stair')):
  print(o.name,o.type,tuple(round(v,2) for v in o.location))
print('ACTIONS')
for a in bpy.data.actions:
 print(a.name,a.frame_range,len(a.slots))
for fr in (1,25,100,313,332,600,1000,1500,2040):
 s.frame_set(fr);print('FRAME',fr,tuple(round(v,2) for v in c.location),tuple(round(degrees(v),1) for v in c.rotation_euler),round(c.data.lens,1))
