"""La carte de France en marbre et laiton, 15,2 s à 21,5 s : on sort des nuages, les jeunes s'allument partout, on plonge dans une lumière."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from plan import *
import json
t0,t1=15.2,21.5;K=3.3;MF=[matiere('marble_01',5.5,rug=(.16,.5),bosse=.004,teinte=c,val=v,sale=.35) for c,v in(('#F2E8D8',1.25),('#E0C7A2',1.05),('#D9A88C',.95),('#F6EDDF',1.0))];LA=laiton(.26);BL=matiere('grey_cartago_03',9,rug=(.12,.45),bosse=.004,teinte='#2B4684',val=.85,sat=.5)
D_=json.load(open(H0+'/france.json'));PTS=[]
def dedans(x,y,r):
    c=False;j=len(r)-1
    for i in range(len(r)):
        if (r[i][1]>y)!=(r[j][1]>y) and x<(r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0]:c=not c
        j=i
    return c
def plaque(a,z,e,m,b=.03):
    cu=bpy.data.curves.new('dep','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=e;cu.bevel_depth=b;cu.bevel_resolution=3;q=cu.splines.new('POLY');q.points.add(len(a)-1);q.use_cyclic_u=True;q.points.foreach_set('co',np.column_stack([a,np.zeros(len(a)),np.ones(len(a))]).ravel());cu.materials.append(m);o=lie(bpy.data.objects.new('dep',cu));o.location.z=z
for r in D_:
    a=np.array(r)*K;m=a.mean(0);e=max(np.ptp(a[:,0]),np.ptp(a[:,1]));plaque(a,.10,.10,LA,.0);a2=m+(a-m)*(1-.075/max(e,.3));z=.22+.16*rg.random();plaque(a2,z,.10,MF[int(rg.integers(0,4))]);al=a2.tolist()
    for _ in range(11 if e>1.5 else 2):
        x,y=rg.uniform(a[:,0].min(),a[:,0].max()),rg.uniform(a[:,1].min(),a[:,1].max())
        if dedans(x,y,al) and hypot(x-.6,y+.4)>1.0:PTS.append((x,y,z+.13))
mail('mer',[(-160,-160,0),(160,-160,0),(160,160,0),(-160,160,0)],[(0,1,2,3)],BL)
for v in np.arange(-60,61,7.5):boite((.05,150,.02),(v,0,.01),LA,0);boite((150,.05,.02),(0,v,.01),LA,0)
for i in range(8):      # rose des vents incrustée
    a=i*pi/4;L_=4.6 if i%2==0 else 2.7
    for s in(-1,1):o=mail('rose',[(0,0,.03),(.62*cos(a+s*pi/8*1.0),.62*sin(a+s*pi/8),.03),(L_*cos(a),L_*sin(a),.03)],[(0,1,2)],LA if s>0 else MF[0]);o.location=(-14.5,-17.5,0)
for r_ in(3.3,3.45):o=tour([(r_,.0),(r_,.03),(r_+.06,.03),(r_+.06,0)],'cercle',LA,96);o.location=(-14.5,-17.5,0)
AL=boule_mat(3.0,chaud=True,nom='jeune')
for x,y,z in PTS[:560]:
    r=rg.uniform(.10,.21);bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=14,radius=r,location=(x,y,z+r*.9));o=bpy.context.object;lisse(o.data,180);o.data.materials.append(AL);td=16.6+hypot(x-.6,y+.4)*.105+rg.random()*.35
    for f in range(0,22,3):t=f/60;k=0 if f==0 else 1+.55*math.exp(-t*9)*sin(t*24);suit(o,'scale',(max(.001,k*min(1,t/.08)),)*3,int(td*60)+f)
R=.5;HB=Vector((.6,-.4,.42+R));B,Lb=boule(R,HB,boule_mat(1.35,chaud=True),170,128)
ciel('evening_museum_courtyard',40,.10);soleil((.80,.42,-.36),3.4,'#FFB878',1.0);l=bpy.data.lights.new('a','AREA');l.energy=16000;l.size=30;l.color=hexa('#9DB6F0')[:3];o=lie(bpy.data.objects.new('a',l));o.location=(20,-10,75);o.visible_camera=False;o.visible_glossy=False
nuages((0,0,72),260,8,3.0,dens=.55,plein=99.2,lum=.683)
KC=[(15.2,(0,-7,100, 0,-2,0, 30,90,8)),(16.6,(0,-13,64, .2,2.0,0, 30,65,8)),(18.2,(-1.2,-16,60, .3,3.6,0, 30,62,8)),(19.7,(1.0,-15.5,57, .4,3.6,.3, 30,59,8)),(20.8,(.9,-6.0,12, .6,-.4,.8, 31,12.6,4)),(21.5,(.6,-.4-R-.05,.42+R+.02, .6,2,.42+R-.02, 36,.05,8))]
camera(KC,t0,t1);calcule(.55)
