"""Outils communs : matières, lumières, ciel, boule, caméra."""
import bpy,sys,math,random,time
import numpy as np
from mathutils import Vector,noise as mn
from math import pi,sin,cos,exp,hypot
NOM,HT,SPP,OUT=sys.argv[sys.argv.index('--')+1:][:4];HT=int(HT);SPP=int(SPP);random.seed(3);rg=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SPP;C.use_adaptive_sampling=True;C.adaptive_threshold=.012;C.use_denoising=False;C.max_bounces=8;C.diffuse_bounces=4;C.glossy_bounces=4;C.transmission_bounces=6;C.volume_bounces=1;C.sample_clamp_indirect=6;C.caustics_reflective=C.caustics_refractive=False
S.render.resolution_y=HT;S.render.resolution_x=round(HT*9/16);S.render.filepath=OUT;S.render.image_settings.file_format='OPEN_EXR_MULTILAYER';S.render.image_settings.color_depth='16';vl=S.view_layers[0];vl.cycles.denoising_store_passes=True;C.filter_width=1.3;EXPO=[0.]
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True
def srgb(h):h=h.lstrip('#');return [((v/12.92) if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2],16)/255 for i in(0,2,4))]+[1]
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():
        if hasattr(n,a):setattr(n,a,b)
    return n
def mat(nom,col,r=.5,m=0,sheen=0,sss=0,em=None,ek=0,bruit=None,bosse=None,trans=0):
    M=bpy.data.materials.new(nom);M.use_nodes=True;nt=M.node_tree;b=nt.nodes['Principled BSDF'];I=b.inputs;I['Base Color'].default_value=srgb(col);I['Roughness'].default_value=r;I['Metallic'].default_value=m
    if sheen:I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.35
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.4,.2,.1);I['Subsurface Scale'].default_value=.3
    if trans:I['Transmission Weight'].default_value=trans
    if em:I['Emission Color'].default_value=srgb(em);I['Emission Strength'].default_value=ek
    co=nt.nodes.new('ShaderNodeTexCoord')
    if bruit:      # (échelle, couleur2, contraste)
        t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bruit[0];t.inputs['Detail'].default_value=8;nt.links.new(co.outputs['Object'],t.inputs['Vector']);cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.5-bruit[2];cr.color_ramp.elements[1].position=.5+bruit[2];cr.color_ramp.elements[0].color=srgb(bruit[1]);cr.color_ramp.elements[1].color=srgb(col);nt.links.new(t.outputs['Fac'],cr.inputs['Fac']);nt.links.new(cr.outputs['Color'],I['Base Color'])
    prev=None
    for e,f,d in(bosse or []):
        t=nt.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=e;t.inputs['Detail'].default_value=10;nt.links.new(co.outputs['Object'],t.inputs['Vector']);bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=f;bu.inputs['Distance'].default_value=d;nt.links.new(t.outputs['Fac'],bu.inputs['Height'])
        if prev:nt.links.new(prev.outputs['Normal'],bu.inputs['Normal'])
        prev=bu
    if prev:nt.links.new(prev.outputs['Normal'],I['Normal'])
    return M
def obj(nom,V,F,m=None,lisse=True):
    me=bpy.data.meshes.new(nom);me.from_pydata(V if isinstance(V,list) else V.tolist(),[],F if isinstance(F,list) else F.tolist());me.update()
    if lisse:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(nom,me);S.collection.objects.link(o)
    if m:me.materials.append(m)
    return o
def grille(nom,xs,ys,Z,m):      # surface z=Z[j,i]
    nx,ny=len(xs),len(ys);X,Y=np.meshgrid(xs,ys);V=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel();return obj(nom,V,np.stack([i,i+1,i+nx+1,i+nx],1),m)
def boite(nom,d,p,m,bz=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rot);o=bpy.context.object;o.scale=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bz:b=o.modifiers.new('b','BEVEL');b.width=bz;b.segments=4;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));b.harden_normals=False
    return o
def boule(r,p,k=9,col='#FFB45A',lum=900):      # la boule du logo : une lumière douce, ivoire et dorée, pas une ampoule
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=p);o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));M=bpy.data.materials.new('boule');M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();E=nt.nodes.new('ShaderNodeEmission');O=nt.nodes.new('ShaderNodeOutputMaterial');L=nt.nodes.new('ShaderNodeLayerWeight');L.inputs['Blend'].default_value=.42;cr=nt.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=srgb('#FFDDA0');e[1].color=srgb('#EE8A2A');nt.links.new(L.outputs['Facing'],cr.inputs['Fac']);nt.links.new(cr.outputs['Color'],E.inputs['Color']);E.inputs['Strength'].default_value=k*.30;nt.links.new(E.outputs['Emission'],O.inputs['Surface']);o.data.materials.append(M);o.visible_shadow=False
    l=bpy.data.lights.new('l','POINT');l.energy=lum;l.color=srgb(col)[:3];l.shadow_soft_size=r*.98;q=bpy.data.objects.new('l',l);q.location=p;S.collection.objects.link(q);q.visible_glossy=False;return o
def cam(p,v,foc=50,fst=None,net=None):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(v)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.lens=foc;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=20000;S.camera=o
    if fst:c.dof.use_dof=True;c.dof.aperture_fstop=fst;c.dof.focus_distance=(Vector(net or v)-Vector(p)).length
def soleil(el,az,k,col,ang=.6):l=bpy.data.lights.new('s','SUN');l.energy=k;l.color=srgb(col)[:3];l.angle=math.radians(ang);o=bpy.data.objects.new('s',l);S.collection.objects.link(o);d=Vector((sin(az)*cos(el),cos(az)*cos(el),sin(el)));o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();return d
def ciel(stops,k=1,halo=None):      # dégradé selon la hauteur + halo autour du soleil
    nt=W.node_tree;nt.nodes.clear();co=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(co.outputs['Generated'],se.inputs[0]);cr=nt.nodes.new('ShaderNodeValToRGB');r=cr.color_ramp;r.interpolation='B_SPLINE'
    while len(r.elements)<len(stops):r.elements.new(.5)
    for e,(p,c) in zip(r.elements,stops):e.position=p;e.color=srgb(c)
    nt.links.new(se.outputs['Z'],cr.inputs['Fac']);out=cr.outputs['Color']
    if halo:
        d,c,kh,pw=halo;v=nt.nodes.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';nt.links.new(co.outputs['Generated'],v.inputs[0]);v.inputs[1].default_value=d;mx=nt.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';mx.inputs[1].default_value=0;nt.links.new(v.outputs['Value'],mx.inputs[0]);pp=nt.nodes.new('ShaderNodeMath');pp.operation='POWER';pp.inputs[1].default_value=pw;nt.links.new(mx.outputs[0],pp.inputs[0]);mm=nt.nodes.new('ShaderNodeMixRGB');mm.blend_type='ADD';mm.inputs['Color2'].default_value=[x*kh for x in srgb(c)[:3]]+[1];nt.links.new(pp.outputs[0],mm.inputs['Fac']);nt.links.new(out,mm.inputs['Color1']);out=mm.outputs['Color']
    b=nt.nodes.new('ShaderNodeBackground');b.inputs['Strength'].default_value=k;nt.links.new(out,b.inputs['Color']);o=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(b.outputs[0],o.inputs['Surface'])
def brume(d,col,an=.4,boite_=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=boite_[1]);o=bpy.context.object;o.scale=boite_[0];M=bpy.data.materials.new('brume');M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();v=nt.nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=d;v.inputs['Color'].default_value=srgb(col);v.inputs['Anisotropy'].default_value=an;x=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(v.outputs[0],x.inputs['Volume']);o.data.materials.append(M)
def bruit2(X,Y,e,g,oc=4):      # bruit lissé, vectorisé
    r=np.random.default_rng(g);out=np.zeros_like(X,dtype='f8');a=1;t=0
    for o in range(oc):
        G=r.random((64,64));u=(X*e*2**o)%64;v=(Y*e*2**o)%64;i=u.astype(int);j=v.astype(int);f=u-i;h=v-j;f=f*f*f*(f*(f*6-15)+10);h=h*h*h*(h*(h*6-15)+10);i1=(i+1)%64;j1=(j+1)%64;out+=a*((G[j,i]*(1-f)+G[j,i1]*f)*(1-h)+(G[j1,i]*(1-f)+G[j1,i1]*f)*h);t+=a;a*=.5
    return out/t

