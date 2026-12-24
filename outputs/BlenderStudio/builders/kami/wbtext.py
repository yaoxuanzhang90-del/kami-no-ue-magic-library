"""Reversible viewport surrogate. Packed UV masks and physical box projections, only in the preview process."""
from pathlib import Path
import bpy, numpy as np
from math import pi
scale={'oak':.83,'oak2':.73,'dark':1.18,'walnut':.56,'floor':.272,'stone':.39,'vault':.355,'slate':.29,
       'plaster':.61,'trim':.95,'path':.47,'lawn':.36,'runner':1.25,'rosewood':.563,'hide':2.0}
def project(me):
    if me.uv_layers or not me.polygons or not any(m and m.name in scale for m in me.materials):return
    nv=len(me.vertices);nf=len(me.polygons);nl=len(me.loops)
    def get(collection,attr,count,dtype):
        a=np.empty(count,dtype)
        collection.foreach_get(attr,a)
        return a
    p=get(me.vertices,'co',nv*3,np.float32).reshape(-1,3)
    n=get(me.polygons,'normal',nf*3,np.float32).reshape(-1,3)
    totals=get(me.polygons,'loop_total',nf,np.int32)
    idx=get(me.polygons,'material_index',nf,np.int32)
    vi=get(me.loops,'vertex_index',nl,np.int32)
    dom=np.repeat(abs(n).argmax(axis=1),totals)
    u=p[vi,(dom==0).astype(np.int32)]
    v=p[vi,np.where(dom==2,1,2)]
    fac=np.array([scale.get(m.name if m else '',1.) for m in me.materials],np.float32)[idx]
    flip=np.array([bool(m and m.name=='floor') for m in me.materials])[idx]
    flip=np.repeat(flip,totals)
    arr=np.stack((np.where(flip,-v,u),np.where(flip,u,v)),axis=1)*np.repeat(fac,totals)[:,None]
    me.uv_layers.new(name='Rehearsal',do_init=False).data.foreach_set('uv',arr.ravel())
    me.update()
def activate(m,node):
    m.node_tree.nodes.active=node
    node.select=True
def texture(m,src,name):
    w,h=src.size
    a=np.empty(w*h*4,dtype=np.float32)
    src.pixels.foreach_get(a)
    a=a.reshape(h,w,4)
    if name.startswith(('stamp','hero_spine')):a=a[::2,::2].copy()
    elif max(w,h)>1100 and name in scale:a=a[::2,::2].copy()
    bg=np.array(m.diffuse_color[:3],np.float32)
    if name in scale:
        # Preserve the master's wood tint, avoiding gray Workbench preview of the bump maps.
        luma=a[:,:,:3].mean(axis=2)
        ratio=np.clip(luma/max(.02,float(luma.mean())),.32,1.8)
        q=.61 if name in ('path','lawn','slate','oak','oak2','walnut','floor','rosewood') else .31
        if name=='lawn':bg*=np.array([1.41,1.65,1.24])
        a[:,:,:3]=bg*((1-q)+q*ratio[:,:,None])
    elif name.startswith(('leaf','lit')):
        fac=np.minimum(a[:,:,0:1]*1.71,1)
        a[:,:,:3]=np.array([.754,.578,.351])*(1-fac)+np.array([.078,.039,.019])*fac
    else:
        fg=(.65,.678,.72) if name in ('foil6','hero_spine6') else (.899,.612,.257)
        factor=a[:,:,0:1].copy()
        if name.startswith('stamp'):factor*=.24
        a[:,:,:3]=bg*(1-factor)+np.array(fg)*factor
    a[:,:,3]=1
    h,w=a.shape[:2]
    im=bpy.data.images.new('study / '+name,width=w,height=h,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(a.ravel())
    im.update()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    activate(m,tex)
def run(s):
    for me in bpy.data.meshes:project(me)
    for m in bpy.data.materials:
        if not m.node_tree:continue
        name=m.name
        imgs=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
        if name.startswith(('leaf','lit','stamp','hero_spine','foil')) and imgs:
            texture(m,imgs[0].image,name)
        elif name in scale:
            for n in imgs:
                if '_Diffuse' in n.image.name:
                    texture(m,n.image,name)
                    break
        elif (name.startswith('art') or name=='rug') and imgs:
            activate(m,imgs[0])
        elif imgs:
            # Texture mode falls back to the diffuse swatch for non-image active nodes.
            for n in list(imgs):m.node_tree.nodes.remove(n)
        if name in ('ivy','pine','winter','olivine','fern','sage','spring'):
            m.diffuse_color=(*(v*1.49 for v in m.diffuse_color[:3]),1)
        if name in ['wick','flame','silk','bulb','linen']:
            m.diffuse_color=(1.0,.751,.315,1)
    d=s.display.shading
    d.color_type='TEXTURE'
    d.show_specular_highlight=False
    d.curvature_ridge_factor=.325;d.curvature_valley_factor=.649
    d.cavity_ridge_factor=.54;d.cavity_valley_factor=1.22
    s.display.matcap_ssao_distance=.62
    s.world.color=(.41,.61,.866)
    s.view_settings.exposure=1.24
