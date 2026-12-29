"""Les textes vivent dans le décor. Chaque scène est rejouée à l'identique, tout devient une découpe invisible, seules les lettres se voient :
elles suivent la caméra, et ce qui passe devant les cache. Une image transparente par instant, posée au montage. TEXTE=1 pour l'activer."""
import bpy,os,re,math
from math import pi
from mathutils import Vector,Matrix
H=os.path.dirname(os.path.abspath(__file__));S=bpy.context.scene;C=S.cycles
IV,EN,OR='#F7F3EA','#141B2D','#D8BC7A'
def lin(h):return tuple((lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5))+(1.,)
ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
FO={}
def fonte(n):
    if n not in FO:FO[n]=bpy.data.fonts.load(os.path.join(H,n+'.ttf'))
    return FO[n]
def encre(col,t0,t1,ent,sor,op=1.,deg=None):      # une encre par mot : elle se révèle et s'efface tout doucement
    M=bpy.data.materials.new('encre');M['encre']=1;M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();N=nt.nodes.new;e=N('ShaderNodeEmission');e.inputs[0].default_value=lin(col);t=N('ShaderNodeBsdfTransparent');m=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial');nt.links.new(t.outputs[0],m.inputs[1]);nt.links.new(e.outputs[0],m.inputs[2]);nt.links.new(m.outputs[0],o.inputs[0]);f0=m.inputs[0]
    for f in range(int(t0*60)-1,int((t0+ent)*60)+2):f0.default_value=op*ss(t0,t0+ent,f/60);f0.keyframe_insert('default_value',frame=f)
    if t1:
        for f in range(int((t1-sor)*60)-1,int(t1*60)+2):f0.default_value=op*(1-ss(t1-sor,t1,f/60));f0.keyframe_insert('default_value',frame=f)
    if deg:      # le mot fort prend la lumière : un dégradé très léger, du haut vers le bas
        c2,y0,y1=deg;tc=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=y0;mr.inputs[2].default_value=y1;mc=nt.nodes.new('ShaderNodeMix');mc.data_type='RGBA';mc.inputs[6].default_value=lin(c2);mc.inputs[7].default_value=lin(col);nt.links.new(tc.outputs['Object'],se.inputs[0]);nt.links.new(se.outputs[1],mr.inputs[0]);nt.links.new(mr.outputs[0],mc.inputs[0]);nt.links.new(mc.outputs[2],e.inputs[0])
    return M
def lettre(tx,serif,c):
    cu=bpy.data.curves.new('txt','FONT');cu.body=tx;cu.font=fonte('serif-i' if serif else 'geist-500');cu.size=c;cu.align_x='LEFT';o=bpy.data.objects.new('txt',cu);o['txt']=1;S.collection.objects.link(o);return o
def bloc(rangs,temps,fin,p,taille,col,axes=((1,0,0),(0,0,1)),inter=1.42,fort=1.30,ent=.75,sor=.5,monte=.10,coule=None,apres=0):
    """rangs : lignes, *mot fort*. p : centre de la première ligne de base. axes : vers la droite, vers le haut du texte."""
    X,Y=Vector(axes[0]).normalized(),Vector(axes[1]).normalized();Z=X.cross(Y);RT=Matrix((X,Y,Z)).transposed().to_euler();k=0;p=Vector(p)
    for i,tx in enumerate(rangs):
        L=[];x=0;g=False
        for m in tx.replace("'",'’').replace(' ?','\u00a0?').replace(' :','\u00a0:').split(' '):
            if m[0]=='*':g=True;m=m[1:]
            f=m[-1]=='*';m=m.rstrip('*');c=taille*(fort if g else 1);o=lettre(m,g,c);bpy.context.view_layer.update();bb=[v[0] for v in o.bound_box];L.append((o,x-min(bb),g,c));x+=max(bb)-min(bb)+taille*.30
            if f:g=False
        x-=taille*.30;lx=x;x+=apres if i==len(rangs)-1 else 0
        for o,dx,g_,c_ in L:
            t=temps[k];k+=1;o.data.materials.append(encre(col,t,fin,ent,sor,1.,(('#E6C98C' if col==IV else '#25386A'),-.12*c_,.62*c_) if g_ else None));o.rotation_euler=RT;a=p+X*(dx-x/2)-Y*(i*taille*inter)
            for f in range(int(t*60)-1,int((t+ent)*60)+3):o.location=a-Y*(monte*taille*4*(1-ss(t,t+ent,f/60))*.25);o.keyframe_insert('location',frame=f)
            if coule:      # le mot s'enfonce entre les tiges : le champ l'avale
                ts,du,pr=coule;ts+=.16*(dx/max(x,.1));w=0;bb=[a+X*b[0]+Y*b[1] for b in o.bound_box];la=max(b.x for b in bb)-min(b.x for b in bb)
                for f in range(int(ts*60)-1,int((ts+du)*60)+3):u=min(1,max(0,(f/60-ts)/du));v=u**2.2;o.location=a-Y*(pr*v);o.keyframe_insert('location',frame=f);o.rotation_euler=(RT[0],RT[1]+w*v,RT[2]);o.keyframe_insert('rotation_euler',frame=f)
                graines((min(b.x for b in bb),a.y,.55),la,ts+du*.45,int(4+la*6))
        fin_=p+X*(lx-x/2)-Y*(i*taille*inter)
    assert k==len(temps),(rangs,k,len(temps));return fin_
rgx=__import__('numpy').random.default_rng(7);GR=[]
def graines(p,la,t0,n):      # les graines que le mot soulève en tombant, emportées par le vent
    if not GR:
        for c in('#E0A93F','#EBC477','#CF2E1E'):
            M=bpy.data.materials.new('grain');M['encre']=1;M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=lin(c);o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=1);q=bpy.context.object;q.data.materials.append(M);q['txt']=1;q.hide_render=True;GR.append(q.data)
    for i in range(n):
        o=bpy.data.objects.new('gr',GR[int(rgx.integers(3))]);o['txt']=1;S.collection.objects.link(o);k=rgx.uniform(.016,.032);t1=t0+rgx.uniform(-.12,.30);vie=rgx.uniform(1.1,2.1);x0=p[0]+rgx.random()*la;y0=p[1]-rgx.uniform(.2,5.);v=(rgx.uniform(.5,1.5),rgx.uniform(-.3,.5),rgx.uniform(1.3,2.9));w=rgx.uniform(-7,7,3);ph=rgx.uniform(0,6)
        for f in range(int(t1*60)-1,int((t1+vie)*60)+3,2):
            t=max(0,f/60-t1);u=min(1,t/vie);o.location=(x0+v[0]*t+.35*t*t+.06*math.sin(ph+t*5),y0+v[1]*t,p[2]+v[2]*(1-math.exp(-1.5*t))/1.5-.45*t*t);o.rotation_euler=(ph+w[0]*t,w[1]*t,w[2]*t);z=k*min(1,t/.10)*(1-ss(.65,1,u))+1e-5;o.scale=(z,z*.45,z*1.9);[o.keyframe_insert(c,frame=f) for c in('location','rotation_euler','scale')]
def drapeau(p,ha,t0):      # trois bandes nettes, à plat
    for b,c in enumerate(('#2B4C9B','#F7F3EA','#D23A34')):
        l=ha*.44;me=bpy.data.meshes.new('dr');me.from_pydata([(b*l,0,0),((b+1)*l,0,0),((b+1)*l,ha,0),(b*l,ha,0)],[],[(0,1,2,3)]);me.materials.append(encre(c,t0,None,.6,.3));o=bpy.data.objects.new('dr',me);o['txt']=1;S.collection.objects.link(o);o.location=p
# --- ce qui passe derrière les mots, à peine visible
arc=lambda x,y,r,a,b,n=24:[(x+r*math.cos(math.radians(a+(b-a)*i/n)),y+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def formes(n):
    if n=='cle':
        a=math.degrees(math.asin(.16));return [arc(-1.6,0,.62,a*1.62,360-a*1.62,48)+[(1.55,-.16),(1.55,-.62),(1.28,-.62),(1.28,-.40),(1.12,-.40),(1.12,-.62),(.84,-.62),(.84,-.16)][::-1]*0+[(.84,-.16),(.84,-.62),(1.10,-.62),(1.10,-.40),(1.28,-.40),(1.28,-.62),(1.56,-.62),(1.56,.16)],arc(-1.6,0,.36,0,360,40)[:-1]]
    if n=='mairie':
        F=[(-1.7,0),(-1.7,1.05),(-1.78,1.05),(-1.78,1.16),(-.62,1.16),(-.62,1.30),(-.30,1.52),(-.30,2.02),(-.36,2.02),(-.36,2.10),(-.03,2.42),(-.03,2.95),(.42,2.86),(.42,2.62),(.03,2.68),(.03,2.42),(.36,2.10),(.36,2.02),(.30,2.02),(.30,1.52),(.62,1.30),(.62,1.16),(1.78,1.16),(1.78,1.05),(1.7,1.05),(1.7,0)];Z=[arc(0,1.78,.15,0,360,28)[:-1],[(-.17,0),(-.17,.52)]+arc(0,.52,.17,180,0,14)[1:]+[(.17,0)]]
        for x in(-1.42,-1.02,-.62+.12,.62-.12,1.02,1.42):Z.append([(x-.10,.40),(x-.10,.78)]+arc(x,.78,.10,180,0,10)[1:]+[(x+.10,.40)])
        Z[1]=[(x,y+.02) for x,y in Z[1]];return [F]+Z
    if n=='bulle':return [arc(1.25,.85,.35,0,90,12)+arc(-1.25,.85,.35,90,180,12)+arc(-1.25,-.05,.35,180,270,12)+[(-.75,-.40),(-1.05,-.92),(-.25,-.40)]+arc(1.25,-.05,.35,270,360,12)]
    if n=='village':
        P=[(-2.6,0),(-2.6,.55),(-2.75,.55),(-2.3,.95),(-1.85,.55),(-2.0,.55),(-2.0,.40)]+arc(-1.68,.62,.30,215,-35,20)+[(-1.38,.40),(-1.38,.72),(-1.50,.72),(-.95,1.16),(-.40,.72),(-.52,.72),(-.52,1.0),(-.20,1.0),(-.20,1.62),(-.28,1.62),(0.02,2.55),(.32,1.62),(.24,1.62),(.24,.95),(1.02,.95),(1.02,.62),(.95,.62),(1.42,1.02),(1.89,.62),(1.80,.62),(1.80,.40)]+arc(2.10,.66,.32,215,-35,20)+[(2.42,.35),(2.7,.35),(2.7,0)];W=lambda x,y:[(x-.08,y),(x-.08,y+.2),(x+.08,y+.2),(x+.08,y)];return [P,W(-2.3,.28),W(-1.12,.36),W(-.78,.36),W(1.28,.28),W(1.58,.28),arc(.02,1.32,.10,0,360,18)[:-1]]
    if n=='feuille':return [[(-.5,-.71),(.5,-.71),(.5,.44),(.23,.71),(-.5,.71)],[(.21,.40),(.21,.62),(.43,.40)]]
def ombre(n,p,k,col,op,t0,t1,dep,tour=(0,0),ent=.7,sor=.5):      # une silhouette pleine qui glisse lentement
    cu=bpy.data.curves.new('om','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH'
    for P in formes(n):q=cu.splines.new('POLY');q.points.add(len(P)-1);q.points.foreach_set('co',[c for x,y in P for c in(x,y,0,1)]);q.use_cyclic_u=True
    M=encre(col,t0,t1,ent,sor,op);cu.materials.append(M);o=bpy.data.objects.new('om',cu);o['txt']=1;S.collection.objects.link(o);o.scale=(k,)*3;p=Vector(p);dep=Vector(dep)
    for f in range(int(t0*60)-2,int(t1*60)+4,2):u=(f/60-t0)/(t1-t0);o.location=p+dep*(u-.5);o.rotation_euler=(pi/2,math.radians(-tour[0]-tour[1]*u),0);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def oiseau(ph,esp,col,op,t0,t1,chemin):      # un oiseau qui bat des ailes ; chemin(t) donne sa position
    n=7;V=[(0,.34,0),(0,-.30,.0)];F=[]
    for s in(-1,1):
        b=len(V)
        for i in range(n):u=i/(n-1);V+=[(s*(.05+u*.95),.20-.34*u**1.7+.10*math.sin(pi*u),0),(s*(.05+u*.95),-.12+.02*u-.12*u**2+.06*math.sin(pi*u),0)]
        F+=[(b+2*i,b+2*i+2,b+2*i+3,b+2*i+1) for i in range(n-1)];F.append((0,b,b+1,1))
    me=bpy.data.meshes.new('oi');me.from_pydata([(x*esp/2,y*esp/2,z) for x,y,z in V],[],F);me.materials.append(encre(col,t0,t1,.5,.4,op));o=bpy.data.objects.new('oi',me);o['txt']=1;S.collection.objects.link(o);o.shape_key_add(name='b');k=o.shape_key_add(name='v');k.slider_min=-1
    for d,(x,y,z) in zip(k.data,V):a=abs(x);d.co=(x*esp/2*(1-.12*a),y*esp/2,esp/2*(.72*a**1.25-.10))
    for f in range(int(t0*60)-2,int(t1*60)+4,2):
        t=f/60;g=.55+.45*math.sin(t*.9+ph);k.value=.18+(.25+.6*g)*math.sin(t*(11+ph%2)+ph)*.8;k.keyframe_insert('value',frame=f);p=Vector(chemin(t));v=Vector(chemin(t+.05))-p;o.location=p;o.rotation_euler=(math.radians(38),math.radians(-10),math.atan2(-v.x,max(.2,v.y))*.75);[o.keyframe_insert(c,frame=f) for c in('location','rotation_euler')]
def voile(p,la,ha,col,op,t0,t1):      # une brume légère qui glisse sur la mer
    M=encre(col,t0,t1,1.2,.5,op);nt=M.node_tree;N=nt.nodes.new;mx=next(q for q in nt.nodes if q.type=='MIX_SHADER');va=N('ShaderNodeValue');tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');no=N('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.055;no.inputs['Detail'].default_value=4;no.inputs['Roughness'].default_value=.5;mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.46;mr.inputs[2].default_value=.72;mu=N('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=op;nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],no.inputs[0]);nt.links.new(no.outputs[0],mr.inputs[0]);nt.links.new(mr.outputs[0],mu.inputs[0]);nt.links.new(mu.outputs[0],mx.inputs[0])
    for f in range(int(t0*60)-2,int(t1*60)+4,2):mu.inputs[1].default_value=op*ss(t0,t0+1.2,f/60);mu.inputs[1].keyframe_insert('default_value',frame=f);mp.inputs[1].default_value=(-(f/60)*2.6,(f/60)*.5,0);mp.inputs[1].keyframe_insert('default_value',frame=f)
    me=bpy.data.meshes.new('vo');me.from_pydata([(-la,-ha,0),(la,-ha,0),(la,ha,0),(-la,ha,0)],[],[(0,1,2,3)]);me.materials.append(M);o=bpy.data.objects.new('vo',me);o['txt']=1;S.collection.objects.link(o);o.location=p
def score(p,c=.40):      # sous « tu montes » : les points gagnés dans l'application grimpent, discrètement
    p=Vector(p);T_=((27.02,'+50'),(27.46,'+100'),(27.90,'+150'));o=lettre('points',0,c);bpy.context.view_layer.update();bb=[v[0] for v in o.bound_box];gx=.02;o.rotation_euler=(pi/2,0,0);o.data.materials.append(encre(EN,T_[0][0],None,.35,.3,.60));q=lettre('+150',1,c*1.34);bpy.context.view_layer.update();ln=max(v[0] for v in q.bound_box);bpy.data.objects.remove(q);tot=ln+c*.30+max(bb);xg=-tot/2;o.location=p+Vector((xg+ln+c*.30,0,0))
    for i,(t,n) in enumerate(T_):
        q=lettre(n,1,c*1.34);bpy.context.view_layer.update();l=max(v[0] for v in q.bound_box);fin=T_[i+1][0]+.16 if i<2 else None;q.rotation_euler=(pi/2,0,0);q.data.materials.append(encre('#25386A',t,fin,.24,.20,.80))
        for f in range(int(t*60)-2,int(((fin or t+.6)+.1)*60)+2):u=f/60-t;m=1-ss(0,.34,u);v=ss(fin-.24,fin,f/60) if fin else 0;q.location=p+Vector((xg+ln-l,0,-.30*m+.30*v));q.keyframe_insert('location',frame=f)
def marque(p,larg,axes,t1,t2,fin,ent=.8,sor=.5):      # Mandat Zéro : les tracés exacts du logo de la charte
    X_=open(H+'/logo.svg').read();X,Y=Vector(axes[0]).normalized(),Vector(axes[1]).normalized();RT=Matrix((X,Y,X.cross(Y))).transposed().to_euler();nb=lambda s:[float(v) for v in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?',s)];T=[]
    for g in re.finditer(r'<g transform="([^"]*)"[^>]*>(.*?)</g>',X_,re.S):
        tr=nb(re.search(r'translate\(([^)]*)\)',g[1])[1]);sc=re.search(r'scale\(([^)]*)\)',g[1]);sc=nb(sc[1]) if sc else [1];sx,sy=sc[0],sc[-1]
        for q in re.finditer(r'<path[^>]*?/>',g[2],re.S):
            d=re.search(r' d="([^"]*)"',q[0])[1];fl=re.search(r'fill="([^"]*)"',q[0]);L=[];P=None
            for k,a in re.findall(r'([MLQCZHV])([^MLQCZHV]*)',d):
                a=nb(a)
                if k=='M':P=[(a[0],a[1])];L.append(P);a=a[2:];k='L'
                if k=='L':P+=[(a[i],a[i+1]) for i in range(0,len(a),2)]
                elif k in 'HV':P+=[(v,P[-1][1]) if k=='H' else (P[-1][0],v) for v in a]
                elif k in 'QC':
                    m=4 if k=='Q' else 6
                    for i in range(0,len(a),m):
                        B=[P[-1]]+[(a[i+j],a[i+j+1]) for j in range(0,m,2)]
                        for u in [z/12 for z in range(1,13)]:w=[(1-u)**2,2*u*(1-u),u*u] if m==4 else [(1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3];P.append(tuple(sum(w[j]*B[j][c] for j in range(len(B))) for c in(0,1)))
            T.append((bool(fl and fl[1].upper()==OR),[[(tr[0]+x*sx,-(tr[1]+y*sy)) for x,y in P] for P in L]))
    xs=[v[0] for _,L in T for P in L for v in P];ys=[v[1] for o,L in T if not o for P in L for v in P];x0,x1,y0=min(xs),max(xs),min(ys);k=larg/(x1-x0);ma={False:encre(IV,t1,fin,ent,sor),True:encre(OR,t2,fin,ent,sor)}
    for o_,L in T:
        cu=bpy.data.curves.new('mz','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH'
        for P in L:
            Q=[((x-(x0+x1)/2)*k,(y-y0)*k) for x,y in P];Q=[v for i,v in enumerate(Q) if math.hypot(v[0]-Q[i-1][0],v[1]-Q[i-1][1])>1e-6]
            if len(Q)<3:continue
            s=cu.splines.new('POLY');s.points.add(len(Q)-1);s.points.foreach_set('co',[c for v in Q for c in(v[0],v[1],0,1)]);s.use_cyclic_u=True
        o=bpy.data.objects.new('mz',cu);o['txt']=1;S.collection.objects.link(o);o.rotation_euler=RT;o.location=p;cu.materials.append(ma[o_])
def decoupe():      # tout le décor devient un trou, en gardant le contour des feuilles
    for M in list(bpy.data.materials):
        if M.get('encre') or not M.use_nodes:continue
        nt=M.node_tree;o=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
        if o is None:continue
        if o.inputs['Volume'].is_linked:
            for q in bpy.data.objects:
                if q.type=='MESH' and M.name in [m.name for m in q.data.materials if m]:q.hide_render=True
            continue
        for l in list(o.inputs['Displacement'].links):nt.links.remove(l)
        h=nt.nodes.new('ShaderNodeHoldout');b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None);al=b.inputs['Alpha'].links if b else None
        if M.name.startswith(('nuage','plein')):
            t=nt.nodes.new('ShaderNodeBsdfTransparent');nt.links.new(t.outputs[0],o.inputs[0]);continue
        if al:t=nt.nodes.new('ShaderNodeBsdfTransparent');m=nt.nodes.new('ShaderNodeMixShader');nt.links.new(al[0].from_socket,m.inputs[0]);nt.links.new(t.outputs[0],m.inputs[1]);nt.links.new(h.outputs[0],m.inputs[2]);nt.links.new(m.outputs[0],o.inputs[0])
        else:nt.links.new(h.outputs[0],o.inputs[0])
    vide=bpy.data.materials.new('trou');vide.use_nodes=True;nt=vide.node_tree;nt.nodes.clear();h=nt.nodes.new('ShaderNodeHoldout');o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(h.outputs[0],o.inputs[0])
    for q in bpy.data.objects:
        if q.type=='LIGHT':q.hide_render=True;q.animation_data_clear() if False else None
        elif q.type in('MESH','CURVE') and not q.get('txt') and not any(m for m in q.data.materials):q.data.materials.append(vide)
NE=float(os.environ.get('NETTE','2.5'))
def reglages():
    W=S.world
    if W and W.use_nodes:
        nt=W.node_tree;nt.nodes.clear();b=nt.nodes.new('ShaderNodeBackground');b.inputs[0].default_value=(0,0,0,1);o=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(b.outputs[0],o.inputs[0])
        if nt.animation_data:nt.animation_data_clear()
    S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0;S.render.image_settings.color_mode='RGBA';C.max_bounces=0;C.transparent_max_bounces=24;C.min_transparent_bounces=24;C.use_denoising=False;C.use_adaptive_sampling=True;C.adaptive_threshold=.02;C.film_exposure=1
    c=S.camera.data;F=[]
    for f in range(S.frame_start,S.frame_end+1):pass
    a=c.animation_data
    if a and a.action:      # la mise au point reste celle du plan, un peu plus indulgente pour que le texte se lise
        try:FC=list(a.action.fcurves)
        except AttributeError:FC=[x for l in a.action.layers for st in l.strips for cb in st.channelbags for x in cb.fcurves]
        for fc in FC:
            if 'aperture' in fc.data_path:
                for kp in fc.keyframe_points:kp.co[1]*=NE
def pose_textes(nom,G):
    HAUTZ=((1,0,0),(0,0,1))
    if nom=='porte':bloc(['Sans piston,','tu restes *dehors.*'],[1.3,1.55,2.15,2.3,2.45],None,(0.02,19.05,G['zp_']+4.15),.40,IV,HAUTZ)
    if nom=='porte':ombre('cle',(.15,19.16,G['zp_']+3.95),.95,'#E3B96A',.17,1.35,4.35,(.9,0,.0),(8,-14),ent=1.)
    if nom=='salle':bloc(['Pourtant,','il reste une *place.*'],[5.3,6.05,6.2,6.35,6.5],7.8,(G['XS_']+G['DEC'].x,33.75-33.3,1.0),.52,IV,HAUTZ,inter=1.3)
    if nom=='champ':
        bloc(['Tu as entre','*16 et 25 ans ?*'],[9.1,9.3,9.4,9.57,9.8,9.93,10.15],None,(.1,15.5,3.25),1.12,EN,HAUTZ,inter=1.3,coule=(10.85,.95,4.7))
        bloc(["Tu n'es pas",'tout *seul.*'],[11.65,11.8,11.93,12.1,12.25],None,(.1,20,3.9),1.15,EN,HAUTZ,inter=1.3,coule=(13.8,.75,5.8))
    if nom=='champ':
        for i in range(3):oiseau(i*2.1,.95,EN,.30,9.0,12.2,lambda t,i=i:(-7.5+3.6*(t-9)+i*1.5,27+i*.8,7.6+.35*i+.25*(t-9)+.12*math.sin(t*2+i)))
        def seul(t):return (-4.6+2.6*(t-11.9),25+.8*(t-11.9),6.6+.55*(t-11.9)+.10*math.sin(t*2.2))
        oiseau(.4,1.05,EN,.42,11.9,14.6,seul)
        for i in range(17):      # les autres le rejoignent, en vol
            rg_,co=(i//2)+1,1 if i%2 else -1;dx,dz=-.80*rg_*.9+rgx.uniform(-.15,.15),co*.38*rg_+rgx.uniform(-.1,.1);t0_=12.15+.07*i
            oiseau(i*1.3,rgx.uniform(.75,1.0),EN,.32,t0_,14.6,lambda t,dx=dx,dz=dz,t0_=t0_,co=co:(lambda p,u:(p[0]+dx-(1-u)*6.5,p[1]+(1-u)*3,p[2]+dz*.9+(1-u)*co*1.6))(seul(t),ss(t0_-.2,t0_+1.25,t)))
    if nom=='france':
        A=((1,0,0),(0,1,0));marque((.2,29.9,.06),25.5,A,16.43,16.73,None);fr=bloc(['ouvre la politique','aux jeunes','de *toute la France.*'],[17.05,17.45,17.57,17.87,18.09,18.31,18.47,18.71,18.89],None,(.2,25.7,.06),2.95,IV,A,inter=1.24,apres=3.2);drapeau(fr+Vector((.95,.0,.02)),1.75,18.8);voile((0,10,.045),70,60,'#C9D6F2',.20,16.2,20.9)
    if nom=='escalier':score((0,17.5,G['zt']+1.98))
    if nom=='escalier' and not os.environ.get('SEUL'):
        cam=S.camera
        def ou(t):S.frame_set(int(t*60));return cam.matrix_world.translation.copy()
        nb_=0
        for rg_,te,fin,ta in((['Tu fais des *missions*'],[22.38,22.48,22.6,22.72],23.6,.44),(['*Assister au*','*conseil municipal*'],[23.55]*4,24.75,.45),(['*Donner*','*ton avis*'],[24.7]*3,25.75,.53),(['*Aider*','*ta commune*'],[25.7]*3,26.7,.56)):
            c=ou((te[0]+fin)/2);bloc(rg_,te,fin,(0,c.y+6.4,c.z+2.0),ta,EN,HAUTZ,inter=1.18 if len(rg_)>1 else 1.4,ent=.38,sor=.22)
            fo=[None,'mairie','bulle','village'][nb_];nb_+=1
            if fo:ombre(fo,(0,c.y+7.4,c.z+dict(mairie=.75,bulle=1.65,village=.95)[fo]),dict(mairie=1.12,bulle=1.55,village=.98)[fo],EN,.115,te[0]-.05,fin,(.55,0,0),ent=.45,sor=.25)
        for i in range(7):oiseau(i*1.7,.80+.1*(i%3),EN,.34,26.5+.12*i,29.05,lambda t,i=i:(-1.9+.50*i+.35*(t-26.5)+.1*math.sin(t*2+i),25+i*.5,G['zt']+6.7+.30*(i%3)+.62*(t-26.5-.12*i)))
        bloc(['À chaque mission,','tu *montes.*'],[26.56,26.68,26.94,27.6,27.7],None,(0,17.5,G['zt']+3.7),.64,EN,HAUTZ)
    if nom=='salle2':
        for i,(x,z,k,a) in enumerate(((-1.75,4.6,.62,28),(1.65,4.0,.78,-24),(.1,5.2,.46,64))):ombre('feuille',(x,.5+.2*i,z),k,IV,.13,29.6+.15*i,32.45,(.25*(1-i),0,-1.5),(a,18-20*i),ent=.9)
        bloc(['Gratuit.','Sans *parti politique.*'],[29.69,30.45,30.57,30.69],32.5,(0,-.2,3.4),.395,IV,HAUTZ)
        # écrit au sol, devant le siège : le sol se découvre, la phrase se redresse vers nous à mesure que la caméra monte
        e=bpy.data.objects.new('sol_txt',None);S.collection.objects.link(e);n0=set(bpy.data.objects);bloc(['Cette place,',"c'est la *tienne.*"],[33.88,34.04,34.8,35.1,35.2],36.95,(0,0,0),1.,IV,((1,0,0),(0,1,0)),inter=1.25,sor=.7);NV=[o for o in bpy.data.objects if o not in n0];Q=[]
        for f in range(2020,2226):
            S.frame_set(f);c=S.camera;m=c.matrix_world;fy=18/c.data.lens;d=(m.to_3x3()@Vector((0,-.50*fy,-1))).normalized();o=m.translation;ZS=.55+1.45*ss(34.1,35.7,f/60);k=(ZS-o.z)/d.z;Q.append((f,o+d*k,k*fy,.6*math.acos(min(1,-d.z))))
        for o in NV:o.parent=e
        for f,p_,k,w in Q:e.location=p_;e.rotation_euler=(w,0,0);e.scale=(k*.126,)*3;e.keyframe_insert('rotation_euler',frame=f);e.keyframe_insert('location',frame=f);e.keyframe_insert('scale',frame=f)
    decoupe();reglages()
