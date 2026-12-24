"""Camera safety audit. Exact segment tests in object space and conservative nearest-surface probes.
Bucket static bounds in metres. Refit moving rigid families, including the secret shelf's GN books.
Nonphysical atmosphere has no collision. No scene objects or assets are saved or removed.
For deforming geometry use a per-frame deformation audit; the library's geometry is rigid."""
import sys,math,json,time
from pathlib import Path
from collections import defaultdict
from itertools import product
import bpy
from mathutils import Vector,Matrix
p=Path(sys.argv[sys.argv.index('--')+1])
cfg=json.loads((p/'request.json').read_text())
bpy.ops.wm.open_mainfile(filepath=cfg['file'],use_scripts=False,load_ui=False)
s=bpy.context.scene
cam=s.camera
if cfg.get('selftest'):
    # In-memory controls. A thin wall cuts the track and a second moving obstruction follows the camera.
    for fr,name in [(660,'CONTROL fixed'),(1245,'CONTROL moving')]:
        s.frame_set(fr)
        at=cam.matrix_world.translation.copy()
        bpy.ops.mesh.primitive_cube_add(size=.09,location=at)
        test=bpy.context.object;test.name=name
        if 'moving' in name:
            for i,h in [(fr-12,4),(fr,0),(fr+12,4)]:
                test.location=at+Vector((0,0,h))
                test.keyframe_insert(data_path='location',frame=i)
for o in s.objects:
    if o.name.startswith(('Mist','Dust','AIR','VOLUME')):o.hide_viewport=True
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
V=Vector
cells=defaultdict(list);moving=defaultdict(list);seen=0
def key(p):
    return tuple(math.floor(i) for i in p)
def limits(ob,m):
    t=[m@V(k) for k in ob.bound_box]
    return tuple(min(k) for k in zip(*t)),tuple(max(k) for k in zip(*t))
def animated(ob):
    while ob:
        if ob.animation_data or ob.constraints:return True
        ob=ob.parent
    return False
def record(ob,m):
    inv=m.inverted_safe()
    return (ob,m,inv,limits(ob,m),max(1e-4,min(abs(x) for x in m.to_scale())))
for ins in dg.object_instances:
    obj=ins.object
    if obj.type!='MESH' or not obj.data.polygons:continue
    original=obj.original
    if original.name.startswith(('Mist','Dust','AIR','VOLUME')):continue
    m=ins.matrix_world.copy()
    seen+=1
    driver=ins.parent.original if ins.is_instance and ins.parent else original
    if animated(driver):
        moving[driver].append((original,driver.matrix_world.inverted_safe()@m))
    else:
        rec=record(original,m)
        (lo,hi)=rec[3]
        axes=[range(math.floor(x-.45),math.floor(y+.45)+1) for x,y in zip(lo,hi)]
        for idx in product(*axes):cells[idx].append(rec)
def within(bounds,point,pad):
    lo,hi=bounds
    return all(l-pad<=p<=h+pad for p,l,h in zip(point,lo,hi))
hits=[]; angles=[];speeds=[];prev=None;unseen=[]
minimum=[1.0,'',0];blocks=[]
bound_cache={}
print('ROUTE · placements',seen,'moving families',len(moving),flush=True)
duration=s.frame_end/s.render.fps
gateframe=793 if s.frame_end==4320 else 313
assert cfg.get('length',s.frame_end)==s.frame_end
for frame in range(1,s.frame_end+1):
    s.frame_set(frame)
    m=cam.matrix_world
    v=m.translation.copy()
    aim=m.to_3x3()@V((0,0,-1))
    if prev:
        distance=(v-prev).length
        speeds.append(distance*24)
        angles.append(math.degrees(aim.angle(lastAim,0))*24)
    near=list(cells.get(key(v),()))
    for driver,family in moving.items():
        t=driver.matrix_world
        if len(family)>1 and (t.translation-v).length>5.6:continue
        if len(family)==1 and (t.translation-v).length>6 and driver.name.startswith(('Vellum','Goose','Armillary')):continue
        if driver not in bound_cache or t!=bound_cache[driver][0]:
            bound_cache[driver]=(t.copy(),[record(o,t@part) for o,part in family])
        near.extend(bound_cache[driver][1])
    for orig,world,inv,bounds,scale in near:
        if not within(bounds,v,.355):continue
        x=inv@v
        if prev and distance>.000001:
            y=inv@prev
            line=x-y
            hit,at,_,_=orig.ray_cast(y,line.normalized(),distance=line.length,depsgraph=dg)
            if hit:blocks.append([frame,orig.name])
        hit,at,_,_=orig.closest_point_on_mesh(x,distance=.351/scale,depsgraph=dg)
        if hit:
            dist=(world@at-v).length
            if dist<.34 and dist<minimum[0]:minimum=[round(dist,4),orig.name,frame]
            if dist<.105:hits.append([frame,round(dist,4),orig.name])
    if frame%24==1:
        hit,at,_,_,ob,_=s.ray_cast(dg,v,aim,distance=100)
        unseen.append([frame,[round(x,3) for x in v],ob.name if hit else None,round((v-at).length,3) if hit else None])
    if frame%240==0:print('ROUTE · frame',frame,'contacts',len(blocks),flush=True)
    prev=v;lastAim=aim.copy()
summary={'frames':s.frame_end,'duration':duration,'mesh_placements':seen,'animated_rigid_groups':len(moving),
         'segments_intersecting':blocks,'close':hits,'nearest_under_34cm':minimum if minimum[0]<1 else None,
         'max_indoor_speed':max(speeds[gateframe:]),'max_entry_speed':max(speeds[:gateframe]),'max_pan_deg_s':max(angles),
         'length_m':sum(speeds)/24,'sightlines':unseen}
summary['source']=cfg['fingerprint']
summary['control']=bool(cfg.get('selftest'))
if summary['control']:
    assert {'CONTROL fixed','CONTROL moving'} <= {i[1] for i in blocks}
    assert {'CONTROL fixed','CONTROL moving'} <= {i[2] for i in hits}
(p/'route.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('ROUTE', {k:str(v)[:350] for k,v in summary.items() if k!='sightlines'})
