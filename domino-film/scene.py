"""Le domino. blender -b -P scene.py -- largeur samples dossier debut:fin[:pas]|t1,t2 (60 images/s)    (une plaine d'eau au lever du soleil, 29 dominos : 5 mm -> 426 m)"""
import sys,os;os.environ['VERT']='1';D0=os.path.dirname(os.path.abspath(__file__))+'/../mission-film/'
exec(compile(open(D0+'outils3d.py').read(),'o','exec'))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import temps as TP,time
AZ=20;N_=29;HT=[.005*1.5**i for i in range(N_)];LA,EP,GA=.50,.17,.42
# --- implantation : la file tourne très doucement, chaque domino à 0,42 fois sa hauteur du suivant
PO=[];x,y,th=0.,0.,0.
for i,h in enumerate(HT):
    d=Vector((math.sin(th),math.cos(th),0))
    if i:p=PO[-1][0]+d*(HT[i-1]*(EP+GA)*1.0)
    else:p=Vector((0,0,0))
    PO.append((p,th,d));th-=math.radians(.6)
def plat(n):S.render.resolution_x=n
# --- profondeur pour la brume
VL.use_pass_mist=True;fo.file_slots.new('z');fo.file_slots['z'].use_node_format=False;fo.file_slots['z'].format.file_format='OPEN_EXR';fo.file_slots['z'].format.color_depth='32';N.links.new(rl.outputs['Mist'],fo.inputs['z'])
RAC=bpy.data.objects.new('racine',None);S.collection.objects.link(RAC)
c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2;c.use_light_tree=False;c.adaptive_threshold=.08;S.render.use_motion_blur=False;c.sample_clamp_direct=12
def ciel(el,az,force):      # vrai ciel calculé (lever de soleil), voile de nuages hauts
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;T=w.node_tree;K=T.links.new;b=T.nodes['Background'];s=T.nodes.new('ShaderNodeTexSky');s.sky_type='NISHITA';s.sun_elevation=math.radians(el);s.sun_rotation=math.radians(az);s.sun_size=math.radians(.9);s.sun_intensity=.35;s.air_density=1.1;s.dust_density=1.6;s.ozone_density=2.2
    tc=T.nodes.new('ShaderNodeTexCoord');sp=T.nodes.new('ShaderNodeSeparateXYZ');K(tc.outputs['Generated'],sp.inputs[0])
    def m(op,a,b_=0,c_=0):
        z=T.nodes.new('ShaderNodeMath');z.operation=op
        for i,j in enumerate((a,b_,c_)):
            if isinstance(j,(int,float)):z.inputs[i].default_value=j
            else:K(j,z.inputs[i])
        return z.outputs[0]
    z=m('MAXIMUM',m('ADD',sp.outputs[2],.10),.02);co_=T.nodes.new('ShaderNodeCombineXYZ');K(m('DIVIDE',sp.outputs[0],z),co_.inputs[0]);K(m('DIVIDE',sp.outputs[1],z),co_.inputs[1])
    mp=T.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.55,1.25,1);mp.inputs['Rotation'].default_value=(0,0,.5);K(co_.outputs[0],mp.inputs[0]);n=T.nodes.new('ShaderNodeTexNoise');n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.56;n.inputs['Scale'].default_value=1.1;n.inputs['Distortion'].default_value=.6;K(mp.outputs[0],n.inputs['Vector'])
    q=T.nodes.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';K(n.outputs[0],q.inputs[0]);q.inputs[1].default_value=.50;q.inputs[2].default_value=.74;q.inputs[4].default_value=.8
    h=T.nodes.new('ShaderNodeMapRange');K(sp.outputs[2],h.inputs[0]);h.inputs[1].default_value=.02;h.inputs[2].default_value=.22;f=m('MULTIPLY',q.outputs[0],h.outputs[0])
    # couleur des nuages : chaude du côté du soleil, rosée ailleurs
    v=T.nodes.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';K(tc.outputs['Generated'],v.inputs[0]);a=math.radians(az);v.inputs[1].default_value=(math.sin(a),math.cos(a),.12);g=T.nodes.new('ShaderNodeMapRange');K(v.outputs['Value'],g.inputs[0]);g.inputs[1].default_value=.2;g.inputs[2].default_value=1
    r=T.nodes.new('ShaderNodeMix');r.data_type='RGBA';K(g.outputs[0],r.inputs['Factor']);r.inputs['A'].default_value=(1.6,1.5,2.1,1);r.inputs['B'].default_value=(9.5,5.0,2.7,1)
    x=T.nodes.new('ShaderNodeMix');x.data_type='RGBA';K(f,x.inputs['Factor']);K(s.outputs[0],x.inputs['A']);K(r.outputs['Result'],x.inputs['B']);K(x.outputs['Result'],b.inputs[0]);b.inputs[1].default_value=force
SOL={}
def sol(R):      # pierre mouillée par une pellicule d'eau ; motifs relayés d'une échelle à l'autre pendant que la caméra recule
    M=bpy.data.materials.new('sol');M.use_nodes=True;T=M.node_tree;K=T.links.new;b=T.nodes['Principled BSDF'].inputs;g=T.nodes.new('ShaderNodeNewGeometry')
    d=T.nodes.new('ShaderNodeVectorMath');d.operation='SUBTRACT';K(g.outputs['Position'],d.inputs[0]);SOL['o']=d.inputs[1]
    def rng(x,a,b_,c_,d_):
        q=T.nodes.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';K(x,q.inputs[0])
        for i,j in enumerate((a,b_,c_,d_)):q.inputs[i+1].default_value=j
        return q.outputs[0]
    def m(op,a,b_):
        z=T.nodes.new('ShaderNodeMath');z.operation=op
        for i,j in enumerate((a,b_)):
            if isinstance(j,(int,float)):z.inputs[i].default_value=j
            else:K(j,z.inputs[i])
        return z.outputs[0],z.inputs[1]
    SOL['n']=[]
    def bruit(base,de,di,cle):      # somme de trois échelles, poids changés à chaque image
        t=None
        for j in range(3):
            v=T.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';K(d.outputs[0],v.inputs[0]);a=T.nodes.new('ShaderNodeTexNoise');K(v.outputs[0],a.inputs['Vector']);a.inputs['Scale'].default_value=base;a.inputs['Detail'].default_value=de;a.inputs['Distortion'].default_value=di
            w,wi=m('MULTIPLY',m('SUBTRACT',a.outputs[0],.5)[0],1.);SOL['n'].append((j,v.inputs[1],v.inputs[2],wi));t=w if t is None else m('ADD',t,w)[0]
        return m('ADD',t,.5)[0]
    fl=bruit(.30,4,0,0);gr=bruit(5.,4.5,0,1);K(rng(fl,.52,.66,.03,.36),b['Roughness'])
    x=T.nodes.new('ShaderNodeMix');x.data_type='RGBA';K(rng(gr,.3,.7,0,1),x.inputs['Factor']);x.inputs['A'].default_value=lin('#5E5A5E');x.inputs['B'].default_value=lin('#A39A93');y_=T.nodes.new('ShaderNodeMix');y_.data_type='RGBA';y_.blend_type='MULTIPLY';y_.inputs['Factor'].default_value=1;K(x.outputs['Result'],y_.inputs['A']);z=T.nodes.new('ShaderNodeCombineColor');q=rng(fl,.52,.66,.40,.9)
    for i in range(3):K(q,z.inputs[i])
    K(z.outputs[0],y_.inputs['B']);K(y_.outputs['Result'],b['Base Color'])
    bp=T.nodes.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.05;K(gr,bp.inputs['Height']);K(rng(fl,.52,.68,.003,.22),bp.inputs['Strength']);K(bp.outputs[0],b['Normal']);b['Specular IOR Level'].default_value=.6
    me=bpy.data.meshes.new('sol');me.from_pydata([(-R,-R,0),(R,-R,0),(R,R,0),(-R,R,0)],[],[(0,1,2,3)]);add(me,M,smooth=False)
def regle_sol(k,o):
    SOL['o'].default_value=o;q=-math.log(k/100.)/math.log(3.);n=math.floor(q);W=[]
    for j in range(3):      # trois échelles consécutives ; chacune garde sa graine toute sa vie
        W.append(max(0,math.cos((n-1+j+.5+ (0) -q)*pi/3))**2)
    e=math.sqrt(sum(w*w for w in W))
    for j,a,b,wi in SOL['n']:
        l=n-1+j;sc=1/(3.**(l)*k/100.) if 0 else (1/k*100.)/(3.**l);a.default_value=(sc*1.,)*3;b.default_value=(l*7.31%50,l*3.17%50,l*5.9%50);wi.default_value=W[j]/e
def pierre(n,h,v):      # pierre claire polie, légèrement usée
    M=marbre(n,h,v,r=.34,e=2.6,k=.62,coat=0);T=M.node_tree;K=T.links.new;b=T.nodes['Principled BSDF'].inputs
    for q in T.nodes:
        if q.type=='NEW_GEOMETRY':
            tc=T.nodes.new('ShaderNodeTexCoord')
            for l in list(q.outputs['Position'].links):K(tc.outputs['Object'],l.to_socket)
            break
    x=T.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=9;x.inputs['Detail'].default_value=6;tc=T.nodes.new('ShaderNodeTexCoord');K(tc.outputs['Object'],x.inputs['Vector']);q=T.nodes.new('ShaderNodeMapRange');K(x.outputs[0],q.inputs[0]);q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=.24;q.inputs[4].default_value=.48;K(q.outputs[0],b['Roughness']);bp=T.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.10;bp.inputs['Distance'].default_value=.01;K(x.outputs[0],bp.inputs['Height']);K(bp.outputs[0],b['Normal']);return M
IV,NU,OR=pierre('ivoire','#F6E9D0','#A8926E'),mat('pip','#141C38',.35),mat('or','#D9A93E',.28,.9)
NUI,IVP=pierre('nuitp','#18234A','#2C3A6A'),mat('ivp','#F3ECDD',.4,em=.25)
PIP={1:[(0,0)],2:[(-1,1),(1,-1)],3:[(-1,1),(0,0),(1,-1)],4:[(-1,1),(1,1),(-1,-1),(1,-1)],5:[(-1,1),(1,1),(0,0),(-1,-1),(1,-1)],6:[(-1,1),(1,1),(-1,0),(1,0),(-1,-1),(1,-1)],0:[]}
FA=[(0,1),(2,1),(3,2),(1,4),(5,3),(2,6),(4,4),(6,1),(3,5),(5,0),(1,6),(4,2),(6,5),(2,3),(5,5),(1,3),(6,4),(3,0),(2,5),(4,6),(6,2),(1,5),(3,4),(5,6),(4,1),(6,3),(2,4),(6,6)]
def domino(i,k,tilt=0):      # face tournée vers la caméra (-y local), bascule autour de l'arête du bas côté +y
    p,th,_=PO[i];h=HT[i]*k;e=bpy.data.objects.new('dom%d'%i,None);S.collection.objects.link(e);e.scale=(h,)*3;last=i==N_-1
    d=PO[i][2];a=p*k+d*(EP*h/2);e.location=a;e.rotation_mode='XYZ';e.rotation_euler=(-tilt,0,-th)
    box((LA,EP,1),(0,-EP/2,.5),NUI if last else IV,.016,par=e)
    f=-EP-.002
    def rond(x,z,r,M):o=cyl(r,.006,(x,f+.0045,z),M,.0015,(pi/2,0,0),par=e,seg=40)
    if last:      # le dernier porte le logo : 27 places, trois dorées
        for j,(R,n) in enumerate(((.085,7),(.135,9),(.185,11))):
            for q in range(n):
                a_=pi*q/(n-1);g=(j,q) in((0,3),(1,6),(2,1));rond(-R*math.cos(a_)*1.03,.60+R*math.sin(a_)*1.03,.0145,OR if g else IVP)
    else:
        box((LA*.74,.006,.009),(0,f+.0042,.5),OR,.002,par=e);A,B=FA[i]
        for n,z in((A,.745),(B,.255)):
            for u,v in PIP[n]:rond(u*.125,z+v*.135,.040,NU)
    return e
def pose_tombe(i):      # couché sur le suivant, lui-même couché
    g=(HT[i]*GA)/HT[i];t=EP*1.5;return pi/2-math.atan2(t,g+.05)
BIL=mat('bille','#FFE3A8',.4,em=14)
def bille(loc,r):ball(r,loc,BIL);l=light('POINT',loc,1,'#FFD890',size=r*1.05);return l
MF=bpy.data.materials.new
def barre(a,b,r,M,seg=10):a,b=Vector(a),Vector(b);v=b-a;o=cyl(r,v.length,(a+b)/2,M,0,seg=seg);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def place(i,cote,av=0):      # un point à côté du domino i ; cote en hauteurs de domino
    p,th,d=PO[i];n=Vector((math.cos(th),-math.sin(th),0));return p+n*cote*HT[i]+d*av*HT[i]
def crayon(k):
    r=.0036*k;L=.172*k;p=Vector((-.0215,.0035,0))+Vector((0,0,.0036));p=p*k;a=Vector((-1,.55,0)).normalized();J,B,G=mat('cr','#C8452B',.35,coat=.4),mat('bo','#D9B98C',.7),mat('mi','#2A2A2E',.4)
    o=cyl(r*1.1,L,p+a*L/2,J,0,seg=6);o.rotation_euler=a.to_track_quat('Z','Y').to_euler()
    for l in o.data.polygons:l.use_smooth=False
    q=p-a*.007*k;o=cyl(r*.32,.016*k,q,B,0,seg=24,r2=r*1.02);o.rotation_euler=a.to_track_quat('Z','Y').to_euler();q=p-a*.0172*k;o=cyl(r*.03,.0045*k,q,G,0,seg=16,r2=r*.32);o.rotation_euler=a.to_track_quat('Z','Y').to_euler()
def gomme(k):p=place(4,1.5)*k;box((.022*k,.044*k,.012*k),p+Vector((0,.01*k,.006*k)),mat('go','#E9E3DA',.8,bump=.1,bs=20),.002*k,rot=(0,0,.4));box((.0225*k,.026*k,.0125*k),p+Vector((.0035*k,.018*k,.00625*k)),mat('go2','#23407F',.6),.0005*k,rot=(0,0,.4))
def chaise(k,i=13):      # chaise d'école
    p=place(i,-1.45,.35);th=.6+pi;R=Matrix.Rotation(th,3,'Z');B,A=mat('bc','#B07A45',.45,var=.3,bs=6),mat('ac','#3C4048',.35,.6);T=lambda x,y,z:(R@Vector((x,y,z))+p)*k;r=.011*k
    for s in(-.17,.17):barre(T(s*1.1,-.20,0),T(s,-.16,.44),r,A,14);barre(T(s*1.1,.22,0),T(s,.17,.44),r,A,14);barre(T(s,.17,.44),T(s,.23,.84),r,A,14);barre(T(s,-.16,.43),T(s,.17,.43),r,A,14)
    for z,sz,ro in((.455,(.38,.37,.012),0),):o=box(tuple(q*k for q in sz),T(0,0,z),B,.005*k,rot=(0,0,th))
    box((.37*k,.012*k,.17*k),T(0,.225,.76),B,.005*k,rot=(-.15,0,th))
def lampadaire(k,i=18):
    p=place(i,-.55,.05);A=mat('fo','#23282E',.45,.5);T=lambda x,y,z:(p+Vector((x,y,z)))*k;cyl(.13*k,.5*k,T(0,0,.25),A,.02*k);cyl(.055*k,5.6*k,T(0,0,2.9),A,0,r2=.04*k);barre(T(0,0,5.6),T(.9,0,5.95),.035*k,A);box((.62*k,.22*k,.09*k),T(1.05,0,5.93),A,.03*k,rot=(0,.05,0))
def maison(k,i=20):
    p=place(i,1.2,.1);M,T_,V,F=mat('cre','#DCCDB4',.9,bump=.15,bs=3,var=.12),mat('tui','#9A4B32',.85,bump=.5,bs=9,var=.35),mat('vol','#41566E',.7),mat('vit','#1A2230',.08);r=.35;R=Matrix.Rotation(r,3,'Z');Q=lambda x,y,z:(R@Vector((x,y,z))+p)*k
    box((9*k,7*k,5.6*k),Q(0,0,2.8),M,.03*k,(0,0,r))
    pts=[(-4,0),(4,0),(0,2.4)];o=prism([(a*k,b*k) for a,b in pts],9.7*k,T_,b=.03*k);o.matrix_world=Matrix.Translation(Q(-4.85,0,5.55))@(Matrix.Rotation(r,4,'Z')@Matrix.Rotation(pi/2,4,'Z')@Matrix.Rotation(pi/2,4,'X'))
    box((.7*k,.7*k,1.6*k),Q(2.6,1.2,7.8),M,.03*k,(0,0,r))
    for x_ in(-3,0,3):
        for z in(1.5,4.1):
            if x_==0 and z<2:box((1.1*k,.08*k,2.2*k),Q(0,-3.51,1.1),V,.02*k,(0,0,r));continue
            box((.95*k,.06*k,1.3*k),Q(x_,-3.51,z),F,0,(0,0,r))
            for s in(-1,1):box((.48*k,.06*k,1.36*k),Q(x_+s*.76,-3.54,z),V,.01*k,(0,0,r))
def eglise(k,i=24):
    p=place(i,-1.05,.2);M,A=mat('pie','#CDBEA6',.9,bump=.2,bs=1,var=.2),mat('ard','#3B4250',.6,var=.2);T=lambda x,y,z:(p+Vector((x,y,z)))*k
    box((8*k,8*k,30*k),T(0,0,15),M,.1*k);cyl(5.6*k,20*k,T(0,0,40),A,0,seg=4,r2=.05*k,rot=(0,0,pi/4));box((12*k,34*k,13*k),T(0,20,6.5),M,.1*k);o=prism([(-6.8*k,0),(6.8*k,0),(0,7*k)],34*k,A,b=0);o.matrix_world=Matrix.Translation(T(0,37,13))@Matrix.Rotation(pi/2,4,'X')
    for q in range(5):
        y_=8+q*6.2;box((.3*k,1.5*k,5.4*k),T(6.02,y_,7),mat('omb2','#20242C',.5),0);o=cyl(.75*k,.3*k,T(6.02,y_,9.7),mat('omb3','#20242C',.5),0,(0,pi/2,0),seg=24);box((1.5*k,.9*k,11*k),T(6.4,y_-3.1,5.5),M,.05*k)
    for x_,y_,ro in((0,-4.05,(pi/2,0,0)),(4.05,0,(0,pi/2,0))):cyl(1.7*k,.2*k,T(x_,y_,19),mat('cad','#EDE6D6',.5),0,ro,seg=40)
    for z in(21,24.6,30.2):box((8.7*k,8.7*k,.5*k),T(0,0,z),M,.05*k)
    for z in(27.4-3.5+3.5,):
        for y_ in(-1.6,1.6):box((.4*k,1.5*k,4.4*k),T(4,y_,z),mat('omb4','#20242C',.9),0)
    for z in(27.4,):
        for x_ in(-1.6,1.6):box((1.5*k,.4*k,4.4*k),T(x_,-4,z),mat('omb','#20242C',.9),0)
def tour(k,i=28,cote=.95):      # tour Eiffel : profil réel, treillis croisé
    p=place(i,cote);F=mat('fer','#5A4334',.6,.3);T=lambda v:(p+Vector(v))*k;import bisect
    PR=[(0,62.5,25.),(20,52,21.5),(40,42.5,18.5),(57,35.4,16.),(85,26.2,13.),(115,19,11.),(150,12.6,9.),(190,8.6,0),(230,5.9,0),(276,4.2,0)]
    seg_=[]
    def coins(z,l,w):      # quatre piliers carrés
        o=[]
        for sx,sy in((1,1),(-1,1),(-1,-1),(1,-1)):o.append([(sx*l,sy*l,z),(sx*(l-w),sy*l,z),(sx*(l-w),sy*(l-w),z),(sx*l,sy*(l-w),z)])
        return o
    def I(z):
        j=max(0,min(len(PR)-2,bisect.bisect([q[0] for q in PR],z)-1));a,b=PR[j],PR[j+1];u=(z-a[0])/(b[0]-a[0]);return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u
    Z=[0,10,20,30,40,49,57,66,76,86,96,106,115,125,136,148]
    for z0,z1 in zip(Z,Z[1:]):
        A,B=coins(z0,*I(z0)),coins(z1,*I(z1))
        for a,b in zip(A,B):
            for q in range(4):seg_+=[(a[q],b[q],.8),(b[q],b[(q+1)%4],.45),(a[q],b[(q+1)%4],.4),(a[(q+1)%4],b[q],.4)]
    Z=[148+(276-148)*q/18 for q in range(19)]
    for z0,z1 in zip(Z,Z[1:]):
        l0,l1=I(z0)[0],I(z1)[0];a=[(s*l0,t*l0,z0) for s,t in((1,1),(-1,1),(-1,-1),(1,-1))];b=[(s*l1,t*l1,z1) for s,t in((1,1),(-1,1),(-1,-1),(1,-1))]
        for q in range(4):seg_+=[(a[q],b[q],.75),(b[q],b[(q+1)%4],.4),(a[q],b[(q+1)%4],.4),(a[(q+1)%4],b[q],.4)]
    for s in range(4):      # les quatre arches
        P=[]
        for q in range(17):
            a=pi*q/16;u,z=-37*math.cos(a),8+36*math.sin(a);y_=-I(z)[0]+1;v=Vector((u,y_,z));v.rotate(Euler((0,0,s*pi/2)));P.append(v)
        seg_+=[(a,b,.9) for a,b in zip(P,P[1:])]
    m=bmesh.new()
    for a,b,r in seg_:
        a,b=T(a),T(b);v=b-a;mt=Matrix.Translation((a+b)/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4();bmesh.ops.create_cone(m,cap_ends=False,segments=4,radius1=r*k,radius2=r*k,depth=v.length,matrix=mt)
    me=bpy.data.meshes.new('tour');m.to_mesh(me);add(me,F,smooth=False)
    for z,l,h in((57,37.5,5),(115,20.5,4.5),(276,6.5,4)):box((2*l*k,2*l*k,h*k),T((0,0,z+h/2)),F,.2*k)
    cyl(3.4*k,9*k,T((0,0,285)),F,.5*k,seg=16);cyl(1.*k,40*k,T((0,0,309)),F,0,seg=8,r2=.3*k)
KEY=[(0,(2.5,-6.6,1.9,4,-.45,.46,27)),(6,(2.9,-5.0,1.35,3,-.40,.54,25.5)),(13,(3.1,-3.5,1.0,2,-.34,.62,24)),(20,(3.3,-3.9,.95,2,-.36,.66,23)),(24,(2.0,-4.2,.8,1.6,-.15,.62,23.5))]
_h=lambda u:.005*1.5**u
def P_(u):
    i=max(0,min(N_-2,math.floor(u)));f=u-i;return PO[i][0]+(PO[i+1][0]-PO[i][0])*((1.5**f-1)/.5)
def fin_cam():      # à la fin, le soleil est caché derrière le dernier domino
    C=PO[28][0]+PO[28][2]*(EP*HT[28]/2);a=math.radians(AZ);d=Vector((math.sin(a),math.cos(a),0));q=(C-d*HT[28]*DF-P_(27))/HT[27];return (q.x,q.y,.22,1,.34,.53,26)
DF=2.35;KEY.append((27,fin_cam()));KP=[(u,)+v for u,v in KEY]
print('fin',KEY[-1])
AN=[];OB=[]
BRV={}
def brume_reflets():      # la même brume, vue dans les reflets de l'eau
    G=bpy.data.node_groups.new('brume','ShaderNodeTree');G.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');G.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader');K=G.links.new;a,z=G.nodes.new('NodeGroupInput'),G.nodes.new('NodeGroupOutput')
    lp,ge,sp=G.nodes.new('ShaderNodeLightPath'),G.nodes.new('ShaderNodeNewGeometry'),G.nodes.new('ShaderNodeSeparateXYZ');K(ge.outputs['Position'],sp.inputs[0])
    for n in 'DH':v=G.nodes.new('ShaderNodeValue');BRV[n]=v.outputs[0]
    def m(op,x,y=0):
        q=G.nodes.new('ShaderNodeMath');q.operation=op
        for i,j in enumerate((x,y)):
            if isinstance(j,(int,float)):q.inputs[i].default_value=j
            else:K(j,q.inputs[i])
        return q.outputs[0]
    zh=m('MAXIMUM',m('DIVIDE',sp.outputs[2],BRV['H']),.001);mo=m('DIVIDE',m('SUBTRACT',1,m('EXPONENT',m('MULTIPLY',zh,-1))),zh);T=m('EXPONENT',m('MULTIPLY',m('MULTIPLY',m('DIVIDE',lp.outputs['Ray Length'],BRV['D']),mo),-1));f=m('MULTIPLY',m('SUBTRACT',1,T),lp.outputs['Is Glossy Ray'])
    dt=G.nodes.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';K(ge.outputs['Incoming'],dt.inputs[0]);a_=math.radians(AZ);dt.inputs[1].default_value=(-math.sin(a_),-math.cos(a_),0);c6=m('POWER',m('MAXIMUM',dt.outputs['Value'],0),6)
    x=G.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.clamp_factor=False;K(c6,x.inputs['Factor']);x.inputs['A'].default_value=(.236,.211,.248,1);x.inputs['B'].default_value=(.59,.40,.34,1);e=G.nodes.new('ShaderNodeEmission');K(x.outputs['Result'],e.inputs[0]);mx=G.nodes.new('ShaderNodeMixShader');K(f,mx.inputs[0]);K(a.outputs[0],mx.inputs[1]);K(e.outputs[0],mx.inputs[2]);K(mx.outputs[0],z.inputs[0])
    W=S.world.node_tree;KW=W.links.new;bg=W.nodes['Background'];lw,tw,sw=W.nodes.new('ShaderNodeLightPath'),W.nodes.new('ShaderNodeTexCoord'),W.nodes.new('ShaderNodeSeparateXYZ');KW(tw.outputs['Generated'],sw.inputs[0]);BRV['R']=(v:=W.nodes.new('ShaderNodeValue')).outputs[0]      # et le ciel reflété près de l'horizon
    def n(op,x,y=0):
        q=W.nodes.new('ShaderNodeMath');q.operation=op
        for i,j in enumerate((x,y)):
            if isinstance(j,(int,float)):q.inputs[i].default_value=j
            else:KW(j,q.inputs[i])
        return q.outputs[0]
    f=n('MULTIPLY',n('SUBTRACT',1,n('EXPONENT',n('MULTIPLY',n('DIVIDE',BRV['R'],n('MAXIMUM',sw.outputs[2],.003)),-1))),lw.outputs['Is Glossy Ray']);dt=W.nodes.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';KW(tw.outputs['Generated'],dt.inputs[0]);dt.inputs[1].default_value=(math.sin(a_),math.cos(a_),0);c6=n('POWER',n('MAXIMUM',dt.outputs['Value'],0),6)
    x=W.nodes.new('ShaderNodeMix');x.data_type='RGBA';KW(c6,x.inputs['Factor']);x.inputs['A'].default_value=(.236,.211,.248,1);x.inputs['B'].default_value=(.59,.40,.34,1);e=W.nodes.new('ShaderNodeBackground');KW(x.outputs['Result'],e.inputs[0]);mx=W.nodes.new('ShaderNodeMixShader');KW(f,mx.inputs[0]);KW(bg.outputs[0],mx.inputs[1]);KW(e.outputs[0],mx.inputs[2]);KW(mx.outputs[0],W.nodes['World Output'].inputs[0])
    for M in bpy.data.materials:
        if M.name in('sol','bille') or not M.use_nodes:continue
        T_=M.node_tree;o=T_.nodes['Material Output'].inputs[0]
        if not o.links:continue
        q=o.links[0].from_socket;g=T_.nodes.new('ShaderNodeGroup');g.node_tree=G;T_.links.new(q,g.inputs[0]);T_.links.new(g.outputs[0],o);M.cycles.emission_sampling='NONE'
def brume(u):      # épaisseur et hauteur, en unités de scène ; la brume se lève à mesure qu'on recule
    E=.5*(1.15-.4*min(1,u/27));return E*(40-0*min(1,u/8)),E*(7+13*(1-TP.ss(0,8,u)))
def monte():
    ciel(8,AZ,.125);sol(6e4);w=S.world.mist_settings;w.start=0;w.depth=300;w.falloff='LINEAR'
    av=set(bpy.data.objects)
    for i in range(N_):AN.append(domino(i,1.))
    def groupe(f,h):
        a=set(bpy.data.objects);f();OB.append((h,[o for o in bpy.data.objects if o not in a]))
    groupe(lambda:crayon(1.),.03);groupe(lambda:chaise(1.),.8);groupe(lambda:lampadaire(1.),3.);groupe(lambda:eglise(1.,23),30.);groupe(lambda:tour(1.),200.)
    for o in bpy.data.objects:
        if o not in av and o.parent is None and o is not RAC:o.parent=RAC
    brume_reflets()
    global BO,BL
    BO=ball(.0011,(0,0,0),BIL);BO.parent=RAC;BL=light('POINT',(0,0,0),1,'#FFD890',size=.1)
def anim(t):
    u=TP.suivi(t);h=_h(u);k=.5/h;q=path(KP,u);p=P_(u)+Vector((q[0],q[1],q[2]))*h;j=u+q[3];v=P_(j)+Vector((q[4],0,q[5]))*_h(j)
    if t<2.2:v+=Vector((0,0,0))
    RAC.scale=(k,)*3;RAC.location=(-p.x*k,-p.y*k,0);cam((0,0,p.z*k),((v.x-p.x)*k,(v.y-p.y)*k,v.z*k),q[6]);regle_sol(k,tuple(RAC.location))
    A=TP.angles(t);BRV['D'].default_value,BRV['H'].default_value=brume(u);BRV['R'].default_value=brume(u)[1]/brume(u)[0]
    for i,(e,a) in enumerate(zip(AN,A)):
        e.rotation_euler=(-a,0,-PO[i][1]);z=HT[i]<h*.006
        for o in e.children:o.hide_render=z
    for hh,L_ in OB:
        z=hh<h*.03
        for o in L_:o.hide_render=z
    r=.0011;d=PO[0][2];av_=TP.T0-t;y=-(EP*.005+r) # le point de lumière roule jusqu'au premier domino, le pousse, puis s'arrête
    s=.0135*max(0,av_/1.25)**1.0 if av_>0 else -.0009*(1-math.exp(av_*5));b_=Vector((-.0002-s*.42,y-s,r));BO.location=b_;BO.scale=(1,)*3;BO.hide_render=u>9;BL.hide_render=u>9;BL.location=RAC.location+b_*k;BL.data.energy=1.6*(k/100)**2;BL.data.shadow_soft_size=r*k*1.05
    if t<4 and cd_.dof.use_dof is False:pass
    f=8+30*max(0,min(1,u/2.));foc=(PO[0][0]*(1-min(1,u/3))+P_(u+1)*min(1,u/3));fd=(Vector((foc.x*k,foc.y*k,h*.5*k))+Vector(RAC.location)-CAM.location).length;cd_.dof.use_dof=u<4;cd_.dof.aperture_fstop=f;cd_.dof.focus_distance=fd
    cd_.clip_start=.02;cd_.clip_end=2e5
    return k,h,u
import json
monte();os.makedirs(OUT,exist_ok=True)
if ':' in TT:q=[int(x) for x in TT.split(':')];F=[(i,i/60) for i in range(q[0],q[1],q[2] if len(q)>2 else 1)]
else:F=[(int(round(float(x)*60)),float(x)) for x in TT.split(',')]
for i,t in F:
    if os.path.exists(OUT+f'/{i:05d}.ok'):continue
    T0=time.time();k,h,u=anim(t);S.frame_set(i);S.render.filepath=OUT+f'/x{os.getpid()}.exr';bpy.ops.render.render(write_still=False)
    for a,b in(('c',''),('a','_a'),('n','_n'),('z','_z')):os.replace(OUT+f'/{a}{i:04d}.exr',OUT+f'/{i:05d}{b}.exr')
    M=CAM.matrix_world;json.dump(dict(t=t,u=u,h=h,k=k,R=[list(r)[:3] for r in M.to_3x3()],o=list(M.translation),rac=list(RAC.location),f=cd_.lens/36,az=AZ,br=brume(u),im=[*((PO[28][0]+PO[28][2]*HT[28]*.62)*k+RAC.location)],dir=list(PO[28][2]),s=time.time()-T0),open(OUT+f'/{i:05d}.ok','w'))
