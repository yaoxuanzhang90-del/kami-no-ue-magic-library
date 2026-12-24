from geo import *
from shell import *
from path85 import rig
def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene
def configure():
    S.name='Yūgyōji   /   A house of paper'
    S.unit_settings.system='METRIC';S.unit_settings.scale_length=1
    S.render.engine='CYCLES';S.cycles.device='GPU'
    S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.render.use_motion_blur=True;S.render.motion_blur_shutter=.5
    S.cycles.samples=192;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.018
    S.cycles.max_bounces=12;S.cycles.diffuse_bounces=4;S.cycles.glossy_bounces=4
    S.cycles.transmission_bounces=8;S.cycles.transparent_max_bounces=8;S.cycles.volume_bounces=2
    S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=False
    S.render.threads_mode='FIXED';S.render.threads=6
    S.render.image_settings.file_format='PNG'
    S.render.filepath='//../renders/approved/Library_'
    S.world=bpy.data.worlds.new('Island air')
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.context.preferences.filepaths.save_version=0

def grey():
    for key,c in [('plaster',.46),('oak',.2),('oak2',.27),('iron',.09),('dark',.105),('floor',.31),('marble',.54),('clear',.3),('trim',.67),('stone',.48),('vault',.32),('brass',.62)]:
        m=bpy.data.materials.new(key);m.diffuse_color=(c*1.04,c,c*.92,1)
        MATS[key]=m
    shell(False)
    g=Geo()
    g.b((0,-14,-.78),(100,36,.27),'stone')
    for x in (-8,8):g.b((x,3,4),(8,6,8),'plaster')
    g.at(0,0,0,rx=pi/2).band((0,0,0),.001,.3,.025,'brass')
    for j in range(4):g.b((0,-2.4+j*.5,-.65+.16*j),(6,.51,.32),'trim')
    g.finish('Site',EX)
    g=Geo()
    g.cyl((0,7.2,.46),.84,.92,'oak');g.ball((0,7.2,1.43),.48,'brass')
    g.finish('Orrery bound',AT)
    g=Geo()
    g.b((0,31.93,.43),(4.25,1.28,.86),'oak',.03)
    g.b((0,23,.36),(2.2,1.4,.72),'oak',.02)
    for x in (-1.85,1.85):
        for y in (22.34,23.66):g.b((x,y,.5),(.7,.8,1),'oak2',.08)
    g.at(0,34.6,3.85,rx=pi/2).cyl((0,0,0),1.55,.05,'brass',64)
    g.finish('Hall props',HA)
    g=Geo();g.ball((-11.44,32.2,.92),(.89,.91,.92),'oak2')
    g.finish('Seat envelope',AL)
    g=Geo()
    g.b((-28.48,26,.42),(5.5,1.56,.84),'oak',.03)
    g.b((-28.91,33.97,.56),(3.48,1.04,1.12),'oak2',.08)
    g.b((-28.94,31.86,.32),(2.27,1.04,.64),'oak',.03)
    g.finish('Tea & dining',TE)
    g=Geo();g.b((-39.4,29.45,-.14),(1.33,3.65,.98),'oak',.032)
    g.finish('Table envelope',VA)
    rig()
def save(filename,frame=693):
    S.frame_set(frame)
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                space=a.spaces.active
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=5
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
                space.shading.light='STUDIO'
                space.shading.show_cavity=True
                space.clip_end=400
    S.display.shading.color_type='MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'shots'/filename),compress=True,relative_remap=True)


def finish():
    # Camera-negative bloom only, before the AgX transform. Physical emitters drive the highlights.
    t=bpy.data.node_groups.new('Printed light   /   gentle halation','CompositorNodeTree')
    S.compositing_node_group=t
    S.render.use_compositing=True
    S.render.compositor_device='CPU'
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=t.nodes.new('CompositorNodeRLayers');src.location=(-432,122)
    src.scene=S
    glow=t.nodes.new('CompositorNodeGlare');glow.location=(-45,121)
    for k,v in [('Type','Fog Glow'),('Quality','High'),('Strength',.127),('Size',.447),
                ('Threshold',2.11),('Smoothness',.63),('Clamp',True),('Maximum',21.4)]:
        glow.inputs[k].default_value=v
    out=t.nodes.new('NodeGroupOutput');out.location=(310,127)
    t.links.new(src.outputs['Image'],glow.inputs['Image'])
    t.links.new(glow.outputs['Image'],out.inputs['Image'])
