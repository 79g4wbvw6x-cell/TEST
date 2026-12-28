"""Le voyage de la boule. blender -b -P film.py -- plan hauteur échantillons dossier début:fin:pas (images à 60 par seconde)
plans : place 0-12,35 | desert 11,65-15,85 | prairie 15,15-19,35 | france 18,65-24,85 | escalier 24,15-34,35 | hemi 33,65-46"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from outils import *
import outils as O_
TR=sys.argv[-1];cl=lambda x,a=0,b=1:min(b,max(a,x));ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(cl((x-a)/(b-a)));s5=lambda a,b,x:(lambda u:u*u*u*(u*(u*6-15)+10))(cl((x-a)/(b-a)));mix=lambda a,b,k:a+(b-a)*k
C.max_bounces=6;S.render.use_persistent_data=True
def cle(K,t):      # interpolation douce, monotone, de listes de nombres
    if t<=K[0][0]:return list(K[0][1])
    if t>=K[-1][0]:return list(K[-1][1])
    i=max(k for k in range(len(K)-1) if K[k][0]<=t);a,b=K[i],K[i+1];h=b[0]-a[0];u=(t-a[0])/h;R=[]
    for k in range(len(a[1])):
        A,B=a[1][k],b[1][k]
        def sl(p,q,r):
            d1=(q[1][k]-p[1][k])/(q[0]-p[0]);d2=(r[1][k]-q[1][k])/(r[0]-q[0]);return 0 if d1*d2<=0 else 2*d1*d2/(d1+d2)
        ma=sl(K[i-1],a,b) if i else 0;mb=sl(a,b,K[i+2]) if i<len(K)-2 else 0;u2=u*u;u3=u2*u;R.append((2*u3-3*u2+1)*A+(u3-2*u2+u)*h*ma+(-2*u3+3*u2)*B+(u3-u2)*h*mb)
    return R
# caméra : tourne autour de la boule. (angle, hauteur, distance en rayons, place de la boule à l'écran x et y, focale)
RACC=[None,None,13.,.0,-.16,36]      # aux raccords : même taille, même place
co=bpy.data.cameras.new('c');CM=bpy.data.objects.new('c',co);S.collection.objects.link(CM);S.camera=CM;co.sensor_fit='VERTICAL';co.sensor_height=36;co.clip_end=20000
def filme(p,R,az,el,d,sx,sy,f,roll=0):
    az,el=math.radians(az),math.radians(el);D=Vector((sin(az)*cos(el),cos(az)*cos(el),-sin(el)));pos=Vector(p)-D*d*R;q=D.to_track_quat('-Z','Y');co.lens=f;co.shift_x=0;co.shift_y=0
    # décale la visée pour placer la boule à l'écran
    h=18/f;v=Vector((-sx*h*9/16,-sy*h,-1));e=(q@v).normalized();CM.location=pos;CM.rotation_euler=(e.to_track_quat('-Z','Y')).to_euler();return pos
def dof(on,dist=1,f=3):co.dof.use_dof=on;co.dof.aperture_fstop=f;co.dof.focus_distance=dist
def bo(r,lum):
    o=boule(r,(0,0,0),7,lum=lum);l=[q for q in bpy.data.objects if q.type=='LIGHT' and q.data.type=='POINT'][-1];e=[n for n in o.data.materials[0].node_tree.nodes if n.type=='EMISSION'][0]
    def f(p,k=1):o.location=p;l.location=p;l.data.energy=lum*k;e.inputs['Strength'].default_value=2.1*k
    return f
def lueur(nom,col,k):M=bpy.data.materials.new(nom);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(0,0,0,1);b['Emission Color'].default_value=srgb(col);b['Emission Strength'].default_value=k;return M,b['Emission Strength']

if NOM=='place':      # la sortie du lycée, une place de ville, un palais avec le drapeau : la porte se referme
    R=.5;d=soleil(math.radians(31),math.radians(-112),5.8,'#FFCF96',.5);ciel([(0,'#F3D3B4'),(.10,'#D9C6C6'),(.30,'#8FB2DA'),(.65,'#3F7EC2'),(1,'#2461AE')],.8)
    P=mat('chaux','#F4E7D3',.9,bruit=(.7,'#E8D3B6',.35),bosse=[(6,.12,.04),(70,.08,.006)]);P2=mat('terre','#E8925F',.9,bruit=(.7,'#D67B4A',.35),bosse=[(6,.12,.04),(70,.08,.006)]);BL=mat('bleu','#25407A',.6,bosse=[(9,.1,.02)]);TO=mat('ardoise','#5B6C8C',.7);VI=mat('vitre','#1B2A4A',.15);SOL=mat('dalles','#EBDCC5',.85,bruit=(.5,'#DCC7A9',.35),bosse=[(30,.08,.01)]);JO=mat('joint','#BFA888',1);LE=mat('lettre','#1C2F5E',.5)
    boite('sol',(170,220,1),(0,40,-.5),SOL,0)
    for y in np.arange(-24,74,4.):boite('j',(170,.05,.006),(0,y,.002),JO,0)
    for x in np.arange(-34,35,4.):boite('j',(.05,220,.006),(x,40,.002),JO,0)
    def mur(x,y,z,l,e,h_,trous,m,rot=0):
        cu=bpy.data.curves.new('mur','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=e/2;cu.bevel_depth=.03;cu.bevel_resolution=2
        def sp(pts):
            q_=cu.splines.new('POLY');q_.points.add(len(pts)-1);q_.use_cyclic_u=True
            for q,pt in zip(q_.points,pts):q.co=(pt[0],pt[1],0,1)
        sp([(-l/2,0),(l/2,0),(l/2,h_),(-l/2,h_)])
        for tx,w,b,n in trous:sp([(tx-w/2,b),(tx+w/2,b)]+([(tx+w/2*cos(a),n+w/2*sin(a)) for a in np.linspace(0,pi,32)] if n>0 else [(tx+w/2,-n),(tx-w/2,-n)]))
        o=bpy.data.objects.new('mur',cu);S.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(pi/2,0,rot);cu.materials.append(m);return o
    PO=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'serif-r.ttf'))
    def mot(tx,T_,p,rz,m,esp=1.06):
        c=bpy.data.curves.new('mot','FONT');c.body=tx;c.font=PO;c.size=T_;c.extrude=.07;c.align_x='CENTER';c.align_y='CENTER';c.space_character=esp;o=bpy.data.objects.new('mot',c);S.collection.objects.link(o);o.location=p;o.rotation_euler=(pi/2,0,rz);c.materials.append(m)
    def drapeau(x,y,z,w,h_,mat_h):
        bpy.ops.mesh.primitive_cylinder_add(radius=.09,depth=mat_h,location=(x,y,z+mat_h/2));bpy.context.object.data.materials.append(mat('mat','#D9A550',.4,.8));L=[]
        for k,c in enumerate(('#1F3FA0','#FFFFFF','#E0262E')):
            u=np.linspace(k/3,(k+1)/3,14);v=np.linspace(0,1,14);U_,V_=np.meshgrid(u,v);o=obj('dr',np.zeros((196,3)),np.array([(j*14+i,j*14+i+1,j*14+i+15,j*14+i+14) for j in range(13) for i in range(13)]),mat('dr%d'%k,c,.8));L.append((o,U_,V_))
        def f(t):
            for o,U_,V_ in L:ph=U_*7-t*5.2+V_*.8;A=.42*U_**.8;o.data.vertices.foreach_set('co',np.stack([x+.09+U_*w*.95,y+A*np.sin(ph),z+mat_h-h_*(1-V_)-.25*U_**1.5+.10*A*np.cos(ph)],-1).reshape(-1).astype('f4'));o.data.update()
        return f
    # le lycée
    mur(0,-15,0,26,1.4,11.5,[(0,4.2,.001,3.6)]+[(q,2.0,2.0,4.2) for q in(-10.5,-7,7,10.5)]+[(q,1.8,7.6,-10.2) for q in(-10.5,-7,7,10.5)],P2);boite('co',(27,1.9,.5),(0,-15,11.7),P,.05);mot('LYCÉE',3.0,(0,-14.22,8.35),pi,mat('blanc','#FFF6E6',.6));boite('fd',(26,.2,11),(0,-19,5.5),P,0);F1=drapeau(-12.4,-14.1,11.6,3.0,2.0,5)
    # les immeubles autour de la place
    def immeuble(x,y,l,h_,m,rot):
        n=int(l//3.2);tr=[((i-(n-1)/2)*3.1,1.35,b,-(b+2.1)) for i in range(n) for b in np.arange(4.4,h_-2.2,3.3)]+[((i-(n-1)/2)*3.1,2.0,.001,2.3) for i in range(n)]
        mur(x,y,0,l,1.0,h_,tr,m,rot);sg=1 if x>0 else -1;boite('v',(.2,l,h_-.3),(x+sg*.55,y,h_/2),VI,0);boite('cr',(1.6,l+.3,.35),(x,y,h_+.1),P,.05);V=[(x-sg*.3,y-l/2,h_+.2),(x-sg*.3,y+l/2,h_+.2),(x+sg*1.6,y+l/2,h_+3.2),(x+sg*1.6,y-l/2,h_+3.2),(x+sg*9,y+l/2,h_+3.6),(x+sg*9,y-l/2,h_+3.6)];obj('toit',V,[(0,1,2,3),(3,2,4,5)],TO,False);boite('ch',(1,1.4,2.6),(x+sg*3,y+l*.3,h_+4.4),P2,.05);boite('ps',(9,l,h_),(x+sg*5.4,y,h_/2),P,0)
    y=-10
    for l,h1_,h2_,m1,m2 in((17,11.5,14.5,P,P2),(20,9.5,15.5,P2,P),(17,12,13.5,P,P)):y+=l/2;immeuble(18.5,y,l,h2_,m1,pi/2);immeuble(-18.5,y,l,h1_-2.2,m2,pi/2);y+=l/2+(4.5 if y<30 else 0)
    # le palais
    YP=64.;mur(0,YP+4,0,44,1.2,17,[(0,7.4,.001,-13.0)]+[(q,2.4,3.0,8.0) for q in(-18.6,-12,12,18.6)],P);boite('vf',(44,.2,12),(-26.5,YP+5.2,6),VI,0);boite('vf',(44,.2,12),(26.5,YP+5.2,6),VI,0)
    for q in(-20.6,-16.2,-11.8,-7.4,7.4,11.8,16.2,20.6):
        bpy.ops.mesh.primitive_cone_add(radius1=1.12,radius2=.95,depth=13.4,location=(q,YP,6.9),vertices=64);o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[len(p_.vertices)<5 for p_ in o.data.polygons]);o.data.materials.append(P)
        for zz,k in((.2,2.9),(13.75,2.8)):boite('b',(k,k,.45),(q,YP,zz),P,.05)
    boite('ent',(46,6.4,2.9),(0,YP+1.6,15.4),P,.06);boite('ent2',(47.2,7.4,.5),(0,YP+1.6,17.0),P,.06);obj('fronton',[(-23.4,YP-1.7,17.2),(23.4,YP-1.7,17.2),(0,YP-1.7,24.2),(-23.4,YP+4.6,17.2),(23.4,YP+4.6,17.2),(0,YP+4.6,24.2)],[(0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2),(0,3,4,1)],P,False);obj('tymp',[(-18.4,YP-1.74,17.9),(18.4,YP-1.74,17.9),(0,YP-1.74,23.2)],[(0,1,2)],P2,False);mot('LIBERTÉ  ÉGALITÉ  FRATERNITÉ',1.75,(0,YP-1.66,15.35),0,LE,1.10);F2=drapeau(0,YP+1,24,7.2,4.8,9)
    BAT=[boite('b',(3.75,.5,13),(0,YP+5.0,6.5),BL,.05) for _ in(-1,1)];OV=mat('or','#D9A550',.38,.85)
    for s_,o in zip((-1,1),BAT):
        for zz in(2.3,6.2,10.2):q=boite('pn',(2.6,.16,3.1),(0,-.3,zz-6.5),BL,.06);q.parent=o
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.2,location=(-s_*1.45,-.55,-2.3));q=bpy.context.object;q.data.materials.append(OV);q.parent=o
    fm,fk=lueur('dedans','#FF9C48',2.6);boite('f',(8.4,.1,14.5),(0,YP+9,7),fm,0);ar=bpy.data.lights.new('ar','AREA');ar.shape='RECTANGLE';ar.size=7;ar.size_y=11;ar.color=srgb('#FFB45E')[:3];ao=bpy.data.objects.new('ar',ar);S.collection.objects.link(ao);ao.location=(0,YP+7.6,6);ao.rotation_euler=(-pi/2,0,0);boite('in',(.3,3.6,14),(-4.2,YP+7.3,7),P,0);boite('in',(.3,3.6,14),(4.2,YP+7.3,7),P,0)
    IVR=mat('ivoire','#F6EBD8',.45);AU=[]
    for x0,t0,xf in((-7,5.6,-1.5),(8,6.2,1.4),(-9,6.9,-.6),(7,7.6,.9)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.72);o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(IVR);AU.append((o,x0,t0,xf))
    brume(.0011,'#FFE0C0',.4,((400,400,60),(0,60,28)));P0=bo(R,75);EXPO[0]=-.05;KY=[(-1,(-14.,)),(0,(-9.5,)),(3,(3.,)),(7,(30.,)),(9.6,(50.,)),(11.0,(59.6,)),(11.3,(60.1,)),(11.8,(59.3,)),(13,(57.8,))]
    def pos(t):y=cle(KY,t)[0];return Vector((.5*sin(y*.09)*ss(58,40,y),y,R))
    CA=[(-1,(188,7,15,0,-.42,34)),(1.9,(184,8,17,0,-.44,34)),(5.0,(22,9,20,-.10,-.42,31)),(6.6,(4,9,24,0,-.48,29)),(9.6,(-3,8,26,0,-.50,28)),(11.0,(0,8,22,0,-.44,30)),(12.0,(0,9,13,0,-.16,36)),(13,(0,9,13,0,-.16,36))]
    def anime(t):
        p=pos(t);P0(p,(1+.05*sin(t*5))*mix(1,.60,ss(11.05,11.5,t)));F1(t);F2(t);f=s5(9.9,11.0,t)
        for s_,o in zip((-1,1),BAT):o.location.x=s_*(1.87+(1-f)*3.2)
        ar.energy=2600*(1-f)
        for o,x0,t0,xf in AU:u=cl((t-t0)/2.9);o.location=(mix(x0,xf,s5(.1,.8,u)),mix(24+x0*.2,YP+7,u**1.05),.72);o.hide_render=u<=0 or u>=1
        c=cle(CA,t);pc=filme(p,R,*c);dof(True,(p-pc).length,9)
if NOM=='france':      # la carte de France en pierre, posée sur la mer : les jeunes s'allument partout
    import json
    R=.5;KF=3.3;d=soleil(math.radians(16),math.radians(-66),3.6,'#FFB071',.8);ciel([(0,'#F0AE8C'),(.08,'#D79AA0'),(.28,'#7C80B8'),(.62,'#33509A'),(1,'#1A3478')],.55,(tuple(d),'#FFB56B',.7,12))
    D_=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'france.json')));MF=[mat('f%d'%i,a,.9,bruit=(.7,b,.35),bosse=[(6,.14,.04),(60,.08,.006)]) for i,(a,b) in enumerate((('#F4E7D3','#E8D3B6'),('#EFDCC0','#DFC6A2'),('#F0C9A4','#E3AE80')))]
    def dedans(x,y,r):
        c=False;j=len(r)-1
        for i in range(len(r)):
            if (r[i][1]>y)!=(r[j][1]>y) and x<(r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0]:c=not c
            j=i
        return c
    HT_=[];PTS=[]
    for r in D_:
        a=np.array(r)*KF;m=a.mean(0);e=max(np.ptp(a[:,0]),np.ptp(a[:,1]));a=m+(a-m)*(1-.045/max(e,.3)*1.2);z=.35+.30*rg.random();cu=bpy.data.curves.new('dep','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=.5;cu.bevel_depth=.022;cu.bevel_resolution=1;q=cu.splines.new('POLY');q.points.add(len(a)-1);q.use_cyclic_u=True;q.points.foreach_set('co',np.column_stack([a,np.zeros(len(a)),np.ones(len(a))]).ravel());cu.materials.append(MF[int(rg.integers(0,3))]);o=bpy.data.objects.new('dep',cu);S.collection.objects.link(o);o.location.z=z-.52;HT_.append((r,z));al=a.tolist()
        for _ in range(9 if e>1.5 else 2):
            x,y=rg.uniform(a[:,0].min(),a[:,0].max()),rg.uniform(a[:,1].min(),a[:,1].max())
            if dedans(x,y,al):PTS.append((x,y,z))
    haut=lambda x,y:next((z for r,z in HT_ if dedans(x/KF,y/KF,r)),.5)
    mer=mat('mer','#1E3F78',.22,bosse=[(1.3,.10,.05),(5,.06,.02)]);boite('mer',(900,900,1),(0,200,-.62),mer,0);P0=bo(R,60);EXPO[0]=.1;LU=[]
    for i,(x,y,z) in enumerate(PTS[:330]):
        M,k=lueur('j%d'%i,'#FF9A3C',0);rr=rg.uniform(.10,.22);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=rr,location=(x,y,z+rr));o=bpy.context.object;o.data.materials.append(M);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));LU.append((o,k,hypot(x-.5,y+1),rg.random()*.35))
    print('POINTS',len(LU));KY=[(18,(-5.,)),(18.9,(-3.2,)),(21,(-1.2,)),(23.2,(-.4,)),(24.2,(1.8,)),(25.4,(5.,))];ZB=[float(np.mean([haut(.6+a,y+b) for a in(-.4,0,.4) for b in(-.6,0,.6)])) for y in np.linspace(-6,6,49)];brume(.0010,'#FFC9A8',.5,((700,700,40),(0,200,12)))
    CA=[(18,(0,9,13,0,-.16,36)),(19.2,(0,9,13,0,-.16,36)),(21.6,(5,58,124,.03,.05,30)),(22.6,(1,60,127,.03,.05,30)),(24.4,(0,9,13,0,-.16,36)),(25.4,(0,9,13,0,-.16,36))]
    def pos(t):y=cle(KY,t)[0];return Vector((.6,y,float(np.interp(y,np.linspace(-6,6,49),ZB))+R+.02))
    def anime(t):
        p=pos(t);P0(p,1.05)
        for o,k,di,ph in LU:u=t-19.5-di*.095-ph;k.default_value=0 if u<0 else 2.2+6*math.exp(-u*3.5);o.scale=[max(.001,cl(u*5))]*3;o.hide_render=u<0
        c=cle(CA,t);pc=filme(p,R,*c);dof(c[2]<30,(p-pc).length,6)
if NOM=='desert':
    R=.62;d=soleil(math.radians(9),math.radians(-62),5.2,'#FFB070',.9);ciel([(0,'#E9A183'),(.06,'#E6A08C'),(.22,'#B98FA6'),(.55,'#5F6FA6'),(1,'#2B3D78')],.62,(tuple(d),'#FFB56B',.9,9))
    YP=66.
    def cx(Y):return 1.7*np.sin(Y*.085+.5)*(1-1/(1+np.exp(-(Y-40)/5)))
    def dun(X,Y):w=bruit2(X+500,Y+500,.012,1,3)*46;u=(Y*.55+X*.83+w);p=(u/34)%1;cr=np.where(p<.70,(p/.70)**1.5,((1-p)/.30)**1.05);return cr*(4+10*bruit2(X+900,Y+300,.010,2,2))+6*bruit2(X+100,Y+800,.018,5,2)
    def HH(X,Y):
        u=X-cx(Y);k=1+.30*np.sin(Y*.05);c1=np.where(u<0,4.6*np.exp(-(np.abs(u)/9.5)**1.25),4.6*np.exp(-(np.abs(u)/5.2)**1.05))*k;pl=1/(1+np.exp(-(Y-41)/3.6));loin=1/(1+np.exp(-(Y-112)/9));cote=1/(1+np.exp(-(np.abs(X)-34)/7));return c1*(1-pl)+2.2*pl*(1-loin)+dun(X,Y)*np.maximum(loin,cote*pl)*.8+.30*bruit2(X+20,Y+60,.09,8,2)
    h=lambda x,y:float(HH(np.array([[x]],'f8'),np.array([[y]],'f8'))[0,0])
    M=mat('sable','#E0A56C',.92,bruit=(.35,'#CF8C58',.25),bosse=[(900,.25,.004)]);nt=M.node_tree;b=nt.nodes['Principled BSDF'];cd=nt.nodes.new('ShaderNodeTexCoord');wv=nt.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=3.4;wv.inputs['Distortion'].default_value=6;wv.inputs['Detail'].default_value=3;wv.inputs['Detail Scale'].default_value=.3;mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,1.1);nt.links.new(cd.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],wv.inputs[0]);bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.30;bu.inputs['Distance'].default_value=.03;nt.links.new(wv.outputs['Fac'],bu.inputs['Height']);nt.links.new([n for n in nt.nodes if n.type=='BUMP'][0].outputs[0],bu.inputs['Normal']);nt.links.new(bu.outputs[0],b.inputs['Normal'])
    def pas_(L):return np.concatenate([np.linspace(a,b_,n,endpoint=False) for a,b_,n in L]+[[L[-1][1]]])
    xs=pas_([(-170,-10,220),(-10,-2.4,130),(-2.4,2.6,200),(2.6,10,130),(10,170,220)]);ys=pas_([(-9,62,1420),(62,120,240),(120,460,300)]);X,Y=np.meshgrid(xs,ys);Z0=HH(X,Y)
    # le sol en deux morceaux : tout, sauf la bande où la boule laisse sa trace
    i0,i1=np.searchsorted(xs,[-2.4,2.6]);j1=np.searchsorted(ys,62);nx=len(xs);jj,ii=np.meshgrid(np.arange(len(ys)-1),np.arange(nx-1),indexing='ij');ok=~((ii>=i0)&(ii<i1)&(jj<j1));k=(jj*nx+ii)[ok];obj('sable',np.stack([X,Y,Z0],-1).reshape(-1,3),np.stack([k,k+1,k+nx+1,k+nx],1),M)
    bx,by=X[:j1+1,i0:i1+1],Y[:j1+1,i0:i1+1];bz=Z0[:j1+1,i0:i1+1];bande=grille('bande',xs[i0:i1+1],ys[:j1+1],bz.copy(),M);bord=np.clip(np.minimum(bx-xs[i0],xs[i1]-bx)/.3,0,1)
    # avancée de la boule : y(t)
    KY=[(11.2,(5.5,)),(12.2,(8.2,)),(14,(12.6,)),(15.4,(17.4,)),(16,(20.,))]
    def px_(y):return float(cx(np.array(y)))-.25
    def pos(t):y=cle(KY,t)[0];x=px_(y);return Vector((x,y,h(x,y)+R-.17))
    TY=np.linspace(-9,58,700);TX=np.array([px_(y) for y in TY]);brume(.0019,'#FFC39A',.55,((900,700,120),(0,250,30)));P0=bo(R,300);P1=bo(.26,70);EXPO[0]=.25
    CA=[(11.2,(0,9,13,0,-.16,36)),(12.2,(0,9,13,0,-.16,36)),(13.9,(-7,10,20,.02,-.24,33)),(15.2,(0,9,13,0,-.16,36)),(16,(0,9,13,0,-.16,36))]
    def anime(t):
        p=pos(t);P0(p,mix(.60,1,ss(14.2,15.2,t)));y=p.y;jd=np.interp(by[:,0],TY,TX)[:,None];q=np.where(by<=y,np.abs(bx-jd),np.hypot(bx-p.x,by-y))
        z=bz+bord*(-.20*np.exp(-(q/.36)**4)+.05*np.exp(-((q-.62)/.15)**2));bande.data.vertices.foreach_set('co',np.stack([bx,by,z],-1).reshape(-1).astype('f4'));bande.data.update()
        u=s5(12.9,15.0,t);P1(p+Vector((mix(9,1.35,u),mix(26,.5,u),mix(5,.35,u)+.15*sin(t*3))),1 if t>12.92 else 0)
        if t<=12.92:P1(p-Vector((0,0,60)),0)
        c=cle(CA,t);pc=filme(p,R,*c);dof(True,(p-pc).length,4.5)
if NOM=='prairie':
    R=.40;d=soleil(math.radians(7),math.radians(14),4.2,'#FFB868',1.2);ciel([(0,'#F2B27C'),(.06,'#EFA67E'),(.20,'#C58FA0'),(.45,'#6F86BE'),(1,'#2F4C92')],.62,(tuple(d),'#FFB45E',1.6,60))
    xs,ys=np.linspace(-34,34,240),np.linspace(-7,110,420);X,Y=np.meshgrid(xs,ys);HH=lambda X,Y:1.7*bruit2(X+200,Y+200,.045,7,2);grille('sol',xs,ys,HH(X,Y),mat('terre','#3A3A1C',1));h=lambda x,y:float(HH(np.array([[x]],'f8'),np.array([[y]],'f8'))[0,0]);px_=lambda y:.25+.30*np.sin(y*.42)
    gm=[]
    for i,(c,e) in enumerate((('#7E8F3A','#B5B24C'),('#9AA04A','#D9C56A'),('#5F7A34','#8FA044'))):
        M=mat('h%d'%i,c,.55);nt=M.node_tree;b=nt.nodes['Principled BSDF'];o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0];tr=nt.nodes.new('ShaderNodeBsdfTranslucent');tr.inputs['Color'].default_value=srgb(e);mx=nt.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.5;nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs['Surface']);gm.append(M)
    epi=mat('epi','#D8BE7C',.6)
    def brins(nom,n,x0,x1,y0,y1,hm,w,epis):
        x=rg.uniform(x0,x1,n);y=y0+(y1-y0)*rg.random(n);ok=np.abs(x-px_(y))>.50+.12*rg.random(n);x,y=x[ok],y[ok];n=len(x);z=HH(x[None],y[None])[0];pr=np.clip((np.abs(x-px_(y))-.5)/1.2,0,1);H_=hm*(.55+.6*rg.random(n))*(.62+.38*pr);a=rg.uniform(0,2*pi,n);cou=.25+.45*rg.random(n);px=np.cos(a)*cou+.22+.0;py=np.sin(a)*cou;px=px+np.sign(x-px_(y))*(1-pr)*.35;K=6;wx,wy=-np.sin(a)*w,np.cos(a)*w;P=np.zeros((n,K,2,3))
        for k,u in enumerate(np.linspace(0,1,K)):
            cx_=x+px*H_*u**2*.75;cy=y+py*H_*u**2*.75;cz=z+H_*(u-.18*u*u*cou);e=(1-u**1.6)*.5+.02;P[:,k,0]=np.stack([cx_-wx*e,cy-wy*e,cz],-1);P[:,k,1]=np.stack([cx_+wx*e,cy+wy*e,cz],-1)
        b=(np.arange(n)[:,None]*K*2+np.arange(K-1)[None]*2).ravel();o=obj(nom,P.reshape(-1,3),np.stack([b,b+1,b+3,b+2],1));[o.data.materials.append(m) for m in gm];o.data.polygons.foreach_set('material_index',np.repeat(rg.integers(0,3,n),K-1));o.data.update()
        t=P[:,-1].mean(1);t=t[rg.random(n)<epis];m=len(t);V=np.stack([t+np.stack([np.full(m,cos(j*1.2566)*.018*rr)+zz*.05,np.full(m,sin(j*1.2566)*.018*rr),np.full(m,zz*.17-.03)],-1) for zz,rr in((0,.3),(.25,1),(.6,.85),(1,.1)) for j in range(5)],1).reshape(-1,3);obj(nom+'e',V,np.concatenate([np.stack([np.arange(m)*20+k*5+j,np.arange(m)*20+k*5+(j+1)%5,np.arange(m)*20+k*5+5+(j+1)%5,np.arange(m)*20+k*5+5+j],-1) for k in range(3) for j in range(5)]),epi)
    def brins2():      # herbe courte sous la boule
        n=26000;y=rg.uniform(-6,30,n);x=px_(y)+rg.uniform(-.55,.55,n);z=HH(x[None],y[None])[0];a=rg.uniform(0,6.28,n);H_=.07+.09*rg.random(n);w=.007;V=np.stack([np.stack([x-w*np.cos(a),y-w*np.sin(a),z],-1),np.stack([x+w*np.cos(a),y+w*np.sin(a),z],-1),np.stack([x+.05*np.sin(a),y+.05*np.cos(a),z+H_],-1)],1).reshape(-1,3);k=np.arange(n)*3;o=obj('ras',V,np.stack([k,k+1,k+2],1));[o.data.materials.append(m) for m in gm];o.data.polygons.foreach_set('material_index',rg.integers(0,3,n));o.data.update()
    brins('pres',90000,-3.6,3.9,-6,30,.62,.012,.10);brins('mil',70000,-13,13,2,48,.75,.022,.16);brins('loin',80000,-32,32,36,105,.85,.06,.10)
    pet=mat('coq','#E2412A',.6);tg=mat('tige','#66752F',.7)
    for i in range(660):
        yy=rg.uniform(-3,22) if i<260 else rg.uniform(-3,55);xx=float(px_(yy))+rg.choice([-1,1])*(1.0+rg.random()**1.7*(2.6 if i<260 else 5+yy*.14));hh=rg.uniform(.72,1.02);z=h(xx,yy);V=[];n=14;rr=rg.uniform(.070,.105);a0=rg.uniform(0,6);tx=rg.uniform(-.35,.35)
        for k in range(5):
            u=k/4
            for q in range(n):a=q/n*2*pi;R_=rr*(u**.6)*(1+.14*sin(4*a+a0));V.append((R_*cos(a),R_*sin(a),rr*u**1.7+.012*sin(7*a+a0)*u+tx*R_*cos(a)))
        o=obj('c',V,[(k*n+q,k*n+(q+1)%n,(k+1)*n+(q+1)%n,(k+1)*n+q) for k in range(4) for q in range(n)],pet);o.location=(xx,yy,z+hh);u6=[(.006*cos(a),.006*sin(a),zz) for zz in(-hh,0) for a in(0,2.1,4.2)];g=obj('t',u6,[(0,1,4,3),(1,2,5,4),(2,0,3,5)],tg);g.location=(xx,yy,z+hh)
    for (yy,hh,c,sd_) in((125,8,'#6E6B57',3),(190,20,'#8B7C7C',5),(300,40,'#A08E9C',8)):
        x_=np.linspace(-220,220,300);pr=hh*(.35+.9*bruit2(x_[None]+300,np.full((1,300),yy*1.),.022,sd_,4)[0]);obj('col',[(float(a),yy,-4) for a in x_]+[(float(a),yy+hh*.6,float(b_)) for a,b_ in zip(x_,pr)],[(k,k+1,301+k,300+k) for k in range(299)],mat('col%d'%yy,c,1))
    brume(.010,'#FFD9A8',.6,((160,240,16),(0,90,6)));P0=bo(R,60);EXPO[0]=.1
    # ceux qui la rejoignent : une lueur, puis dix, puis cent
    lm,_=lueur('ami','#FFC46A',9);AM=[]
    for i in range(110):
        r=(.13 if i==0 else rg.uniform(.010,.022) if i>14 else rg.uniform(.03,.055));bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r);o=bpy.context.object;o.data.materials.append(lm);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));t0=14.0 if i==0 else (15.4+rg.random()*1.0 if i<15 else 16.2+rg.random()*2.2);a=rg.uniform(0,2*pi);rr=rg.uniform(1.0,3.4) if i else 1.05;AM.append((o,t0,a if i else 2.6,rr,rg.uniform(.35,2.5) if i else .75,rg.uniform(0,6),rg.uniform(2.5,7),rg.choice([-1,1])))
    KY=[(14.6,(1.2,)),(15.4,(3.6,)),(17,(9.,)),(19.4,(17.4,)),(20,(19.6,))]
    def pos(t):y=cle(KY,t)[0];x=float(px_(y));return Vector((x,y,h(x,y)+R+.03))
    CA=[(14.6,(0,9,13,0,-.16,36)),(15.7,(0,9,13,0,-.16,36)),(17.2,(2.5,7,14.5,.03,-.20,38)),(18.7,(0,9,13,0,-.16,36)),(20,(0,9,13,0,-.16,36))]
    def anime(t):
        p=pos(t);P0(p,(1+.05*sin(t*5))*mix(1,1.1,ss(15,17,t)))
        for o,t0,a,rr,z,ph,v,sg in AM:
            u=ss(0,1.8,t-t0);ang=a+t*.35*sg;q=Vector((cos(ang)*rr,sin(ang)*rr*1.2+.4,z+.18*sin(t*1.6+ph)));loin=Vector((cos(a)*v*1.4,6+v*1.5,-.5));o.location=p+loin.lerp(q,u);o.scale=[max(.001,ss(0,.6,t-t0))]*3;o.hide_render=t<t0
        c=cle(CA,t);pc=filme(p,R,*c);dof(True,(p-pc).length,3.2)
if NOM=='escalier':
    R=.40;d=soleil(math.radians(34),math.radians(-128),6.2,'#FFD39A',.5);ciel([(0,'#CBE0EC'),(.22,'#6FAEDD'),(.6,'#2F7CC8'),(1,'#1F5FB0')],.85)
    P=mat('chaux','#F4E7D3',.9,bruit=(.7,'#E8D3B6',.35),bosse=[(6,.16,.04),(70,.10,.006)]);P2=mat('terre','#E8925F',.9,bruit=(.7,'#D67B4A',.35),bosse=[(6,.16,.04),(70,.10,.006)]);P3=mat('bleu','#25407A',.85,bosse=[(6,.16,.04),(70,.10,.006)])
    def mur(x,y,z,l,e,h_,trous,m,rot=0):
        cu=bpy.data.curves.new('mur','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=e/2;cu.bevel_depth=.03;cu.bevel_resolution=3
        def sp(pts):
            s=cu.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=True
            for q,pt in zip(s.points,pts):q.co=(pt[0],pt[1],0,1)
        sp([(-l/2,0),(l/2,0),(l/2,h_),(-l/2,h_)])
        for tx,w,n in trous:sp([(tx-w/2,.001),(tx+w/2,.001)]+[(tx+w/2*cos(a),n+w/2*sin(a)) for a in np.linspace(0,pi,48)])
        o=bpy.data.objects.new('mur',cu);S.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(pi/2,0,rot);cu.materials.append(m)
    boite('sol',(60,90,1),(0,20,-.5),P,0);n=16;NZ=[]
    for i in range(n):
        boite('m',(3.6,.62,.30*(i+1)),(.2,5.2+i*.62,.15*(i+1)),P,.025);m,k=lueur('nez%d'%i,'#FF9A3C',0);NZ.append(k);boite('nz',(3.44,.012,.035),(.2,5.2+i*.62-.311,.30*(i+1)-.075),m,0)
    zt=.30*n;YH=5.2+n*.62;boite('pal',(9,14,zt),(.2,YH+6.69,zt/2),P,.03);mur(.2,YH+7.0,zt,9,1.0,8.6,[(0,3.0,3.4)],P2);mur(-4.2,9,0,13,1.0,9.5,[(-3.6,2.4,3.2),(0,2.4,4.6),(3.6,2.4,5.8)],P2,pi/2);mur(5.4,11,0,16,1.0,12,[(-4.5,2.6,4.0),(1.,2.6,6.6)],P,pi/2);boite('t1',(4.4,4.4,17),(-6.3,24,8.5),P,.05);boite('t2',(3.6,3.6,22),(5.6,31,11),P3,.05);mur(.2,36,0,16,1.4,15,[(0,5,6.5)],P,0)
    P0=bo(R,60);EXPO[0]=-.15;T0=25.5;X0=.25;SU=[];IV2=mat('amis','#F6E9D2',.5,em='#FFC98A',ek=.30)
    for dx,re in((-1.05,.62),(1.0,1.13),(-.55,1.62),(1.25,2.1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.27);o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(IV2);SU.append((o,dx,re))
    def sol_(i):return (0,3.4) if i<0 else (.30*(i+1),5.2+i*.62)
    def pos(t):
        if t<T0-.5:u=cl((t-24.0)/(T0-.5-24.0));return Vector((X0,mix(.2,3.4,u),R))
        k=(t-T0)/.5;i=math.floor(k);f=k-i
        if i>=n-1:v=min(t,34.6)-(T0+(n-1)*.5);return Vector((X0-.05*ss(0,1,v),5.2+(n-1)*.62+1.24*v+1.5*v*v,zt+R))
        a,b_=sol_(i),sol_(i+1);return Vector((X0,mix(a[1],b_[1],f),mix(a[0],b_[0],f)+R+1.55*f*(1-f)))
    def doux(t):w=[(j*.09,math.exp(-j*j/9)) for j in range(-7,8)];s=sum(q for _,q in w);v=Vector((0,0,0));[v.__iadd__(pos(t+e)*(q/s)) for e,q in w];return v
    CA=[(24,(0,9,13,0,-.16,36)),(24.9,(0,9,13,0,-.16,36)),(27,(7,4,20,-.05,-.28,34)),(30.5,(-7,6,20,.05,-.24,34)),(33.2,(0,8,14,0,-.18,36)),(33.9,(0,9,13,0,-.16,36)),(35,(0,9,13,0,-.16,36))]
    def anime(t):
        p=pos(t);im=math.exp(-((t-T0)%.5)*8) if T0<=t<T0+n*.5 else 0;P0(p,1+.35*im)
        for i,k in enumerate(NZ):e=t-(T0+i*.5);k.default_value=0 if e<0 else 3.2+9*math.exp(-e*3)
        for o,dx,re in SU:v=pos(t-re);o.location=(X0+dx,v.y,v.z-R+.27)
        c=cle(CA,t);q=doux(t);pc=filme(q,R,*c);dof(True,(q-pc).length,5)
if NOM=='hemi':
    R=.80;d=soleil(math.radians(20),math.radians(-58),5.6,'#FFC07E',.6);ciel([(0,'#F6C9A2'),(.10,'#EBB3A2'),(.30,'#9FA3CC'),(.65,'#4A78BE'),(1,'#2458A6')],.8,(tuple(d),'#FFC98E',.8,20))
    P=mat('chaux','#F4E7D3',.9,bruit=(.7,'#E8D3B6',.35),bosse=[(6,.16,.04),(70,.10,.006)]);P2=mat('terre','#E8925F',.9,bruit=(.7,'#D67B4A',.35),bosse=[(6,.16,.04),(70,.10,.006)]);OV=mat('or','#D9A550',.38,.85);BO=mat('bois','#6B2C17',.38,bruit=(2.2,'#4E1D0F',.3),bosse=[(14,.10,.01)]);VE=mat('velours','#B3162A',.75,sheen=.8,bosse=[(60,.10,.006)]);k=.36;LI=[(9.5,5,2),(16.5,9,6),(23.5,13,3)]
    def anneau(r0,r1,z0,z1,m,a0=-.10,a1=pi+.10,n=128):
        pr=[(r0,z0),(r0,z1-.05),(r0+.05,z1),(r1-.05,z1),(r1,z1-.05),(r1,z0)];V=[(-r*cos(a),r*sin(a),z) for a in np.linspace(a0,a1,n) for r,z in pr];F=[(i*6+j,i*6+j+1,i*6+j+7,i*6+j+6) for i in range(n-1) for j in range(5)];F+=[tuple(range(5,-1,-1)),tuple((n-1)*6+j for j in range(6))];return obj('an',V,F,m,False)
    bpy.ops.mesh.primitive_cylinder_add(radius=13.5,depth=1.6,location=(0,0,-.8),vertices=160);bpy.context.object.data.materials.append(P);boite('allee',(5,62,1.6),(0,-42.6,-.815),P,.05);PL=[]
    for j,(R_,n,g) in enumerate(LI):
        r_=R_*k;z=.55+j*.85;anneau(r_-1.15,r_+1.37,0,z,BO);anneau(r_-1.17,r_+1.37,z-.10,z+.012,OV);anneau(r_-1.10,r_+1.37,z,z+.02,P)
        for i in range(n):
            a=pi*i/(n-1);x,y=-r_*cos(a),r_*sin(a);bpy.ops.mesh.primitive_torus_add(major_radius=.66,minor_radius=.055,location=(x,y,z+.03),major_segments=64,minor_segments=12);o=bpy.context.object;o.data.materials.append(OV);o.data.polygons.foreach_set('use_smooth',[True]*768)
            fx=lambda u,rr,zz:(-(r_+rr)*cos(a+u/(r_+rr)),(r_+rr)*sin(a+u/(r_+rr)),z+zz);V=[];F=[];m_=17      # le fauteuil : un dossier de velours arrondi, liseré d'or
            for g_,(ep,dz,mm) in enumerate(((.20,0,VE),(.10,.05,OV))):
                V=[];F=[]
                for q in range(m_):
                    u=-.80+1.6*q/(m_-1);hh=(.55+1.05*(1-abs(u/.80)**3.2)**.55)+dz;b0=.90+.0*g_-.25*(u/.8)**2+(0 if g_==0 else .055)
                    V+=[fx(u,b0,0),fx(u,b0,hh),fx(u,b0+ep,hh),fx(u,b0+ep,0)]
                for q in range(m_-1):
                    for w in range(3):F.append((q*4+w,q*4+w+1,q*4+w+5,q*4+w+4))
                F+=[(0,1,2,3),((m_-1)*4+3,(m_-1)*4+2,(m_-1)*4+1,(m_-1)*4)];fo=obj('faut',V,F,mm);md=fo.modifiers.new('b','BEVEL');md.width=.03;md.segments=2
            if j==0 and i==2:MOI=Vector((x,y,z+R-.02));continue
            M=mat('bl%d_%d'%(j,i),'#D9A550' if i==g else '#F3E8D6',.38 if i==g else .55,.85 if i==g else 0,em='#FFB040' if i==g else '#FFD9A0',ek=0);bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=R,location=(x,y,z+R-.02));o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(M);PL.append((o,Vector((x,y,z+R-.02)),len(PL),M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],hypot(x,y-MOI.y) if 'MOI' in globals() else hypot(x,y-3.42)))
    def colonne(x,y):
        bpy.ops.mesh.primitive_cone_add(radius1=.56,radius2=.47,depth=8.0,location=(x,y,4.5),vertices=48);o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[len(p_.vertices)<5 for p_ in o.data.polygons]);o.data.materials.append(P)
        for zz,r1,r2,h_,mm in((.25,.80,.80,.5,P),(.60,.70,.60,.2,OV),(8.25,.49,.74,.55,OV),(8.70,.86,.86,.35,P)):bpy.ops.mesh.primitive_cone_add(radius1=r1,radius2=r2,depth=h_,location=(x,y,zz),vertices=48);bpy.context.object.data.materials.append(mm);md=bpy.context.object.modifiers.new('b','BEVEL');md.width=.04;md.segments=2
    for i in range(15):a=pi*i/14;colonne(-11.6*cos(a),11.6*sin(a))
    anneau(10.9,12.3,8.85,10.5,P);anneau(10.75,12.4,10.45,10.75,OV);anneau(10.84,12.3,8.85,9.0,OV)
    anneau(11.05,11.4,0,3.5,BO);anneau(10.95,11.5,3.45,3.65,OV);anneau(10.98,11.4,.0,.35,OV)
    PO=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'serif-r.ttf'));TX_='RÉPUBLIQUE FRANÇAISE'
    LG=[]
    for ch in TX_:
        c_=bpy.data.curves.new('g','FONT');c_.body=ch;c_.font=PO;c_.size=1.18;c_.extrude=.05;c_.align_x='CENTER';o=bpy.data.objects.new('g',c_);S.collection.objects.link(o);c_.materials.append(OV);bpy.context.view_layer.update();LG.append((o,max(o.dimensions.x,.42 if ch==' ' else 0)+.20))
    tot=sum(w for _,w in LG);u=-tot/2
    for o,w in LG:a=pi/2+(u+w/2)/10.9;o.location=(-10.86*cos(a),10.86*sin(a),9.34);o.rotation_euler=(pi/2,0,pi/2-a);u+=w
    xs=np.linspace(-300,300,460);ys=np.linspace(-90,500,460);X,Y=np.meshgrid(xs,ys);Z=-26+20*bruit2(X+700,Y+300,.022,4,5)**1.2+5*np.abs(np.sin(bruit2(X+300,Y+300,.05,6,3)*9));cln=mat('nuage','#FFFFFF',1,sss=1);cln.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(4,4,4);cln.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value=2;grille('nu',xs,ys,Z,cln)
    brume(.0010,'#FFD9BE',.5,((700,700,60),(0,250,0)));P0=bo(R,140);TP=40.
    KY=[(33.4,(-34,)),(34.3,(-29,)),(37.4,(-7.0,)),(39.0,(-3.5,)),(TP-.62,(-3.0,))]
    def pos(t):
        if t<TP-.62:return Vector((0,cle(KY,t)[0],R))
        f=cl((t-TP+.62)/.62);a=Vector((0,-3.0,R));p=a.lerp(MOI,f);p.z+=4*1.5*f*(1-f);return p
    CA=[(33.4,(0,9,13,0,-.16,36)),(34.2,(0,9,13,0,-.16,36)),(37.4,(3,18,26,0,-.32,30)),(40,(0,21,24,0,-.22,30)),(41.2,(0,22,23.4,0,-.18,30))]
    HC=Vector((0,4.23,2.0));HD=57.
    def anime(t):
        p=pos(t);e=t-TP;P0(p,1+(2.2*math.exp(-e*2.2) if e>0 else .05*sin(t*5)))
        for o,F_,n_,q,di in PL:
            t0=34.9+3.5*((n_*7)%26)/26;f=cl((t-t0)/1.0);a_=Vector((F_.x*.45,-15,R+.1));w=a_.lerp(F_,f);w.z+=4*3.2*f*(1-f);o.location=w;o.hide_render=f<=0;u=e-.10-di*.085;v0=.28+1.3*math.exp(-max(0,t-t0-1)*4)*(f>=1);q.default_value=v0 if u<0 else (.62+1.9*math.exp(-u*3))
        v=p.copy();c=cle(CA,t);filme(Vector((v.x,mix(v.y,MOI.y,ss(39,40.4,t)),mix(R,MOI.z,ss(39,40.4,t)))),R,*c);g=s5(41.0,45.2,t)
        if g>0:      # la caméra s'élève jusqu'à la verticale : on lit le logo
            a=CM.location.copy();ra=(a-HC);el0=math.atan2(ra.z,-ra.y);d0=math.hypot(ra.z,ra.y);el=mix(el0,pi/2,g);dd=math.exp(mix(math.log(d0),math.log(HD),g));CM.location=HC+Vector((ra.x*(1-g),-cos(el)*dd,sin(el)*dd));e0=CM.rotation_euler.x;CM.rotation_euler=(mix(e0,0,g),0,CM.rotation_euler.z*(1-g));co.lens=mix(co.lens,36,g)
        dof(False)
        if t>45.5:
            from bpy_extras.object_utils import world_to_camera_view as W2;bpy.context.view_layer.update();print('REPERE',[tuple(round(z,5) for z in W2(S,CM,Vector((s_*23.5*k,0,.55+1.7+R)))) for s_ in(-1,1)])
a,b,s=[int(x) for x in TR.split(':')];os.makedirs(OUT,exist_ok=True);T1=time.time()
for f in range(a,b,s):
    q=f'{OUT}/{f:05d}'
    if os.path.exists(q+'.ok'):continue
    anime(f/60);S.frame_set(f);S.render.filepath=q+'.exr';bpy.ops.render.render(write_still=True);open(q+'.ok','w').write(str(EXPO[0]));print('IMAGE',f,round(time.time()-T1,1),flush=True)
