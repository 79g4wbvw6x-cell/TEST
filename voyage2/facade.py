"""La façade du palais, au crépuscule, pavés mouillés. blender -b -P facade.py -- sortie.png hauteur échantillons [vue]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modeles import *
import time;T0=time.time();A=sys.argv[sys.argv.index('--')+1:];OUT,Hh,SP=A[0],int(A[1]),int(A[2]);VUE=A[3] if len(A)>3 else 'large'
PI=matiere('beige_wall_001',2.2,teinte='#EFE3D0',rug=(.45,.9),bosse=.006,val=1.5,sale=.55);BL=matiere('marble_01',3.4,rug=(.4,.85),bosse=.012,val=1.05,sale=.45);PA=matiere('cobblestone_floor_04',3.0,rug=(.03,.50),bosse=.035,val=.62,sat=.55);BO=matiere('fine_grained_wood',1.8,rug=(.2,.6),bosse=.002,coat=.25,sale=.5,val=1.0,teinte='#9FB2D8');LA=laiton(.28);NO=laiton(.4,'#5B5A58')
mail('sol',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],PA)
YF=16.;NM=11;hm=.17;zp=NM*hm
for i in range(NM):o=boite((19.6+(NM-i)*.7,.36*(NM-i)+8,hm),(0,YF-3.0+4-.18*(NM-i),hm*(i+.5)),BL,.018)
HC=9.6;RC=.62;CO=groupe(colonne(RC,HC,BL,PI,PI),'colonne');XS=[-8.2,-5.2,-2.55,2.55,5.2,8.2]
for x in XS:pose(CO,(x,YF-1.8,zp));pose(CO,(x,YF+2.4,zp))
ZE=zp+HC
def ent(y0,z,L,m=PI):      # entablement droit : profil extrudé en longueur
    pr=[(0,0),(0,.32),(-.05,.34),(-.05,.66)]+moulure(-.05,.66,-.17,.80)+[(-.02,.86),(-.02,1.95)]+moulure(-.02,1.95,-.20,2.12)+[(-.20,2.38),(-.68,2.42),(-.70,2.60)]+moulure(-.70,2.60,-.98,2.92)+[(-.98,2.98),(6.0,3.0)]
    pr=np.array(pr);tissu(np.array([[(x,y0+p,z+q) for p,q in pr] for x in(-L,L)]).transpose(0,1,2),'ent',m,ang=25)
    for s in(-1,1):tissu(np.array([[(s*(L-p if p<0 else L),y,z+q) for p,q in pr[:-1]] for y in(y0-.0,y0+7)]),'cote',m,ang=25)
ent(YF-2.4,ZE,9.2)
de=groupe([boite((.20,.24,.22),(0,0,0),PI,.015)],'dent')
for x in np.arange(-9.2,9.3,.36):pose(de,(x,YF-2.72,ZE+2.25))
PO=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'serif-r.ttf'));c=bpy.data.curves.new('g','FONT');c.body='LIBERTÉ · ÉGALITÉ · FRATERNITÉ';c.font=PO;c.size=1.12;c.space_character=1.12;c.extrude=.04;c.bevel_depth=.008;c.align_x='CENTER';o=lie(bpy.data.objects.new('g',c));o.location=(0,YF-2.45,ZE+1.05);o.rotation_euler=(pi/2,0,0);c.materials.append(LA)
# le fronton : tympan, corniches rampantes, couronne de laurier
zf=ZE+3.0;Lf=10.2;hf=4.3;mail('tympan',[(-Lf,YF-2.0,zf),(Lf,YF-2.0,zf),(0,YF-2.0,zf+hf)],[(0,1,2)],PI)
pr=np.array([(0,0),(-.10,.05),(-.12,.25)]+[(-.12-a,.25+b) for a,b in((.35,.05),(.37,.22))]+moulure(-.49,.47,-.80,.80)+[(-.80,.86),(5,.9)]);an=math.atan2(hf,Lf)
for s in(-1,1):tissu(np.array([[(s*(Lf+.5)*(1-t),YF-2.3+p,zf+(hf+.21)*t-.05+q/cos(an)) for p,q in pr] for t in(0,1)]),'ramp',PI,ang=25)
for s in(-1,1):
    for t in np.linspace(.04,.95,30):pose(de,(s*Lf*(1-t),YF-2.56,zf+hf*t+.12))
for i in range(26):      # deux branches
    for s in(-1,1):
        a=-pi/2+s*(.25+i/26*2.55)
        for d,rr in((.5,1.22),(-.5,1.02)):
            x,y,z=feuille(.24,.52,.05,10,7);b=a+s*(pi/2-d*.9);X=x*cos(b-pi/2)-z*sin(b-pi/2);Z=x*sin(b-pi/2)+z*cos(b-pi/2);tissu(np.stack([rr*cos(a)+X,YF-2.06-y*1.2-.04,zf+1.75+rr*sin(a)+Z],-1),'laurier',LA,ang=180)
o=tour([(0,.0),(.62,0),(.66,.05),(.72,.10),(.78,.05),(.80,0)],'medaillon',PI,72);o.rotation_euler=(pi/2,0,0);o.location=(0,YF-2.02,zf+1.75)
c=bpy.data.curves.new('g','FONT');c.body='RF';c.font=PO;c.size=1.0;c.extrude=.05;c.bevel_depth=.01;c.align_x='CENTER';c.align_y='CENTER';o=lie(bpy.data.objects.new('g',c));o.location=(0,YF-2.08,zf+1.75);o.rotation_euler=(pi/2,0,0);c.materials.append(LA)
# le mur du fond, la grande porte entrouverte
YM=YF+3.4;lp=2.3;hp=7.4
for s in(-1,1):boite((8,1,HC),(s*(lp+4),YM+.5,zp+HC/2),BL,.02)
boite((2*lp+.1,1,HC-hp),(0,YM+.5,zp+hp+(HC-hp)/2),BL,.02);boite((22,9,.4),(0,YF+1.6,ZE+.1),PI,.02)
for d,e in((.0,.16),(.22,.24),(.50,.12)):
    for s in(-1,1):boite((.24,.3+e,hp+d*1),(s*(lp+.10+d),YM-.05,zp+(hp+d)/2),PI,.03)
    boite((2*lp+.44+2*d,.3+e,.24),(0,YM-.05,zp+hp+.10+d),PI,.03)
boite((2*lp+2.2,.9,.22),(0,YM-.25,zp+hp+1.05),PI,.04);boite((2*lp+2.6,1.1,.14),(0,YM-.30,zp+hp+1.23),PI,.04)
TROU=[];POR=[]
def vantail(serrure=False):
    O=[boite((lp,.16,hp),(lp/2,0,hp/2),BO,.02)]
    for z,h in((.95,1.3),(2.75,1.7),(4.75,1.7),(6.45,1.1)):
        for dx,ep,b,m in((0,.10,.045,BO),(.13,.05,.02,LA),(.17,.09,.03,BO),(.36,.14,.05,BO)):O.append(boite((lp-.42-dx,.10+ep,h-dx),(lp/2,-.04,z),m,b))
    for z in(1.85,3.75,5.72):
        for x in np.linspace(.22,lp-.22,9):bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.05,location=(x,-.10,z));O.append(bpy.context.object);O[-1].data.materials.append(LA);lisse(O[-1].data,180)
    bpy.ops.mesh.primitive_torus_add(major_radius=.20,minor_radius=.028,location=(lp-.34,-.24,2.75),rotation=(pi/2,0,0),major_segments=48);O.append(bpy.context.object);O[-1].data.materials.append(LA);lisse(O[-1].data,180);
    if serrure:      # une vraie serrure percée, avec sa plaque de bronze
        xs,zs=lp-.105,2.3;pl=boite((.15,.05,.34),(xs,-.085,zs-.03),LA,.02);O.append(pl)
        cu=bpy.data.curves.new('trou','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=.5;q=cu.splines.new('POLY');pt=[(.042*cos(a),.042*sin(a)) for a in np.linspace(-pi/2+.42,3*pi/2-.42,60)]+[(-.034,-.125),(.034,-.125)];q.points.add(len(pt)-1);q.points.foreach_set('co',[c for v in pt for c in(v[0],v[1],0,1)]);q.use_cyclic_u=True;t=lie(bpy.data.objects.new('trou',cu));t.rotation_euler=(pi/2,0,0);t.location=(xs,0,zs);bpy.context.view_layer.update();t=(lambda m:lie(bpy.data.objects.new('trou',m)))(bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())));t.rotation_euler=(pi/2,0,0);t.location=(xs,0,zs);t.hide_render=True
        for o in O:
            b=[o.matrix_basis@Vector(c) for c in o.bound_box];xx=[v.x for v in b];zz=[v.z for v in b]
            if min(xx)<xs+.05 and max(xx)>xs-.05 and min(zz)<zs+.05 and max(zz)>zs-.14:o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons));m=o.modifiers.new('perce','BOOLEAN');m.object=t;m.solver='EXACT'
        c=groupe(O,'vantail2');bpy.data.objects['trou'].hide_render=True;TROU.append(t);return c
    return groupe(O,'vantail')
VA=vantail();VB=vantail(True)
OU=.17 if VUE=='choc' else 1.05
for s,ou in((-1,OU),(1,OU)):
    o=pose(VA if s<0 else VB,(s*lp,YM+.45,zp));POR.append((s,o));o.scale=(-s,1,1);o.rotation_euler=(0,0,-s*ou if s<0 else -ou)
    o.rotation_euler=(0,0,(ou if s<0 else -ou))
l=bpy.data.lights.new('d','AREA');l.shape='RECTANGLE';l.size=4;l.size_y=6.5;l.energy=2300 if VUE=='anim' else 5200;l.color=hexa('#FFAE57')[:3];o=lie(bpy.data.objects.new('d',l));o.location=(0,YM+7,zp+4);o.rotation_euler=(-pi/2,0,0);boite((14,.3,12),(0,YM+9,zp+5),matiere('velour_velvet',1.5,val=.5,teinte='#FF9A70'),0)
for s in(-1,1):boite((.3,8,11),(s*5,YM+5,zp+5),BL,0)
boite((11,9,.3),(0,YM+5.3,zp+9.2),PI,0)
ch=scan('Chandelier_01',3.);pose(ch,(0,YM+5,zp+3.6));q=bpy.data.lights.new('d','POINT');q.energy=700;q.color=hexa('#FFB465')[:3];q.shadow_soft_size=.5;o=lie(bpy.data.objects.new('d',q));o.location=(0,YM+4.6,zp+5.4)
# alentours : façades, réverbères, statues équestres, drapeaux
HO=scan('horse_statue_01',2.9);LP=scan('street_lamp_01',5.2)
for s in(-1,1):
    o=tour([(0,0),(1.55,0),(1.55,.35)]+moulure(1.5,.35,1.3,.6)+[(1.28,2.0)]+moulure(1.28,2.0,1.5,2.25)+[(1.5,2.45),(0,2.45)],'pied',BL,4,pi/4,2*pi+pi/4);o.location=(s*5.5,YF-9.6,0);pose(HO,(s*5.5,YF-9.6,2.45),s*pi/2*1+pi/2)
    for y in(-1,8):
        pose(LP,(s*(3.5 if y>0 else 4.4),y-1,0));q=bpy.data.lights.new('r','POINT');q.energy=330;q.color=hexa('#FFAA55')[:3];q.shadow_soft_size=.16;o=lie(bpy.data.objects.new('r',q));o.location=(s*(3.5 if y>0 else 4.4),y-1,4.75)
drapeau((0,YF-1.5,zf+hf+.9),4.6,3.0,6.2,.4,0,NO)
ciel('belfast_sunset_puresky',-28,.16 if VUE!='jour' else .75);soleil((-.72,.55,-.20),.55,'#FF8A4A',1.2);brume(.0055,(0,0,15),(110,110,30),'#FFE3CC',.6)
PC=(.0,YM-3.0,zp+.52) if VUE=='choc' else (.45,-3.2,.52);BOU=boule(.52,PC,boule_mat(1.35,chaud=True),130,128)
if VUE=='large':cam((-.6,-9.4,.95),(0,16,8.6),25,2.8,PC)
elif VUE=='choc':
    cam((-.75,YM-8.2,zp+.42),(.05,YM,zp+3.55),30,2.0,PC);pm=boule_mat(.7,nom='pous');bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);g=bpy.context.object;g.data.materials.append(pm);G_=groupe([g],'grain')
    for _ in range(260):pose(G_,(rg.normal(0,.55),YM-rg.uniform(.2,6),zp+rg.uniform(.05,5)),0,rg.uniform(.0012,.0038))
elif VUE=='porte':cam((1.6,2.5,2.0),(0,19,6.6),40,2.8,(0,16,5))
print('PRET',round(time.time()-T0));rend(OUT,Hh,SP,.75 if VUE!='choc' else .9);print('FINI',round(time.time()-T0))
