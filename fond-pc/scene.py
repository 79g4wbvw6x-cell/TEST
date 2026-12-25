"""Fond d'écran PC Mandat Zéro : pièce usinée. blender -b -P scene.py -- largeur hauteur samples sortie.exr [graine]
Toutes les lumières sont calculées en une fois, séparément (light groups) : l'animation n'est ensuite qu'un mélange."""
import bpy,sys,math,json
from math import pi,sin,cos
from mathutils import Vector
W,H,SP=map(int,sys.argv[sys.argv.index('--')+1:][:3]);OUT=sys.argv[sys.argv.index('--')+4];SEED=int((sys.argv[sys.argv.index('--')+5:]or[0])[0])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;C=sc.collection;VL=bpy.context.view_layer
NL=20                                    # positions de la lumière qui glisse
def mat(n,col,ro,metal=1,an=0,bump=None,em=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=metal
    if an:
        b.inputs['Anisotropic'].default_value=an;t=N.new('ShaderNodeTangent');t.direction_type='UV_MAP';t.uv_map='uv';K.new(t.outputs[0],b.inputs['Tangent'])
        u=N.new('ShaderNodeUVMap');u.uv_map='uv';mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.5,150,1);K.new(u.outputs[0],mp.inputs[0])      # fin brossage dans le sens de l'usinage
        n_=N.new('ShaderNodeTexNoise');n_.inputs['Scale'].default_value=1;n_.inputs['Detail'].default_value=3;K.new(mp.outputs[0],n_.inputs['Vector'])
        r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=ro-.05;r.inputs['To Max'].default_value=ro+.07;K.new(n_.outputs[0],r.inputs['Value']);K.new(r.outputs[0],b.inputs['Roughness'])
        bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.05;bu.inputs['Distance'].default_value=.004;K.new(n_.outputs[0],bu.inputs['Height']);K.new(bu.outputs[0],b.inputs['Normal'])
    if em:b.inputs['Emission Color'].default_value=(*em[0],1);b.inputs['Emission Strength'].default_value=em[1]
    return m
ENC=mat('encre',(.060,.076,.128),.27,an=.78);SOL=mat('sol',(.060,.076,.128),.27,an=.78);CER=mat('ivoire',(.86,.81,.72),.25,an=.8);LAI=mat('or',(.93,.58,.19),.22,an=.8);LAC=mat('orc',(.93,.58,.19),.2);PUI=mat('puits',(.035,.045,.08),.38);CHA=mat('chanfrein',(.30,.33,.42),.22);LUE=mat('lueur',(0,0,0),1,em=((1,.62,.22),9))
def mesh(n,V,F,m,uv=None,lisse=True):
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m)
    if uv:
        l=me.uv_layers.new(name='uv')
        for p in me.polygons:
            for li in p.loop_indices:l.data[li].uv=uv[me.loops[li].vertex_index]
    me.polygons.foreach_set('use_smooth',[lisse]*len(me.polygons));o=bpy.data.objects.new(n,me);C.objects.link(o);return o
def profil(P,r=.012,n=6):      # ligne brisée (rayon, hauteur) → arêtes adoucies
    o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        a,b,c=map(Vector,(a,b,c));u=a-b;v=c-b;q=min(r,u.length*.45,v.length*.45);p0=b+u.normalized()*q;p1=b+v.normalized()*q
        o+=[tuple(p0*(1-t)**2+b*2*t*(1-t)+p1*t*t) for t in[i/n for i in range(n+1)]]
    return o+[P[-1]]
# --- le relief : des gradins en arche, comme l'hémicycle
G=[];z=0.;G+=[(.36,0.),(.415,0.)]
def marche(r0,r1,z):G.extend([(r0,z),(r1,z)])
RG=(.62,.98,1.34)
z=.075
for R in RG:marche(R-.165,R+.165,z);marche(R+.169,R+.191,z-.05);z+=.075      # trois gradins, séparés par une saignée nette
r=1.535;z=.24
marche(r,r+.20,z);r+=.20
for i in range(9):marche(r+.012,r+.034,z-.075);marche(r+.038,r+.062,z);r+=.054      # ailettes fines
r+=.012;marche(r,r+.62,z+.06);r+=.62
marche(r+.004,r+.03,z-.03);r+=.034;marche(r,r+.50,z+.14);r+=.5
for i in range(9):marche(r+.012,r+.034,z+.05);marche(r+.038,r+.062,z+.14);r+=.054
r+=.012;marche(r,r+.9,z+.2);r+=.9;marche(r+.004,r+.03,z+.1);marche(r+.034,9,z+.28)
P=[]
for p in G:
    if P and abs(P[-1][0]-p[0])<1e-6:p=(p[0]+.004,p[1])
    P.append(p)
P=profil(P,.010,5)
S=[];nb=260;BAS=-5.
for i in range(nb+1):a=pi*i/nb;S.append((a,0))
def chemin(R):      # jambe gauche, demi-cercle, jambe droite
    o=[(-R,BAS,0),(-R,-.001,-BAS)]+[(-R*cos(a),R*sin(a),-BAS+a) for a,_ in S[1:-1]]+[(R,-.001,-BAS+pi),(R,BAS,-2*BAS+pi)];return o
V=[];UV=[];F=[];M=len(chemin(1))
for R,h in P:
    for x,y,s in chemin(max(R,1e-4)):V.append((x,y,h));UV.append((s,R))
for i in range(len(P)-1):
    for j in range(M-1):a=i*M+j;F.append((a,a+1,a+M+1,a+M))
o=mesh('relief',V,F,ENC,UV);o.data.polygons.foreach_set('use_smooth',[True]*len(F))
mesh('sol',[(-.37,BAS,0),(.37,BAS,0),(.37,.0,0)]+[(.37*cos(pi*i/60),.37*sin(pi*i/60),0) for i in range(1,61)],[tuple(range(63))],SOL,[(BAS,-.37),(BAS,.37),(0,.37)]+[(.37*sin(pi*i/60),.37*cos(pi*i/60)) for i in range(1,61)],False)
def tour(n,P,c,m,k=128):      # pièce tournée
    V=[(c[0]+r*cos(2*pi*j/k),c[1]+r*sin(2*pi*j/k),c[2]+h) for r,h in P for j in range(k)];V=[(c[0]+r*cos(2*pi*j/k),c[1]+r*sin(2*pi*j/k),c[2]+h) for r,h in P for j in range(k+1)];K=k+1;F=[(i*K+j,(i+1)*K+j,(i+1)*K+j+1,i*K+j+1) for i in range(len(P)-1) for j in range(k)];return mesh(n,V,F,m,[(2*j/k,7*r+h) for r,h in P for j in range(k+1)])
# --- les 27 places du logo, trois dorées
rd=.105
for j,(R,n,g) in enumerate(((.62,7,3),(.98,9,7),(1.34,11,1))):
    zt=.075*(j+1)
    for q in range(n):
        a=pi*q/(n-1);c=(-R*cos(a),R*sin(a),zt);or_=q==g
        tour('chanfrein',profil([(rd+.034,.0005),(rd+.030,.010),(rd+.020,.010),(rd+.012,.001),(rd+.011,.0006)],.003,4),c,LAC if or_ else CHA)
        tour('puits',[(rd+.0115,.0012),(rd,.0011)],c,PUI)
        B=profil([(rd,.0),(rd,.030),(rd-.010,.040),(rd-.016,.040),(rd-.020,.0365),(rd*.5,.0372),(.0003,.0375)],.004,5);tour('place',B,c,LAI if or_ else CER)
        if or_:o=tour('lueur',[(rd+.0105,.0022),(rd+.002,.0022)],c,LUE);o.lightgroup='or'
# --- caméra
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);sc.camera=cam
ci=Vector((0,.64,.15));cam.location=Vector((0,-5.4,8.9));cam.rotation_euler=(ci-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=62;cd.dof.use_dof=True;cd.dof.focus_distance=(Vector((0,.6,.2))-cam.location).length;cd.dof.aperture_fstop=1.1 if 0 else 2.2
# --- lumières
def aire(n,loc,vers,sx,sy,e,col,lg):
    l=bpy.data.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=col;o=bpy.data.objects.new(n,l);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector(vers)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.lightgroup=lg;return o
LG=['fixe','or']+[f'g{i:02d}' for i in range(NL)]
for n in LG:bpy.ops.scene.view_layer_add_lightgroup(name=n) if False else VL.lightgroups.add(name=n)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.45,.75,1);w.node_tree.nodes['Background'].inputs[1].default_value=.02;w.lightgroup='fixe'
aire('fond',(0,9,5.5),(0,0,0),14,1.2,230,(.72,.82,1),'fixe')
aire('cote',(-9,1,4),(0,0,0),1.0,7,60,(.60,.72,1),'fixe')
for i in range(NL):      # un arc de bandes lumineuses jointives au-dessus de la pièce
    a=pi*(.06+.88*(i+.5)/NL);R=9.;aire(f'g{i:02d}',(-R*cos(a),2.4,R*sin(a)*.95+.4),(0,.3,0),pi*.88*R/NL*1.02,7.5,90,(1,.93,.84),f'g{i:02d}')
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SP;cy.use_adaptive_sampling=False;cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=4;cy.caustics_reflective=False;cy.sample_clamp_indirect=4;cy.blur_glossy=.6;cy.use_denoising=False;cy.seed=SEED
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=W,H,100
VL.cycles.denoising_store_passes=True;sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.render.image_settings.color_depth='16';sc.render.image_settings.exr_codec='ZIP';sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
