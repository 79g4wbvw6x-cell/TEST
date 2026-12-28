"""Modèles et matières réalistes (Blender 5.3). Matières, ciels et objets scannés : Poly Haven, CC0."""
import bpy,math,os,numpy as np
from math import sin,cos,pi,hypot
from mathutils import Vector
PH=os.environ.get('PH') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'ph')
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;rg=np.random.default_rng(11)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True
def hexa(h,a=1):c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(a,)
def lie(o,col=None):S.collection.objects.link(o);return o
def lisse(me,ang=40):
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(ang)) if hasattr(me,'set_sharp_from_angle') else None
def mail(nom,V,F,m=None,uv=None,ang=40):
    me=bpy.data.meshes.new(nom);me.from_pydata(np.asarray(V).tolist(),[],np.asarray(F).tolist() if not isinstance(F,list) else F);lisse(me,ang)
    if uv is not None:
        l=me.uv_layers.new();vi=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',vi);l.data.foreach_set('uv',np.asarray(uv,'f4')[vi].ravel())
    o=bpy.data.objects.new(nom,me);lie(o)
    if m:me.materials.append(m)
    return o
def tissu(P,nom,m,uv=None,boucle=False,ang=40):      # P : grille (i,j,3)
    a,b=P.shape[:2];i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij');k=(i*b+j).ravel();return mail(nom,P.reshape(-1,3),np.stack([k,k+b,k+b+1,k+1],1),m,None if uv is None else np.asarray(uv).reshape(-1,2),ang)
def tour(pr,nom,m,n=64,a0=0,a1=2*pi,mod=None,ang=35):      # profil (r,z) tourné
    pr=np.array(pr,'f8');A=np.linspace(a0,a1,n+1);R=pr[:,0][:,None]*np.ones(n+1);Z=pr[:,1][:,None]*np.ones(n+1)
    if mod is not None:R=mod(R,Z,A[None]*np.ones_like(R))
    P=np.stack([R*np.cos(A),R*np.sin(A),Z],-1);L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]);rm=max(pr[:,0].max(),.01)
    return tissu(P.transpose(1,0,2),nom,m,np.stack([np.repeat(A[:,None]*rm,len(pr),1),np.repeat(L[None],n+1,0)],-1),ang=ang)
def arc(pr,nom,m,n=160,a0=0.,a1=pi,ang=35):return tour(pr,nom,m,n,a0,a1,None,ang)
def moulure(x0,z0,x1,z1,n=10,t='doucine'):      # morceau de profil mouluré
    u=np.linspace(0,1,n)
    if t=='tore':a=u*pi;return [(x0+(x1-x0)*q+abs(z1-z0)*.5*sin(w),z0+(z1-z0)*(.5-.5*cos(w))) for q,w in zip(u,a)]
    if t=='doucine':return [(x0+(x1-x0)*(q-sin(2*pi*q)/(2*pi)*.85),z0+(z1-z0)*q) for q in u]
    if t=='cavet':return [(x0+(x1-x0)*(1-cos(q*pi/2)),z0+(z1-z0)*sin(q*pi/2)) for q in u]
    return [(x0,z0),(x1,z1)]
def boite(d,p,m,b=.01,r=0,nom='b'):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=(0,0,r));o=bpy.context.object;o.scale=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.name=nom
    if b:q=o.modifiers.new('b','BEVEL');q.width=b;q.segments=3
    lisse(o.data);o.data.materials.append(m);return o
# ---------- matières
def img(p,nc=False):
    i=bpy.data.images.load(p,check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def matiere(tex,ech=1.,uv=False,teinte=None,rug=(.0,1.),bosse=.02,sat=1,val=1,metal=0,coat=0,sale=.0,sheen=0,spec=.5):
    M=bpy.data.materials.new(tex);M.use_nodes=True;nt=M.node_tree;N=nt.nodes;L=nt.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/ech,)*3;L.new(tc.outputs['UV' if uv else 'Object'],mp.inputs[0]);D=f'{PH}/tex/{tex}/'
    def im(k,nc):
        t=N.new('ShaderNodeTexImage');t.image=img(D+k+'.jpg',nc);L.new(mp.outputs[0],t.inputs[0])
        if not uv:t.projection='BOX';t.projection_blend=.25
        return t
    d=im('d',False);h=N.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;L.new(d.outputs[0],h.inputs['Color']);out=h.outputs[0]
    if teinte:x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(out,x.inputs[6]);x.inputs[7].default_value=hexa(teinte);out=x.outputs[2]
    if sale:      # crasse dans les creux
        ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=.18;cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.35;cr.color_ramp.elements[0].color=(1-sale,)*3+(1,);cr.color_ramp.elements[1].position=.85;L.new(ao.outputs['AO'],cr.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(out,x.inputs[6]);L.new(cr.outputs[0],x.inputs[7]);out=x.outputs[2]
    L.new(out,b.inputs['Base Color']);r=im('r',True);m=N.new('ShaderNodeMapRange');m.inputs['To Min'].default_value,m.inputs['To Max'].default_value=rug;L.new(r.outputs[0],m.inputs[0]);L.new(m.outputs[0],b.inputs['Roughness'])
    if bosse:t=im('h' if os.path.exists(D+'h.jpg') else 'r',True);u=N.new('ShaderNodeBump');u.inputs['Distance'].default_value=bosse;u.inputs['Strength'].default_value=.8;L.new(t.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.12;b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Specular IOR Level'].default_value=spec;return M
def laiton(rug=.24,col='#C9973F'):      # bronze doré, un peu usé
    M=bpy.data.materials.new('laiton');M.use_nodes=True;nt=M.node_tree;N=nt.nodes;L=nt.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');b.inputs['Metallic'].default_value=1;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=8;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Object'],n.inputs[0]);m=N.new('ShaderNodeMapRange');m.inputs[1].default_value=.3;m.inputs[2].default_value=.7;m.inputs[3].default_value=rug*.7;m.inputs[4].default_value=rug*1.9;L.new(n.outputs[0],m.inputs[0]);L.new(m.outputs[0],b.inputs['Roughness'])
    ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=.06;x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=hexa('#3B2410');x.inputs[7].default_value=hexa(col);L.new(ao.outputs['AO'],x.inputs[0]);L.new(x.outputs[2],b.inputs['Base Color']);return M
def boule_mat(k=1,dore=False,nom='boule',chaud=False):      # verre opalin éclairé de l'intérieur
    M=bpy.data.materials.new(nom);M.use_nodes=True;nt=M.node_tree;N=nt.nodes;L=nt.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=hexa('#C98A2C' if dore else ('#B98A4C' if chaud else '#EFE6D6'));b.inputs['Roughness'].default_value=.22;b.inputs['Coat Weight'].default_value=.6;b.inputs['Coat Roughness'].default_value=.05
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.38;cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].color=hexa('#FFB13A' if dore else ('#FFB04E' if chaud else '#FFCF8A'));e[1].color=hexa('#B4560C' if dore else ('#C2500A' if chaud else '#E0701A'));L.new(lw.outputs['Facing'],cr.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.7;n.inputs['Detail'].default_value=7;n.inputs['Distortion'].default_value=1.6;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Object'],n.inputs[0]);m=N.new('ShaderNodeMapRange');m.inputs[1].default_value=.35;m.inputs[2].default_value=.65;m.inputs[3].default_value=.62;m.inputs[4].default_value=1.12;L.new(n.outputs[0],m.inputs[0]);v=N.new('ShaderNodeMath');v.operation='MULTIPLY';v.label='force';L.new(m.outputs[0],v.inputs[0]);v.inputs[1].default_value=k;L.new(cr.outputs[0],b.inputs['Emission Color']);L.new(v.outputs[0],b.inputs['Emission Strength']);return M
def boule(r,p,M,lum=0,n=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2,radius=r,location=p);o=bpy.context.object;lisse(o.data,180);o.data.materials.append(M)
    if lum:l=bpy.data.lights.new('l','POINT');l.energy=lum;l.color=hexa('#FFB765')[:3];l.shadow_soft_size=r;q=lie(bpy.data.objects.new('l',l));q.location=p;o.visible_shadow=False;return o,q
    return o
# ---------- architecture
def feuille(w,h,cour,n=18,m=11):      # feuille d'acanthe
    u=np.linspace(0,1,n);v=np.linspace(-1,1,m);U,V=np.meshgrid(u,v,indexing='ij');la=w*(.62+.55*np.sin(U*pi*.85))*(1-U**5)*(1+.16*np.abs(np.sin(U*pi*4.5)));x=V*la/2;enr=np.clip((U-.62)/.38,0,1);z=h*(U-.42*enr**2);y=.10*h*U**2+cour*enr**1.6+.05*w*np.cos(V*pi*3)*(1-U*.6)-.10*w*V**2;return x,y,z
def chapiteau(r,h,m,m2=None):      # corinthien
    P=[];F=[];m2=m2 or m
    def aj(G):
        b=len(P)and sum(len(p) for p in P);a_,b_=G.shape[:2];P.append(G.reshape(-1,3));i,j=np.meshgrid(np.arange(a_-1),np.arange(b_-1),indexing='ij');k=(i*b_+j).ravel()+b;F.append(np.stack([k,k+b_,k+b_+1,k+1],1))
    for et,(n,hf,w,c,dec,r0) in enumerate(((8,h*.44,r*.80,r*.30,0,r*.98),(8,h*.74,r*.82,r*.36,pi/8,r*.99))):
        x,y,z=feuille(w,hf,c)
        for i in range(n):a=2*pi*i/n+dec;ry=r0+y+.02*r;aj(np.stack([ry*cos(a)-x*sin(a),ry*sin(a)+x*cos(a),z],-1))
    for i in range(4):      # volutes d'angle
        for s in(-1,1):
            a=pi/4+i*pi/2;t=np.linspace(0,1,60);th=t*pi*3.6;rad=r*.27*(1-.80*t);cx=r*1.42;cz=h*.80;px=cx+rad*np.cos(th+pi/2);pz=cz+rad*np.sin(th+pi/2)
            px=np.concatenate([np.linspace(r*1.0,px[0],14)[:-1],px]);pz=np.concatenate([h*.42+(pz[0]-h*.42)*np.linspace(0,1,14)[:-1]**.7,pz]);ep=np.array([-.5,-.35,0,.35,.5])*r*.16;G=np.stack([np.stack([px*cos(a+s*.10)-e*sin(a),px*sin(a+s*.10)+e*cos(a),pz],-1) for e in ep],1);G[:,2]+=0;aj(G)
    V=np.concatenate(P);o=mail('chap',V,np.concatenate(F),m2,ang=60);q=o.modifiers.new('s','SOLIDIFY');q.thickness=r*.05;q.offset=-1
    c=tour([(r*.93,0),(r*.96,h*.5),(r*1.10,h*.80),(r*1.22,h*.88)],'cloche',m,48);ab=[]
    for z in np.linspace(0,1,7):      # abaque aux côtés creusés
        k=1+.05*sin(z*pi)+.03*z;ab.append([(r*k*(1.28+.42*abs(cos(2*q_))**7)*cos(q_+pi/4),r*k*(1.28+.42*abs(cos(2*q_))**7)*sin(q_+pi/4),h*(.88+.12*z)) for q_ in np.linspace(0,2*pi,97)])
    ab.append([(0,0,h)]*97);a_=tissu(np.array(ab).transpose(1,0,2),'abaque',m);return [o,c,a_]
def colonne(r,h,mf,mb,mc,cannel=24):      # base attique, fût cannelé galbé, chapiteau
    hb=r*1.0;hc=r*2.3;b=[(0,0),(r*1.42,0),(r*1.42,hb*.30)]+moulure(r*1.32,hb*.30,r*1.32,hb*.60,12,'tore')+[(r*1.24,hb*.62)]+moulure(r*1.24,hb*.62,r*1.12,hb*.78,8,'cavet')+moulure(r*1.10,hb*.80,r*1.10,hb*.97,10,'tore')+[(r*1.02,hb)]
    O=[tour(b,'base',mb,72)];z=np.linspace(0,1,40);gal=r*(1-.15*z**1.8)
    def mod(R,Z,A):t=(A*cannel/(2*pi))%1;c=np.clip((np.abs(t-.5)-.0)/.41,0,1);cr=np.sqrt(np.maximum(0,1-c**2));f=np.clip(np.minimum((Z-hb-.12*r)/(.25*r),(h-hc-.10*r-Z)/(.25*r)),0,1);return R-r*.085*cr*np.sqrt(f)
    pr=[(g,hb+q*(h-hc-hb)) for g,q in zip(gal,z)];pr[1:1]=[(gal[0],hb+k*r) for k in(.14,.2,.3)];pr[-1:-1]=[(gal[-1],h-hc-k*r) for k in(.34,.22,.14)];O.append(tour(pr,'fut',mf,cannel*12,mod=mod,ang=70));rt=r*.85;O.append(tour(moulure(rt*1.0,h-hc-.12*r,rt*1.0,h-hc+.04*r,10,'tore'),'astra',mc,64))
    for o in chapiteau(rt,hc,mc):o.location.z=h-hc;O.append(o)
    return O
def groupe(O,nom):
    c=bpy.data.collections.new(nom)
    for o in O:
        c.objects.link(o)
        for q in list(o.users_collection):
            if q!=c:q.objects.unlink(o)
    return c
def pose(c,p,r=0,e=1):o=lie(bpy.data.objects.new(c.name,None));o.instance_type='COLLECTION';o.instance_collection=c;o.location=p;o.rotation_euler=(0,0,r);o.scale=(e,)*3;return o
def scan(nom,h=None,garde=None):      # objet scanné, posé au sol, mis à la hauteur voulue
    av=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}/mod/{nom}/{nom}.gltf');O=[o for o in bpy.data.objects if o not in av];bpy.context.view_layer.update();P=np.array([o.matrix_world@Vector(c) for o in O if o.type=='MESH' for c in o.bound_box]);a,b=P.min(0),P.max(0);k=h/(b[2]-a[2]) if h else 1;R=lie(bpy.data.objects.new('r_'+nom,None))
    for o in O:
        if o.parent is None:o.parent=R
    R.scale=(k,)*3;R.location=(-(a[0]+b[0])/2*k,-(a[1]+b[1])/2*k,-a[2]*k);return groupe(O+[R],nom)
def fauteuil(ve,bo,la):      # dossier enveloppant capitonné, assise bombée, bois et clous dorés
    O=[];n,m=150,70;a=np.linspace(-1.95,1.95,n);v=np.linspace(0,1,m);A,V=np.meshgrid(a,v,indexing='ij');haut=.62+.62*np.clip(np.cos(A*.62),0,1)**1.6;R=.80+.10*V
    def cap(A,V,H):u=A*3.6;w=V*H*4.6;p,q=(u+w),(u-w);d=np.minimum(np.abs(np.sin(p*pi/2)),1)*np.minimum(np.abs(np.sin(q*pi/2)),1);return d**.42
    ri=R-.10-.085*cap(A,V,haut)*np.sin(np.clip(V*1.06,0,1)*pi)**.35;Pi=np.stack([ri*np.sin(A),ri*np.cos(A),.42+V*haut],-1);O.append(tissu(Pi,'dedans',ve,np.stack([A*.8,V*haut],-1),ang=180));ro=R+.03;O.append(tissu(np.stack([ro*np.sin(A),ro*np.cos(A),.30+V*(haut+.12)],-1),'dos',bo,np.stack([A*.8,V*haut],-1),ang=180))
    t=np.linspace(0,2*pi,17);hh=.42+haut[:,0];rm=(ri[:,-1]+ro[:,-1])/2+.01;G=np.stack([np.stack([(rm+.085*np.cos(q))*np.sin(a),(rm+.085*np.cos(q))*np.cos(a),hh+.045*np.sin(q)+.005],-1) for q in t],1);O.append(tissu(G,'crete',bo,np.stack([np.repeat((a*.9)[:,None],17,1),np.repeat((t*.05)[None],n,0)],-1),ang=180))
    for s in(0,-1):
        g=G[s];c=g.mean(0);O.append(mail('bout',np.vstack([[c],g]),[(0,i+1,i+2) for i in range(16)],la))
    u=np.linspace(0,2*pi,64);ph=np.linspace(-pi/2,pi/2,22);U,Q=np.meshgrid(u,ph,indexing='ij');se=lambda c,p:np.sign(c)*np.abs(c)**p;O.append(tissu(np.stack([.68*se(np.cos(Q),.35)*se(np.cos(U),.6),.62*se(np.cos(Q),.35)*se(np.sin(U),.6)-.02,.40+.17*se(np.sin(Q),.7)],-1),'assise',ve,np.stack([U*.6,Q*.3],-1),ang=180));O.append(tour([(0,.10),(.72,.10),(.78,.14)]+moulure(.80,.14,.80,.26,8,'tore')+[(.78,.30),(.6,.31)],'socle',bo,64))
    cl=[]
    for q in np.linspace(-1.9,1.9,46):bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.014,location=((rm[0]-.075)*sin(q),(rm[0]-.075)*cos(q),.42+np.interp(q,a,haut[:,0])-.05));cl.append(bpy.context.object)
    for o in cl:o.data.materials.append(la)
    with bpy.context.temp_override(active_object=cl[0],selected_editable_objects=cl):bpy.ops.object.join()
    O.append(cl[0]);return O
def drapeau(p,l,h,mat_h,t=0,r=0,mt=None):      # tissu qui flotte
    n,m=90,40;u=np.linspace(0,1,n);v=np.linspace(0,1,m);U,V=np.meshgrid(u,v,indexing='ij');ph=U*8.5-t*5+V*1.1;Am=.20*l*U**.75;Y=Am*(.62*np.sin(ph)+.25*np.sin(ph*1.9+V*3+1.3));P=np.stack([U*l*.90,Y,mat_h-.15-h*(1-V)-.20*h*U**1.4*(1.1-V)+.05*h*np.sin(ph*.8)*U],-1);E=lie(bpy.data.objects.new('drapeau',None));E.location=p;E.rotation_euler=(0,0,r)
    for i,c in enumerate(('#12307F','#F1EEE6','#C81D28')):
        M=bpy.data.materials.new('t%d'%i);M.use_nodes=True;b=next(q for q in M.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=hexa(c);b.inputs['Roughness'].default_value=.75;b.inputs['Sheen Weight'].default_value=.2;b.inputs['Transmission Weight'].default_value=0;a,z=i*30,min((i+1)*30+1,n);o=tissu(P[a:z],'t',M,ang=180);o.parent=E
    q=tour([(0,0),(.055,0),(.04,mat_h),(0,mat_h)],'mat',mt,20);q.parent=E;q=tour([(0,mat_h)]+[(.11*sin(a),mat_h+.11-.11*cos(a)) for a in np.linspace(0,pi,14)],'pomme',mt,20);q.parent=E;return E
def ciel(nom,rot=0,k=1):
    nt=W.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{PH}/hdri/{nom}.hdr');tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(rot));b=nt.nodes.new('ShaderNodeBackground');b.inputs[1].default_value=k;o=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],b.inputs[0]);nt.links.new(b.outputs[0],o.inputs[0])
def soleil(vers,k,col='#FFCF92',ang=.5):l=bpy.data.lights.new('s','SUN');l.energy=k;l.color=hexa(col)[:3];l.angle=math.radians(ang);o=lie(bpy.data.objects.new('s',l));o.rotation_euler=Vector(vers).to_track_quat('-Z','Y').to_euler();return o
def brume(d,p,s,col='#FFFFFF',g=.5):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.scale=s;M=bpy.data.materials.new('brume');M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();v=nt.nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=d;v.inputs['Color'].default_value=hexa(col);v.inputs['Anisotropy'].default_value=g;q=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(v.outputs[0],q.inputs['Volume']);o.data.materials.append(M);return o
def cam(p,v,f=35,fst=None,net=None):
    c=bpy.data.cameras.new('c');o=lie(bpy.data.objects.new('c',c));o.location=p;o.rotation_euler=(Vector(v)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.lens=f;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=5000;S.camera=o
    if fst:c.dof.use_dof=True;c.dof.aperture_fstop=fst;c.dof.focus_distance=(Vector(net or v)-Vector(p)).length
    return o
def carte_graphique():      # AMD (HIP), NVIDIA (OPTIX) ou Intel
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('HIP','OPTIX','CUDA','ONEAPI'):
        try:p.compute_device_type=t;p.get_devices()
        except Exception:continue
        D=[d for d in p.devices if d.type==t]
        if D:
            for d in p.devices:d.use=d.type==t
            C.device='GPU';print('CARTE',t,[d.name for d in D],flush=True);return
    print('CARTE aucune : calcul sur le processeur',flush=True)
def rend(out,h,spp,expo=0,look='AgX - Medium High Contrast',fils=4,calcule=True):
    if calcule and out=='-':return      # scène seulement montée, pour l'animation
    S.render.resolution_x=h*9//16;S.render.resolution_y=h;C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=8;C.diffuse_bounces=4;C.glossy_bounces=4;C.volume_bounces=0;C.sample_clamp_indirect=6;C.caustics_reflective=C.caustics_refractive=False;C.use_light_tree=True;S.view_settings.view_transform='AgX'
    try:S.view_settings.look=look
    except Exception as e:print(e)
    S.view_settings.exposure=expo;S.render.image_settings.file_format='PNG';S.render.filepath=out;carte_graphique() if os.environ.get('GPU') else (setattr(S.render,'threads_mode','FIXED'),setattr(S.render,'threads',fils));
    if calcule:bpy.ops.render.render(write_still=True)
