"""Camera score in seconds, metres, degrees, mm and f-stops. C1 shape-preserving Hermite."""
from math import sin,cos,pi,sqrt,atan2,degrees,radians,exp
from functools import lru_cache
import bisect
# Time, X, Y, Z, yaw (0 looks N), pitch, 35mm lens, focus m, f-stop
SCORE=[
 (0,-8.4,-24.64,1.755,-21.78,6.1,32.65,25,4.5),
 (2.4,-7.336,-22.55,1.761,-21.1,6.65,31,23,4.4),
 (5.9,-4.69,-17.5,1.873,-16.1,7.45,29,18,4),
 (8.9,-1.645,-10.2,2.283,-8.2,7.9,27,10.4,4),
 (11.6,-.12,-3.45,2.22,-1.65,5.2,26,4,3.8),
 (13,0,0,2.05,-1,8.2,19,5,4),
 (13.78,.109,1.14,2.018,-.1,18.6,12.31,6.6,4.5),
 (14.5,.32,2.147,1.974,.1,21.9,13.45,6.5,4.8),
 (16.3,1.35,4.45,2.72,-3,36.2,16.47,8,4.5),
 (17.9,2.05,5.87,3.05,12,31,20.5,7.2,4),
 (19.5,2.19,7.65,2.86,35,5.2,22,5.2,3.6),
 (20.8,1.76,9.23,2.33,29,0,23.5,5,3.5),
 (22.45,.55,11.83,1.91,10,1.2,24.5,3.6,3.6),
 (24,0,14.4,1.7,0,3,25,8,3.8),
 (25.55,0,16.83,1.82,0,5.3,24,13,4),
 (28.8,0,19.81,1.63,0,4.5,27,13,3.6),
 (31.5,0,21.53,1.72,0,4.5,30,11,3.4),
 (34.5,0,25.22,1.91,0,1.9,31.2,7.5,3.1),
 (36.4,0,28.16,1.96,0,-5.8,34,3.77,3),
 (37.7,-.68,29.54,1.83,12,-7.1,32,3.3,2.9),
 (39.3,-2.83,30.18,1.73,53,-2,28,5,3.1),
 (41.7,-6.57,30.37,1.48,71,-5.8,30,5.3,2.5),
 (43.4,-7.73,30.59,1.446,72.7,-3.8,35.3,3.74,2.6),
 (45.5,-8.37,30.73,1.42,72.2,-4.56,39.5,3.051,2.65),
 (47.5,-8.97,30.57,1.213,66,-8.7,46,2.413,2.1),
 (48.9,-9.95,30.12,1.23,50.5,-8.9,42,2.3,2.2),
 (50,-11.38,29.32,1.48,74,-1,31,3.2,2.7),
 (51.2,-13.27,29,1.59,90,0,27,6,3.2),
 (52.01,-14.63,29.024,1.55,85,0,26.8,5.2,3),
 (53.38,-16.837,28.90,1.52,38,-1.16,26,4.4,3),
 (54.13,-17.934,28.878,1.515,22,-1.5,25,5.4,3),
 (54.87,-18.659,28.809,1.51,8,-1.82,26.53,5.65,3),
 (55.43,-19.284,28.874,1.516,23,-1.7,25.3,5.135,3),
 (56.97,-21.684,28.941,1.556,78,-.36,26,5,3.2),
 (58.52,-24.537,29.04,1.614,124,-1.921,23.5,6,3),
 (59.30,-25.817,29.235,1.631,129,-3.78,23.2,4.8,3.23),
 (60.64,-27.619,29.361,1.56,84,-2.084,23.5,5.145,3.03),
 (62.18,-29.474,29.53,1.513,22,-3.1,22.5,4.5,3),
 (62.61,-29.94,29.553,1.48,23,-4.4,23.142,4.154,3),
 (64.06,-31.815,29.561,1.54,78,-1.2,24.5,3.122,2.9),
 (65.1,-33.16,29.45,1.55,90,-.3,27,4,3.4),
 (67.2,-35.37,29.36,1.24,89,2.2,29,4.25,3.2),
 (69.3,-36.1,29.03,1.10,83,2.8,31,3.3,3.2),
 (71.8,-36.65,28.49,1.13,70,0,32,2.95,2.8),
 (74.5,-37.42,28.12,1.28,56,-10.5,35,2.28,2.6),
 (76.8,-38.24,28.37,1.03,41.5,-20,42,1.34,2.4),
 (78.7,-38.72,28.93,.78,49,-24,47,0.68,2.3),
 (80.1,-38.26,29.51,.91,86,-8,42,1.11,2.4),
 (82.5,-37.37,30.2,1.21,110,5.4,37,2.5,2.7),
 (85,-36.76,30.44,1.51,110.5,17,35,3.3,3.1)]
MARKS=[(1,'I   •   Garden'),(313,'II   •   The Rotunda'),(577,'III   •   The Rose'),
       (937,'IV   •   Yoruko'),(1225,'V   •   The Gallery'),(1405,'VI   •   Tea at home'),
       (1561,'VII   •   Grimoire Vault'),(1873,'Coda   •   The Page')]
times=[p[0] for p in SCORE]
@lru_cache(None)
def raw_pose(t):
    j=min(len(SCORE)-2,max(0,bisect.bisect_right(times,t)-1))
    h=times[j+1]-times[j]
    a=max(0,min(1,(t-times[j])/h))
    def interp(k):
        def vel(i):
            if i in (0,len(SCORE)-1):return 0.
            l,r=times[i]-times[i-1],times[i+1]-times[i]
            x=(SCORE[i][k]-SCORE[i-1][k])/l
            y=(SCORE[i+1][k]-SCORE[i][k])/r
            if x*y<=0:return 0.
            return 3*(l+r)/((l+2*r)/x+(2*l+r)/y)
        return ((1-a)**2*(1+2*a)*SCORE[j][k]+a**2*(3-2*a)*SCORE[j+1][k]+h*a*(1-a)*((1-a)*vel(j)-a*vel(j+1)))
    return [interp(k) for k in range(1,9)]

@lru_cache(None)
def pose_at(t):
    p=raw_pose(t)[:]
    for k in (3,4):
        radius=5 if k==3 else 3
        samples=[(raw_pose(round(t+i/10,4))[k],exp(-.5*(i/radius)**2)) for i in range(-15,16)]
        p[k]=sum(a*b for a,b in samples)/sum(b for a,b in samples)
    return p

def rig():
    from geo import bpy,S,group,obj,block,V
    col=group('00   |   CAMERA   ·   Single take')
    cam=obj('CAM_OneTake_Main',bpy.data.cameras.new('Cine 36 · optical'),col)
    cam.data.sensor_width=36
    cam.data.dof.use_dof=True
    cam.data.dof.aperture_blades=9
    cam.data.clip_start=.035
    cam.data.clip_end=360
    S.camera=cam
    S.frame_start=1;S.frame_end=2040;S.render.fps=24
    for frame,name in MARKS:S.timeline_markers.new(name,frame=frame)
    for name,guide in [('RIG_Camera_Path_Spline',False),('RIG_Camera_Target_Spline',True)]:
        data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
        line=data.splines.new('POLY')
        line.points.add(680)
        for i,p in enumerate(line.points):
            x,y,z,a,b,f,d,s=pose_at(i/8)
            u,v=radians(a),radians(b)
            if guide:x-=sin(u)*cos(v)*d;y+=cos(u)*cos(v)*d;z+=sin(v)*d
            p.co=(x,y,z,1)
        o=obj(name,data,col)
        o.hide_render=True;o.hide_viewport=True
    # Samples on the underlying analytic curve, including each beat and the final exposure.
    for fr in sorted(set([*range(1,2041,3),2040]+[round(i*24)+1 for i in times[:-1]])):
        x,y,z,a,b,f,d,s=pose_at((fr-1)/24)
        cam.location=x,y,z
        cam.rotation_euler=(radians(90+b),0,radians(a))
        cam.data.lens=f
        cam.data.dof.focus_distance=d
        cam.data.dof.aperture_fstop=s
        for owner,key in [(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens'),(cam.data,'dof.focus_distance'),(cam.data,'dof.aperture_fstop')]:
            owner.keyframe_insert(data_path=key,frame=fr)
    return cam
if __name__=='__main__':
    samples=[pose_at(i/24) for i in range(2040)]
    for j in range(len(SCORE)-1):
        a=round(times[j]*24);b=min(2039,round(times[j+1]*24))
        speed=max(24*sqrt(sum((samples[i+1][k]-samples[i][k])**2 for k in range(3))) for i in range(a,b))
        rot=max(24*abs(samples[i+1][3]-samples[i][3]) for i in range(a,b))
        print(f'{times[j]:5.1f} - {times[j+1]:5.1f}  {speed:.2f} m/s   {rot:.2f} deg/s')
