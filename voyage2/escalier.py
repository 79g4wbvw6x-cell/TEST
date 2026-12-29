"""Le grand escalier, 21,5 s à 29 s : on sort de la lumière de la boule ; une marche par temps de musique ; on passe derrière une colonne."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from plan import *
t0,t1=21.5,29.0;R=.40;T0=22.5;N_=12;Y0=4.;g=.62;h=.30;zt=N_*h;YH=Y0+N_*g
PI=matiere('beige_wall_001',2.2,teinte='#F2E6D4',rug=(.4,.85),bosse=.004,val=1.5,sale=.45);MA=matiere('marble_01',3.2,rug=(.10,.42),bosse=.002,val=1.12,sale=.35);SO=matiere('floor_tiles_06',2.4,rug=(.06,.42),bosse=.001,sat=.8,val=1.05,sale=.25);VE=matiere('velour_velvet',1.1,uv=True,rug=(.7,1),bosse=.0015,sheen=.05,val=.45,teinte='#FF8A86');LA=laiton();LB=laiton(.38,'#B98636')
mail('sol',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],SO)
def marche(y,z,l,m):      # nez de marche mouluré
    pr=[(y+.05,z-h),(y+.05,z-.085)]+moulure(y+.05,z-.085,y+.02,z-.05,5)+[(y+.035-.045*sin(a),z-.024-.024*cos(a)) for a in np.linspace(0,pi,9)]+[(y+g+.06,z)];tissu(np.array([[(x,p,q) for p,q in pr] for x in(-l,l)]),'marche',m,ang=30)
for i in range(N_):
    y,z=Y0+i*g,h*(i+1);marche(y,z,2.02,MA)
    for s in(-1,1):boite((.02,g+.03,z),(s*2.01,y+g/2,z/2),MA,0)
boite((14,16,zt),(0,YH+8.0,zt/2),MA,0)
# tapis qui épouse les marches, tringles de laiton
P=[(-14,.012),(Y0+.03,.012)]
for i in range(N_):y,z=Y0+i*g,h*(i+1);P+=[(y+.038,z-h+.02),(y+.038,z-.06),(y-.012,z-.045),(y-.016,z-.012),(y+.006,z+.012),(y+g*.5,z+.013),(y+g+.02,z+.013)]
P+=[(YH+15,zt+.013)];P=np.array(P);L_=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]);tissu(np.array([[(x,p,q) for p,q in P] for x in np.linspace(-1.12,1.12,9)]),'tapis',VE,np.array([[(x,l) for l in L_] for x in np.linspace(-1.12,1.12,9)]),ang=60)
for s in(-1,1):tissu(np.array([[(s*x,p,q+.004) for p,q in P] for x in(1.0,1.05)]),'galon',LA,ang=60)
NZ=[]
for i in range(N_):
    o=tour([(0,-1.24),(.016,-1.24),(.016,1.24),(0,1.24)],'tringle',LA,14);o.rotation_euler=(0,pi/2,0);o.location=(0,Y0+i*g+.018,h*i+.034)
    for s in(-1,1):boule(.032,(s*1.25,Y0+i*g+.018,h*i+.034),LA,0,20)
# balustrade tournée
pb=[(0,0),(.105,0),(.105,.05)]+moulure(.09,.05,.05,.12,6)+[(.045,.14)]+[(.045+.052*sin(pi*u)**1.4*(1-.35*u),.14+.42*u) for u in np.linspace(0,1,16)]+moulure(.045,.56,.045,.61,6,'tore')+moulure(.045,.62,.09,.69,6)+[(.10,.70),(.10,.75),(0,.75)]
BA=groupe([tour(pb,'balustre',MA,24)],'balustre')
for s in(-1,1):
    for i in range(N_):
        for d in(.16,.46):pose(BA,(s*1.83,Y0+i*g+d,h*(i+1)))
    pm=[(-.13,.0),(-.13,.05)]+moulure(-.13,.05,-.10,.10,5)+[(-.08,.15),(0,.175),(.08,.15)]+moulure(.10,.10,.13,.05,5)+[(.13,0),(-.13,0)];a_,b_=(Y0-.02,h*1+.62),(YH+.1,h*N_+.72+.10);tissu(np.array([[(s*1.83+p,y,z+q) for p,q in pm] for y,z in((Y0-.05,h+.72),(YH+.15,zt+.79+h*.25))]),'rampe',MA,ang=30)
    for y,z in((Y0-.28,0),(YH+.35,zt)):
        boite((.46,.46,1.25),(s*1.83,y,z+.62),MA,.02);boite((.58,.58,.10),(s*1.83,y,z+1.29),MA,.02);boite((.56,.56,.16),(s*1.83,y,z+.08),MA,.02);o=tour([(0,0),(.17,0),(.17,.03)]+moulure(.15,.03,.05,.14,8)+[(.035,.30)]+moulure(.035,.30,.09,.44,8)+[(.10,.47),(0,.48)],'pied',LA,32);o.location=(s*1.83,y,z+1.34);boule(.21,(s*1.83,y,z+2.0),boule_mat(1.9,chaud=True,nom='globe'),38,48)
# colonnes, mur, voûte à caissons
HC=10.2;CO=groupe(colonne(.55,HC,MA,PI,LB),'colonne');CP=groupe(colonne(.46,7.6,MA,PI,LB),'colonnep')
for s in(-1,1):
    for y in np.arange(-6.5,21,4.4):pose(CO,(s*4.75,y,0))
    pr=[(0,0),(0,.28),(-.05,.30),(-.05,.62)]+moulure(-.05,.62,-.18,.78)+[(-.03,.84),(-.03,1.5)]+moulure(-.03,1.5,-.55,1.95)+[(-.55,2.05),(3.2,2.05)];tissu(np.array([[(s*(4.2-p*-1 if False else 4.2+p),y,HC+q) for p,q in pr] for y in(-12,24)]),'ent',PI,ang=25);boite((3.4,36,.4),(s*5.9,6,HC+.1),PI,0)
boite((.4,40,12),(7.9,6,6),PI,0);tissu(np.array([[(7.66+.05*sin(y*5.2),y,z) for z in(1.2,9.6)] for y in np.linspace(-8,22,420)]),'tenture',VE,np.array([[(y,z) for z in(1.2,9.6)] for y in np.linspace(-8,22,420)]),ang=180)
nc,nl=9,16;na,nn=nc*20,nl*20;a=np.linspace(0,pi,na+1);y=np.linspace(-12,24,nn+1);AA,YY=np.meshgrid(a,y,indexing='ij');fa=(AA/pi*nc)%1;fy=((YY+12)/36*nl)%1;dd=np.maximum(np.abs(fa-.5),np.abs(fy-.5))*2;RR=4.45+np.where(dd<.80,.12,0)+np.where(dd<.64,.12,0);ro=np.hypot(fa-.5,fy-.5);RR-=np.where(ro<.18,.12*(1-(ro/.18)**2)*(1+.3*np.cos(8*np.arctan2(fy-.5,fa-.5))),0);tissu(np.stack([RR*np.cos(AA),YY,HC+2.0+RR*np.sin(AA)],-1),'voute',PI,ang=28)
CH=scan('Chandelier_03',3.);
for y in(3.,14.):pose(CH,(0,y,9.6));boite((.03,.03,4.5),(0,y,14.6),LB,0);l=bpy.data.lights.new('lu','POINT');l.energy=240;l.color=hexa('#FFB061')[:3];l.shadow_soft_size=.6;q=lie(bpy.data.objects.new('lu',l));q.location=(0,y,10.4)
Xc,Yc=-2.95,12.4;pose(CP,(Xc,Yc,zt));pose(CP,(-Xc,Yc,zt));bu=scan('marble_bust_01',1.7)
for s in(-1,1):o=tour([(0,0),(.46,0),(.46,.12)]+moulure(.42,.12,.34,.28)+[(.33,1.3)]+moulure(.33,1.3,.44,1.48)+[(.44,1.6),(0,1.6)],'piedestal',PI,48);o.location=(s*3.0,2.2,0);pose(bu,(s*3.0,2.2,1.6),pi if s>0 else pi)
# au fond, la grande porte de lumière
for s in(-1,1):boite((6,.8,14),(s*4.9,21,zt+7),PI,0)
boite((4,.8,6),(0,21,zt+10.2),PI,0);l=bpy.data.lights.new('p','AREA');l.shape='RECTANGLE';l.size=3.6;l.size_y=7;l.energy=2600;l.color=hexa('#FFC27A')[:3];o=lie(bpy.data.objects.new('p',l));o.location=(0,22.5,zt+3.6);o.rotation_euler=(-pi/2,0,0)
def sol_(i):return (0.,Y0-.55) if i<0 else (h*(i+1),Y0+i*g+.30)
def pos(t):
    if t<T0-.5:u=cl((t-21.3)/(T0-.5-21.3));return (0,mix(1.6,Y0-.55,u*u*(1.6-.6*u)),R+.02)
    k=(t-T0+.5)/.5-1;i=math.floor(k);f=k-i
    if i>=N_-1:v=t-(T0+(N_-1)*.5);return (0,sol_(N_-1)[1]+1.24*v+1.6*v*v,zt+R+.02)
    a,b=sol_(i),sol_(i+1);return (0,mix(a[1],b[1],f),mix(a[0],b[0],f)+R+.02+1.5*f*(1-f))
def doux(t):w=[(j*.10,math.exp(-j*j/9)) for j in range(-7,8)];s=sum(q for _,q in w);return sum((np.array(pos(cl(t+e,21.31,29.6)))*(q/s) for e,q in w),np.zeros(3))
B,Lb=boule(R,pos(t0),boule_mat(1.35,chaud=True),60,128);roule(B,Lb,pos,t0,t1+.1,R)
IV=boule_mat(.45,nom='amis')
for dx,re in((-1.45,.62),(1.45,1.13),(-.75,1.62),(.85,2.12),(-1.4,2.6)):      # les autres montent aussi
    o=boule(.29,(0,0,0),IV,0,64);roule(o,None,lambda t,dx=dx,re=re:(lambda p:(dx,p[1],p[2]-R+.29))(pos(max(21.31,t-re))) if t-re>21.31 else (dx,1.6-(21.31-t+re)*1.3,.31),t0,t1,.29)
KR=[(21.5,(0,-R-.05,.02, 36,.05,8)),(21.85,(.12,-1.6,.35, 32,1.6,4)),(22.8,(.55,-5.0,1.25, 28,5.0,2.4)),(25.5,(-.75,-4.7,1.55, 29,4.8,2.2)),(27.6,(.35,-4.5,1.6, 30,4.6,2.2))]
KC=[]
for t in np.arange(t0,28.01,.1):p=doux(t) if t>21.8 else np.array(pos(t));k=cle(KR,t);w=ss(21.7,22.8,t);KC.append((t,(p[0]+k[0],p[1]+k[1],p[2]+k[2],p[0],p[1]+mix(.6,1.6,w),p[2]+mix(.0,.95,w),k[3],k[4],k[5])))
KC+=[(28.55,(-1.45,9.6,5.35, -.7,16,5.4, 30,4.2,2.6)),(29.0,(Xc,Yc-.84,zt+1.7, Xc,Yc+4,zt+1.7, 30,.5,5))]
ciel('wasteland_clouds_puresky',150,.7);soleil((.80,.30,-.52),7.5,'#FFCB92',.4);brume(.013,(0,6,8),(30,40,18),'#FFE9CC',.55)
camera(KC,t0,t1);calcule(.08)
