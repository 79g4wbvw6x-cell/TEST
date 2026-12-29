"""La grande salle. blender -b -P salle.py -- sortie.png hauteur échantillons [vue]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modeles import *
import time;T0=time.time();A=sys.argv[sys.argv.index('--')+1:];OUT,Hh,SP=A[0],int(A[1]),int(A[2]);VUE=A[3] if len(A)>3 else 'salle'
PI=matiere('beige_wall_001',2.2,teinte='#F2E6D4',rug=(.35,.8),bosse=.004,val=1.55,sale=.45);MA=matiere('marble_01',3.2,rug=(.12,.5),bosse=.002,val=1.1,sale=.3);BO=matiere('dark_wood',1.6,uv=True,rug=(.10,.55),bosse=.0015,coat=.45,sale=.5,val=.62);VE=matiere('velour_velvet',.55,uv=True,rug=(.6,1),bosse=.0012,sheen=.18,val=.62,teinte='#FF8A86');MU=matiere('velour_velvet',1.1,uv=True,rug=(.7,1),bosse=.0012,sheen=.05,val=.40,teinte='#FF8A86');SO=matiere('floor_tiles_06',2.4,rug=(.06,.42),bosse=.001,sat=.8,val=1.05,sale=.25);LA=laiton();LB=laiton(.38,'#B98636')
k=.36;R=.60;LI=[(9.5,5,2),(16.5,9,6),(23.5,13,3)]
mail('sol',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],SO);tissu(np.array([[(x,y,.012+.004*sin(y*3+x)) for x in np.linspace(-1.25,1.25,24)] for y in np.linspace(-22,1.7,160)]),'tapis',MU,np.array([[(x,y) for x in np.linspace(-1.25,1.25,24)] for y in np.linspace(-22,1.7,160)]))
for s in(-1,1):boite((.09,24,.03),(s*1.17,-10.2,.012),LB,.008)
FA=groupe(fauteuil(VE,BO,LA),'fauteuil');IV=boule_mat(.42,nom='assise');OR=boule_mat(.8,True,'or');MOI=None;SIE=[];SIO=[]
for j,(r0,n,g) in enumerate(LI):
    r_=r0*k;z=.42+j*.72;ri=r_-1.42;re=r_+1.10
    arc([(ri,0),(ri,.06)]+moulure(ri+.03,.06,ri+.07,.12,6)+[(ri+.07,z-.10)]+moulure(ri+.05,z-.10,ri-.02,z,8)+[(ri-.02,z),(re+.6,z)],'gradin',BO,220,-.09,pi+.09)
    if j:      # pupitres d'acajou, panneaux à cadres, filets de bronze
        q=ri+.10;arc([(q,z),(q,z+.05),(q+.03,z+.09),(q+.03,z+.60)]+moulure(q+.03,z+.60,q-.05,z+.68,8)+[(q-.05,z+.70),(q+.34,z+.78),(q+.36,z+.76),(q+.36,z)],'pupitre',BO,220,-.07,pi+.07);arc(moulure(q-.052,z+.685,q-.052,z+.705,6,'tore'),'filet',LA,220,-.07,pi+.07)
        for a in np.linspace(0,pi,n*2-1):
            w=pi/(n*2-1)*.40;U=np.linspace(-1,1,25);h0,h1=z+.17,z+.53
            for (d,e) in((1.,.0),(.86,.012)):
                T=np.concatenate([np.stack([U*d,np.full(25,-d)],1),np.stack([np.full(9,d),np.linspace(-d,d,9)],1),np.stack([-U*d,np.full(25,d)],1),np.stack([np.full(9,-d),np.linspace(d,-d,9)],1)])
                G=np.array([[((q+.03-e_)*cos(a+w*(x+dx*np.sign(x))),(q+.03-e_)*sin(a+w*(x+dx*np.sign(x))),(h0+h1)/2+(h1-h0)/2*y+dx*.12*np.sign(y)) for dx,e_ in((0,0),(.03,.016),(.06,.018),(.09,0))] for x,y in T]);tissu(G,'cadre',LB if e else BO,ang=25)
    for i in range(n):
        a=pi*i/(n-1);x,y=-r_*cos(a),r_*sin(a);pose(FA,(x,y,z),math.atan2(y,x)-pi/2,.92)
        if j==0 and i==2:MOI=Vector((x,y,z));continue
        SIE.append((j,i));SIO.append(boule(R*.86,(x*(1-.05/r_),y*(1-.05/r_),z+.55+R*.80),OR if i==g else IV))
# le mur : lambris, marbre, tenture rouge, colonnes, entablement
RM=12.6;RC=11.4;Z1=2.35;HC=7.6;zc=2.1
arc([(RM-.5,0),(RM-.5,.3)]+moulure(RM-.5,.3,RM-.42,.42)+[(RM-.42,1.95)]+moulure(RM-.42,1.95,RM-.56,2.2)+[(RM-.56,2.35),(RM,2.35)],'lambris',BO,260,-.1,pi+.1);arc([(RM,2.3),(RM,zc+HC+.4)],'tenture',MU,260,-.1,pi+.1);arc([(RC-.95,0),(RC-.95,.35)]+moulure(RC-.95,.35,RC-.80,.55)+[(RC-.80,1.75)]+moulure(RC-.80,1.75,RC-.95,1.95)+[(RC-.95,zc),(RM,zc)],'stylobate',MA,260,-.1,pi+.1)
CO=groupe(colonne(.46,HC,MA,PI,LB),'colonne');NC=11
BU=scan('marble_bust_01',1.75);LU=scan('Chandelier_03',3.4)
for i in range(NC):
    a=pi*i/(NC-1);pose(CO,(-RC*cos(a),RC*sin(a),zc),-a+pi/2)
    if i<NC-1:
        b=a+pi/(NC-1)/2;p=Vector((-(RC+.25)*cos(b),(RC+.25)*sin(b),zc));o=tour([(0,0),(.46,0),(.46,.12)]+moulure(.42,.12,.34,.28)+[(.33,1.5)]+moulure(.33,1.5,.44,1.68)+[(.44,1.8),(0,1.8)],'piedestal',PI,48);o.location=p;pose(BU,(p.x,p.y,p.z+1.8),math.atan2(p.y,p.x)-pi/2)
ZE=zc+HC;rf=RC-.52
ent=[(RM,ZE),(rf,ZE),(rf,ZE+.24),(rf-.04,ZE+.26),(rf-.04,ZE+.5)]+moulure(rf-.04,ZE+.5,rf-.14,ZE+.62)+[(rf-.02,ZE+.66),(rf-.02,ZE+1.62)]+moulure(rf-.02,ZE+1.62,rf-.16,ZE+1.76)+[(rf-.16,ZE+1.98),(rf-.55,ZE+2.02),(rf-.57,ZE+2.16)]+moulure(rf-.57,ZE+2.16,rf-.80,ZE+2.42)+[(rf-.80,ZE+2.47),(RM,ZE+2.5)]
arc(ent,'entablement',PI,300,-.1,pi+.1,25);arc(moulure(rf-.045,ZE+.235,rf-.045,ZE+.275,6,'tore'),'f1',LA,300,-.1,pi+.1);arc(moulure(rf-.80,ZE+2.42,rf-.80,ZE+2.50,6,'tore'),'f2',LA,300,-.1,pi+.1)
de=groupe([boite((.15,.17,.19),(0,0,0),PI,.012)],'dent')
for a in np.linspace(-.05,pi+.05,150):pose(de,((rf-.24)*cos(a),(rf-.24)*sin(a),ZE+1.88),a+pi/2)
# l'inscription gravée
PO=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'serif-r.ttf'));LG=[];LO_=laiton(.42,'#F0C566');q_=next(n for n in LO_.node_tree.nodes if n.type=='BSDF_PRINCIPLED');q_.inputs['Emission Color'].default_value=hexa('#F2BE5C');q_.inputs['Emission Strength'].default_value=.75      # dorure qui accroche la lumière, lisible même dans l'ombre
for ch in 'RÉPUBLIQUE FRANÇAISE':
    c_=bpy.data.curves.new('g','FONT');c_.body=ch;c_.font=PO;c_.size=1.08;c_.extrude=.06;c_.bevel_depth=.006;c_.align_x='CENTER';o=lie(bpy.data.objects.new('g',c_));c_.materials.append(LO_);bpy.context.view_layer.update();LG.append((o,max(o.dimensions.x,.36 if ch==' ' else 0)+.17))
u=-sum(w for _,w in LG)/2
for o,w in LG:a=pi/2+(u+w/2)/rf;o.location=(-(rf-.05)*cos(a),(rf-.05)*sin(a),ZE+.76);o.rotation_euler=(pi/2,0,pi/2-a);u+=w
# la coupole à caissons
ZD=ZE+2.45;RD=RM-1.6;nc,ne=22,6;na,nn=nc*22,ne*22;a=np.linspace(-.1,pi+.1,na+1);e=np.linspace(.02,1.12,nn+1);AA,EE=np.meshgrid(a,e,indexing='ij');fa=((AA+.1)/(pi+.2)*nc)%1;fe=((EE-.02)/1.10*ne)%1;dd=np.maximum(np.abs(fa-.5),np.abs(fe-.5))*2
pr=np.where(dd<.80,.13,0)+np.where(dd<.66,.13,0)+np.where(dd<.50,.10,0);ro=np.hypot(fa-.5,fe-.5);pr=pr-np.where(ro<.17,.10*(1-(ro/.17)**2)*(1+.3*np.cos(8*np.arctan2(fe-.5,fa-.5))),0);RR=RD+pr;P=np.stack([RR*np.cos(EE)*np.cos(AA),RR*np.cos(EE)*np.sin(AA),ZD+RR*np.sin(EE)*.92],-1);o=tissu(P,'coupole',PI,ang=28);o.data.materials.append(LB)
i,j=np.meshgrid(np.arange(na),np.arange(nn),indexing='ij');cf=np.hypot(((i+.5)/22)%1-.5,((j+.5)/22)%1-.5).ravel();dm=(np.maximum(np.abs(((i+.5)/22)%1-.5),np.abs(((j+.5)/22)%1-.5))*2).ravel();o.data.polygons.foreach_set('material_index',((cf<.19)|((dm>.68)&(dm<.78))).astype('i4'))
rz=RD*cos(1.12);arc([(rz-.0,ZD+RD*sin(1.12)*.92-.1)]+moulure(rz,ZD+RD*sin(1.12)*.92-.1,rz-.2,ZD+RD*sin(1.12)*.92+.2,10,'tore')+[(rz-.2,ZD+RD*sin(1.12)*.92+.9)],'lanterne',LB,200,-.1,pi+.1)
for x,y in((-5.2,1.6),(5.2,1.6),(0,-4.5)) if VUE!='anim2' else ((-5.4,-4.5),(5.4,-4.5)):pose(LU,(x,y,ZE-1.3+.4),0);boite((.03,.03,9),(x,y,ZE+6.2),LB,0)
LUS=[]
for x,y in((-5.2,1.6),(5.2,1.6)) if VUE!='anim2' else ((-5.4,-4.5),(5.4,-4.5)):l=bpy.data.lights.new('lu','POINT');l.energy=260;l.color=hexa('#FFB061')[:3];l.shadow_soft_size=.6;q=lie(bpy.data.objects.new('lu',l));q.location=(x,y,ZE+.6);LUS.append(l)
# lumière : grand soleil par les hautes fenêtres, derrière la caméra à gauche, et ciel réel
ciel('wasteland_clouds_puresky',90,.55);su=soleil((.62,.78,-.66),9.5,'#FFD09A',.35)
FEN=[boite((1.55,.4,40),(x,-15,21),PI,0) for x in np.arange(-34,20,3.3)]+[boite((70,.4,5.2),(0,-15,2.6),PI,0),boite((70,.4,1.2),(0,-15,14.5),PI,0)]
for o in FEN:o.visible_camera=False
brume(.020,(0,0,9),(50,29,24),'#FFE9CC',.55)
pm=bpy.data.materials.new('pous');pm.use_nodes=True;b_=pm.node_tree.nodes[0] if pm.node_tree.nodes[0].type=='BSDF_PRINCIPLED' else pm.node_tree.nodes[1];b_.inputs['Emission Color'].default_value=hexa('#FFD9A0');b_.inputs['Emission Strength'].default_value=1.6;bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);g=bpy.context.object;g.data.materials.append(pm);G_=groupe([g],'grain')
for _ in range(900):p=(rg.uniform(-5,5),rg.uniform(-11,8),rg.uniform(.2,8));pose(G_,p,0,rg.uniform(.002,.0065))
P0=Vector((0,-3.6,R+.02));VUE.startswith('anim') or boule(R,P0,boule_mat(1.5,chaud=True),150,128)
if VUE=='salle':cam((-.55,-11.6,1.15),(0,6,4.6),30,1.8,(0,-3.9,R))
elif VUE=='fauteuil':cam((-1.5,-1.6,2.1),(0,3.6,1.35),45,2.2,(0,3.2,1.2))
print('PRET',round(time.time()-T0));rend(OUT,Hh,SP,.35);print('FINI',round(time.time()-T0))
