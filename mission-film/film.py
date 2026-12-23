"""Vidéo « Zéro » (TikTok, 24 s, 9:16). blender -b -P film.py -- largeur samples dossier debut:fin[:pas] (images à 60 i/s) | t1,t2,..."""
import bpy,bmesh,sys,math,os,time
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];FN='/tmp/claude-0/s/902918356511/scratchpad/'
_s=open(os.path.dirname(os.path.abspath(__file__))+'/outils3d.py').read();exec(_s)
S.render.resolution_y=W*16//9;cd_.sensor_fit='HORIZONTAL';c.max_bounces=5;c.diffuse_bounces=3;S.render.film_transparent=False
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(clamp((x-a)/(b-a)))
def back(a,b,x,s=1.9):u=clamp((x-a)/(b-a))-1;return 1+(s+1)*u**3+s*u*u      # dépasse puis revient
def outq(a,b,x):return 1-(1-clamp((x-a)/(b-a)))**4
def inq(a,b,x):return clamp((x-a)/(b-a))**3
# --- couleurs : celles de la marque, en grands aplats
C=dict(nuit='#1A2340',or_='#E2B04A',ivoire='#F4EDDD',brique='#C4502F',bleu='#3E5FA8',noir='#07090F',vert='#5E8C6A')
MT={k:mat('m_'+k,v,.9,bump=.10,bs=2.2,var=.055) for k,v in C.items()}      # mur peint
MB={k:mat('b_'+k,v,.52,bump=.10,bs=5,var=.10) for k,v in C.items()}      # bois peint à la main
ORM=mat('orm','#D9A441',.33,1);CAR=mat('carton','#B48A5C',.85,bump=.12,bs=9,var=.16);SCO=mat('scotch','#D8BE8E',.35);PIR=mat('pierre','#E3D8C3',.8,bump=.16,bs=6,var=.12);ARD=mat('ardoise','#39414F',.6,bump=.2,bs=9,var=.25);MOU=mat('mousse','#C4502F',1,bump=1.,bs=30,var=.3);VIT=mat('vitre','#2A3650',.12,coat=.4);PAP=mat('papier','#F6F0E2',.9,var=.03,bs=2)
def parquet(c='#7A5636'):
    M=mat('parquet',c,.42,bump=.08,bs=6,coat=.08);T=M.node_tree;L=T.links.new;tc=T.nodes.new('ShaderNodeNewGeometry');mp=T.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,pi/2);b=T.nodes.new('ShaderNodeTexBrick');L(tc.outputs['Position'],mp.inputs[0]);L(mp.outputs[0],b.inputs['Vector']);q=lin(c)
    for k,f in(('Color1',1.1),('Color2',.72),('Mortar',.18)):b.inputs[k].default_value=tuple(v*f for v in q[:3])+(1,)
    b.inputs['Scale'].default_value=1;b.inputs['Mortar Size'].default_value=.012;b.inputs['Brick Width'].default_value=3.1;b.inputs['Row Height'].default_value=.46;L(b.outputs[0],T.nodes['Principled BSDF'].inputs['Base Color']);return M
PAR=parquet();TXI=mat('txi','#FFF6E4',.5,em=1.15);LUM=mat('lum','#FFD592',.5,em=6);VEL=mat('vel','#9E2B22',.8,sheen=.6)
W0=bpy.data.worlds.new('w');S.world=W0;W0.use_nodes=True;WB=W0.node_tree.nodes['Background'];WB.inputs[0].default_value=lin('#C9D2E6')
def monde(v,col='#C9D2E6'):WB.inputs[1].default_value=v;WB.inputs[0].default_value=lin(col)
# --- plans : chaque décor ne contient que ses objets
PL={};cur=[None]
class plan:
    def __init__(s,n):s.n=n
    def __enter__(s):s.a=set(bpy.data.objects);return s
    def __exit__(s,*a):PL[s.n]=[o for o in bpy.data.objects if o not in s.a and o is not CAM]
def montre(n):
    if cur[0]==n:return
    cur[0]=n
    for k,L in PL.items():
        for o in L:o.hide_render=k!=n
def zero(M,k=1.,ep=.36,pr=.42):      # le zéro : anneau ovale, bords ronds
    m=bmesh.new();N,P=96,28;a,b=.78*k,1.12*k;V=[]
    ao,bo,ai,bi=1.09*k,1.42*k,.44*k,.80*k
    for i in range(N):
        t=2*pi*i/N;R=[]
        for j in range(P):
            u=2*pi*j/P;f=lambda v:math.copysign(abs(v)**.62,v);e,d=f(math.cos(u)),f(math.sin(u))*pr*k
            R.append(m.verts.new((((ao+ai)/2+(ao-ai)/2*e)*math.cos(t),d,((bo+bi)/2+(bo-bi)/2*e)*math.sin(t))))
        V.append(R)
    for i in range(N):
        for j in range(P):m.faces.new((V[i][j],V[i][(j+1)%P],V[(i+1)%N][(j+1)%P],V[(i+1)%N][j]))
    bmesh.ops.recalc_face_normals(m,faces=m.faces);me=bpy.data.meshes.new('zero');m.to_mesh(me);o=add(me,M,smooth=False)
    for p in me.polygons:p.use_smooth=True
    return o
def carte(w,h,loc,M,e=.10,q=0,rr=.42):
    P=[];R=min(rr,h/2-.001)
    for cx,cz,a0 in((w/2-R,h/2-R,0),(-w/2+R,h/2-R,90),(-w/2+R,-h/2+R,180),(w/2-R,-h/2+R,270)):
        P+=[(cx+R*math.cos(math.radians(a0+9*i)),cz+R*math.sin(math.radians(a0+9*i))) for i in range(11)]
        if a0==180 and q:g=-w*.22 if q<0 else w*.22;P+=[(g-.22,-h/2),(g-.30*(1 if q>0 else -1)*-1-.05,-h/2-.42),(g+.22,-h/2)]
    return prism(P,e,M,loc,.012,(pi/2,0,0))
HZ=1.42      # demi-hauteur du zéro
MX={k:mat('x_'+k,v,.9) for k,v in C.items()}      # textes : mats, sans reflet
for m in list(MX.values())+list(MT.values()):m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08
def T3(s,size,loc,M,ext=.02,font='geist6',al='CENTER',ls=.95):
    M=next((MX[k] for k in C if M is MB[k]),M)
    o=text(s,size,loc,M,ext=ext,font=font);o.data.align_x=al;o.data.space_character=ls;o.data.space_line=.92;return o
def fond(M,y=6,z0=None):
    box((60,.2,60),(0,y,0),M,0)
    if z0 is not None:box((60,60,.2),(0,y-20,z0-.1),M,0)
def lampes(cle=900,col='#FFF1DC',cote=250,z=9):
    light('AREA',(-6.5,-10,z+1),cle*1.7,col,6,(0,1,0));light('AREA',(9,-7,2),cote*1.3,'#D6DEF2',8,(0,0,0))
def esc(o,k,kz=None):o.scale=(k,k,k if kz is None else kz)
def cache(o,v):o.scale=(1e-4,)*3 if not v else o.scale
L_=50;LARG=lambda d:d*36/L_      # largeur visible à la distance d
# 1. ACCROCHE  0-2 s
with plan('A'):
    A_f=mat('A_f',C['nuit'],.9);A_f.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08;A_z=mat('A_z',C['or_'],.5,bump=.10,bs=5,var=.10);A_t=mat('A_t',C['ivoire'],.8,em=.25);fond(A_f,3.2)
    A_0=zero(A_z,1.75);A_w=[T3(w,1.45,(0,0,-3.0),A_t) for w in('contact','diplôme','expérience','Parfait.')];A_w[2].data.size=1.28;A_w[3].data.size=1.75;lampes(1100)
def pA(t):
    monde(.55);k=min(3,int(t/.5));u=t-k*.5
    B=k==3;A_f.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=lin(C['brique'] if B else C['nuit'])
    p=1+.10*math.exp(-u*9)*(1 if t>.02 else .0);A_0.scale=(p*1.75/1.75,p,p*(1+.05*math.exp(-u*9)));A_0.location=(0,0,1.15);A_0.rotation_euler=(0,.10*math.sin(t*6.3)*(not B),0)
    for i,o in enumerate(A_w):
        o.hide_render=i!=k;o.rotation_euler=(pi/2-(1-back(0,.17,u))*1.5*(t>.17),0,0)
    if B:      # on plonge dans le zéro
        z=inq(1.62,2.0,t);A_0.rotation_euler=(0,0,0);cam((0,mix(-13.4,-1.0,z),mix(0,1.15,sm(1.55,1.8,t))),(0,4,mix(0,1.15,sm(1.55,1.8,t))),L_)
    else:cam((0,-13.4+.35*t,0),(0,4,0),L_)
# 2. LA LIGNE DE DÉPART  2-4 s
with plan('B'):
    fond(MT['or_'],26,0);B_z=[]
    cols=['ivoire','nuit','brique','bleu','ivoire','brique','nuit','bleu','ivoire']
    for j in range(3):
        for i in range(5):
            k=[.62,.8,.7,.55,.75][(i*2+j)%5];o=zero(MB[cols[(i*3+j*4)%9]],k);o.location=((i-2)*1.62+(j%2)*.8-.4,j*1.9,HZ*k);B_z.append((o,k,(i*7+j*3)%5/5))
    box((14,.34,.03),(0,-1.5,.0),MB['ivoire'],0);T3('La politique,',1.12,(0,5.4,6.35),MB['nuit']);T3('en partant de zéro.',.90,(0,5.4,5.25),MB['nuit']);light('SUN',(0,0,10),2.6,'#FFF3DE',.2,None).rotation_euler=(.75,-.45,0)
def pB(t):
    monde(.75);u=t-2;z=outq(0,.9,u)
    for o,k,f in B_z:
        b=((u+f*.18)/.5)%1;h=.34*4*b*(1-b)*k;q=1-.16*math.exp(-b*9)-.10*math.exp(-(1-b)*9);o.location.z=HZ*k*q+h;o.scale=(1+(1-q)*.6,1,q)
    q=inq(3.72,4.0,t);cam((0,mix(-2.5,-8.6,z)+.35*u,mix(1.0,3.2,z)+q*7),(0,6,mix(1.4,3.0,z)+q*9),L_)
# 3. LES MISSIONS  4-8 s
def scene_mission(n,M,bt,cl):
    pass
with plan('C0'):
    fond(MT['ivoire'],5,-3.1);C0_t=[T3('Tu choisis',1.12,(0,1.2,2.9),MB['nuit']),T3('une mission.',1.12,(0,1.2,1.75),MB['brique'])];C0_z=zero(ORM,1.05);lampes(1200)
def pC0(t):
    monde(.8);u=t-4;x=mix(-5.5,0,outq(0,.62,u));C0_z.location=(x,0,-3.1+HZ*1.05+.0);C0_z.rotation_euler=(0,x*.92,0)
    j=inq(.72,1.0,u);C0_z.location.z+=j*9
    for i,o in enumerate(C0_t):o.location.z=(2.9,1.75)[i]-(1-back(.02+i*.09,.3+i*.09,u))*3;o.location.y=1.2
    cam((0,-12.8+.3*u,0),(0,3,0),L_)
# micro
with plan('C1'):
    fond(MT['bleu'],5,-3.1);C1_g=[]
    C1_g.append(cyl(.24,2.6,(0,0,-1.6),mat('manche','#15171C',.38,.4),.05,r2=.33));C1_g.append(box((1.02,1.02,.86),(0,0,.05),PAP,.05));C1_g.append(ball(.70,(0,0,.98),MOU));C1_b=[]
    q=text('Zéro',.50,(0,-.53,-.02),MB['nuit'],ext=.004,font='serif');q.parent=C1_g[1];q=ball(.045,(-.0,-.52,.30),ORM);q.parent=C1_g[1]
    for i,(x,z,w,k,s) in enumerate(((-2.0,1.75,2.3,1,'Et vous ?'),(1.95,2.45,2.1,-1,'Moi, je…'),(2.15,.15,1.6,-1,'Bof.'))):
        o=carte(w,.94,(x,.6,z),PAP,.08,k);q=T3(s,.46,(0,0,.13),MB['nuit'],ext=.003);q.rotation_euler=(0,0,0);q.parent=o;C1_b.append(o)
    C1_t=T3('Interroge\nton quartier.',.98,(0,-.6,4.75),MB['ivoire']);lampes(1300)
    C1_z=zero(ORM,.8);C1_z.location=(-2.1,-.3,-3.1+HZ*.8)
def pC1(t):
    monde(.7);u=t-5;b=back(0,.3,u);r=.16*math.sin(u*6.3)
    for o,z in zip(C1_g,(-1.6,.05,.98)):o.location=(math.sin(r)*(z+3),0,z-(1-b)*5);o.rotation_euler=(0,r,0)
    for i,o in enumerate(C1_b):k=back(.12+i*.14,.36+i*.14,u);esc(o,max(k,1e-4))
    C1_z.rotation_euler=(0,.25*math.sin(u*12.6),0);C1_t.location.z=3.95+(1-back(0,.25,u))*3;cam((0,-12.8+.4*u,0),(0,3,0),L_)
# mairie
with plan('C2'):
    fond(MT['brique'],5,-3.1);z=-3.1;C2=[]
    C2+=[box((4.7,1.5,2.75),(0,.8,z+1.72),PIR,.02),box((4.95,1.7,.36),(0,.8,z+.18),PIR,.03),box((5.0,1.8,.14),(0,.8,z+2.02),PIR,.02),box((5.1,1.9,.20),(0,.8,z+3.18),PIR,.03)]
    C2.append(prism([(-2.45,0),(2.45,0),(2.0,1.05),(-2.0,1.05)],1.5,ARD,(0,.8,z+3.28),.02,(pi/2,0,0)))
    C2+=[box((1.5,.5,1.5),(0,.0,z+3.7),PIR,.02),prism([(-.95,0),(.95,0),(0,.52)],.62,PIR,(0,.0,z+4.45),.02,(pi/2,0,0)),cyl(.42,.08,(0,-.27,z+3.86),PAP,.01,(pi/2,0,0))]
    to=bpy.data.objects.new('cad',None);to=torus=None
    for a in range(12):C2.append(box((.022,.02,.07),(.34*math.sin(a*pi/6),-.32,z+3.86+.34*math.cos(a*pi/6)),MB['nuit'],0,(0,a*pi/6,0)))
    C2+=[box((.035,.02,.24),(.06,-.33,z+3.94),MB['nuit'],0,(0,.62,0)),box((.028,.02,.32),(-.10,-.335,z+3.93),MB['nuit'],0,(0,-.95,0))]
    for i in range(3):C2.append(box((1.9-.3*i,1.0-.25*i,.13),(0,-.32+.1*i,z+.065+.13*i),PIR,.015))
    C2+=[box((1.0,.14,1.42),(0,.05,z+1.09),PIR,.02),box((.40,.10,1.24),(-.215,-.02,z+1.02),MB['nuit'],.01),box((.40,.10,1.24),(.215,-.02,z+1.02),MB['nuit'],.01)]
    for x_ in(-1.65,1.65):
        for z_,h_ in((1.14,1.0),(2.58,.74)):
            C2+=[box((.62,.1,h_+.12),(x_,.03,z+z_),PIR,.015),box((.48,.1,h_),(x_,.0,z+z_),VIT,0),box((.03,.12,h_),(x_,-.02,z+z_),PAP,0),box((.48,.12,.03),(x_,-.02,z+z_+.08),PAP,0),box((.72,.2,.06),(x_,.0,z+z_-h_/2-.07),PIR,.01)]
            for s_ in(-1,1):
                C2.append(box((.29,.06,h_+.04),(x_+s_*.47,-.02,z+z_),MB['bleu'],.008))
                for q_ in range(int(h_/.11)):C2.append(box((.22,.03,.022),(x_+s_*.47,-.055,z+z_-h_/2+.07+.11*q_),MB['nuit'],0))
    C2.append(text('MAIRIE',.40,(0,.02,z+2.44),MB['nuit'],ext=.02,font='serif-r'));C2.append(cyl(.03,1.5,(0,.0,z+5.6),ORM,0))
    C2_d=[box((.36,.03,.66),(.20+.36*i,.0,z+5.95),MB[k],0) for i,k in enumerate(('bleu','ivoire','brique'))];C2_o=PL
    C2_t=T3('Va au conseil\nmunicipal.',.98,(0,-.6,4.6),MB['ivoire']);lampes(1300);C2_z=zero(ORM,.62);C2_e=bpy.data.objects.new('e',None);S.collection.objects.link(C2_e)
    for o in C2+C2_d:o.parent=C2_e;o.matrix_parent_inverse.identity();o.location.z-=z
    C2_e.location.z=z
def pC2(t):
    monde(.7);u=t-6;b=back(0,.3,u,1.1);C2_e.scale=(.9+.22*(1-b),.9,.87*max(b,.01));x=mix(-4.6,-2.05,sm(.15,.95,u));C2_z.location=(x,-1.7,-3.1+HZ*.62);C2_z.rotation_euler=(0,x*1.55,0)
    for i,o in enumerate(C2_d):o.location.y=.0+.05*math.sin(u*13+i*1.3)
    C2_t.location.z=3.95+(1-back(0,.25,u))*3;cam((0,-12.8+.4*u,0),(0,3,0),L_)
# coup de main
with plan('C3'):
    fond(MT['nuit'],5,-3.1);z=-3.1;C3=[]
    for i,(x,h,w,n_,a) in enumerate(((-1.65,0,2.15,'LIVRES',.05),(.62,0,2.0,'COURSES',-.07),(-.55,1,2.05,'VÊTEMENTS',.10),(-.45,2,1.7,'JOUETS',-.12))):
        o=box((w,1.7,1.48),(x,.6,z+.75+h*1.49),CAR,.018);o.rotation_euler=(0,0,a);q=box((.26,1.708,1.488),(0,0,0),SCO,0);q.parent=o;q=box((w*.62,.02,.42),(0,-.87,-.12),PAP,0);q.parent=o;q=text(n_,.23 if len(n_)<9 else .20,(0,-.885,-.13),MB['nuit'],ext=.002,font='geist6');q.parent=o
        for sx in(-1,1):q=box((.02,.42,.13),(sx*w/2,0,.35),MB['noir'],.0);q.parent=o
        C3.append((o,z+.75+h*1.49,i))
    C3_t=T3('Donne un\ncoup de main.',.98,(0,-.6,4.6),MB['ivoire']);lampes(1300);C3_z=zero(ORM,.66)
def pC3(t):
    monde(.6);u=t-7
    for o,h,i in C3:
        a=.04+i*.11;f=inq(a,a+.16,u);o.location.z=h+(1-f)*9;q=math.exp(-max(0,u-a-.16)*14)*(u>a+.16);o.scale=(1+.12*q,1,1-.16*q)
    C3_z.location=(2.55,-.9,-3.1+HZ*.66+abs(math.sin(u*6.3))*.5);C3_t.location.z=3.95+(1-back(0,.25,u))*3;cam((0,-12.8+.4*u,0),(0,3,0),L_)
# 4. LES POINTS  8-10 s
with plan('D'):
    fond(MT['or_'],5,-3.1);NOI=mat('compteur','#1B2233',.45,bump=.05,bs=6);D_x=(-1.62,0,1.62);D_c=[]
    for z_,h_ in((3.78,1.5),(.02,1.5)):box((5.7,.6,h_),(0,0,z_),NOI,.05)
    for x_ in(-2.68,-.81,.81,2.68):box((.30,.56,2.6),(x_,.02,1.9),NOI,.02)
    for x_ in(-2.62,2.62):
        for z_ in(4.30,-.50):cyl(.08,.05,(x_,-.32,z_),ORM,.012,(pi/2,0,0));box((.10,.01,.02),(x_,-.35,z_),NOI,0,(0,.5,0))
    T3('POINTS',.56,(0,-.31,3.74),ORM,ext=.02).data.space_character=1.25;box((5.5,.05,5.0),(0,1.25,1.9),mat('fondc','#0C101A',.8),0)
    for x_ in D_x:
        L=[]
        for q in range(10):
            p=box((1.34,.06,1.86),(x_,.2,0),PAP,.02);n_=T3(str(q),2.15,(0,-.04,-.02),MB['nuit'],ext=.003);n_.parent=p;p['n']=n_;g=box((1.30,.02,.03),(0,-.045,.0),mat('trait%d'%q,'#CFC6B2',.9),0);g.parent=p;g.hide_render=True;L.append(p)
        D_c.append(L)
    D_t=T3('Mission faite,\npoints gagnés.',.92,(0,-.4,-1.6),MB['nuit']);lampes(1300)
def roule(t,a,d):return back(a,a+d,t,.9)
def pD(t):
    monde(.75);u=t-8;V=(2*roule(u,1.02,.5),5*roule(u,.02,.5)+5*roule(u,1.0,.42),10*roule(u,.0,.38)+10*roule(u,1.0,.38))      # 000, 050, 200
    for L,v in zip(D_c,V):
        for q,p in enumerate(L):f=(q-v+5)%10-5;a=f*pi/5;p.location.y=.16+2.92*(1-math.cos(a));p.location.z=1.9+2.92*math.sin(a);p.rotation_euler=(-a,0,0);p.hide_render=abs(f)>1.12;p['n'].hide_render=abs(f)>.93
    D_t.location.z=-1.65-(1-outq(.1,.45,u))*3;b=.05*(math.exp(-max(0,u-.45)*12)*(u>.45)+math.exp(-max(0,u-1.45)*12)*(u>1.45));cam((0,-12.8+.3*u-b*3,0),(0,3,0),L_)
# 5. TU MONTES  10-12 s
NM=14
with plan('E'):
    E_f=mat('E_f',C['nuit'],.6);fond(E_f,7);E_m=[]
    for i in range(NM):
        m=mat('E%d'%i,C['bleu'],.6,bump=.12,bs=4);h=12;o=box((1.62,3.2,h),(i*1.6,1,i*.95-h/2),m,.07);E_m.append((o,m))
    E_z=zero(ORM,.9);E_t=T3('Tu montes.',1.22,(0,0,0),MB['ivoire']);E_l=light('AREA',(-5,-7,9),1500,'#FFF1DC',5,(0,0,0));E_l2=light('AREA',(6,-5,3),350,'#BFD0FF',5,(0,0,0))
def marche(t):      # une marche par demi-temps
    b=(t-10)/.25;i=int(b);f=b-i;return i,f
def pE(t):
    monde(.5);i,f=marche(t);i+=2;x=(i+f)*1.6;zz=(i+min(1,f*1.25))*.95+1.15*4*f*(1-f)*.6;q=1-.2*math.exp(-f*8)
    E_z.location=(x,0,zz+HZ*.9*q);E_z.scale=(1+(1-q)*.6,1,q);E_z.rotation_euler=(0,sm(0,1,f)*pi,0)
    for j,(o,m) in enumerate(E_m):
        on=clamp((i+f-j)*8) if j<=i else 0;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=tuple(mix(a,b,on) for a,b in zip(lin(C['bleu']),lin(C['or_'])))
        d=math.exp(-f*8)*.16 if j==i else 0;o.location.z=j*.95-6-d
    s=(t-10)/.25+2+.3;cx,cz=s*1.6,s*.95;E_t.location=(cx-.1,-2.2,cz+4.6);E_t.scale=(max(back(10.02,10.3,t),.01),)*3;E_l.location=(cx-5,-7,cz+9);E_l2.location=(cx+6,-5,cz+3);z=inq(11.7,12,t)
    cam((cx+.3,-13.2+z*5,cz+.9),(cx+.3,4,cz+.9+z*3),L_)
# 6. LES PORTES  12-14 s
KP=['ivoire','brique','bleu','or_','noir'];NP=5;EC=8.0
with plan('F'):
    F_d=[]
    for i in range(NP-0):
        y=i*EC;M=MT[KP[i]]
        for sx in(-1,1):box((10,.3,30),(sx*(1.5+5),y,0),M,.0)
        box((3,.3,14),(0,y,2.7+7),M,0);box((3,.3,14),(0,y,-3.0-7),M,0)
        for sx in(-1,1):box((.16,.46,5.7),(sx*1.5,y,-.15),ORM,.04)
        box((3.16,.46,.16),(0,y,2.7),ORM,.04)
        P=box((2.94,.16,5.64),(1.47,0,0),MB[KP[(i+1)%5] if i<4 else 'nuit'],.03);h=bpy.data.objects.new('g',None);S.collection.objects.link(h);h.location=(-1.47,y,-.15);P.parent=h
        for zz in(1.35,-1.3):q=box((2.0,.2,2.1),(0,0,zz),MB[KP[(i+1)%5] if i<4 else 'nuit'],.06);q.parent=P
        kb=ball(.17,(1.12,-.2,0),ORM);kb.parent=P;F_d.append(h);light('AREA',(-2.5,y-4.5,6.5),620,'#FFF0DA',5,(0,y,0));box((22,EC if i else 14,.1),(0,y-(EC/2 if i else 7),-3.05),PAR,0);[box((7.0,.07,.42),(sx*(1.58+3.5),y-.18,-2.79),PAP,.015) for sx in(-1,1)]
    for y,L,M in((0,(('Des portes',1.12,5.0),('s’ouvrent.',1.12,3.85)),MB['nuit']),(EC,(('Des rencontres.',.86,3.75),),MB['ivoire']),(2*EC,(('Des stages.',1.05,3.75),),MB['ivoire']),(3*EC,(('Un réseau.',1.1,3.75),),MB['nuit'])):
        for q,k,z in L:T3(q,k,(0,y-.2,z),M,ext=.05)
    F_z=zero(ORM,.7)
def pF(t):
    monde(.65);u=t-12;b=u/.75;i=min(3,int(b));f=b-i;y=-13+EC*(i+sm(.42,1,f))-(0 if i<3 else 0)+.35*f      # on s'arrête devant chaque porte, puis on file à travers
    for k,h in enumerate(F_d):h.rotation_euler=(0,0,1.75*(back(k*.75+.22,k*.75+.55,u,1.0) if k<NP-1 else 0))
    cam((0,y,.55),(0,y+10,.55),L_);F_z.location=(0,y+8.3-1.2*sm(.4,1,f)*0,-3.0+HZ*.7+.5*abs(math.sin(b*pi)));F_z.rotation_euler=(0,0,sm(.3,1,f)*pi)
# 7. LE MYSTÈRE  14-19 s
with plan('G'):
    MN=mat('G_mur','#10141F',.6);MD=mat('G_porte','#3A2015',.42,coat=.25,bump=.05,bs=6);PIE=mat('G_pierre','#8D8778',.6,bump=.08,bs=5);SOL=mat('G_sol','#0B0D14',.13,coat=.5)
    for sx in(-1,1):box((12,.6,30),(sx*(2.0+6),0,6),MN,0)
    box((4.0,.6,20),(0,0,4.9+10),MN,0);box((60,40,.2),(0,-15,-3.1),SOL,0)
    for sx in(-1,1):
        cyl(.42,7.6,(sx*2.75,-.75,.7),PIE,.03);cyl(.60,.3,(sx*2.75,-.75,-2.9),PIE,.05);cyl(.60,.34,(sx*2.75,-.75,4.65),PIE,.05)
    box((7.0,1.3,.5),(0,-.7,5.08),PIE,.05);box((7.4,1.5,.2),(0,-.75,5.42),PIE,.04)
    from importlib.machinery import SourceFileLoader
    G_p=[]      # au-dessus de la porte, l'hémicycle en relief
    for r,n in((.78,7),(1.12,9),(1.46,11)):
        for i in range(n):a=pi*(i+.0)/(n-1);m=mat('G_l%d_%d'%(n,i),'#E9B44C',.4,.6);o=ball(.115,(-r*math.cos(a),-.5,5.75+r*math.sin(a)),m);G_p.append((o,m,a,r))
    G_v=[]
    for sx in(-1,1):
        h=bpy.data.objects.new('h',None);S.collection.objects.link(h);h.location=(sx*1.98,0,0);D_=box((1.96,.22,7.9),(-sx*.99,0,.9),MD,.03);D_.parent=h
        for zz,hh in((3.35,2.0),(.75,2.6),(-1.95,1.7)):
            q=box((1.36,.30,hh),(0,0,zz-.2),MD,.09);q.parent=D_
            for dx,dz,w_,h_ in((0,hh/2+.09,1.6,.06),(0,-hh/2-.09,1.6,.06),(.78,0,.06,hh+.22),(-.78,0,.06,hh+.22)):q=box((w_,.28,h_),(dx,0,zz-.2+dz),ORM,.015);q.parent=D_
        an=zero(ORM,.20);an.parent=D_;an.location=(-sx*.76*-1*-1,-.24,-1.0);G_v.append((h,sx))
    # derrière : une lumière, du velours rouge
    G_a=light('AREA',(0,5.5,2.5),0,'#FFC878',5,(0,0,.5));G_b=box((14,.2,16),(0,8,3),mat('G_fond','#FFCB7D',.5,em=3.2),0);SI=[]
    for i,(x,y,k) in enumerate(((-1.35,3.2,1),(1.35,3.2,1),(0,4.6,1.05),(-2.6,4.6,1.05),(2.6,4.6,1.05))):
        box((1.7*k,.5,2.2*k),(x,y+.5,-1.2),VEL,.22);cyl(.85*k,.5,(x,y+.5,-.1),VEL,.1,(pi/2,0,0));box((1.9*k,1.1,.7),(x,y,-2.2),VEL,.18)
        for s_ in(-1,1):ball(.17,(x+s_*.86*k,y-.35,-1.35),ORM)
    G_z=zero(ORM,.62);G_t=T3('Et tout en haut…',.86,(0,-1.6,8.35),TXI,ext=.03);G_c=T3('Chut.',2.5,(0,-4.2,.6),TXI,ext=.12);G_s=T3('C’est une\nsurprise.',1.12,(0,-4.2,-.9),TXI,ext=.05)
    G_k=light('AREA',(-5,-9,9),1500,'#AFC0FF',5,(0,0,1));G_r=light('AREA',(4,-7,8),500,'#FFD9A0',2,(0,0,5.4))
CLAC=18.0
def pG(t):
    monde(.22,'#6F86C0');u=t-15;ou=0
    if t<CLAC:ou=.80*sm(16.0,17.7,t)-0
    f=inq(CLAC-.13,CLAC,t);ou*=1-f
    for h,sx in G_v:h.rotation_euler=(0,0,-sx*ou*-1)
    G_a.data.energy=2600*clamp(ou*2.2);fe=t>=CLAC
    for o,m,a,r in G_p:
        on=sm(15.3+.0*a+r*.35+a*.18,15.7+r*.35+a*.18,t)*(1 if not fe else math.exp(-(t-CLAC)*7));em(m,.06+1.7*on)
    x=mix(-3.6,-.55,sm(15.2,16.5,t));G_z.location=(x,-3.4,-3.0+HZ*.62);G_z.rotation_euler=(0,x*1.55,0)
    if fe:q=outq(0,.5,t-CLAC);G_z.location=(-.55-.9*q,-3.4-1.4*q,-3.0+HZ*.62+max(0,1.1*4*q*(1-q)));G_z.rotation_euler=(0,-.55*1.55-1.5*q,0)
    G_t.hide_render=not(15.1<t<17.0);G_t.scale=(max(.01,back(15.1,15.4,t)),)*3
    G_c.hide_render=not(18.2<=t<19.0);G_c.scale=(max(.01,back(18.2,18.42,t)),)*3;G_s.hide_render=t<19.0;G_s.scale=(max(.01,back(19.0,19.25,t)),)*3;G_s.location=(0,-4.2,.7);G_c.location=(0,-4.2,.2)
    k=sm(15,17.9,t) if not fe else 1-.0*t;b=.25*math.exp(-max(0,t-CLAC)*9)*fe
    cam((0,mix(-16.5,-13.9,k)-b-.9*outq(0,.6,t-CLAC)*fe,1.25),(0,3,mix(1.9,1.55,k)),L_)
# 8. À TOI  19-24 s
with plan('H'):
    fond(MT['brique'],6,-3.1);H_t=[T3(s,1.45,(0,0,z),MB['ivoire']) for s,z in(('Gratuit.',3.6),('16-25 ans.',1.95),('Sans étiquette.',.35))];H_t[2].data.size=1.0;lampes(1300);H_z=zero(ORM,.8)
def pH(t):
    monde(.75);u=t-20
    for i,o in enumerate(H_t):a=i*.5;o.hide_render=u<a;o.scale=(max(.01,back(a,a+.22,u)),)*3;o.rotation_euler=(pi/2,(1-back(a,a+.3,u))*.35*(1 if i%2 else -1),0)
    x=mix(-4.6,4.8,clamp(u/1.7));H_z.location=(x,-1.0,-3.1+HZ*.8);H_z.rotation_euler=(0,x*1.2,0);cam((0,-12.8+.3*u,0),(0,3,0),L_)
with plan('I'):
    fond(MT['nuit'],3.2);I_b=carte(5.7,1.75,(0,0,.7),PAP,.14,-1,.62);I_q=bpy.data.objects.new('vide',None);S.collection.objects.link(I_q);I_l=[]
    lar=[1.02,.40,.70,.70,.40,.86,.84];x=-sum(lar)/2
    for ch,w_ in zip('MISSION',lar):o=T3(ch,1.12,(x+w_/2,-.20,.68),MB['brique'],ext=.02);I_l.append(o);x+=w_
    I_c=box((.09,.1,1.05),(0,-.22,.70),MB['nuit'],0);I_h=T3('Écris',1.35,(0,-.1,2.35),MB['ivoire']);I_s=T3('en commentaire.',.92,(0,-.1,-1.35),MB['ivoire']);lampes(1400);I_z=zero(mat('I_z',C['or_'],.5,bump=.10,bs=5,var=.10),1.75)
    I_n=T3('Mandat',.80,(-.80,-.1,3.95),MB['ivoire'],ext=.03);I_n2=T3('Zéro',.94,(1.24,-.1,3.95),MB['or_'],ext=.03,font='serif')
    I_p=bpy.data.objects.new('hemi',None);S.collection.objects.link(I_p);I_p.location=(0,-.1,4.95)      # logo : 27 places, trois dorées
    for r_,n,dq in((.62,7,(3,)),(.98,9,(7,)),(1.34,11,(1,))):
        for q in range(n):a=pi*q/(n-1);o=ball(.105,(-r_*math.cos(a),0,r_*math.sin(a)),MB['or_'] if q in dq else MB['ivoire']);o.parent=I_p
I_H=[(o,o.location.z) for o in [I_b,I_q,I_c,I_h,I_s,I_n,I_n2,I_p]+I_l]
BX=[-sum(lar)/2+sum(lar[:i]) for i in range(8)]
def pI(t):
    monde(.8);u=t-21.75;esc(I_b,max(.01,back(.1,.36,u)));esc(I_q,max(.01,back(.2,.42,u)));I_h.scale=(max(.01,back(0,.22,u)),)*3;n=0
    for i,o in enumerate(I_l):
        a=.5+i*.125;o.hide_render=u<a;o.scale=(max(.01,back(a,a+.14,u,3)),)*3;n+=u>=a
    I_c.hide_render=u<.36 or (n==7 and (u*2)%1>.5);I_c.location.x=BX[n]+.06;I_s.scale=(max(.01,back(1.5,1.75,u)),)*3;I_n.scale=I_n2.scale=(max(.01,back(.05,.3,u)),)*3
    q=math.exp(-((u-1.5)%.5)*9)*(u>1.5)*.045
    for o in(I_b,):o.scale=[v*(1+q) for v in o.scale]
    I_p.scale=(max(.01,back(0,.28,u)),)*3;z=inq(2.52,2.86,u)      # tout tombe, le zéro du début revient : la vidéo boucle
    for o,h in I_H:o.location.z=h-z*11
    q=back(2.86,3.16,u);I_z.location=(0,0,1.15);I_z.scale=(max(.01,q),)*3;I_z.hide_render=u<2.86;cam((0,-13.4,0),(0,4,0),L_)
SUITE=[(0,'A',pA),(2,'B',pB),(4,'C0',pC0),(5,'C1',pC1),(6,'C2',pC2),(7,'C3',pC3),(8,'D',pD),(10,'E',pE),(12,'F',pF),(15,'G',pG),(20,'H',pH),(21.75,'I',pI)];FIN=25.
def anim(t):
    a,n,f=[q for q in SUITE if t>=q[0]-1e-6][-1];montre(n);f(t)
if __name__=='__main__' and not os.environ.get('SANS'):
    if ':' in TT:q=[int(x) for x in TT.split(':')];F=[(i,i/60) for i in range(q[0],q[1],q[2] if len(q)>2 else 1)]
    else:F=[(int(round(float(x)*60)),float(x)) for x in TT.split(',')]
    os.makedirs(OUT,exist_ok=True)
    for i,t in F:
        if os.path.exists(OUT+f'/{i:05d}.ok'):continue
        T0=time.time();anim(t);S.frame_set(i);S.render.filepath=OUT+f'/x{os.getpid()}.exr';bpy.ops.render.render(write_still=False)
        for a,b in(('c',''),('a','_a'),('n','_n')):os.replace(OUT+f'/{a}{i:04d}.exr',OUT+f'/{i:05d}{b}.exr')
        open(OUT+f'/{i:05d}.ok','w').write('%.1f '%(time.time()-T0))
