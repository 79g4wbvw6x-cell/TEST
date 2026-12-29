"""39 s à 45 s : les boules sont en place, la lumière revient, le nom sort du mur. Le logo de la charte (logo.svg, géométrie exacte) en vrai volume. blender -b -P logo3d.py -- sortie.png hauteur échantillons"""
import sys,os,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from plan import *
X=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'logo.svg')).read()
LET=[];AI=[];K=1/62;CX,CY=289.4,150.6;wm=bpy.data.materials.new('mur');wm.use_nodes=True;b=next(n for n in wm.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=hexa('#1B2540');b.inputs['Roughness'].default_value=.62;b.inputs['Coat Weight'].default_value=0;b.inputs['Coat Roughness'].default_value=.2
nt=wm.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=130;n.inputs['Detail'].default_value=5;tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],n.inputs[0]);u=nt.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.10;u.inputs['Distance'].default_value=.01;nt.links.new(n.outputs[0],u.inputs['Height']);nt.links.new(u.outputs[0],b.inputs['Normal'])
mail('mur',[(-40,0,-40),(40,0,-40),(40,0,40),(-40,0,40)],[(0,1,2,3)],wm)
IV=boule_mat(.80,nom='iv');OR=boule_mat(1.0,chaud=True,nom='or');LA=laiton(.42,'#E0B45C');qb=next(n for n in LA.node_tree.nodes if n.type=='BSDF_PRINCIPLED');qb.inputs['Metallic'].default_value=.55;qb.inputs['Emission Color'].default_value=hexa('#D8AE5A');qb.inputs['Emission Strength'].default_value=.16;LT=bpy.data.materials.new('ivoire');LT.use_nodes=True;q=next(n for n in LT.node_tree.nodes if n.type=='BSDF_PRINCIPLED');q.inputs['Base Color'].default_value=hexa('#F7F3EA');q.inputs['Roughness'].default_value=.35;q.inputs['Emission Color'].default_value=hexa('#F7F3EA');q.inputs['Emission Strength'].default_value=.18
def nb(s):return [float(v) for v in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?',s)]
for g in re.finditer(r'<g transform="([^"]*)"[^>]*>(.*?)</g>',X,re.S):
    t=g.group(1);tr=nb(re.search(r'translate\(([^)]*)\)',t).group(1));sc=re.search(r'scale\(([^)]*)\)',t);sc=nb(sc.group(1)) if sc else [1];sx,sy=sc[0],sc[-1];f=lambda x,y:((tr[0]+x*sx-CX)*K,-(tr[1]+y*sy-CY)*K)
    for c in re.finditer(r'<circle cx="([^"]*)" cy="([^"]*)" r="([^"]*)" fill="([^"]*)"',g.group(2)):
        x,z=f(float(c[1]),float(c[2]));r=float(c[3])*sx*K;o_=c[4].upper()=='#D8BC7A';boule(r,(x,-r*.72,z),OR if o_ else IV,1.6 if o_ else .9);w=tour([(r*.98,.0),(r*1.10,.0),(r*1.10,.035)]+moulure(r*1.10,.035,r*.98,.05,6),'bague',LA if o_ else wm,64);w.rotation_euler=(pi/2,0,0);w.location=(x,0,z)
    for p in re.finditer(r'<path[^>]*?/>',g.group(2),re.S):
        d=re.search(r' d="([^"]*)"',p[0])[1];fl=re.search(r'fill="([^"]*)"',p[0]);or_=bool(fl and fl[1].upper()=='#D8BC7A');cu=bpy.data.curves.new('l','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=.055;cu.bevel_depth=.012;cu.bevel_resolution=3;L=[];P=None
        for k,a in re.findall(r'([MLQCZHV])([^MLQCZHV]*)',d):
            a=nb(a)
            if k=='M':P=[(a[0],a[1])];L.append(P);a=a[2:];k='L'
            if k=='L':P+=[(a[i],a[i+1]) for i in range(0,len(a),2)]
            elif k in 'HV':P+=[(v,P[-1][1]) if k=='H' else (P[-1][0],v) for v in a]
            elif k in 'QC':
                m=4 if k=='Q' else 6
                for i in range(0,len(a),m):
                    B=np.array([P[-1]]+[(a[i+j],a[i+j+1]) for j in range(0,m,2)]);u_=np.linspace(0,1,11)[1:,None];P+=[tuple(v) for v in((1-u_)**2*B[0]+2*u_*(1-u_)*B[1]+u_**2*B[2] if m==4 else (1-u_)**3*B[0]+3*u_*(1-u_)**2*B[1]+3*u_**2*(1-u_)*B[2]+u_**3*B[3])]
        for P in L:
            Q=[f(*v) for v in P];Q=[v for i,v in enumerate(Q) if hypot(v[0]-Q[i-1][0],v[1]-Q[i-1][1])>1e-5]
            if len(Q)<3:continue
            s=cu.splines.new('POLY');s.points.add(len(Q)-1);s.points.foreach_set('co',[c for v in Q for c in(v[0],v[1],0,1)]);s.use_cyclic_u=True
        o=lie(bpy.data.objects.new('l',cu));LET.append(o);o.rotation_euler=(pi/2,0,0);o.location=(0,-.07,0);cu.materials.append(LA if or_ else LT)
def aire(p,v,e,s,c):l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=hexa(c)[:3];o=lie(bpy.data.objects.new('a',l));o.location=p;o.rotation_euler=(Vector(v)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False;AI.append(l)
aire((-6,-3.2,7.5),(0,0,-.2),1500,1.2,'#FFD3A0');aire((7,-7,-2),(0,0,0),260,4,'#8FA8E0');ciel('evening_museum_courtyard',0,.05)
t0,t1=39.,45.
for M,a_,b_ in((IV,.80,.46),(OR,1.0,.80)):
    for f in range(2338,2520,4):cle_val(force(M),1,mix(a_,b_,ss(39.4,40.8,f/60)),f)
for l,e in zip(AI,(1500,260)):
    for f in range(2338,2520,3):suit(l,'energy',e*ss(39.3,40.7,f/60),f)
bg=next(n for n in W.node_tree.nodes if n.type=='BACKGROUND')
for f in range(2338,2520,3):cle_val(bg.inputs[1],1,.05*ss(39.3,40.7,f/60),f)
for l in [q.data for q in bpy.data.objects if q.type=='LIGHT' and q.data.type=='POINT']:
    e=l.energy
    for f in range(2338,2500,4):suit(l,'energy',e*ss(39.2,40.2,f/60),f)
for o in LET:o.hide_render=True      # le nom est posé à plat au montage, dans les couleurs exactes de la charte ; seules les boules sont en volume
ol=next(o for o in bpy.data.objects if o.type=='LIGHT' and o.data is AI[0])
for f in range(2338,2706,3):t=f/60;p_=Vector((mix(-6,-1.5,ss(39.4,45,t)),-3.2,7.5));suit(ol,'location',p_,f);suit(ol,'rotation_euler',(Vector((0,0,-.2))-p_).to_track_quat('-Z','Y').to_euler(),f)      # la lumière glisse lentement sur les boules
camera([(39.,(0,-19,0, 0,0,0, 34,18.9,5)),(45.1,(0,-19,0, 0,0,0, 34,18.9,5))],t0,t1);calcule(.35)
