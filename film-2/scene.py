"""Film 2, un seul plan. blender -b -P scene.py -- largeur samples dossier plan1,plan2,..   (plans : essais fixes)"""
import bpy,sys,math,json,os
from math import pi,sin,cos
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];W=int(A[0]);SP=int(A[1]);OUT=A[2];PL=A[3].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;C=sc.collection;VL=bpy.context.view_layer
K=3.4;RB=.30;YP=-19.;SEUIL=3.2      # échelle de l'hémicycle, rayon de la bille, plan de la porte, hauteur du seuil
# ---------- matières
def mat(n,col,ro,metal=1,an=0,em=None,br=150,marbre=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=metal
    if an:
        b.inputs['Anisotropic'].default_value=an;t=N.new('ShaderNodeTangent');t.direction_type='UV_MAP';t.uv_map='uv';L.new(t.outputs[0],b.inputs['Tangent'])
        u=N.new('ShaderNodeUVMap');u.uv_map='uv';mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.5,br,1);L.new(u.outputs[0],mp.inputs[0]);n_=N.new('ShaderNodeTexNoise');n_.inputs['Scale'].default_value=1;n_.inputs['Detail'].default_value=2;L.new(mp.outputs[0],n_.inputs['Vector'])
        r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.3;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=ro-.05;r.inputs['To Max'].default_value=ro+.08;L.new(n_.outputs[0],r.inputs['Value']);L.new(r.outputs[0],b.inputs['Roughness'])
    if marbre:
        g=N.new('ShaderNodeNewGeometry');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.32;no.inputs['Detail'].default_value=9;no.inputs['Distortion'].default_value=.6;L.new(g.outputs['Position'],no.inputs['Vector']);c=N.new('ShaderNodeValToRGB');e=c.color_ramp.elements;e[0].position=.40;e[0].color=(*col,1);e[1].position=.545;e[1].color=(*col,1);v=e.new(.50);v.color=(*[x*.62 for x in col],1);L.new(no.outputs[0],c.inputs[0]);L.new(c.outputs[0],b.inputs['Base Color'])
    if em:b.inputs['Emission Color'].default_value=(*em[0],1);b.inputs['Emission Strength'].default_value=em[1]
    return m
ENC=mat('encre',(.060,.076,.128),.28,an=.75);IVO=mat('ivoire',(.86,.81,.72),.27,an=.7,br=40);LAI=mat('or',(.93,.58,.19),.22);PIE=mat('pierre',(.46,.445,.42),.30,metal=0,marbre=True);BIO=mat('billes',(.92,.88,.80),.34)
BIL=mat('bille',(1,.8,.5),.4,metal=0,em=((1,.52,.17),4.6));LUI=mat('lueur',(0,0,0),1,em=((1,.55,.18),5));POR=mat('dela',(0,0,0),1,em=((1,.60,.27),2.3));ALL=mat('allume',(.9,.85,.75),.4,metal=0,em=((1,.86,.66),1.15));ALO=mat('allume_or',(.9,.6,.2),.4,metal=0,em=((1,.47,.06),1.5))
def sol():
    m=mat('eau',(.012,.015,.026),.06,metal=0);N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry')
    a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=.35;a.inputs['Detail'].default_value=5;L.new(g.outputs['Position'],a.inputs['Vector']);r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.42;r.inputs['From Max'].default_value=.62;r.inputs['To Min'].default_value=.045;r.inputs['To Max'].default_value=.30;L.new(a.outputs[0],r.inputs['Value']);L.new(r.outputs[0],b.inputs['Roughness'])
    c=N.new('ShaderNodeTexNoise');c.inputs['Scale'].default_value=2.2;c.inputs['Detail'].default_value=3;L.new(g.outputs['Position'],c.inputs['Vector']);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.10;u.inputs['Distance'].default_value=.05;L.new(c.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.9;return m
EAU=sol()
# ---------- formes
def mesh(n,V,F,m,uv=None,lisse=True):
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m)
    if uv:
        l=me.uv_layers.new(name='uv')
        for p in me.polygons:
            for li in p.loop_indices:l.data[li].uv=uv[me.loops[li].vertex_index]
    me.polygons.foreach_set('use_smooth',[lisse]*len(me.polygons));o=bpy.data.objects.new(n,me);C.objects.link(o);return o
def profil(P,r=.012,n=5):
    o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        a,b,c=map(Vector,(a,b,c));u=a-b;v=c-b;q=min(r,u.length*.45,v.length*.45);p0=b+u.normalized()*q;p1=b+v.normalized()*q
        o+=[tuple(p0*(1-t)**2+b*2*t*(1-t)+p1*t*t) for t in[i/n for i in range(n+1)]]
    return o+[P[-1]]
def propre(G):
    P=[]
    for p in G:
        if P and abs(P[-1][0]-p[0])<1e-6:p=(p[0]+.004,p[1])
        P.append(p)
    return P
def arche(n,P,bas,m,f,nb=160,ech=1):      # balaie un profil (rayon, relief) le long d'une arche
    V,UV,F=[],[],[]
    def ch(R):return [(-R,bas,0),(-R,-.001,-bas)]+[(-R*cos(pi*i/nb),R*sin(pi*i/nb),-bas+pi*i/nb) for i in range(1,nb)]+[(R,-.001,-bas+pi),(R,bas,-2*bas+pi)]
    M=len(ch(1))
    for R,h in P:
        for x,y,s in ch(max(R,1e-4)):V.append(f(x,y,h));UV.append((s/ech,R/ech))
    for i in range(len(P)-1):
        for j in range(M-1):a=i*M+j;F.append((a,a+1,a+M+1,a+M))
    return mesh(n,V,F,m,UV)
def tour(n,P,c,m,k=72):
    V=[(c[0]+r*cos(2*pi*j/k),c[1]+r*sin(2*pi*j/k),c[2]+h) for r,h in P for j in range(k+1)];q=k+1;F=[(i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1) for i in range(len(P)-1) for j in range(k)];return mesh(n,V,F,m,[(2*j/k,7*r+h) for r,h in P for j in range(k+1)])
def boite(n,c,d,m,b=.02):
    x,y,z=[v/2 for v in d];o=mesh(n,[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,lisse=False);o.location=c
    if b:q=o.modifiers.new('b','BEVEL');q.width=b;q.segments=3
    return o
def boule(c,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r,location=c);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def lum(t,c,e,col,s=.3,vers=None,sy=None):
    l=bpy.data.lights.new('l',t);l.energy=e;l.color=col;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=c
    if t=='AREA':l.shape='RECTANGLE';l.size=s;l.size_y=sy or s
    elif t in('POINT','SPOT'):l.shadow_soft_size=s
    if vers:o.rotation_euler=(Vector(vers)-Vector(c)).to_track_quat('-Z','Y').to_euler()
    return o
# ---------- 1. l'hémicycle, avec son allée centrale (posé à plat, relief = hauteur)
G=[(.36,0.),(.415,0.)]
def mr(r0,r1,z):G.extend([(r0,z),(r1,z)])
z=.075
for R in(.62,.98,1.34):mr(R-.165,R+.165,z);mr(R+.169,R+.191,z-.05);z+=.075
z=.24;r=1.535;mr(r,r+.2,z);r+=.2
for i in range(9):mr(r+.012,r+.034,z-.075);mr(r+.038,r+.062,z);r+=.054
r+=.012;mr(r,r+.62,z+.06);r+=.62;mr(r+.004,r+.03,z-.03);r+=.034;mr(r,r+.5,z+.14);r+=.5
for i in range(9):mr(r+.012,r+.034,z+.05);mr(r+.038,r+.062,z+.14);r+=.054
mr(r+.012,30,z+.3)
YB=YP/K+.15
def salle():
    arche('gradins',[(a*K,b*K) for a,b in profil(propre(G),.010)],YB*K,ENC,lambda x,y,h:(x,y,h),ech=K)
    mesh('allee',[(-.37*K,YB*K,0),(.37*K,YB*K,0)]+[(.37*K*cos(pi*i/60),.37*K*sin(pi*i/60),0) for i in range(61)],[tuple(range(63))],ENC,[(YB,-.37),(YB,.37)]+[(.37*sin(pi*i/60),.37*cos(pi*i/60)) for i in range(61)],False)
rd=.105;PLACES=[];VIDE=(0,3)      # l'unique place libre
PIECE=[(rd,.0),(rd,.030),(rd-.010,.040),(rd-.016,.040),(rd-.020,.0365),(rd*.5,.0372),(.0003,.0375)]
CREUX=[(rd+.012,.002),(rd+.004,.0),(rd,-.012),(rd*.92,-.05),(rd*.7,-.070),(rd*.4,-.080),(.0003,-.083)]
def places(allume,assise):
    for j,(R,n,g) in enumerate(((.62,7,3),(.98,9,7),(1.34,11,1))):
        for q in range(n):
            a=pi*q/(n-1);c=(-R*cos(a)*K,R*sin(a)*K,.075*(j+1)*K);or_=q==g;s=lambda P,f=.004:[(a_*K,b_*K) for a_,b_ in profil(P,f,4)]
            tour('ch',s([(rd+.034,.0005),(rd+.030,.010),(rd+.020,.010),(rd+.012,.001),(rd+.011,.0006)],.003),c,LAI if or_ else IVO)
            if (j,q)==VIDE and not assise:PLACES.append(c);tour('creux',s([(rd+.011,.012),(rd+.003,.012),(rd,.004),(rd*.9,-.0)][:3]+[(rd*.99,.0012),(rd*.93,.0010)]),c,LUI);tour('fond',s([(rd*.93,.0010),(rd*.92,-.0),(.0003,-.0)]),c,mat('vide',(.004,.005,.009),.25));continue
            tour('piece',s(PIECE),c,(ALO if or_ else ALL) if allume else (LAI if or_ else IVO))
# ---------- 2. la porte : la même arche, dressée, haute de 24
def porte(ouv):
    H_=11.5;f=lambda x,y,h:(x,YP-h,H_+y);G.clear()
    G.append((2.55,-1.6));mr(2.6,2.9,-.9);r=2.9
    for i in range(3):mr(r+.02,r+.55,-.55+.42*i);r+=.6
    for i in range(7):mr(r+.05,r+.13,.15);mr(r+.16,r+.27,.62);r+=.24
    mr(r+.03,r+1.3,.95);r+=1.35;mr(r+.02,r+.12,.7);mr(r+.16,46,1.05)
    arche('portail',profil(propre(G),.045,4),-H_,ENC,f,ech=3)
    for s in(-1,1):      # deux battants
        n=60;x=lambda a:2.6*cos(a);V=[(0,0),(2.6,0)]+[(2.6*cos(pi/2*i/n),H_-SEUIL+2.6*sin(pi/2*i/n)) for i in range(n+1)];d=ouv*s
        o=mesh('battant',[(s*a+d,YP+1.35,SEUIL+b) for a,b in V],[tuple(range(len(V)))],ENC,[(b/3,a/3) for a,b in V],False);o.modifiers.new('e','SOLIDIFY').thickness=.3
        for q in range(4):
            r=.55+.5*q
            for a in(r,):boite('rail',(s*a+d,YP+1.02,SEUIL+(H_-SEUIL)*.5),(.07,.12,H_-SEUIL-1.0),ENC,.02)
        boite('fil',(s*.07+d,YP+1.0,SEUIL+4.4),(.07,.16,8.4),LAI,.02)
    p=mesh('dela',[(-2.7,YP+2.3,SEUIL),(2.7,YP+2.3,SEUIL),(2.7,YP+2.3,H_+2.7),(-2.7,YP+2.3,H_+2.7)],[(0,1,2,3)],POR)
    boite('seuil',(0,YP-.35,SEUIL/2-.02),(5.8,4.2,SEUIL),PIE,.05)
def ascenseur(h):
    x=-3.95;y=YP-2.6
    for dx,dy in((-.62,-.0),(.62,.0)):tour('colonne',[(.075,0),(.075,17)],(x+dx,y+.35,0),LAI,32)
    tour('plateau',profil([(.0003,-.16),(.80,-.16),(.86,-.10),(.86,.0),(.80,.05),(.0003,.05)],.02,3),(x,y,h),LAI);tour('halo',[(.70,-.17),(.0003,-.171)],(x,y,h),LUI)
    for i,(a,b) in enumerate(((-.36,.12),(.36,.14),(0,-.36))):boule((x+a,y+b,h+.05+RB),RB,BIO)
    lum('POINT',(x,y,h-.5),60,(1,.7,.35),.3);lum('SPOT',(x+1.5,y-5,h+3),900,(.9,.93,1),.5,(x,y,h+.3))
NM=8
def marche_pos(i):return (0,YP-2.6-1.15*(NM-1-i),(i+1)*SEUIL/(NM+0.))
def marches(n):      # n marches sorties de l'eau
    for i in range(NM):
        k=max(0,min(1,n-i));x,y,z=marche_pos(i)
        if k<=0:continue
        z=z*k-.02;e=.34;boite('marche',(x,y,z-e/2),(3.6-.0*i,1.15,e),PIE,.03);boite('liseré',(x,y-.50,z-e-.012),(3.4,.03,.03),LUI,0);lum('AREA',(x,y-.2,z-e-.03),7*k,(1,.66,.3),3.3,(x,y-.2,-5),.6)
def monde(b):
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;q=w.node_tree.nodes['Background'];q.inputs[0].default_value=(.30,.42,.80,1);q.inputs[1].default_value=b
def cam(o,v,l,f=5.6,mise=None):
    cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);C.objects.link(c);sc.camera=c;c.location=o;c.rotation_euler=(Vector(v)-Vector(o)).to_track_quat('-Z','Y').to_euler();cd.lens=l;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_end=500;cd.dof.use_dof=True;cd.dof.aperture_fstop=f;cd.dof.focus_distance=(Vector(mise or v)-Vector(o)).length;return c
def bille(p,e=90):boule(p,RB,BIL);lum('POINT',p,e,(1,.74,.40),RB*1.02).visible_glossy=False
def eau():
    mesh('eau',[(-300,-300,0),(300,-300,0),(300,YP+1,0),(-300,YP+1,0)],[(0,1,2,3)],EAU,lisse=False)
BR=(60,9)
def plan(p):
    global BR
    if p in 'ABC':
        eau();lum('AREA',(-9,YP-30,44) if p=='A' else (-5,YP-9,33),8500 if p=='A' else 6500,(.50,.66,1),44 if p=='A' else 16,(0,YP,9),24 if p=='A' else 7);lum('AREA',(20,YP-5,16),1100,(.60,.72,1),3,(0,YP,8),16)
    if p=='A':monde(.03);porte(.05);b=(0,YP-13.5,RB);bille(b,170);cam((0,YP-27.5,1.0),(0,YP,8.9),27,8,b)
    if p=='B':monde(.03);porte(.10);ascenseur(5.2);b=(.7,YP-6.6,RB);bille(b,120);cam((1.6,YP-17.,.95),(-1.0,YP,5.9),29,8,(-1,YP-3,3))
    if p=='C':monde(.03);porte(.55);marches(NM);x,y,z=marche_pos(4);b=(0,y,z+RB+.35);bille(b,120);lum('AREA',(0,YP+2,8),900,(1,.72,.40),4,(0,YP-12,0),8);cam((2.9,YP-16.5,2.4),(-.1,YP,5.9),28,8,b)
    if p in 'DE':
        monde(.02);salle();places(p=='E',p=='E');BR=(90,6)
        for i in range(5):lum('AREA',(-9+4.5*i,7,16),230 if p=='D' else 330,(.62,.74,1),2.2,(0,2,0),9)
    if p=='D':c=PLACES[0];b=(0,-1.6,RB);bille(b,110);lum('AREA',(0,YP,7),700,(1,.70,.38),3,(0,2,0),9);[lum('AREA',(8*q,-2,6),260,(.8,.88,1),1.2,(0,3,0),7) for q in(-1,1)];cam((0,-9.5,7.2),(0,2.1,.2),36,4,(0,1.5,.4))
    if p=='E':cam((0,-2.6,25),(0,.55,0),46,11)
    sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SP;cy.use_adaptive_sampling=False;cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=4;cy.caustics_reflective=False;cy.sample_clamp_indirect=4;cy.blur_glossy=.5;cy.use_denoising=False
    sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=W,W*16//9,100
    VL.cycles.denoising_store_passes=True;VL.use_pass_z=True;sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.render.image_settings.color_depth='16';sc.render.image_settings.exr_codec='ZIP'
    os.makedirs(OUT,exist_ok=True);sc.render.filepath=f'{OUT}/{p}.exr';bpy.ops.render.render(write_still=True);c=sc.camera;json.dump({'z':c.location.z,'R':[list(r) for r in c.matrix_world.to_3x3()],'f':c.data.lens/36,'br':BR},open(f'{OUT}/{p}.json','w'))
def vide():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
if __name__=='__main__':plan(PL[0])
