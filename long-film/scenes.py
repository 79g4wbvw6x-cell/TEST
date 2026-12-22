# ===================== 1. LA CHAMBRE (16 s)
def scene_chambre():
    world('#16264F',.55);random.seed(2)
    MUR=mat('mur','#33456B',.85,bump=.05,bs=60);SOL=mat('parquet','#6B4527',.42,var=.5,bs=3);DRAP=mat('drap','#8FA2C8',.9,sheen=.4);COUV=mat('couette','#C2553A',.92,sheen=.5,bump=.05,bs=25);OREI=mat('oreiller','#EFE7D6',.9,sheen=.3);BOIS=mat('bois','#8A5A33',.5,var=.35,bs=4);NOIR=mat('noir','#0C0F18',.25,coat=.6)
    for i in range(16):box((.44,9,.08),(-3.4+i*.45,0,-.04),SOL,.008)
    # murs, percés d'une fenêtre (x -.9..1.1, z 1.25..3.05) sur le mur du fond y=3
    for sz,l in(((3.1,.2,4.2),(-2.45,3.1,2.1)),((2.9,.2,4.2),(2.55,3.1,2.1)),((2,.2,1.25),(.1,3.1,.62)),((2,.2,1.15),(.1,3.1,3.62))):box(sz,l,MUR,0)
    box((.2,8,4.2),(-3.6,-.5,2.1),MUR,0);box((.2,8,4.2),(3.7,-.5,2.1),MUR,0)
    BL=mat('blanc','#E9E3D6',.5)
    for sz,l in(((2.3,.16,.1),(.1,2.95,1.22)),((2.2,.1,.09),(.1,3,3.08)),((.09,.1,1.9),(-.93,3,2.15)),((.09,.1,1.9),(1.13,3,2.15))):box(sz,l,BL,.02)
    RID=mat('rideau','#C9983C',.9,sheen=.5,bump=.1,bs=50);cyl(.035,3.9,(.1,2.89,3.32),LAIT,0,(0,pi/2,0))
    for sx in(-1,1):
        m=bmesh.new();bmesh.ops.create_grid(m,x_segments=90,y_segments=30,size=1)
        for v in m.verts:
            x,h=v.co.x,(v.co.y+1)/2;w=.36+.10*(1-h)**2-.10*math.exp(-((h-.38)/.12)**2);v.co=(sx*1.42+.1+x*w+sx*.10*math.exp(-((h-.38)/.16)**2),2.89+.04*math.sin(x*19+h*1.5)+.015*math.sin(x*7),.25+h*3.05)
        me=bpy.data.meshes.new('rid');m.to_mesh(me);o=add(me,RID);o.modifiers.new('s','SOLIDIFY').thickness=.02
    # affiche au mur et guirlande lumineuse au-dessus du lit
    box((.03,1.0,1.35),(-3.48,.9,2.3),mat('aff','#EFE7D6',.7),.01);
    for rr,(n_,q_) in enumerate(((5,9.5),(9,16.5),(13,23.5))):
        for kk in range(n_):aa=pi-pi*kk/(n_-1);cyl(.026,.03,(-3.46,.9+q_*.0165*math.cos(aa),2.2+q_*.0165*math.sin(aa)),mat('pt','#1B2744',.6) if kk+rr==0 else bpy.data.materials['pt'],0,(0,pi/2,0),seg=24)
    GU=mat('guir','#FFC070',.5,em=7)
    for kk in range(15):
        u=kk/14;ball(.035,(-3.42,-1.6+u*4.4,3.35-.32*math.sin(pi*((u*2)%1))),GU)
    for kk in(2,7,12):light('POINT',(-3.2,-1.6+kk/14*4.4,3.1),5,'#FFB765',.15)
    for sz,l in(((7.2,.05,.16),(0,2.98,.08)),):box(sz,l,BL,.01)
    # lit
    box((2.3,4.1,.35),(-1.9,.6,.3),BOIS,.05);box((2.3,.16,1.5),(-1.9,2.68,.75),BOIS,.07);box((2.16,3.9,.42),(-1.9,.6,.66),DRAP,.14)
    m=bmesh.new();bmesh.ops.create_grid(m,x_segments=70,y_segments=80,size=1)
    for v in m.verts:
        x,y=v.co.x*1.27,v.co.y*1.45;e=max(0,abs(x)-1.02);z=.16+.10*noise.noise(Vector((x*1.5,y*1.1,3)))+.045*noise.noise(Vector((x*4,y*3,9)))+.03*math.sin(x*3+y*5+2*noise.noise(Vector((x,y,1))))-e*e*9-max(0,-y-1.3)**2*5
        v.co=(x,y,z)
    me=bpy.data.meshes.new('couette');m.to_mesh(me);o=add(me,COUV,(-1.9,-.05,.78));o.modifiers.new('s','SOLIDIFY').thickness=.09
    for x,r in((-2.38,.12),(-1.42,-.1)):
        o=box((.86,.62,.26),(x,2.1,1.0),OREI,.12,(.35,0,r));o.modifiers['b'].segments=6
    # téléphone posé sur la couette
    TEL=(-1.55,-.35,1.045);tel=box((.36,.74,.035),TEL,NOIR,.016,(.05,-.04,-.35));ECR=mat('ecran','#BFD4FF',.3,em=3);ec=box((.33,.70,.004),(TEL[0],TEL[1],TEL[2]+.02),ECR,0,(.05,-.04,-.35))
    # bureau, livres, lampe, chaussures, sac
    box((1.5,2.3,.09),(2.75,.9,1.25),BOIS,.03)
    for x in(2.1,3.4):
        for y in(-.15,1.95):box((.09,.09,1.22),(x,y,.6),BOIS,.02)
    z=1.3
    for h,l,c_,r in((.12,.85,'#C9983C',.1),(.09,.8,'#2F6F73',-.12),(.13,.72,'#B9472F',.2),(.07,.66,'#EFE7D6',0)):box((.58,l,h),(2.7,1.45,z+h/2),mat('l'+c_,c_,.6),.012,(0,0,r));z+=h
    cyl(.17,.04,(2.9,.45,1.31),LAITM);cyl(.016,.62,(2.9,.45,1.62),LAIT,0);cyl(.2,.22,(2.86,.42,1.98),mat('abat','#22304F',.4),.01,(.15,.2,0),.09)
    o=box((.62,.4,.8),(1.55,2.55,.42),mat('sac','#2F6F73',.85,sheen=.3),.15,(-.12,0,.2));box((.44,.12,.34),(1.52,2.3,.3),mat('sac2','#28595D',.85),.06,(-.12,0,.2))
    # tapis
    cyl(1.35,.03,(.75,-.2,.015),mat('tapis','#D9CBA9',.95,sheen=.4,bump=.5,bs=60),.01)
    # dehors : collines, village, étoiles, lune
    CO=[mat('col%d'%i,h,.95) for i,h in enumerate(('#22345E','#33497D','#4A63A0'))]
    for i in range(3):
        m=bmesh.new();bmesh.ops.create_grid(m,x_segments=90,y_segments=24,size=1);Y=30+i*28;w=40+i*28
        for v in m.verts:x,y=v.co.x*w,v.co.y*13;v.co=(x,y,(-4+i*2.5)+(3.2+i*4)*(1-(y/13)**2)*(.55+.5*noise.noise(Vector((x*.05+i*7,y*.04,i)))))
        me=bpy.data.meshes.new('h');m.to_mesh(me);add(me,CO[i],(0,Y,0))
    CR=mat('crepi','#5A6485',.9);TU=mat('tuile','#7A3B2C',.9);FE=mat('fen','#FFC36B',.5,em=9)
    for i in range(26):
        x,y=random.uniform(-9,11),random.uniform(13,24);h=random.uniform(1.2,2.2);w=random.uniform(1.3,2);z=-3+.12*(y-13);r=random.uniform(-.3,.3);box((w,w,h),(x,y,z+h/2),CR,0,(0,0,r))
        prism([(-w*.6,0),(w*.6,0),(0,w*.45)],w*1.15,TU,(x-math.sin(-r)*w*.57,y+math.cos(r)*w*.57,z+h),0,(pi/2,0,r))
        for u in(-.28,.28):
            if random.random()<.55:box((.22,.05,.32),(x+u*w*math.cos(r)+math.sin(r)*w*.5,y+u*w*math.sin(r)-math.cos(r)*w*.505,z+h*.55),FE,0,(0,0,r))
    box((1.1,1.1,4.2),(2.4,19,-.3),CR,0);cyl(.95,1.8,(2.4,19,2.7),TU,0,(0,0,pi/4),0,4)
    ET=mat('etoile','#DDE6FF',.5,em=14)
    for i in range(170):
        a,e=random.uniform(-.9,.9),random.uniform(.1,.75);ball(random.choice((.10,.14,.2)),(160*math.sin(a)*math.cos(e),160*math.cos(a)*math.cos(e),160*math.sin(e)),ET)
    ball(5,(-34,150,66),mat('lune','#FFF3DC',.5,em=5))
    light('AREA',(2.2,9,7.5),1900,'#8FB0FF',2.2,(-1.2,0,.6));light('AREA',(.5,-5.5,4.4),95,'#7E98DA',5,(0,1,1));light('SUN',(0,0,50),1.5,'#8FB0FF',to=(8,40,0),angle=.05)
    le=light('AREA',(TEL[0],TEL[1],TEL[2]+.06),1,'#BFD4FF',.4);le.rotation_euler=(pi,0,0)
    H=Heros(.115,20)
    P=[(3.2,*TEL),(5,-1.5,-.35,1.75),(6.6,-1.1,-.5,1.9),(8,-.2,-.6,1.55),(9.6,.75,.2,1.35),(11.2,.35,1.6,2.0),(12.6,.12,3.0,2.15),(14.2,.3,7,3.1),(16,.8,16,7)]
    def f(t):
        e=ss(2.2,3.0,t)*(1-.75*ss(3.6,5,t));em(ECR,.4+6*e);le.data.energy=1+16*e
        a=ss(3.0,4.0,t);H.a(path(P,t)+Vector((0,0,.03*math.sin(t*2.6)*ss(4,5,t))),a);H.o.hide_render=t<3.02;H.o.scale=(a,)*3 if a>0 else (.001,)*3
        c_=path([(0,2.35,-3.9,2.7),(4,1.75,-3.55,2.45),(8,1.35,-3.1,2.15),(10.8,.9,-1.6,2.0),(13,.35,1.3,2.15),(14.8,.3,4.2,2.5),(16,.35,7.5,3.3)],t);g=path([(0,-1.0,.7,1.15),(4,-1.2,.2,1.35),(8,-.25,.6,1.5),(10.8,.3,2.6,1.95),(13,.3,8,2.6),(16,.8,17,6.6)],t)
        cam(c_,g,path([(0,27.),(9,29.),(16,26.)],t),H.o.location if t>4 else TEL,2.4 if t<9 else 4)
    return f
# ===================== 2. LA FRANCE (18 s)
def scene_france():
    q=json.load(open(D+'france.json'));world('#16244C',.8);random.seed(5)
    MER=mat('mer','#0A1226',.3,bump=.12,bs=2.2);TER=[mat('t%d'%i,h,.6) for i,h in enumerate(('#3A5292','#4662A8','#314780'))];o=box((90,90,.1),(0,0,-.09),MER,0)
    DEP=[]
    for i,d in enumerate(q['dep']):
        for p in d['p']:
            cx=sum(a for a,b in p)/len(p);cy=sum(b for a,b in p)/len(p);o=prism([(a-cx,b-cy) for a,b in p],.32,TER[(i*7)%3],(cx,cy,-.02),.012);DEP.append((o,cx,cy))
    pe,pa=Vector(q['perp']),Vector(q['paris']);PM=[mat('p%d'%i,'#FFC36B',.5,em=0.01) for i in range(24)];pts=sorted(q['pts'],key=lambda p:(Vector(p)-pe).length);B=[]
    for i,p in enumerate(pts):B.append((ball(.026,(*p,.345),PM[i%24]),p,2.2+7.5*(Vector(p)-pe).length/8+random.uniform(-.5,.5)))
    LU=mat('lumP','#FFC36B',.5,em=26);PL=[]
    for i in range(34):
        a=i*2.4;r=.035*i**.62;PL.append(ball(.024,(pa.x+r*math.cos(a),pa.y+r*math.sin(a),.34),LU))
    lp=light('POINT',(pa.x,pa.y,.9),1,'#FFB65A',.2)
    light('AREA',(-9,7,11),900,'#8FB0FF',9,(0,0,0));light('AREA',(8,-9,5),160,'#FFD9A0',5,(0,0,0))
    H=Heros(.07,14)
    def pos(t):
        u=ss(3.5,15.2,t);w=Vector((-1.05,.25));p=pe.lerp(pa,u)+w*math.sin(pi*u)*1.0;return Vector((p.x,p.y,mix(.55,.62,u)+1.15*math.sin(pi*u)))
    cu=bpy.data.curves.new('tr','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');n=160;sp.points.add(n);TR=mat('trace','#FFC36B',.5,em=7)
    for i in range(n+1):sp.points[i].co=(*pos(3.5+11.7*i/n),1)
    cu.bevel_depth=.011;cu.materials.append(TR);tro=bpy.data.objects.new('tr',cu);S.collection.objects.link(tro);cu.bevel_factor_mapping_end='SPLINE'
    TL=[sum((pos(3.5+11.7*(k+1)/n)-pos(3.5+11.7*k/n)).length for k in range(i)) for i in range(n+1)]
    def f(t):
        p=pos(t);H.a(p,.4+.6*ss(0,1.5,t));u=clamp((t-3.5)/11.7)*n;i=min(int(u),n-1);L=mix(TL[i],TL[i+1],u-i)/TL[-1];cu.bevel_factor_end=max(L,.0001);tro.hide_render=L<.002
        for o,x,y in DEP:d=(x-p.x)**2+(y-p.y)**2;o.location.z=-.02+.16*math.exp(-d/.55)*ss(1,3.4,t)
        for j,(o,pt,t0) in enumerate(B):
            a=ss(t0,t0+.5,t);d=(pt[0]-p.x)**2+(pt[1]-p.y)**2;s=max(a*(1+.6*math.sin(pi*clamp((t-t0)/.9))),.001);o.scale=(s,)*3;o.location.z=.33+.16*math.exp(-d/.55)*ss(1,3.4,t)
        for j,m in enumerate(PM):em(m,6+2*math.sin(t*1.7+j*1.9))
        k=ss(8,14,t);em(LU,4+26*k);lp.data.energy=4+55*k
        c_=path([(0,1.7,-8.6,2.0),(4,.8,-9.0,4.2),(9,-1.4,-8.4,9.6),(13.4,-.8,-3.6,5.6),(18,.05,.9,1.7)],t);g=vmix(vmix((pe.x,pe.y,.4),(0,-1.1,.2),ss(0,8,t)),(pa.x,pa.y,.35),ss(8.5,14.5,t));cam(c_,g,path([(0,34.),(9,33.),(18,38.)],t),p,2.8)
    return f
# ===================== 3. LA MACHINE À PISTON (34 s)
def engr(R,n,M,loc,h=.28,ph=0):
    p=[]
    for i in range(n):
        for a,r in((-.28,R*.87),(-.17,R),(.17,R),(.28,R*.87)):b=2*pi*(i+a)/n;p.append((r*math.cos(b),r*math.sin(b)))
    e=bpy.data.objects.new('axe',None);S.collection.objects.link(e);e.location=loc;e.rotation_euler=(pi/2,0,0);o=prism(p,h,M,(0,0,0),.025);o.parent=e
    for i in range(5):b=2*pi*i/5;cyl(R*.17,h+.05,(R*.5*math.cos(b),R*.5*math.sin(b),h/2),NUIT,.02,par=o)
    cyl(R*.2,h+.22,(0,0,h/2),LAIT,.04,par=o);return o
def scene_machine():
    world('#101A38',.22);random.seed(8)
    PIER=mat('pierre','#D9CDB4',.7,bump=.12,bs=9,var=.12);BLEU=mat('panneau','#2A3E72',.68,bump=.05,bs=20);SOMB=mat('fond','#0F1730',.8);MARC=mat('marche','#EFE7D6',.5,bump=.05,bs=12);BB=mat('bille','#E9E0CE',.4,coat=.3)
    box((22,2.9,.6),(-5.05,-.05,-.3),PIER,.06);box((22,2.5,7),(-5.05,0,-4.1),BLEU,.05);box((1.86,2.5,.9),(7.0,.35,-7.0),BLEU,0)
    box((24,.5,16),(-5.05,1.75,3.4),BLEU,0);box((60,.5,40),(0,5,5),SOMB,0)
    # panneaux du fond et rivets
    for i in range(7):
        x=-14+i*3;box((2.75,.1,2.6),(x,1.47,5.6),BLEU,.05);box((2.75,.1,3.2),(x,1.47,2.2),BLEU,.05)
        for a in(-1.2,1.2):
            for z in(4.5,6.7,.8,3.6):ball(.05,(x+a,1.4,z),LAIT)
    # estrade : un grand bloc de pierre, porte lumineuse en arc
    X0=7.05;box((16,4,12),(X0+8,.65,0),PIER,.08);box((16.2,4.2,.22),(X0+8,.6,5.92),LAITM,.05)
    PORTE=mat('porte','#FFD48A',.5,em=6);xp=13.5
    pr=[(1.35*math.cos(a),1.9+1.35*math.sin(a)) for a in[pi*i/30 for i in range(31)]]+[(-1.35,0),(1.35,0)];prism(pr,.05,PORTE,(xp,2.0,6.03),0,(pi/2,0,0))
    for r,h in((1.62,.35),):
        for i in range(17):a=pi*i/16;box((.34,h,.36),(xp+r*math.cos(a),1.95,6.03+1.9+r*math.sin(a)),IVO,.03,(0,-a,0))
        for s in(-1,1):box((.4,.4,1.95),(xp+s*r,1.95,7.0),IVO,.03)
    lpo=light('AREA',(xp-.2,1.6,7.6),260,'#FFCB7D',1.8,(9,-1,6))
    text('LA POLITIQUE',.8,(11.6,-1.4,4.7),LAIT,ext=.05)
    # piston : corps, tige, plateau, cadran, enseigne
    XP=6.05;cyl(1.02,3.4,(XP,-.45,-2.3),LAIT,.08);
    for z in(-.75,-2.2,-3.8):cyl(1.12,.22,(XP,-.45,z),LAITM,.05)
    tige=cyl(.26,8,(XP,-.45,-4.2),ACIER,.03);plat=cyl(.93,.22,(XP,-.45,-.11),LAIT,.07);pl2=cyl(.6,.3,(XP,-.45,-.3),LAITM,.05)
    box((3.6,.14,1.0),(2.6,1.42,4.55),LAITM,.08);text('PISTON',.82,(2.6,1.33,4.53),NUIT,ext=.035)
    # voyant
    VO=mat('voyant','#FF3B22',.3,em=1);cyl(.055,1.9,(4.75,.95,.95),LAIT,.01);ball(.24,(4.75,.95,2.0),VO);cyl(.27,.1,(4.75,.95,1.78),LAITM,.02);lv=light('POINT',(4.75,.6,2.0),10,'#FF3B22',.24)
    # engrenages et tuyaux
    G=[(engr(1.35,16,LAIT,(-2.3,1.4,4.6)),1,16),(engr(.85,10,LAITM,(-.2,1.4,3.9)),-1.6,10),(engr(.6,8,LAIT,(-3.9,1.4,3.35)),-2,8),(engr(1.0,12,ACIER,(-6.2,1.4,4.9)),.8,12)]
    for z,r in((6.95,.13),(7.35,.09)):cyl(r,24,(-5,1.25,z),LAIT,0,(0,pi/2,0))
    for x in(-11,-4.6,.6):cyl(.13,1.4,(x,1.25,7.6),LAIT,0);cyl(.2,.16,(x,1.25,6.95),LAITM,.03,(0,pi/2,0))
    # rails
    for y in(-.95,.05):cyl(.05,19,(-4.5,y,.09),LAIT,0,(0,pi/2,0))
    # goulotte de rejet devant le plateau
    # marches cachées dans le mur
    MA=[box((1.02,2.5,.3),(1.0-.02+i*1.02-1.0,2.9,.85+i*.99),MARC,.05) for i in range(6)]
    R=.42;YL=-.45;OR_=[ball(R,(0,0,0),ORB) for i in range(4)];BL_=[ball(R,(0,0,0),BB) for i in range(9)];H=Heros(R,45)
    cle=light('AREA',(-4,-9,9),1500,'#FFE3B8',3.5,(3,0,2));rim=light('AREA',(9,-6,12),500,'#8FB0FF',4,(5,0,3));fil=light('AREA',(-13,-7,3),260,'#7F9CFF',5,(0,0,1))
    fin=light('AREA',(2.5,-5,10),0,'#FFD9A0',5,(4,0,3))
    # calendrier : arrivées sur le plateau. or -> monte. blanc -> rouge, rejeté.
    CY=[(3.0,'o',0),(7.2,'o',1),(11.2,'h',0),(16.2,'o',2)]
    JAM=19.4;UP=6.05
    def piston(t):
        z=0
        for t0,k,_ in CY:
            if k=='o' and t0+.5<=t:
                u=t-t0-.5
                if u<.32:z=UP*(1-(1-u/.32)**3)
                elif u<1.35:z=UP
                elif k=='o' and t0==16.2:z=mix(UP,2*R+.24,clamp((u-1.35)/1.35)**2)
                elif u<2.3:z=UP*(1-ss(1.35,2.3,u))
                else:z=0
        if t>JAM-.15:
            v=t-JAM;z=2*R+.24+(.10*math.sin(v*26)*math.exp(-v*1.6) if v>0 else 0)
        return z
    def orpos(t,t0):
        xa=XP;d=t-t0
        if d<0:x=xa-ss_in(-d);return Vector((x,YL,R)),x
        if d<.5:return Vector((xa,YL,R)),xa
        if d<.95:return Vector((xa,YL,R+piston(t)+(.0))),xa
        v=d-.95;x=xa+3.0*v*min(1,v/.5)*.9;return Vector((x,mix(YL,.55,ss(0,1.8,v)),6.03+R+.35*abs(math.sin(clamp(v/.45)*pi))*(1 if v<.45 else 0))),x
    ss_in=lambda d:2.9*d*min(1,(d+.25)/.9)
    YF=.76
    HK=[(0,-8.6,YF,R),(5,-5.2,YF,R),(8.4,-.8,YF,R),(9.4,2.4,YF,R),(10.4,4.7,YL+.15,R),(11.2,XP,YL,R),(12.1,XP,YL,R),(12.7,XP-.9,YL+.1,R),(13.4,3.2,YF-.05,R),(14.3,1.2,YF,R),(15.4,.9,YF,R),(16.5,1.1,YF,R),(17.2,2.6,YF-.15,R),(18.0,4.9,YL+.05,R),(18.55,XP-.36,YL-.52,R),(23.0,XP-.36,YL-.52,R)]
    def marche(k):return Vector((-.02+k*1.02,-.45,1.0+k*.99+R))
    def monte(t,t0,x0): # saute de marche en marche puis file vers la porte
        d=(t-t0)/.36
        if d<0:return Vector((x0,YF,R))
        P=[Vector((x0,YL if x0>-1.3 else YF,R)),Vector((-1.15,YL,R))]+[marche(k) for k in range(6)]+[Vector((7.6,-.3,6.03+R)),Vector((9.4,.1,6.03+R)),Vector((11.2,.5,6.03+R)),Vector((13.2,1.0,6.03+R)),Vector((13.5,2.4,6.03+R))]
        i=int(d)
        if i>=len(P)-1:return P[-1]
        u=d-i;p=P[i].lerp(P[i+1],u);p.z+= (.62*4*u*(1-u) if 1<=i<=7 else 0);return p
    def f(t):
        z=piston(t);plat.location.z=z-.11;pl2.location.z=z-.33;tige.location.z=z-4.3
        for t0,k,i in CY:
            if k=='o':p,x=orpos(t,t0);OR_[i].location=p;OR_[i].rotation_euler=(0,x/R,0);OR_[i].hide_render=x>xp or x<-16
        OR_[3].hide_render=True
        # billes blanches : file d'attente qui avance d'un cran
        for i,b in enumerate(BL_):
            x0=-1.75-i*1.02
            if t<27.5+i*.62:p=Vector((min(-1.75,x0-8.6*(1-ss(4.4+i*.06,10+i*.06,t))+1.02*max(0,(t-27.5)/.62)),YF,R))
            else:p=monte(t,27.5+i*.62,-1.75)
            b.location=p;b.rotation_euler=(0,p.x/R,0);b.hide_render=p.y>2.2
        jam=ss(JAM-.1,JAM+1.2,t);p=path(HK,t)
        if t>23.0:p=vmix(p,(-1.15,YL,R),ss(23.0,24.7,t)) if t<26 else monte(t,26.0,-1.15)
        H.a(p,1+1.5*math.exp(-abs(t-JAM)*1.3)*(t>JAM-.2));H.o.hide_render=p.y>2.2
        s=1-.12*math.exp(-abs(t-JAM)*5);H.o.scale=(2-s,2-s,s)
        # voyant : vert pour l'or, rouge pour les autres
        vert=max([ss(t0-.35,t0-.1,t)*(1-ss(t0+1.4,t0+1.8,t)) for t0,k,_ in CY if k=='o']+[0]);rouge=ss(10.9,11.2,t)*(1-ss(13,13.4,t));bl=(.5+.5*math.sin(t*22))*ss(JAM,JAM+.2,t)*(1-ss(JAM+1.8,JAM+2.4,t));fi=ss(25,26,t);r=rouge+bl
        col=(1,.05,.02,1) if r>max(vert,fi) else (1,.6,.18,1) if fi>vert else (.12,1,.3,1) if vert>.02 else (1,.6,.3,1);k=max(vert,r,fi*.8);em(VO,.05+16*k,col);lv.data.energy=60*k;lv.data.color=col[:3]
        a=t*.9 if t<JAM else JAM*.9+.45*(1-math.exp(-(t-JAM)*2.2))+.05*math.sin((t-JAM)*24)*math.exp(-(t-JAM)*2)
        for o,s,n in G:o.rotation_euler=(0,0,a*s)
        nu=ss(JAM+.1,JAM+1.6,t)*(1-ss(24.2,27,t));cle.data.energy=1500*(1-.82*nu);rim.data.energy=500*(1-.4*nu);fil.data.energy=260*(1-.5*nu);fin.data.energy=1300*ss(24.5,28,t);lpo.data.energy=260+500*ss(26,30,t)
        for i,o in enumerate(MA):o.location.y=mix(2.9,.15,ss(24.5+i*.17,25.3+i*.17,t))
        c_=path([(0,-3.2,-17.5,4.6),(3.5,2.6,-18.5,4.4),(8,3.8,-18.5,4.6),(11.2,3.6,-10.5,2.7),(14.5,1.8,-11,2.6),(16.8,3.2,-17.5,4.2),(18.6,4.6,-9.0,2.0),(21.5,5.2,-6.4,1.3),(23.6,5.0,-7.6,1.7),(26,3.2,-19,5.4),(30,5.0,-19,6.0),(34,11.2,-9.5,8.0)],t)
        g=path([(0,-2.5,0,1.8),(3.5,4.4,0,3.4),(8,5.0,0,3.6),(11.2,5.0,0,1.3),(14.5,3.2,0,1.2),(16.8,4.8,0,3.0),(18.6,5.6,0,1.1),(21.5,5.7,-.4,.8),(23.6,5.4,0,1.2),(26,3.0,0,3.2),(30,5.4,0,4.4),(34,13.3,2,7.5)],t)
        cam(c_,g,32,H.o.location if 9.5<t<24 else g,5 if not 17.5<t<24 else 3.2)
    return f
# ===================== 4. L'HÉMICYCLE (44 s) puis LE LOGO
RN=[(5,9.5),(9,16.5),(13,23.5)];K=.3
def scene_hemi():
    wb=world('#1A2A5C',.35);random.seed(3)
    SOLH=mat('solh','#18213A',.22,coat=.4,var=.25,bs=1.2);GRAD=mat('grad','#2A3657',.55,bump=.05,bs=14);VEL=mat('velours','#A33A2A',.85,sheen=.8,bump=.08,bs=60);VELN=mat('veloursn','#27406F',.85,sheen=.8,bump=.08,bs=60);COL=mat('colonne','#E4D8BF',.55,bump=.08,bs=7,var=.1);MURH=mat('murh','#6E3A2C',.8,var=.2,bs=2);BOI=mat('boiserie','#5B351F',.4,var=.35,bs=3,coat=.3)
    cyl(16,.2,(0,0,-.1),SOLH,0,seg=128)
    TH=(0,.55,1.1)
    def sec(r0,r1,h,M,z=0,e=1.0,b=.03):
        n=72;p=[(r1,-e)]+[(r1*math.cos(pi*i/n),r1*math.sin(pi*i/n)) for i in range(n+1)]+[(-r1,-e),(-r0,-e)]+[(r0*math.cos(pi-pi*i/n),r0*math.sin(pi-pi*i/n)) for i in range(n+1)]+[(r0,-e)];return prism(p,h,M,(0,0,z),b)
    RB=(9.5*K-1.05,16.5*K-1.05,23.5*K-1.05,23.5*K+1.35)
    for r in range(3):
        sec(RB[r],RB[3],.55 if r else .12,GRAD,TH[r-1] +.12 if r>1 else (.12 if r==1 else 0));sec(RB[r]-.02,RB[r]+.07,.05,LAIT,(0,.55,1.1)[r]+.10,1.01,.01)
    TZ=(.12,.67,1.22)
    # pupitres courbes derrière chaque rang
    for r in(1,2):sec(RB[r]+.02,RB[r]+.13,.42,BOI,TZ[r],1.0,.02)
    sec(RB[3]-.13,RB[3],1.1,BOI,TZ[2],1.0,.02)
    # fauteuil
    def fauteuil():
        ob=[box((1.24,1.0,.42),(0,.02,.26),VEL,.13),box((1.02,.86,.2),(0,-.04,.5),VEL,.09)]
        for s in(-1,1):ob.append(box((.22,.98,.62),(s*.6,0,.36),VEL,.1))
        p=[(.71*math.cos(a),.75+.62*math.sin(a)) for a in[pi*i/28 for i in range(29)]]+[(-.71,.1),(.71,.1)];ob.append(prism(p,.24,VEL,(0,.62,0),.09,(pi/2,0,0)));ob.append(prism([(1.06*x,1.0*(y-.1)*1.05+.1) for x,y in p],.05,LAIT,(0,.67,0),.02,(pi/2,0,0)))
        for s in(-1,1):ob.append(cyl(.115,.05,(s*.6,-.5,.62),LAIT,.015,(pi/2,0,0)))
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();m=bmesh.new();mi=[]
        for o in ob:
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);n0=len(m.faces);m.from_mesh(me);m.faces.ensure_lookup_table()
            for q in m.faces[n0:]:q.material_index=int(o.data.materials[0]==LAIT)
            bpy.data.objects.remove(o)
        me=bpy.data.meshes.new('fauteuil');m.to_mesh(me);me.materials.append(VEL);me.materials.append(LAIT);return me
    FM=fauteuil();R=.5;SI=[];MB=[]
    for r,(n,q) in enumerate(RN):
        for k in range(n):
            a=pi-pi*k/(n-1);x,y=q*K*math.cos(a),q*K*math.sin(a);add(FM,None,(x,y,TZ[r]),(0,0,a-pi/2))
            lit=(r==2 and k==3) or (r==0 and k==2) or (r==1 and k==6);SI.append((r,k,Vector((x-.03*math.cos(a),y-.03*math.sin(a),TZ[r]+.6+R)),lit,a))
    HS=next(i for i,s in enumerate(SI) if s[0]==1 and s[1]==6)
    BI=[]
    for i,s in enumerate(SI):
        M=mat('bi%d'%i,'#E9E0CE',.45,em=.02,coat=.2);MB.append(M);BI.append(ball(R,s[2],M))
    # mur courbe, colonnes, corniche, coupole ouverte
    DEC=bpy.data.objects.new('dec',None);S.collection.objects.link(DEC);n0=len(S.collection.objects)
    Rm=11.2
    def arc(r0,r1,h,M,z,b=.03):
        n=72;p=[(r1*math.cos(-.35+(pi+.7)*i/n),r1*math.sin(-.35+(pi+.7)*i/n)) for i in range(n+1)]+[(r0*math.cos(-.35+(pi+.7)*(1-i/n)),r0*math.sin(-.35+(pi+.7)*(1-i/n))) for i in range(n+1)];return prism(p,h,M,(0,0,z),b)
    L=[arc(Rm,Rm+.4,9,MURH,0,0),arc(Rm-.25,Rm+.1,1.4,BOI,0),arc(Rm-.9,Rm+.3,.35,COL,6.6),arc(Rm-1.05,Rm+.3,.18,LAIT,6.95),arc(Rm-.8,Rm+.3,.5,COL,7.15)]
    for i in range(13):
        a=-.2+(pi+.4)*i/12
        if i==6:pass
        x,y=(Rm-.55)*math.cos(a),(Rm-.55)*math.sin(a);L+=[cyl(.34,5.0,(x,y,3.9),COL,0,r2=.29),cyl(.48,.3,(x,y,6.45),LAITM,.05),cyl(.46,.25,(x,y,1.5),COL,.05)]
    NI=mat('niche','#FFC36B',.5,em=.3)
    for i in range(12):
        a=-.2+(pi+.4)*(i+.5)/12;L.append(prism([(.6*math.cos(b),2.5+.6*math.sin(b)) for b in[pi*q/20 for q in range(21)]]+[(-.6,0),(.6,0)],.06,NI,((Rm-.02)*math.cos(a),(Rm-.02)*math.sin(a),2.6),0,(pi/2,0,a-pi/2)))
    for o in L:o.parent=DEC
    spot=light('SPOT',(SI[HS][2].x*.5,-1.5,11),0,'#FFE0AC',.25,SI[HS][2],spot_size=.21,spot_blend=.5)
    lune=light('AREA',(-7,-9,10),160,'#7F9CFF',6,(0,3,1));porte=light('AREA',(9,-8,3.5),60,'#FFC36B',2,(0,2,1))
    gen=light('AREA',(0,1.5,13),0,'#FFE6BE',9,(0,3,0));gen.visible_glossy=False;cov=[light('POINT',((Rm-1.6)*math.cos(a),(Rm-1.6)*math.sin(a),5.6),0,'#FFB45E',.5) for a in[pi*(i+.5)/7 for i in range(7)]]
    H=Heros(R*.62,38);PC=['#E4572E','#2E86AB','#F2B632','#3A9D6E','#E27BB1','#6C4AB6','#F28C28'];sp=SI[HS][2]
    SIT=19.0
    K0=[(5.5,3.6,-11,.33),(8,1.2,-6.4,.33),(10.4,-.5,-2.6,.33),(12.4,.2,-.5,.33),(14.0,1.3,.45,.33),(14.8,1.75,.75,.33)]
    def hop(a,b,u,h):p=vmix(a,b,u);p.z+=h*4*u*(1-u);return p
    AI=[Vector((1.75,.75,.33)),Vector((2.66,1.12,TZ[0]+.31)),Vector((3.2,2.35,TZ[1]+.42+.31)),sp-Vector((0,0,R*.38))]
    IVl=lin('#EFE7D6');GOl=lin('#E3AE4C')
    def f(t):
        if t<15.2:p=path(K0,t)
        elif t<16.0:p=hop(AI[0],AI[1],(t-15.2)/.8,.7)
        elif t<16.9:p=AI[1]
        elif t<17.7:p=hop(AI[1],AI[2],(t-16.9)/.8,.7)
        elif t<18.2:p=AI[2]
        else:p=hop(AI[2],AI[3],clamp((t-18.2)/.8),.9)
        g=ss(SIT,SIT+1.2,t);H.o.scale=(mix(1,1/.62,g),)*3;p=Vector(p);p.z+=R*.38*g*(t>18.2);fin_=ss(29,33,t)
        H.a(p,mix(1,1.5,g)*(1-.75*fin_));H.l.data.energy=38*mix(1,2.0,g)*(1-.9*fin_)
        gros=ss(27.5,32,t);H.o.scale=(H.o.scale[0]*(1+.4*gros),)*3
        for i,(r,k,q,lit,a) in enumerate(SI):
            d=(q-sp).length;al=ss(SIT+.5+d*.33,SIT+1.3+d*.33,t);I=MB[i].node_tree.nodes['Principled BSDF'].inputs
            wi=ss(33.2+.16*(k+3*r)*.6,33.9+.16*(k+3*r)*.6,t)*(1-ss(38.0+.03*k,39.0+.03*k,t));base=GOl if lit else IVl;pc=lin(PC[(k*3+r)%7])
            if not lit:base=IVl
            else:base=tuple(mix(u,v,ss(39,40.5,t)) for u,v in zip(IVl,GOl))
            c_=tuple(mix(u,v,wi) for u,v in zip(base,pc));I['Base Color'].default_value=c_;I['Emission Color'].default_value=tuple(u*v for u,v in zip(c_,(1,.93,.8,1)));I['Emission Strength'].default_value=.015+al*mix(.32,.95,fin_)
            if i==HS:BI[i].hide_render=t<34.06;H.o.hide_render=t>=34.06
            if BI[i]:BI[i].scale=(1+.4*gros,)*3;BI[i].location.z=q.z+.16*math.sin(pi*clamp((t-(SIT+.5+d*.33))/.7))
        spot.data.energy=5200*ss(1,4,t)*(1-g*.6)*(1-fin_);al=ss(SIT+1,SIT+6,t)
        gen.data.energy=(230*ss(0,2,t)+1300*al)*(1-.93*fin_);lune.data.energy=520*(1-.8*fin_);porte.data.energy=60*(1-fin_)
        for l in cov:l.data.energy=(34+146*al)*(1-fin_)
        em(NI,.35+2.8*al*(1-fin_),tuple(mix(u,v,al) for u,v in zip(lin('#5F7FD0'),lin('#FFC36B'))));wb.inputs[1].default_value=mix(.35,.05,fin_)
        DEC.location.z=-14*ss(27.8,31.2,t)
        c_=path([(0,-3.5,-11.5,5.4),(5,-.4,-8.4,3.6),(9.5,.6,-9.4,1.5),(13.5,-1.5,-4.6,1.9),(17,-.6,-1.9,3.0),(20,.2,-2.6,3.6),(25,-.6,-9.5,5.4),(29,-.2,-3.0,15),(32,0,1.9,25),(44,0,1.9,25)],t)
        u=ss(26,31.6,t);g_=path([(0,0,3.0,1.9),(5,2.6,3.4,1.6),(9.5,.6,1.5,1.4),(13.5,1.8,1.9,1.1),(17,3.1,2.9,1.6),(20,2.9,3.4,1.7),(25,0,4.2,2.0),(29,0,3.0,.8),(32,0,1.91,0),(44,0,1.91,0)],t)
        le=path([(0,26.),(5,34.),(9,28.),(17,34.),(25,25.),(32,36.),(44,36.)],t);foc=p if 6<t<24 else (sp if t<=6 else g_);cam(c_,g_,le,foc,3.0 if t<24 else 0)
        if t>=31.95:CAM.rotation_euler=(0,0,0)
    return f
