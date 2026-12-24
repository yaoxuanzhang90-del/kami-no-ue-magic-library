"""Physical surface library. Box projection uses real metres. Typeset objects have explicit print UVs."""
from geo import *
DIR=ROOT/'assets/textures/Yugyouji'
def rgb(h):
    if not isinstance(h,str):return tuple(h)
    def s(v):return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
    return tuple(s(int(h[i:i+2],16)/255) for i in (0,2,4))
def rgba(h):return (*rgb(h),1)
def link(t,a,b):t.links.new(a,b)
def node(t,typ,pos):
    n=t.nodes.new('ShaderNode'+typ)
    n.location=pos
    return n
def image(name,bw=False):
    i=bpy.data.images.load(str(DIR/name),check_existing=True)
    if bw:i.colorspace_settings.name='Non-Color'
    return i
def tex(t,name,position,socket,bw=False,uv=False):
    n=node(t,'TexImage',position)
    n.image=image(name,bw)
    if not uv:
        n.projection='BOX';n.projection_blend=.08
    link(t,socket,n.inputs[0]);return n.outputs[0]
def mul(t,s,f,x=-360,y=300):
    m=node(t,'MixRGB',(x,y))
    m.blend_type='MULTIPLY';m.inputs[0].default_value=1
    link(t,s,m.inputs[1])
    if isinstance(f,(list,tuple)):m.inputs[2].default_value=(*f,1)
    else:link(t,f,m.inputs[2])
    return m.outputs[0]
def mathN(t,op,one,two,x=-280,y=-300):
    m=node(t,'Math',(x,y));m.operation=op
    for i,v in enumerate([one,two]):
        if type(v) in (int,float):m.inputs[i].default_value=v
        else:link(t,v,m.inputs[i])
    return m.outputs[0]
def ramp(t,s,a,b,pos=(-150,180),left=.23,right=.79):
    n=node(t,'ValToRGB',pos)
    for el,p,color in zip(n.color_ramp.elements,(left,right),(a,b)):
        el.position=p;el.color=rgba(color)
    link(t,s,n.inputs[0]);return n.outputs[0]
def bump(t,bs,h,d,st=.42):
    n=node(t,'Bump',(-25,-320));n.inputs['Strength'].default_value=st;n.inputs['Distance'].default_value=d
    link(t,h,n.inputs['Height']);link(t,n.outputs[0],bs.inputs['Normal'])
def base(name,c,rough=.41,metal=0,coat=0,sheen=0,emit=0,display=None):
    m=bpy.data.materials.new(name)
    if not m.node_tree:m.use_nodes=True
    MATS[name]=m
    m.diffuse_color=rgba(display or c)
    m.roughness=rough;m.metallic=metal
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    bs.location=(280,180)
    t.nodes.get('Material Output').location=(660,190)
    for i,v in {'Base Color':rgba(c),'Metallic':metal,'Roughness':rough,'Coat Weight':coat,'Coat Roughness':.25,
      'Sheen Weight':sheen,'Sheen Roughness':.46,'Sheen Tint':(.37,.32,.29,1),'Emission Strength':emit,
      'Emission Color':rgba(c)}.items():bs.inputs[i].default_value=v
    return t,bs
def coord(t,scale=1,typ='Object',rot=0):
    o=node(t,'TexCoord',(-1540,120)).outputs[typ]
    if scale==1 and not rot:return o
    n=node(t,'Mapping',(-1280,120))
    n.inputs['Scale'].default_value=(scale,)*3 if type(scale) in (float,int) else scale
    n.inputs['Rotation'].default_value[2]=rot
    link(t,o,n.inputs['Vector'])
    return n.outputs[0]
def noise(t,s,k=4,detail=4):
    n=node(t,'TexNoise',(-960,80))
    n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.62
    link(t,s,n.inputs[0])
    return n.outputs['Fac']
def real(name,c,asset,scale,rough,bump_d,f=(1,1,1),coat=0,sheen=0,gray=False,rot=0,metal=0):
    t,b=base(name,c,rough,metal,coat,sheen)
    s=coord(t,scale,'Object',rot)
    col=tex(t,asset+'_Diffuse.jpg',(-970,580),s)
    if gray:
        col=ramp(t,col,[x*.4 for x in rgb(c)],[x*1.4 for x in rgb(c)],(-420,480),.01,.23)
    else:col=mul(t,col,f)
    link(t,col,b.inputs[0])
    h=tex(t,asset+'_Displacement.jpg',(-950,0),s,True)
    bump(t,b,h,bump_d)
    if (DIR/(asset+'_Rough.jpg')).exists():height=tex(t,asset+'_Rough.jpg',(-960,-420),s,True)
    else:height=h
    link(t,mathN(t,'ADD',rough-.12,mathN(t,'MULTIPLY',height,.24,-510,-120),-260,-100),b.inputs['Roughness'])
    return t,b
def irregular(key,c,rough=.47,metal=0,scale=22,dist=.00098,delta=.33,**kw):
    t,b=base(key,c,rough,metal,**kw)
    fac=noise(t,coord(t),scale)
    link(t,ramp(t,fac,[x*(1-delta) for x in rgb(c)],[x*(1+delta) for x in rgb(c)]),b.inputs[0])
    link(t,mathN(t,'ADD',rough-.15,mathN(t,'MULTIPLY',fac,.3,-520,-300),-240,-150),b.inputs['Roughness'])
    if dist:bump(t,b,fac,dist)
    return t,b
def glass(key,col,strength=0,trans=.7,rough=.08,window=False):
    t,b=base(key,col,rough,0,emit=strength,display=col)
    b.inputs['Transmission Weight'].default_value=trans
    b.inputs['IOR'].default_value=1.52
    n=noise(t,coord(t),25,3);bump(t,b,n,.001,.18)
    if window:
        # Thin sheets. Let filtered sun traverse a real aperture without relying on caustic paths.
        out=t.nodes.get('Material Output')
        transNode=node(t,'BsdfTransparent',(350,-390));transNode.inputs[0].default_value=rgba(col)
        mix=node(t,'MixShader',(710,100));mix.inputs[0].default_value=.76 if strength==0 else .58
        link(t,b.outputs[0],mix.inputs[1]);link(t,transNode.outputs[0],mix.inputs[2])
        link(t,mix.outputs[0],out.inputs[0]);out.location=(960,90)
def custom(key,c,filename,dx=.001,rough=.54,sheen=0,mult=None):
    t,b=base(key,c,rough=rough,sheen=sheen)
    col=tex(t,filename,(-970,300),coord(t,1,'UV'),False,True)
    if mult:col=mul(t,col,mult)
    link(t,col,b.inputs[0])
    if dx:bump(t,b,col,dx)
    return t,b
def foil(key,c,filename,edge=.28,uvscale=1):
    t,b=base(key,c,.51,.065,coat=.095)
    s=coord(t,1,'UV')
    stamped=tex(t,filename,(-980,350),s,True,True)
    leather=noise(t,s,93 if 'stamp' not in key else 237,3)
    col=ramp(t,leather,[v*.56 for v in rgb(c)],[v*1.38 for v in rgb(c)],(-605,-50))
    if 'stamp' in key:
        # Dark oxblood title cartouche on the upper third of each spine.
        v=node(t,'SeparateXYZ',(-900,-390));link(t,s,v.inputs[0])
        mask=mathN(t,'MULTIPLY',mathN(t,'GREATER_THAN',v.outputs[1],.637,-687,-510),
              mathN(t,'LESS_THAN',v.outputs[1],.785,-675,-710),-452,-520)
        paste=node(t,'MixRGB',(-348,146));paste.inputs[2].default_value=rgba('421412')
        link(t,col,paste.inputs[1]);link(t,mask,paste.inputs[0]);col=paste.outputs[0]
    n=node(t,'MixRGB',(-80,260))
    tint=['c6a55f','d29b7a','dac58e','c59f62','ceae67','e2bf8a','b3b6bc'][int(key[-1])] if key.startswith(('foil','hero_spine')) else 'c9a45f'
    n.inputs[2].default_value=rgba(tint)
    link(t,stamped,n.inputs[0]);link(t,col,n.inputs[1]);link(t,n.outputs[0],b.inputs[0])
    link(t,stamped,b.inputs['Metallic'])
    if key.startswith('foil'):
        b.inputs['Roughness'].default_value=[.569,.401,.439,.526,.623,.586,.478][int(key[-1])]
        b.inputs['Specular IOR Level'].default_value=.31
        if key in ('foil0','foil4','foil5'):b.inputs['Sheen Weight'].default_value=.206
        if key=='foil6':
            # Black pearl. Blender 5.3 exposes thin-film thickness in nanometres.
            # A faint, uneven film over the waxed cover, with bare silver leaf.
            thickness=b.inputs.get('Thin Film Thickness')
            if thickness is not None:
                film=mathN(t,'ADD',mathN(t,'MULTIPLY',leather,42,-260,-690),101,-40,-690)
                plain=mathN(t,'SUBTRACT',1,stamped,-256,-800)
                link(t,mathN(t,'MULTIPLY',film,plain,149,-706),thickness)
                b.inputs['Thin Film IOR'].default_value=1.365
    bump(t,b,mathN(t,'SUBTRACT',mathN(t,'MULTIPLY',leather,.32,-540,-370),stamped,-275,-310),.00045)
def paper(key,fn,glow):
    t,b=base(key,'e4c994',.73)
    b.inputs['Subsurface Weight'].default_value=.052
    b.inputs['Subsurface Scale'].default_value=.002
    uv=coord(t,1,'UV')
    ink=tex(t,fn,(-1000,520),uv,True,True)
    n=noise(t,uv,12,7)
    stock=ramp(t,n,'a98250','fbeac0',(-670,80),.18,.74)
    lines=node(t,'MixRGB',(-105,410))
    lines.inputs[2].default_value=rgba('311809')
    link(t,mathN(t,'MINIMUM',1,mathN(t,'MULTIPLY',ink,2.15,-613,580),-357,557),lines.inputs[0]);link(t,stock,lines.inputs[1]);link(t,lines.outputs[0],b.inputs[0])
    bump(t,b,n,.00062,.34)
    if glow:
        split=node(t,'SeparateXYZ',(-1250,-380));link(t,uv,split.inputs[0])
        loc=node(t,'Value',(-1220,-660));loc.label='Ink • moving glint'
        for f in range(-60,2180,90):
            loc.outputs[0].default_value=1.12 if ((f+60)//90)%2 else -.12
            loc.outputs[0].keyframe_insert(data_path='default_value',frame=f)
        delta=mathN(t,'SUBTRACT',split.outputs[0],loc.outputs[0],-1000,-490)
        edge=mathN(t,'ABSOLUTE',delta,0,-780,-490)
        fac=mathN(t,'MULTIPLY',edge,-7.3,-540,-510)
        fac=mathN(t,'MAXIMUM',mathN(t,'ADD',fac,1.22,-310,-530),.035,-95,-530)
        b.inputs['Emission Color'].default_value=rgba('ffe197')
        link(t,mathN(t,'MULTIPLY',fac,ink,100,-350),b.inputs['Emission Strength'])
    out=t.nodes.get('Material Output')
    n=node(t,'BsdfTranslucent',(270,-660));n.inputs[0].default_value=rgba('ebcea8')
    mix=node(t,'MixShader',(670,140));mix.inputs[0].default_value=.129
    link(t,b.outputs[0],mix.inputs[1]);link(t,n.outputs[0],mix.inputs[2]);link(t,mix.outputs[0],out.inputs[0])
    out.location=(895,115)
BOOKCOL=['512b1b','412f22','633828','7d4c26','553022','43271e','834238','393324','302a23','522928',
         '4c3a29','2d3a36','443241','242e3c','927047','48352e','4a1c1b','8e592f','8d6c41','252422']
GEM=['1e6b5c','7b1e2b','1b365d','4a2c5a','4f8c94','b87d87','181a1f']
def palette():
    real('oak','553220','wood_table_001',.83,.426,.002,(.721,.898,1.137),.16)
    real('oak2','764129','dark_wood',.73,.458,.002,(.656,.757,.927),.139)
    real('dark','361e15','wood_table_001',1.18,.49,.002,(.35,.476,.612),.084)
    real('walnut','64432f','wood_table_001',.56,.37,.0022,(1.095,1.248,1.482),.201)
    real('floor','785139','plank_flooring_04',.272,.353,.008,(1.46,1.658,1.944),.17,rot=pi/2)
    real('stone','bba988','sandstone_blocks_05',.39,.75,.033,(1,.98,.96))
    real('vault','555967','large_sandstone_blocks',.355,.76,.026,(.69,.76,.93))
    real('slate','454d55','roof_slates_02',.29,.6,.028,(.27,.35,.48))
    real('plaster','cdc2a3','grey_plaster',.61,.68,.004,(1.53,1.36,1.12))
    real('trim','d3bc91','grey_plaster',.95,.6,.002,(1.79,1.56,1.23))
    for j,c in enumerate(['bba98f','c2b39b','bfae94','a5947e','bca584','b1a28c','bca78b']):
        t,b=irregular('ashlar'+str(j),c,.78,0,4.53,.009,.63)
        h=tex(t,'grey_plaster_Displacement.jpg',(-994,511),coord(t,.453),True)
        n=node(t,'Bump',(-5,-719));n.inputs['Distance'].default_value=.014;n.inputs['Strength'].default_value=.78
        link(t,h,n.inputs['Height'])
        link(t,b.inputs['Normal'].links[0].from_socket,n.inputs['Normal'])
        link(t,n.outputs[0],b.inputs['Normal'])
    irregular('paint','b8b1a3',.61,0,19,.0014,.187)
    irregular('celadon','524941',.58,.02,42,.0023,.543)
    irregular('mortar','988971',.81,0,103,.00364,.191)
    irregular('verdigris','485749',.57,.59,9,.00397,.68)
    irregular('ocean','1a4859',.128,.32,1.44,.066,.23)
    real('path','90806a','stone_pathway',.47,.63,.031,(1.09,1.08,1.13))
    real('lawn','465225','leafy_grass',.36,.78,.011,(.51,.77,.34))
    real('bark','554733','pine_bark',.61,.75,.013,(.56,.56,.48))
    real('hide','ae6538','brown_leather',2,.44,.0019,(1.84,2.2,2.18),.13)
    for key,col in [('green','273220'),('moss','374327'),('crimson','751422'),('wine','641725'),('indigo','203440')]:
        t,b=real(key,col,'velour_velvet',2.15,.72,.0014,sheen=.49,gray=True)
        b.inputs['Specular IOR Level'].default_value=.086
        b.inputs['Sheen Tint'].default_value=rgba('aeb18c' if key=='green' else 'a0745f')
        b.inputs['Sheen Roughness'].default_value=.55
        f=noise(t,coord(t),362,4)
        velvet=ramp(t,f,[v*.08 for v in rgb(col)],[v*2.14 for v in rgb(col)],(-585,230),.31,.687)
        link(t,velvet,b.inputs[0])
        b2=node(t,'Bump',(0,-635));b2.inputs['Distance'].default_value=.00032;b2.inputs['Strength'].default_value=.78
        link(t,f,b2.inputs['Height'])
        link(t,b.inputs['Normal'].links[0].from_socket,b2.inputs['Normal'])
        link(t,b2.outputs[0],b.inputs['Normal'])
    real('runner','791729','quatrefoil_jacquard_fabric',1.25,.76,.0022,(.81,1.3,1.3),sheen=.38)
    real('rosewood','5d2318','dark_wood',.563,.242,.00135,(.835,.426,.435),.406)
    irregular('cambric','f0dbc4',.79,0,363,.00049,.153,sheen=.29)
    irregular('wax','ebd3a4',.483,0,26,.00042,.08)
    irregular('hessian','b0a088',.64,0,68,.001,.34,sheen=.42)
    base('silk','ffc380',.528,emit=1.606)
    for i,c in enumerate(['d6c789','906235','375f58','65978e','db843a','893f24']):glass('tiff'+str(i),c,1.13,.357,.29,True)
    irregular('marble','c9b48f',.32,0,3,.001,.26,coat=.21)
    irregular('blackmarble','403731',.25,0,5,.0006,.48,coat=.32)
    irregular('pearl','f2e3c8',.2,0,78,.00015,.09,coat=.43)
    irregular('brass','b38946',.34,.93,31,.0015,.38)
    irregular('gold','d7ae62',.29,.87,71,.0005,.28)
    irregular('bronze','694127',.39,.87,12,.0015,.55)
    irregular('iron','272725',.44,.84,37,.00087)
    irregular('silver','c7c5ba',.24,.96,90,.00041)
    irregular('paper','d7b782',.69,0,83,.00051,.22)
    irregular('deckle','c4a777',.65,0,93,.00054,.25)
    irregular('leather','5e1717',.42,0,275,.00051,.45,coat=.22)
    irregular('ink','120c12',.15,0,77,.00013,coat=.42)
    irregular('tea','7b3613',.13,.15,2,.00001,.08,coat=.49)
    irregular('feather','fff5e2',.49,0,135,.00015,.08,sheen=.65)
    for key,col,strength in [('flame','ffbd6e',22),('wick','ffcd84',84),('linen','ffe0aa',5.25),
                              ('dustGold','ffd08b',1.85),('dust','d3b795',.095)]:
        base(key,col,.35,emit=strength)
    glass('clear','dae8f8',window=True)
    glass('skylight','ecf3ff',window=True)
    glass('bottle','e5edf4',rough=.057,trans=.98)
    glass('bulb','ffcf85',2.15,.79,.14,True)
    for j,col in enumerate(['ffdf9c','f1a943','ffe6b4','ce5f26','a42c18','5b92bf','f1d19d','fff7dd','636a89']):
        glass('pane'+str(j),col,3.47 if j not in (4,5,8) else 1.447,.63,.136,True)
    custom('rug','b89565','savonnerie.png',.0021,.8,.41,(.78,.8,.86))
    for j,c in enumerate(BOOKCOL):
        irregular('hide'+str(j),c,.47,0,103,.00086,.37)
        foil('stamp'+str(j),c,'dies.png')
    for j,c in enumerate(GEM):
        irregular('gem'+str(j),c,.41,0,160,.0011,.36,coat=.19)
        foil('foil'+str(j),c,f'foil{j}.png')
        foil('hero_spine'+str(j),c,'dies.png')
    for i in range(4):
        paper('leaf'+str(i),f'press{i}.png',False)
        paper('lit'+str(i),f'press{i}.png',True)
    for i in [436534,437853,435882,436535]:
        custom('art'+str(i),'5d5435',f'art{i}.jpg',.0008,.52)
    for key,col in [('sage','73805c'),('earth','5d4930'),('olivine','3b5731'),('ivy','324425'),('fern','648445'),
                    ('spring','87a231'),('leaflight','728533'),('rose','e5cae2'),('hydrangea','7766bc'),('azure','a1aade'),
                    ('pollen','e3cea9'),('pine','2a4027'),('winter','1e311c')]:
        t,b=base(key,col,.58)
        b.inputs['Subsurface Weight'].default_value=.08
        b.inputs['Subsurface Scale'].default_value=.002
        if key in ('olivine','fern','pine','winter','ivy','spring','sage'):
            out=t.nodes.get('Material Output')
            leaflight=node(t,'BsdfTranslucent',(310,-336));leaflight.inputs[0].default_value=rgba(col)
            mix=node(t,'MixShader',(591,43));mix.inputs[0].default_value=.365
            link(t,b.outputs[0],mix.inputs[1]);link(t,leaflight.outputs[0],mix.inputs[2]);link(t,mix.outputs[0],out.inputs[0])
            b.inputs['Emission Color'].default_value=rgba('658045')
            b.inputs['Emission Strength'].default_value=.0874
            out.location=(882,121)
    for key,density in [('air',.0046),('vaultAir',.0128),('alcoveAir',.006),('islandAir',.0039)]:
        m=bpy.data.materials.new(key)
        if not m.node_tree:m.use_nodes=True
        t=m.node_tree;t.nodes.remove(t.nodes.get('Principled BSDF'))
        v=node(t,'VolumeScatter',(-220,0));v.inputs['Density'].default_value=density;v.inputs['Anisotropy'].default_value=.65
        v.inputs['Color'].default_value=(1,.945,.86,1);link(t,v.outputs[0],t.nodes.get('Material Output').inputs['Volume'])
        MATS[key]=m

def uvmesh(name,col,verts,faces,uv,mat,transform=I,parent=None,smooth=False):
    g=Geo();g.add(verts,faces,mat,smooth)
    o=g.finish(name,col,transform,parent)
    uvLayer=o.data.uv_layers.new(name='Paper coordinate')
    uvLayer.data.foreach_set('uv',[a for f in faces for vi in f for a in uv[vi]])
    return o
def proofrect(name,col,m,w,h,mat,vertical=False,parent=None):
    def p(x,y):return (x,0,y) if vertical else (x,y,0)
    verts=[p(-w/2,-h/2),p(w/2,-h/2),p(w/2,h/2),p(-w/2,h/2)]
    return uvmesh(name,col,verts,[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],mat,m,parent)
