"""blender -b -P 3d/outils/rendu.py -- scene sortie.png largeur hauteur samples"""
import bpy,sys,math,os
from mathutils import Vector,Euler
a=sys.argv[sys.argv.index('--')+1:];sc,out,W,HH,SM=a[0],a[1],int(a[2]),int(a[3]),int(a[4])
STL=os.path.dirname(os.path.abspath(__file__))+'/../stl/'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SM;S.cycles.use_denoising=False;S.cycles.sample_clamp_indirect=2
S.render.resolution_x=W;S.render.resolution_y=HH;S.render.filepath=out;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
def lin(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))+(1,)
def mat(n,h,rough=.45,metal=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
INK=mat('encre','#1B2744',.42);PAP=mat('papier','#F4EFE4',.5);OR=mat('or','#C79A45',.33,.55);SOL=mat('sol',{'proj':'#CFC8BA'}.get(sc,'#E9E2D3'),.8)
def load(n,pos=(0,0,0),rot=(0,0,0),mats=(INK,),cuts=()):
    bpy.ops.import_mesh.stl(filepath=STL+n+'.stl');o=bpy.context.object
    for m in mats:o.data.materials.append(m)
    for p in o.data.polygons:
        z=p.center.z;p.material_index=sum(z>c for c in cuts)
    bpy.ops.object.shade_smooth();o.data.use_auto_smooth=True;o.data.auto_smooth_angle=math.radians(32)
    b=o.modifiers.new('b','BEVEL');b.width=.35 if n[0] in'15' else .18;b.segments=2;b.limit_method='ANGLE';b.angle_limit=math.radians(50)
    o.location=pos;o.rotation_euler=[math.radians(x) for x in rot];return o
def cam(target,az,el,dist,lens):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=99999;o=bpy.data.objects.new('c',c);S.collection.objects.link(o)
    A,E=math.radians(az),math.radians(el);t=Vector(target);o.location=t+Vector((math.sin(A)*math.cos(E),-math.cos(A)*math.cos(E),math.sin(E)))*dist
    o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler();S.camera=o
def area(loc,size,power,target=(0,0,0),col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=power;l.color=col;o=bpy.data.objects.new('l',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def world(v,h='#ffffff'):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin(h);b.inputs[1].default_value=v
def floor():
    bpy.ops.mesh.primitive_plane_add(size=20000);bpy.context.object.data.materials.append(SOL)
def studio(k=1):
    floor();world(.8,'#F1EBDF');area((-260,-200,420),160,k*2.3e6);area((380,-60,260),300,k*7e5,col=(1,.95,.86))
if sc.startswith('mot'):
    studio();d=20*2**.5+5
    load('1-mot-socle',mats=(PAP,));load('1-mot-piston-mandat',(0,d/2+1,34.8),mats=(INK,));load('1-mot-zero',(0,-d/2-.4,4.8),mats=(OR,))
    az={'mot-g':-45,'mot-m':0,'mot-d':45}[sc];cam((0,0,35),az,7,1500,235)
elif sc in('huit','ensemble'):
    if sc=='huit':
        studio();load('2-socle',mats=(INK,PAP,OR),cuts=(6.45,7.65))
        for k in range(8):
            r=90-22.5*(k+.5)
            if k==5: 
                load(f'2-piece-{k+1}',(92,-108,0),(0,0,18),(INK,PAP,INK,PAP,OR),(.55,.65,3.02,4.7));continue
            load(f'2-piece-{k+1}',(0,0,3),(0,0,r),(INK,PAP,INK,PAP,OR),(.55,.65,3.02,4.7))
        cam((12,-2,0),10,50,1000,135)
    else:
        studio()
        for k in range(8):
            # retournée : la pièce k passe à droite -> gauche
            o=load(f'2-piece-{k+1}',(0,0,6),(0,0,0),(INK,PAP,INK,PAP,OR),(.55,.65,3.02,4.7))
            r=-(90-22.5*(k+.5));o.rotation_euler=(Euler((0,0,math.radians(r))).to_matrix()@Euler((0,math.pi,0)).to_matrix()).to_euler()
        cam((0,52,0),0,66,1000,165)
elif sc=='proj':
    world(.012,'#8090c0');SOL2=mat('mur','#E4DFD6',.9)
    bpy.ops.mesh.primitive_plane_add(size=20000);bpy.context.object.data.materials.append(mat('table','#4a3b30',.5))
    bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,1500,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(SOL2)
    # téléphone debout contre le mur opposé : projecteur couché vers le mur
    h=560;o=load('3-projecteur',(0,80,h),(90,180,0),(INK,));o.rotation_euler=(math.radians(90),math.radians(180),0)
    b=bpy.data.materials.new('e');b.use_nodes=True;n=b.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');u=n.new('ShaderNodeOutputMaterial');b.node_tree.links.new(e.outputs[0],u.inputs[0]);e.inputs[1].default_value=float(2.6e5);e.inputs[0].default_value=(1,.97,.9,1)
    bpy.ops.mesh.primitive_circle_add(radius=2,fill_type='NGON',location=(0,.5,h),rotation=(-math.pi/2,0,0));bpy.context.object.data.materials.append(b)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-5,h-40));p=bpy.context.object;p.scale=(74,8,150);p.data.materials.append(mat('tel','#22242a',.3))
    cam((0,1500,900),0,0,3000,44);area((900,-1500,1500),500,1.2e7,(0,0,200),(.6,.7,1))
elif sc=='badge':
    studio(.35)
    load('4-badge-face',(-27,4,0),(0,0,8),(INK,PAP,OR),(1.62,2.45));load('4-badge-dos',(27,-2,0),(0,0,-10),(PAP,))
    import math as m
    bpy.ops.mesh.primitive_cylinder_add(radius=12.5,depth=.3,vertices=96,location=(27,-2,1.2));bpy.context.object.data.materials.append(mat('nfc','#dfe3e8',.3))
    for i in range(6):
        bpy.ops.mesh.primitive_torus_add(major_radius=11.4-i*.75,minor_radius=.16,location=(27,-2,1.38),major_segments=96);bpy.context.object.data.materials.append(mat('cu','#B87333',.3,.9))
    cam((0,2,0),0,58,600,190)
elif sc.startswith('pot'):
    studio();load('5-pot',(0,-31,0),mats=(INK,))
    s=2.62
    for ri,k,n in((2,3,13),(0,2,5),(1,6,9)):
        r=9.5+7*ri;t=math.pi-math.pi*k/(n-1);z=[28,48,68][ri];R=2.45*s+1.55
        bpy.ops.mesh.primitive_cylinder_add(radius=R,depth=5,vertices=96,location=(r*math.cos(t)*s,r*math.sin(t)*s-31,z-1));o=bpy.context.object;o.data.materials.append(OR)
        bpy.ops.mesh.primitive_cylinder_add(radius=2.45*s-1.25,depth=30,vertices=96,location=(r*math.cos(t)*s,r*math.sin(t)*s-31,z));c=bpy.context.object;c.hide_render=True;q=o.modifiers.new('x','BOOLEAN');q.object=c;q.operation='DIFFERENCE'
    if sc=='pot': cam((0,0,28),28,30,1100,190)
    else: cam((0,2,30),0,89.9,1500,250)
if sc.startswith('bloc'):
    studio();load('6-bloc-MZ0',mats=(PAP if 0 else INK,));cam((0,0,29),{'bloc-m':0,'bloc-z':90,'bloc':42}[sc],{'bloc':28}.get(sc,7),700,175)
elif sc=='lanterne':
    world(.02,'#7f93c8');bpy.ops.mesh.primitive_plane_add(size=9000);bpy.context.object.data.materials.append(mat('s','#b9ad98',.8))
    bpy.ops.mesh.primitive_plane_add(size=9000,location=(0,260,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(mat('m','#cfc6b6',.9))
    load('7-lanterne-socle',mats=(INK,));g=mat('pla','#F7F2E8',.6);load('7-lanterne',(0,0,3),mats=(g,))
    l=bpy.data.lights.new('b','POINT');l.energy=3.2e6;l.shadow_soft_size=1.3;l.color=(1,.72,.4);o=bpy.data.objects.new('b',l);S.collection.objects.link(o);o.location=(0,0,38)
    cam((0,0,95),-14,13,1100,62)
elif sc in('cachee','cachee-off'):
    I=bpy.data.images.load(os.path.dirname(os.path.abspath(__file__))+'/cachee.png');w,h=I.size;P=list(I.pixels)[::4]
    load('8-image-cachee',mats=(PAP,));on=sc=='cachee';IM=mat('im','#F4EFE4',.5);vs=[];cs=[]
    for q in range(h):
        for u in range(w):
            a=(u/(w-1)-.5)*1.25;vs.append((120.06*math.sin(a),120-120.06*math.cos(a),q/(h-1)*95));k=math.exp(-1.25*P[q*w+u]*2.6);cs.append((k,k*.85,k*.6,1))
    me=bpy.data.meshes.new('i');me.from_pydata(vs,[],[(q*w+u,q*w+u+1,q*w+w+u+1,q*w+w+u) for q in range(h-1) for u in range(w-1)]);at=me.color_attributes.new('t','FLOAT_COLOR','POINT')
    for i_,c_ in enumerate(cs): at.data[i_].color=c_
    ob=bpy.data.objects.new('i',me);S.collection.objects.link(ob);me.materials.append(IM);ob.hide_render=not on
    n=IM.node_tree;c=n.nodes.new('ShaderNodeVertexColor');c.layer_name='t';b=n.nodes['Principled BSDF']
    n.links.new(c.outputs[0],b.inputs['Emission Color'] if 'Emission Color' in b.inputs else b.inputs['Emission']);b.inputs['Emission Strength'].default_value=2.2 if on else 0
    if on: floor();world(.05,'#8090c0');area((-200,-300,300),200,3e5,col=(.6,.7,1));area((0,90,70),60,2.5e5,(0,300,0),(1,.75,.45))
    else: studio()
    cam((0,0,48),-10,8,900,190)
elif sc in('eventail','eventail-ferme'):
    studio();ST=(180-34)/7
    for k in range(8):
        e=1 if sc=='eventail' else 0
        load('9-eventail-lame-'+'AB'[k%2],(0,0,1.6+k*1.62),(0,0,(-73+k*ST)*e),(INK,))
    load('9-eventail-axe',(0,0,0),mats=(INK,));load('9-eventail-capuchon',(0,0,17.3),(180,0,0),(INK,))
    cam((0,42,0) ,0,58,1000,150)
elif sc=='vase':
    studio();load('10-vase',mats=(INK,))
    import random;random.seed(4)
    cam((0,0,84),0,14,1400,175)
if sc.startswith('siege'):
    studio();load('11-siege',mats=(PAP,))
    if sc=='siege-tel':
        t=math.radians(15);bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0));q=bpy.context.object;q.scale=(72,8,150);bpy.ops.object.transform_apply(scale=True);b=q.modifiers.new('b','BEVEL');b.width=3.5;b.segments=4;q.rotation_euler=(-t,0,0);q.location=(0,-14.5+math.sin(t)*75-1,34+math.cos(t)*75);q.data.materials.append(mat('tel','#15171d',.12))
        cam((0,-20,86),24,14,1100,150)
    else: cam((0,-18,66),{'siege':-26,'siege-dos':152,'siege-face':0}[sc],16,1000,170)
elif sc=='plaque':
    world(.8,'#F1EBDF');bpy.ops.mesh.primitive_plane_add(size=9000,location=(0,0,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(mat('mur','#C9A77C',.9))
    load('12-plaque',(0,-1,0),(90,0,0),(INK,PAP),(4.05,));area((-300,-420,420),120,2.6e6,(0,0,0));cam((0,0,18),14,6,1000,130)
elif sc=='film':
    studio();load('13-film-sculpte',mats=(PAP,));cam((0,0,88),28,20,1100,150)
if sc.startswith('gradins'):
    import json as J
    studio();q=J.load(open(os.path.dirname(os.path.abspath(__file__))+'/../gradins.json'));peint='peint' in sc;b=2.45*3.15+4+34
    load('14-logo-gradins',(0,0,b),(90,0,0),(PAP,INK) if peint else (PAP,),(22.5,) if peint else ())
    if peint:
        CO=['#E4572E','#2E86AB','#F2B632','#3A9D6E','#E27BB1','#6C4AB6','#F28C28']
        for k,(x,y,h,l,rg) in enumerate(q['p']):
            bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=q['r']-1.25,depth=.3,location=(x,-h-.1,y+b),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(mat('c%d'%k,'#D9A93A' if l else CO[(k*3+rg)%7],.6))
    cam((0,-8,58),{'gradins-peint':-24,'gradins':-48,'gradins-face':0}[sc],{'gradins-face':3}.get(sc,14),1100,205)
bpy.ops.render.render(write_still=True)
