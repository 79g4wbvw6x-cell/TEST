"""La dernière place, 29 s à 39 s : la boule prend son siège, tout s'allume, la caméra monte, la lumière baisse et les boules s'envolent former le logo."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from plan import *
sys.argv=[sys.argv[0],'--','-','100','1','anim2'];f_=H0+'/salle.py';exec(compile(open(f_,encoding='utf-8').read(),f_,'exec'))
import re
t0,t1=29.,39.;TP=33.;r_=R*.86;V0=Vector((MOI.x,MOI.y*(1-.05/3.42),MOI.z+.55+R*.80))
XC,YCo=-1.0,-13.2;pose(CO,(XC,YCo,0));pose(CO,(-XC*3.6,YCo,0));pose(CO,(XC*3.6,YCo,0))
l=bpy.data.lights.new('co','AREA');l.size=1.5;l.color=hexa('#FFCF9A')[:3];o=lie(bpy.data.objects.new('co',l));o.location=(XC+.7,YCo-1.75,2.3);o.rotation_euler=(Vector((XC,YCo,1.7))-o.location).to_track_quat('-Z','Y').to_euler();LCO=l
# où chaque boule doit arriver pour dessiner exactement le logo de la charte
YV,ZV,FV,DD=4.2,14.6,14.,9.;X_=open(H0+'/logo.svg').read();G=re.search(r'<g transform="translate\(([-\d.]+) ([-\d.]+)\) scale\(([\d.]+)\)">(.*?)</g>',X_,re.S);K=1/62;fac=(34/18.87)*(DD/FV);LO=[]
for c in re.finditer(r'<circle cx="([^"]*)" cy="([^"]*)" r="([^"]*)" fill="([^"]*)"',G[4]):LO.append(((float(G[1])+float(c[1])*float(G[3])-289.4)*K*fac,-(float(G[2])+float(c[2])*float(G[3])-150.6)*K*fac,float(c[3])*float(G[3])*K*fac,c[4].upper()=='#D8BC7A'))
ORD=[(j,i) for j,n in enumerate((5,9,13)) for i in range(n)];assert len(LO)==27
def pos(t):
    if t<TP-.62:y=cle([(28.8,(-9.0,)),(30.5,(-5.2,)),(32.0,(.35,)),(TP-.62,(1.15,))],t)[0];return (0,y,r_+.03)
    f=cl((t-TP+.62)/.62);a=Vector((0,1.15,r_+.03));p=a.lerp(V0,f);p.z+=4*.85*f*(1-f);e=t-TP
    if e>0:p.z+=.07*math.exp(-e*7)*abs(sin(e*13))
    return tuple(p)
def vol(o,dep,j,i,ray,f0=36.7):      # l'envol : chacune quitte son siège, tourne dans l'air et trouve sa place
    X,Z,r1,_=LO[ORD.index((j,i))];but=Vector((X,YV+Z,ZV-DD));td=f0+.028*((i*5+j*3)%13);D=Vector(dep);cen=Vector((0,YV,0))
    for f in range(int(f0*60)-2,int(t1*60)+4):
        t=f/60;u=s5(td,38.75,t);p=D.lerp(but,u);tw=(1-u)*u*4*1.15;q=p-cen;p=cen+Vector((q.x*cos(tw)-q.y*sin(tw),q.x*sin(tw)+q.y*cos(tw),q.z+.9*sin(u*pi)*((i%3)-1)));suit(o,'location',p,f);suit(o,'scale',(mix(1,r1/ray,u),)*3,f)
B,Lb=boule(r_,pos(t0),boule_mat(1.35,chaud=True,nom='heros'),130,128);roule(B,Lb,pos,t0,36.66,r_);vol(B,pos(36.7),0,2,r_)
fh=force(B.data.materials[0])
for f in range(int(t0*60)-2,int(t1*60)+4,2):t=f/60;e=t-TP;cle_val(fh,1,1.35+(1.5*math.exp(-e*2.4) if e>0 else 0)-.35*ss(37.6,38.6,t),f);suit(Lb.data,'energy',(130+(420*math.exp(-e*2) if e>0 else 0))*(1-ss(36.7,38.3,t)),f)
for (j,i),o in zip(SIE,SIO):      # la lumière se propage de siège en siège
    g=LO[ORD.index((j,i))][3];M=boule_mat(.42,chaud=g,nom='s');o.data.materials.clear();o.data.materials.append(M);k=force(M);dl=TP+.10+.075*(o.location-V0).length;haut_,bas_=(1.5,1.0) if g else (1.0,.80)
    for f in [int(t0*60)-2]+list(range(int(dl*60)-1,int(dl*60)+90,3)):e=f/60-dl;cle_val(k,1,(.62 if g else .42) if e<0 else mix(.42,bas_,min(1,e/.08))+haut_*math.exp(-e*3)*min(1,e/.08),f)
    vol(o,o.location.copy(),j,i,r_)
for l,v0 in [(su.data,9.5)]+[(q,None) for q in LUS]:      # les lustres s'allument, puis la salle s'éteint
    v0=v0 or 260
    for f in range(int(t0*60)-2,int(t1*60)+4,4):
        t=f/60;x=v0*(1-(ss(35.9,37.9,t) if l is su.data else ss(36.9,38.4,t)))
        if l is not su.data:x*=.5+2.2*ss(TP,TP+.5,t)
        suit(l,'energy',x,f)
for f in range(int(t0*60)-2,int(t0*60)+60,2):suit(LCO,'energy',150*(1-ss(29.1,29.75,f/60)),f)
bg=next(n for n in W.node_tree.nodes if n.type=='BACKGROUND')
for f in range(int(t0*60)-2,int(t1*60)+4,4):cle_val(bg.inputs[1],1,.55*(1-ss(36.9,38.5,f/60)),f)
KC=[(29.,(XC,YCo-.84,1.7, XC,-8,1.7, 30,.5,5)),(29.55,(XC-1.05,YCo+.1,1.55, -.5,-4,1.3, 29,5.0,2.4)),(30.8,(-.75,-9.3,1.3, .0,0,2.0, 28,4.9,2.2)),(32.4,(.55,-4.9,1.75, 0,3.2,1.9, 30,6.3,2.4)),(33.6,(.7,-2.6,2.2, 0,3.5,1.75, 31,6.2,2.6)),(35.0,(.3,-1.9,5.2, 0,3.7,1.4, 25,6.8,4)),(36.7,(0,YV-.6,ZV-1.4, 0,YV,0, 15.5,12,11)),(37.5,(0,YV-.02,ZV, 0,YV,0, FV,11,11)),(39.1,(0,YV-.02,ZV, 0,YV,0, FV,9,11))]
camera(KC,t0,t1,haut=lambda t:(0,ss(34.6,36.6,t),1-.999*ss(34.6,36.6,t)));calcule(.35)
