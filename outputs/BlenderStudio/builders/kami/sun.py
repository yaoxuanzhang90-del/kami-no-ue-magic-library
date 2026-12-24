from geo import *
from surface import rgb,link,node
def world():
    if not S.world.node_tree:S.world.use_nodes=True
    t=S.world.node_tree
    out=t.nodes.get('World Output') or t.nodes.new('ShaderNodeOutputWorld')
    bg=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground')
    bg.inputs[1].default_value=.416
    bg.location=(0,100);out.location=(280,100)
    root=Path(bpy.app.binary_path).parent
    hdri=next(root.glob('*/datafiles/studiolights/world/forest.exr'))
    n=node(t,'TexEnvironment',(-333,150))
    n.image=bpy.data.images.load(str(hdri),check_existing=True)
    n.interpolation='Linear'
    coord=node(t,'TexCoord',(-929,161));transform=node(t,'Mapping',(-654,161))
    transform.inputs['Rotation'].default_value[2]=1.24
    link(t,coord.outputs['Generated'],transform.inputs[0])
    link(t,transform.outputs[0],n.inputs[0])
    link(t,n.outputs[0],bg.inputs[0])
    # Preserve diffuse/bounce light from the forest panorama. A continuous sky model extends to the horizon.
    from surface import ramp,mathN,noise
    z=node(t,'SeparateXYZ',(-675,681));link(t,coord.outputs['Generated'],z.inputs[0])
    cloud=noise(t,coord.outputs['Generated'],4.67,6)
    haze=mathN(t,'ADD',z.outputs[2],mathN(t,'MULTIPLY',cloud,-.23,-515,724),-319,756)
    col=ramp(t,haze,'ffedda','668ac2',(-27,559),.012,.79)
    sky=node(t,'Background',(351,601));sky.inputs[1].default_value=1.76
    link(t,col,sky.inputs[0])
    path=node(t,'LightPath',(89,804))
    mix=node(t,'MixShader',(611,372))
    link(t,path.outputs['Is Camera Ray'],mix.inputs[0])
    link(t,bg.outputs[0],mix.inputs[1]);link(t,sky.outputs[0],mix.inputs[2])
    out.location=(841,347);link(t,mix.outputs[0],out.inputs[0])
    sou=bpy.data.lights.new('Sun · 16:40','SUN');sou.energy=8.321;sou.color=rgb('ffe0ad');sou.angle=radians(1.28)
    sun=obj('Sun · western edge',sou,'07 · Light',pose(-10,-9,12))
    sun.rotation_euler=V((-.531,.883,-.461)).to_track_quat('-Z','Y').to_euler()
    S.view_settings.exposure=-.634
    S.view_settings.use_white_balance=True
    S.view_settings.white_balance_temperature=5320
    S.view_settings.white_balance_tint=4
