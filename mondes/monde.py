"""Images d'essai : la boule du logo dans des mondes différents. blender -b -P monde.py -- nom hauteur échantillons sortie.png"""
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

if NOM=='dunes':      # le désert au couchant : la boule remonte une crête vers une porte immense
    d=soleil(math.radians(9),math.radians(-62),5.2,'#FFB070',.9);ciel([(0,'#E9A183'),(.06,'#E6A08C'),(.22,'#B98FA6'),(.55,'#5F6FA6'),(1,'#2B3D78')],.62,(tuple(d),'#FFB56B',.9,9))
    def H(X,Y):
        w=bruit2(X+500,Y+500,.012,1,3)*46;u=(Y*.55+X*.83+w);p=(u/34)%1;cr=np.where(p<.70,(p/.70)**1.5,((1-p)/.30)**1.05);am=4+10*bruit2(X+900,Y+300,.010,2,2);return cr*am+6*bruit2(X+100,Y+800,.018,5,2)+.0*X
    # une grande crête sinueuse au premier plan, puis les dunes
    def cx(Y):return 1.6*np.sin(Y*.085+.5)+Y*.030
    def H1(X,Y):
        u=X-cx(Y);k=1+.35*np.sin(Y*.05);cr=np.where(u<0,4.6*np.exp(-(np.abs(u)/9.5)**1.25),4.6*np.exp(-(np.abs(u)/5.2)**1.05));return cr*k
    def HT_(X,Y):f=1/(1+np.exp(-(Y-46)/7));return H1(X,Y)*(1-f)+H(X,Y)*f*.8+.35*bruit2(X+20,Y+60,.09,8,2)
    xs=np.concatenate([np.linspace(-150,-9,240),np.linspace(-8.9,9,900),np.linspace(9.1,150,240)]);ys=np.concatenate([np.linspace(-6,40,1500),np.linspace(40.3,420,700)]);X,Y=np.meshgrid(xs,ys);Z=HT_(X,Y);M=mat('sable','#E0A56C',.92,bruit=(.35,'#CF8C58',.25),bosse=[(900,.25,.004)])
    nt=M.node_tree;b=nt.nodes['Principled BSDF'];co=nt.nodes.new('ShaderNodeTexCoord');wv=nt.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=3.4;wv.inputs['Distortion'].default_value=6;wv.inputs['Detail'].default_value=3;wv.inputs['Detail Scale'].default_value=.3;mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,1.1);nt.links.new(co.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],wv.inputs[0]);bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.30;bu.inputs['Distance'].default_value=.03;nt.links.new(wv.outputs['Fac'],bu.inputs['Height']);nt.links.new([n for n in nt.nodes if n.type=='BUMP'][0].outputs[0],bu.inputs['Normal']);nt.links.new(bu.outputs[0],b.inputs['Normal'])
    h=lambda x,y:float(HT_(np.array([[x]],'f8'),np.array([[y]],'f8'))[0,0]);yb=9.;B=(float(cx(np.array(yb)))-.25,yb)
    q=np.full(X.shape,9.)
    for yy in np.linspace(-6,yb,170):q=np.minimum(q,np.hypot(X-(float(cx(np.array(yy)))-.25-.25*sin(yy*.9)*(1-yy/yb if yy>0 else 1)),Y-yy))
    Z=Z-.20*np.exp(-(q/.36)**4)+.05*np.exp(-((q-.62)/.15)**2)
    grille('sable',xs,ys,Z,M);boule(.62,(B[0],B[1],h(*B)+.45),7,lum=300)
    pm=mat('pierre','#CF946C',.85,bruit=(.5,'#AC7250',.3),bosse=[(3,.25,.1),(40,.2,.02)]);y0=170;X0=13
    for sx in(-1,1):boite('p',(9,10,92),(X0+sx*19,y0,36),pm,.25)
    boite('l',(56,11.5,11),(X0,y0,84),pm,.25)
    brume(.0019,'#FFC39A',.55,((900,700,120),(0,250,30)))
    cam((B[0]-1.9,-3.4,h(B[0]-1.2,-3.4)+2.1),(B[0]+1.35,14,h(*B)+2.4),36,3.2,(B[0],B[1],h(*B)));EXPO[0]=.25
if NOM=='prairie':      # l'herbe haute à l'heure dorée : la boule avance, des lueurs montent
    d=soleil(math.radians(7),math.radians(14),4.2,'#FFB868',1.2);ciel([(0,'#F2B27C'),(.06,'#EFA67E'),(.20,'#C58FA0'),(.45,'#6F86BE'),(1,'#2F4C92')],.62,(tuple(d),'#FFB45E',1.6,60))
    X,Y=np.meshgrid(np.linspace(-30,30,240),np.linspace(-3,90,360));HH=lambda X,Y:1.7*bruit2(X+200,Y+200,.045,7,2)+.00*Y;sol=grille('sol',np.linspace(-30,30,240),np.linspace(-3,90,360),HH(X,Y),mat('terre','#3A3A1C',1))
    h=lambda x,y:float(HH(np.array([[x]],'f8'),np.array([[y]],'f8'))[0,0]);B=(.25,5.2);zb=h(*B)+.40
    gm=[]
    for i,(c,e) in enumerate((('#7E8F3A','#B5B24C'),('#9AA04A','#D9C56A'),('#5F7A34','#8FA044'))):
        M=mat('h%d'%i,c,.55);nt=M.node_tree;b=nt.nodes['Principled BSDF'];o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0];tr=nt.nodes.new('ShaderNodeBsdfTranslucent');tr.inputs['Color'].default_value=srgb(e);mx=nt.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.5;nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs['Surface']);gm.append(M)
    epi=mat('epi','#D8BE7C',.6);
    def brins(nom,n,zone,hm,w,mats,epis=0):
        x=rg.uniform(*zone[0],n);y=zone[1][0]+(zone[1][1]-zone[1][0])*rg.random(n)**1.6;dd=np.hypot(x-B[0],y-B[1]);ch=np.minimum(np.abs(x-(B[0]+.16*np.sin(y*1.3))),9);ok=(dd>.62)&~((y<B[1])&(ch<.60));x,y=x[ok],y[ok];n=len(x);z=HH(x[None],y[None])[0];H_=hm*(.55+.6*rg.random(n));a=rg.uniform(0,2*pi,n);cou=.25+.45*rg.random(n);px=np.cos(a)*cou+.22;py=np.sin(a)*cou;K=6;V=[];F=[];q=np.linspace(0,1,K);P=np.zeros((n,K,2,3));wx,wy=-np.sin(a)*w,np.cos(a)*w
        for k,u in enumerate(q):
            cx=x+px*H_*u**2*.75;cy=y+py*H_*u**2*.75;cz=z+H_*(u-.18*u*u*cou);e=(1-u**1.6)*.5+.02
            P[:,k,0]=np.stack([cx-wx*e,cy-wy*e,cz],-1);P[:,k,1]=np.stack([cx+wx*e,cy+wy*e,cz],-1)
        V=P.reshape(-1,3);b=(np.arange(n)[:,None]*K*2+np.arange(K-1)[None]*2).ravel();o=obj(nom,V,np.stack([b,b+1,b+3,b+2],1));[o.data.materials.append(m) for m in mats];o.data.polygons.foreach_set('material_index',np.repeat(rg.integers(0,len(mats),n),K-1));o.data.update()
        if epis:
            t=P[:,-1].mean(1);s=rg.random(n)<epis;t=t[s];m=len(t);r=.018;L=.17;R=[];ff=[]
            for k,(zz,rr) in enumerate(((0,.3),(.25,1),(.6,.85),(1,.1))):
                for j in range(5):R.append(t+np.stack([np.full(m,cos(j*1.2566)*r*rr)+zz*.05,np.full(m,sin(j*1.2566)*r*rr),np.full(m,zz*L-.03)],-1))
            V=np.stack(R,1).reshape(-1,3)
            for k in range(3):
                for j in range(5):ff.append(np.stack([np.arange(m)*20+k*5+j,np.arange(m)*20+k*5+(j+1)%5,np.arange(m)*20+k*5+5+(j+1)%5,np.arange(m)*20+k*5+5+j],-1))
            obj(nom+'e',V,np.concatenate(ff),epi)
    brins('pres',26000,((-3.2,3.2),(-.6,9)),.62,.012,gm,.10);brins('mil',90000,((-11,11),(8,30)),.75,.022,gm,.16);brins('loin',90000,((-28,28),(28,88)),.85,.06,gm,.10)
    boule(.40,(B[0],B[1],zb+.06),7,lum=60)
    pet=mat('coq','#E2412A',.6);pet.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.0;tg=mat('tige','#66752F',.7)
    for i in range(150):
        yy=1.6+26*rg.random()**1.5;xx=rg.uniform(-1,1)*(1.4+yy*.42)+.2
        if abs(xx-B[0])<.62 and yy<B[1]+.5:continue
        hh=rg.uniform(.62,.98);z=h(xx,yy);V=[];F=[];n=14;rr=rg.uniform(.055,.085);a0=rg.uniform(0,6);tx,ty=rg.uniform(-.35,.35,2)
        for k in range(5):
            u=k/4
            for q in range(n):a=q/n*2*pi;R_=rr*(u**.6)*(1+.14*sin(4*a+a0));V.append((R_*cos(a),R_*sin(a),rr*1.0*u**1.7+.012*sin(7*a+a0)*u+tx*R_*cos(a)))
        for k in range(4):
            for q in range(n):F.append((k*n+q,k*n+(q+1)%n,(k+1)*n+(q+1)%n,(k+1)*n+q))
        o=obj('c',V,F,pet);o.location=(xx,yy,z+hh);bpy.ops.mesh.primitive_cylinder_add(radius=.006,depth=hh,location=(xx,yy,z+hh/2),vertices=6);bpy.context.object.data.materials.append(tg)
    for (yy,hh,c,sd_) in((95,7,'#6E6B57',3),(150,17,'#8B7C7C',5),(240,34,'#A08E9C',8)):
        x_=np.linspace(-160,160,300);pr=hh*(.35+.9*bruit2(x_[None]+300,np.full((1,300),yy*1.),.022,sd_,4)[0]);obj('col',[(float(a),yy,-3) for a in x_]+[(float(a),yy+hh*.6,float(b_)) for a,b_ in zip(x_,pr)],[(k,k+1,301+k,300+k) for k in range(299)],mat('col%d'%yy,c,1))
    for i in range(46):x,y=rg.uniform(-4,4),rg.uniform(3,22);r=rg.uniform(.008,.018);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(x,y,h(x,y)+rg.uniform(.7,3.6)));o=bpy.context.object;o.data.materials.append(bpy.data.materials.get('lu') or mat('lu','#000000',1,em='#FFC46A',ek=12))
    brume(.010,'#FFD9A8',.6,((120,160,14),(0,60,5)));cam((-.35,-1.5,h(-.35,-1.5)+1.25),(.32,8,zb+.52),44,2.4,(B[0],B[1]-.4,zb));EXPO[0]=.1
if NOM=='soie':      # un océan de soie : la boule glisse dans les plis
    ciel([(0,'#0E1430'),(.4,'#1A2450'),(1,'#3A4A86')],.55)
    xs=np.linspace(-11,11,1300);ys=np.linspace(-5,34,1900);X,Y=np.meshgrid(xs,ys)
    def H(X,Y):
        w=bruit2(X+50,Y+50,.10,3,2)*7;w2=bruit2(X+80,Y+20,.07,9,2)*8;a=np.sin((X*.55+Y*.42)*1.05+w)*.62;b=np.abs(np.sin((X*.8-Y*.30)*.75+w2))**.55*.75;c=np.abs(np.sin((X*.35+Y*.95)*.9+w*1.4))**.45*.55;f=.10*np.sin((X*.9-Y*.5)*3.4+w*2.2+w2)*(.4+.6*np.abs(np.sin(X*.3+w)))+.045*np.sin((X*.7+Y*.8)*7.5+w2*3);return a*1.1+b+c+f+(Y*.055)
    B=(.35,4.6);h0=H(np.array([[B[0]]]),np.array([[B[1]]]))[0,0];q=np.hypot(X-B[0],Y-B[1]);Z=H(X,Y);k=np.exp(-(q/1.5)**2);Z=Z*(1-k)+(h0-.35+.10*np.hypot(X-B[0],Y-B[1])**2)*k
    Mx=mat('soie','#F1E4CF',.34,sheen=.4);Mx.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value=.55;grille('soie',xs,ys,Z,Mx)
    boule(.62,(B[0],B[1],h0-.35+.60),7,lum=150)
    for p,e,c,s in(((-9,12,5.5),1500,'#FFB673',3),((9,20,8),1100,'#6F8CFF',5),((3,-6,8),70,'#B9C6FF',5)):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=srgb(c)[:3];l.size=s;o=bpy.data.objects.new('a',l);S.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,6,0))-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam((-.6,-4.2,4.6),(.45,6.4,.9),44,2.0,(B[0],B[1]-.3,h0));EXPO[0]=.25
if NOM=='canyon':      # une ville de pierre claire, soleil rasant : arches, escaliers, ombres longues
    d=soleil(math.radians(34),math.radians(-128),6.2,'#FFD39A',.5);ciel([(0,'#CBE0EC'),(.22,'#6FAEDD'),(.6,'#2F7CC8'),(1,'#1F5FB0')],.85)
    P=mat('chaux','#F4E7D3',.9,bruit=(.7,'#E8D3B6',.35),bosse=[(6,.16,.04),(70,.10,.006)]);P2=mat('terre','#E8925F',.9,bruit=(.7,'#D67B4A',.35),bosse=[(6,.16,.04),(70,.10,.006)]);P3=mat('bleu','#25407A',.85,bosse=[(6,.16,.04),(70,.10,.006)])
    def mur(x,y,z,l,e,h_,trous,m,rot=0):      # mur percé d'arches (x local, largeur, naissance)
        bpy.ops.mesh.primitive_plane_add(size=1);bpy.ops.object.delete();cu=bpy.data.curves.new('mur','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=e/2;cu.bevel_depth=.03;cu.bevel_resolution=3
        def sp(pts):
            s=cu.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=True
            for q,pt in zip(s.points,pts):q.co=(pt[0],pt[1],0,1)
        sp([(-l/2,0),(l/2,0),(l/2,h_),(-l/2,h_)])
        for tx,w,n in trous:sp([(tx-w/2,.001),(tx+w/2,.001)]+[(tx+w/2*cos(a),n+w/2*sin(a)) for a in np.linspace(0,pi,48)])
        o=bpy.data.objects.new('mur',cu);S.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(pi/2,0,rot);cu.materials.append(m);return o
    boite('sol',(60,80,1),(0,25,-.5),P,0)
    n=16
    for i in range(n):boite('m',(3.6,.62,.30*(i+1)),(.2,5.2+i*.62,.15*(i+1)),P,.025)
    zt=.30*n;boite('pal',(9,8,zt),(.2,5.2+n*.62+3.69,zt/2),P,.03)
    mur(.2,5.2+n*.62+7.0,zt,9,1.0,8.6,[(0,3.0,3.4)],P2);mur(-4.2,9,0,13,1.0,9.5,[(-3.6,2.4,3.2),(0,2.4,4.6),(3.6,2.4,5.8)],P2,pi/2);mur(5.4,11,0,16,1.0,12,[(-4.5,2.6,4.0),(1.,2.6,6.6)],P,pi/2)
    boite('t1',(4.4,4.4,17),(-6.3,24,8.5),P,.05);boite('t2',(3.6,3.6,22),(5.6,29,11),P3,.05);mur(.2,33,0,16,1.4,15,[(0,5,6.5)],P,0)
    boule(.40,(.35,5.2+5*.62+.04,.30*6+.40),6,lum=60);cam((-1.7,-3.6,2.3),(.45,11,4.7),36,4,(.35,8.3,2.2));EXPO[0]=-.15
if NOM=='arrivee':      # l'hémicycle de pierre au-dessus des nuages : 26 boules, une place vide. Vraie géométrie du logo (5, 9, 13).
    d=soleil(math.radians(20),math.radians(-58),5.6,'#FFC07E',.6);ciel([(0,'#F6C9A2'),(.10,'#EBB3A2'),(.30,'#9FA3CC'),(.65,'#4A78BE'),(1,'#2458A6')],.8,(tuple(d),'#FFC98E',.8,20))
    P=mat('chaux','#F4E7D3',.9,bruit=(.7,'#E8D3B6',.35),bosse=[(6,.16,.04),(70,.10,.006)]);P2=mat('terre','#E8925F',.9,bruit=(.7,'#D67B4A',.35),bosse=[(6,.16,.04),(70,.10,.006)]);IVR=mat('ivoire','#F3E8D6',.55);OV=mat('or','#D9A550',.38,.85)
    k=.36;LI=[(9.5,5,2),(16.5,9,6),(23.5,13,3)]
    def anneau(r0,r1,z0,z1,m,a0=-.10,a1=pi+.10,n=128):
        pr=[(r0,z0),(r0,z1-.05),(r0+.05,z1),(r1-.05,z1),(r1,z1-.05),(r1,z0)];V=[(-r*cos(a),r*sin(a),z) for a in np.linspace(a0,a1,n) for r,z in pr];F=[(i*6+j,i*6+j+1,i*6+j+7,i*6+j+6) for i in range(n-1) for j in range(5)];F+=[tuple(range(5,-1,-1)),tuple((n-1)*6+j for j in range(6))];o=obj('an',V,F,m,False);return o
    bpy.ops.mesh.primitive_cylinder_add(radius=13.5,depth=1.6,location=(0,0,-.8),vertices=160);bpy.context.object.data.materials.append(P)
    for j,(R,n,g) in enumerate(LI):
        r_=R*k;z=.55+j*.85;anneau(r_-1.15,r_+1.37,0,z,P if j%2==0 else P)
        for i in range(n):
            a=pi*i/(n-1);x,y=-r_*cos(a),r_*sin(a)
            bpy.ops.mesh.primitive_torus_add(major_radius=.60,minor_radius=.055,location=(x,y,z+.03),major_segments=64,minor_segments=12);bpy.context.object.data.materials.append(OV);bpy.context.object.data.polygons.foreach_set('use_smooth',[True]*768)
            if j==0 and i==2:MOI=(x,y,z);continue
            bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.72,location=(x,y,z+.70));o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(OV if i==g else IVR)
    for i in range(15):      # la colonnade, simple et haute
        a=pi*i/14;x,y=-11.6*cos(a),11.6*sin(a);boite('co',(.9,.9,9),(x,y,4.5),P2,.05,(0,0,-a+pi/2))
    anneau(10.9,12.3,9,10.3,P2)
    boule(.72,(-.9,-3.6,.72),7,lum=140)
    V=bruit2;xs=np.linspace(-260,260,420);ys=np.linspace(-20,500,420);X,Y=np.meshgrid(xs,ys);w=V(X+700,Y+300,.022,4,5);Z=-26+20*w**1.2+5*np.abs(np.sin(V(X+300,Y+300,.05,6,3)*9));cl=mat('nuage','#FFFFFF',1,sss=1);cl.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(4,4,4);cl.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value=2;grille('nu',xs,ys,Z,cl)
    brume(.0010,'#FFD9BE',.5,((700,700,60),(0,250,0)));cam((-1.1,-22.5,8.6),(0,2.2,3.1),30,6,(-.9,-3.6,.7));EXPO[0]=.0
t=time.time();bpy.ops.render.render(write_still=True);open(OUT+'.expo','w').write(str(EXPO[0]));print('TEMPS',NOM,round(time.time()-t),'s')
