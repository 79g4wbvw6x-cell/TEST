"""Le champ de coquelicots, 8,4 s à 15,2 s : on sort du rouge d'un pétale, on suit la boule, on monte dans les nuages."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from plan import *
t0,t1=8.4,15.2;R=.36
def relief(x,y):return .22*np.sin(x*.21+1)*np.cos(y*.17)+.10*np.sin(x*.6+y*.45)+.35*np.sin(y*.045+.5)
ch=lambda y:.35*np.sin(y*.33)
X,Y=np.meshgrid(np.linspace(-110,110,320),np.linspace(-12,260,380),indexing='ij');dx=np.abs(X-ch(Y));Z=relief(X,Y)-.05*np.exp(-(dx/.4)**2)+.018*np.sin(X*5.1+Y*1.3)*np.sin(Y*4.3);SO=matiere('grass_path_2',1.7,rug=(.7,1),bosse=.03,val=.85,teinte='#E2C49A');tissu(np.stack([X,Y,Z],-1),'sol',SO)
def vert(col,tr,nom):
    M=bpy.data.materials.new(nom);M.use_nodes=True;nt=M.node_tree;N=nt.nodes;L=nt.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');o=next(n for n in N if n.type=='OUTPUT_MATERIAL');oi=N.new('ShaderNodeObjectInfo');h=N.new('ShaderNodeHueSaturation');h.inputs['Color'].default_value=hexa(col);m=N.new('ShaderNodeMapRange');m.inputs[3].default_value=.55;m.inputs[4].default_value=1.35;L.new(oi.outputs['Random'],m.inputs[0]);L.new(m.outputs[0],h.inputs['Value']);L.new(h.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;t=N.new('ShaderNodeBsdfTranslucent');t.inputs[0].default_value=hexa(tr);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.45;L.new(b.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return M
HE=[vert('#4E6424','#8FA03A','h1'),vert('#6B7A34','#A8AC4C','h2'),vert('#9A8A54','#CDB26E','h3')];EP=vert('#A89468','#D8BE86','epi');TI=vert('#4C5C2A','#8A9A44','tige')
def vent(o,amp,ph):      # la touffe se balance : une forme, animée
    me=o.data;n=len(me.vertices);co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);o.shape_key_add(name='b');k=o.shape_key_add(name='v');d=co.copy();h=np.clip(co[:,2],0,None);d[:,0]+=amp*h**1.7;d[:,1]+=amp*.35*h**1.7;d[:,2]-=amp*amp*.3*h;k.data.foreach_set('co',d.ravel())
    k.slider_min=-2;k.slider_max=2
    for f in range(int(t0*60)-6,int(t1*60)+8,6):t=f/60;k.value=.45+.55*sin(t*2.1+ph)+.25*sin(t*4.7+ph*2.3);k.keyframe_insert('value',frame=f)
def touffe(n,h,l,ep,i):
    V=[];F=[];K=7;mi=[]
    for q in range(n):
        x0,y0=rg.normal(0,.13,2);a=rg.uniform(0,2*pi);H_=h*rg.uniform(.55,1.15);c=rg.uniform(.05,.55);w=l*rg.uniform(.7,1.3);b=len(V);m=int(rg.choice(3,p=(.50,.33,.17)))
        for k in range(K):u=k/(K-1);r=c*H_*u**2.2;la=w*(1-u**1.5)*.5+.0006;px,py,pz=x0+r*cos(a),y0+r*sin(a),H_*(u-.22*c*u**3);V+=[(px-la*sin(a),py+la*cos(a),pz),(px+la*sin(a),py-la*cos(a),pz)]
        for k in range(K-1):F.append((b+2*k,b+2*k+1,b+2*k+3,b+2*k+2));mi.append(m)
        if rg.random()<ep:      # épi
            tx,ty,tz=x0+c*H_*cos(a),y0+c*H_*sin(a),H_*(1-.22*c);L_=rg.uniform(.045,.085);b=len(V)
            for k in range(6):
                u=k/5;rr=.0042*sin(pi*(u*.86+.1))**.7
                for j in range(6):V.append((tx+.25*L_*u*cos(a)+rr*cos(j*pi/3+k*.5),ty+.25*L_*u*sin(a)+rr*sin(j*pi/3+k*.5),tz-.01+L_*u))
            for k in range(5):
                for j in range(6):F.append((b+k*6+j,b+k*6+(j+1)%6,b+k*6+6+(j+1)%6,b+k*6+6+j));mi.append(3)
    o=mail('touffe',V,F,ang=180);[o.data.materials.append(m) for m in HE+[EP]];o.data.polygons.foreach_set('material_index',mi);vent(o,.16,i*1.3);return groupe([o],'touffe%d'%i)
PR=bpy.data.materials.new('petale');PR.use_nodes=True;nt=PR.node_tree;N=nt.nodes;L=nt.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');uv=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(26,1.5,1);L.new(uv.outputs['UV'],mp.inputs[0]);no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2;no.inputs['Detail'].default_value=7;L.new(mp.outputs[0],no.inputs[0]);se=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs['UV'],se.inputs[0]);cr=N.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.0;e[0].color=hexa('#1A0405');e[1].position=.30;e[1].color=hexa('#C4160E');q=e.new(1.);q.color=hexa('#DE2A14');L.new(se.outputs['Y'],cr.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.30;L.new(cr.outputs[0],mx.inputs[6]);L.new(no.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.55;b.inputs['Sheen Weight'].default_value=.12;bu=N.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.002;bu.inputs['Strength'].default_value=.7;L.new(no.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal']);tr=N.new('ShaderNodeBsdfTranslucent');L.new(mx.outputs[2],tr.inputs[0]);xs=N.new('ShaderNodeMixShader');xs.inputs[0].default_value=.55;L.new(b.outputs[0],xs.inputs[1]);L.new(tr.outputs[0],xs.inputs[2]);L.new(xs.outputs[0],next(n for n in N if n.type=='OUTPUT_MATERIAL').inputs[0])
NO=bpy.data.materials.new('coeur');NO.use_nodes=True;next(n for n in NO.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=hexa('#1C1712')
def coquelicot(i,ouv,H_):
    O=[];cb=rg.uniform(-.05,.05,2)
    for k in range(4):      # pétales froissés, deux dehors, deux dedans
        n,m=40,64;u=np.linspace(0,1,n);v=np.linspace(-1,1,m);U,V=np.meshgrid(u,v,indexing='ij');ph=rg.uniform(0,6,4);L_=.058*(1 if k%2 else .92);w=1.42*(1 if k%2 else 1.1);a=k*pi/2+rg.normal(0,.12);rr=L_*U**.75*(1-.20*np.abs(V)**3*U+.045*np.sin(V*5+ph[0])*U**4+.018*np.sin(V*23+ph[1])*U**6+.010*np.sin(V*41+ph[2])*U**8);el=ouv*(1.18-.55*U)*U**.35+.22*U**3*np.sin(V*3+ph[2]);x=rr*np.cos(el);z=L_*np.sin(el)*U**.9*1.05+.0030*np.sin(V*11+ph[3]+U*5)*U**2+.0016*np.sin(V*29+U*13+ph[1])*U**1.5+.0011*np.sin(V*53-U*21)*U;P=np.stack([x*np.cos(a+V*w),x*np.sin(a+V*w),z+(0 if k%2 else .003)],-1);o=tissu(P,'pet',PR,np.stack([(V+1)/2,U],-1),ang=180);O.append(o)
    c=tour([(0,.0),(.007,.002),(.0095,.010),(.008,.017),(.011,.019),(.0,.021)],'coeur',TI,16);O.append(c)
    V=[];F=[]
    for j in range(46):a=rg.uniform(0,2*pi);r=rg.uniform(.012,.021);z=rg.uniform(.010,.020);b_=len(V);V+=[(.007*cos(a),.007*sin(a),.003),(.007*cos(a+.1),.007*sin(a+.1),.003),(r*cos(a),r*sin(a),z)]+[(r*cos(a)+.0016*cos(q),r*sin(a)+.0016*sin(q),z+.0014*(q>2)) for q in(0,1.6,3.1,4.7)];F+=[(b_,b_+1,b_+2),(b_+3,b_+4,b_+5,b_+6)]
    O.append(mail('eta',V,F,NO))
    for o in O:o.data.transform(Matrix.Translation((cb[0],cb[1],H_))@Matrix.Rotation(rg.uniform(.05,.35),4,'X'));
    z=np.linspace(0,1,12);t=np.linspace(0,2*pi,7);G=np.array([[(cb[0]*q**2+.0028*cos(a),cb[1]*q**2+.0028*sin(a),H_*q) for a in t] for q in z]);O.append(tissu(G,'tige',TI,ang=180))
    J=O[0]
    with bpy.context.temp_override(active_object=J,selected_editable_objects=O,object=J,selected_objects=O):bpy.ops.object.join()
    vent(J,.10,i*1.7+.4);return J
def graine(i,H_,bouton):      # capsules de graines et boutons penchés
    O=[]
    if bouton:
        t=np.linspace(0,1,20);L_=np.stack([.05*np.clip(t-.6,0,1)**1.2*2.6,0*t,H_*np.minimum(t*1.12,1)-.10*np.clip(t-.86,0,1)*4*(t>.86)],-1);b_=tour([(0,-.020)]+[(.0085*sin(pi*u)**.6,-.02+.036*u) for u in np.linspace(.04,.96,12)]+[(0,.016)],'bouton',TI,16);b_.data.transform(Matrix.Translation(L_[-1]))
    else:
        t=np.linspace(0,1,12);L_=np.stack([.03*t**2,.01*t,H_*t],-1);b_=tour([(0,0),(.004,.001)]+[(.0095*sin(pi*(.12+u*.62))**.8,.002+.017*u) for u in np.linspace(0,1,9)]+[(.0112,.020),(.010,.0225),(0,.0235)],'capsule',EP,16);b_.data.transform(Matrix.Translation(L_[-1]))
    a=np.linspace(0,2*pi,7);G=np.array([[p+np.array([.0017*cos(q),.0017*sin(q),0]) for q in a] for p in L_]);o=tissu(G,'tg',TI,ang=180)
    with bpy.context.temp_override(active_object=o,selected_editable_objects=[o,b_],object=o,selected_objects=[o,b_]):bpy.ops.object.join()
    vent(o,.10,i*1.1);return groupe([o],'graine%d'%i)
def scannees(nom,q,ech):      # vraies plantes photographiées, une collection par plante
    c=scan(nom);R_=[]
    for o in [o for o in c.objects if o.type=='MESH']:
        if not any(o.name.endswith(x) or x+'_LOD0' in o.name for x in q):continue
        me=o.data.copy();n=len(me.vertices);co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);W_=np.array(o.matrix_world.to_3x3());co=co@W_.T;co[:,:2]-=(co[:,:2].min(0)+co[:,:2].max(0))/2;co[:,2]-=np.percentile(co[:,2],1);co*=ech;me.vertices.foreach_set('co',co.ravel());me.update()
        for M in me.materials:      # les feuilles laissent passer le soleil
            nt=M.node_tree;b=next((x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if b is None or 'tr' in M:continue
            M['tr']=1;out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL');t=nt.nodes.new('ShaderNodeBsdfTranslucent');li=b.inputs['Base Color'].links
            if li:nt.links.new(li[0].from_socket,t.inputs[0])
            al=b.inputs['Alpha'].links;mx_=nt.nodes.new('ShaderNodeMixShader');mx_.inputs[0].default_value=.40;nt.links.new(b.outputs[0],mx_.inputs[1])
            if al:
                tp=nt.nodes.new('ShaderNodeBsdfTransparent');m2=nt.nodes.new('ShaderNodeMixShader');nt.links.new(al[0].from_socket,m2.inputs[0]);nt.links.new(tp.outputs[0],m2.inputs[1]);nt.links.new(t.outputs[0],m2.inputs[2]);nt.links.new(m2.outputs[0],mx_.inputs[2])
            else:nt.links.new(t.outputs[0],mx_.inputs[2])
            nt.links.new(mx_.outputs[0],out.inputs[0])
        k=lie(bpy.data.objects.new('p_'+o.name,me));R_.append(groupe([k],'s_'+o.name))
    print('SCAN',nom,len(R_),flush=True);return R_
TOU=[touffe(38,rg.uniform(.34,.52),.0044,.10,i) for i in range(7)]
CQ=[groupe([coquelicot(i,rg.uniform(.62,1.32),rg.uniform(.40,.66))],'coq%d'%i) for i in range(9)]
GR=[graine(i,rg.uniform(.38,.58),i%2) for i in range(4)]
G1=scannees('grass_medium_01',['large_a','large_b','large_c','mid_a','mid_b','mid_c'],1.35);G2=scannees('grass_medium_02',['_c','_d','_e'],1.25);HB=scannees('weed_plant_02',['_a','_b','_c'],1.1)+scannees('nettle_plant',['tall_a','tall_b','medium_a'],1.5)+scannees('celandine_01',['_a','_b','_c'],1.0)
def place(n,x0,x1,y0,y1,garde,pw=1.):x=rg.uniform(-1,1,n);x=np.sign(x)*np.abs(x)**pw*(x1-x0)/2+(x0+x1)/2;y=rg.uniform(y0,y1,n);k=np.abs(x-ch(y))>garde+rg.uniform(0,.22,n);x,y=x[k],y[k];return np.stack([x,y,relief(x,y)-.02],-1)
def taches(P,seuil,f=1.):      # rien n'est régulier dans un vrai champ : ça pousse par plaques
    x,y=P[:,0]*f,P[:,1]*f;v=np.sin(x*.9+1.3*np.sin(y*.5))*np.cos(y*.7+.8*np.sin(x*.4))+.5*np.sin(x*2.3+y*1.7);return P[v+rg.normal(0,.35,len(P))>seuil]
def zone(L,n1,n2,n3,ech,garde,seuil=-9,nom='z',inc=.06):
    for t in L:
        for n,b,p in((n1,(-4.5,4.5,-5,16),1),(n2,(-24,24,14,60),1.25),(n3,(-95,95,55,240),2.3)):
            if n:P=taches(place(n,*b,garde),seuil);seme(t,P,ech*p*rg.lognormal(0,.20,len(P)),nom,inc)
zone(TOU,1150,2300,1900,1.,.34);zone(G1,620,1300,1000,1.15,.20,-.5);zone(G2,300,900,700,1.1,.26,.0);zone(HB,130,150,0,1.1,.24,.3)
for t in G1[3:]+HB[:3]:P=place(260,-.5,.5,-4,20,.0);P[:,0]+=ch(P[:,1]);seme(t,P,rg.uniform(.25,.55,len(P)),'chemin')
zone(CQ,400,1700,4200,1.15,.34,-.15,'cq',.14);zone(GR,190,300,0,1.,.36,-.4,'gr',.12)
HX,HY=-.02,-1.0;hz=.62;her=coquelicot(99,.95,hz);her.location=(HX,HY,relief(HX,HY));her.scale=(1.25,)*3;her.shape_key_clear()
P_her=Vector((HX,HY,relief(HX,HY)+hz*1.25+.045))
def pos(t):y=cle([(8.2,(.9,)),(9.4,(3.2,)),(12,(8.6,)),(15.4,(16.0,))],t)[0];x=float(ch(y));return (x,y,float(relief(np.array(x),np.array(y)))+R-.03)
B,Lb=boule(R,pos(t0),boule_mat(.75,chaud=True),22,128);roule(B,Lb,pos,t0,t1,R)
AM=boule_mat(3.2,chaud=True,nom='ami')
for i in range(70):      # les autres lumières rejoignent la boule
    r=.085 if i<5 else rg.uniform(.010,.030);bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=r);o=bpy.context.object;lisse(o.data,180);o.data.materials.append(AM);a=rg.uniform(0,2*pi);td=10.8+i*.22 if i<5 else rg.uniform(11.4,14);rr=rg.uniform(.65,1.0) if i<5 else rg.uniform(.7,2.6);z=rg.uniform(.15,.6) if i<5 else rg.uniform(.2,2.0);ph=rg.uniform(0,6)
    for f in range(int(t0*60),int(t1*60)+4,3):
        t=f/60;u=ss(0,1.7,t-td);p=Vector(pos(t));an=a+t*.5;suit(o,'location',p+Vector((mix(7*cos(a),rr*cos(an),u),mix(9+3*sin(a),rr*sin(an)+.5,u),mix(.4,z+.10*sin(t*1.9+ph),u))),f)
im=bpy.data.images.load(PH+'/hdri/spruit_sunrise.hdr');w,h_=im.size;A=np.empty(w*h_*4,'f4');im.pixels.foreach_get(A);A=A.reshape(h_,w,4)[:,:,:3].sum(2);v_,u_=np.unravel_index(A.argmax(),A.shape);az=-((u_+.5)/w-.5)*2*pi;el=((v_+.5)/h_-.5)*pi;AZ=math.radians(101);print('SOLEIL',A.max(),math.degrees(el),flush=True)
ciel('spruit_sunrise',math.degrees(az-AZ),1.);soleil((-cos(AZ)*cos(el),-sin(AZ)*cos(el),-sin(el)),2.6,'#FFBE84',.6);brume(.0035,(0,120,7),(260,300,20),'#FFE6C8',.7)
pz=float(relief(0.,16.));nuages((0,18,22),160,7,2.0,plein=38.2)
Q=P_her
KC=[(8.4,(Q.x-.05,Q.y-.07,Q.z-.04, Q.x-.03,Q.y,Q.z, 90,.043,8)),(8.75,(Q.x-.06,Q.y-.20,Q.z+.03, Q.x-.02,Q.y+.8,Q.z-.02, 38,.20,2.8)),(9.7,(-.22,-2.5,1.22, .15,4,.62, 34,5.4,2.4)),(12,(ch(4.4)-.1,3.6,1.18, ch(9.5),9.6,.62, 35,5.0,2.2)),(13.4,(.0,6.6,1.5, .2,13.5,1.0, 33,5.6,2.4)),(14.3,(0,9.4,7.5, 0,21,7.6, 31,14,4)),(15.2,(0,15,37.4, 0,22,46, 30,40,8))]
l=bpy.data.lights.new('pe','AREA');l.size=.12;l.color=hexa('#FFD9B8')[:3];o=lie(bpy.data.objects.new('pe',l));o.location=(Q.x-.10,Q.y-.20,Q.z-.05);o.rotation_euler=(Vector((Q.x-.04,Q.y,Q.z))-o.location).to_track_quat('-Z','Y').to_euler()      # le rouge du fauteuil devient celui du pétale
for f in range(int(t0*60)-2,int(t0*60)+40):suit(l,'energy',.9*(1-ss(8.42,8.8,f/60)),f)
camera(KC,t0,t1);calcule(0)
