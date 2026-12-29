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
def encre(col,t0,t1,ent,sor):      # une encre par mot : elle se révèle et s'efface tout doucement
    M=bpy.data.materials.new('encre');M['encre']=1;M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();N=nt.nodes.new;e=N('ShaderNodeEmission');e.inputs[0].default_value=lin(col);t=N('ShaderNodeBsdfTransparent');m=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial');nt.links.new(t.outputs[0],m.inputs[1]);nt.links.new(e.outputs[0],m.inputs[2]);nt.links.new(m.outputs[0],o.inputs[0]);f0=m.inputs[0]
    for f in range(int(t0*60)-1,int((t0+ent)*60)+2):f0.default_value=ss(t0,t0+ent,f/60);f0.keyframe_insert('default_value',frame=f)
    if t1:
        for f in range(int((t1-sor)*60)-1,int(t1*60)+2):f0.default_value=1-ss(t1-sor,t1,f/60);f0.keyframe_insert('default_value',frame=f)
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
            f=m[-1]=='*';m=m.rstrip('*');c=taille*(fort if g else 1);o=lettre(m,g,c);bpy.context.view_layer.update();bb=[v[0] for v in o.bound_box];L.append((o,x-min(bb)));x+=max(bb)-min(bb)+taille*.30
            if f:g=False
        x-=taille*.30;lx=x;x+=apres if i==len(rangs)-1 else 0
        for o,dx in L:
            t=temps[k];k+=1;o.data.materials.append(encre(col,t,fin,ent,sor));o.rotation_euler=RT;a=p+X*(dx-x/2)-Y*(i*taille*inter)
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
def drapeau(p,ha,t0,X=(1,0,0),Y=(0,1,0)):      # trois lés de tissu qui ondulent ; ils se déroulent l'un après l'autre
    X,Y=Vector(X),Vector(Y);nx,ny=12,2;la=ha*1.5
    for b,c in enumerate(('#2B4C9B','#F7F3EA','#D23A34')):
        V=[];n=nx+1
        for i in range(n):
            for j in range(ny):V.append((la*(b+i/nx)/3,ha*j/(ny-1),0))
        F=[(i*ny,(i+1)*ny,(i+1)*ny+1,i*ny+1) for i in range(nx)];me=bpy.data.meshes.new('dr');me.from_pydata(V,[],F);o=bpy.data.objects.new('dr',me);o['txt']=1;S.collection.objects.link(o);o.location=p;o.shape_key_add(name='b')
        A=lambda x:ha*.085*(.25+.75*x/la)
        for nm,g in(('s',math.sin),('c',math.cos)):
            k=o.shape_key_add(name=nm);k.slider_min=-1
            for v,co in zip(k.data,V):v.co=(co[0],co[1]+A(co[0])*g(co[0]/la*2*pi*1.05),0)
        M=encre(c,t0+.13*b,None,.45,.3);me.materials.append(M);nt=M.node_tree;N=nt.nodes.new;e=next(q for q in nt.nodes if q.type=='EMISSION');tc=N('ShaderNodeTexCoord');se=N('ShaderNodeSeparateXYZ');mu=N('ShaderNodeMath');mu.operation='MULTIPLY_ADD';mu.inputs[1].default_value=2*pi*1.05/la;si=N('ShaderNodeMath');si.operation='COSINE';fo=N('ShaderNodeMath');fo.operation='MULTIPLY_ADD';fo.inputs[1].default_value=.13;fo.inputs[2].default_value=.90;nt.links.new(tc.outputs['Object'],se.inputs[0]);nt.links.new(se.outputs[0],mu.inputs[0]);nt.links.new(mu.outputs[0],si.inputs[0]);nt.links.new(si.outputs[0],fo.inputs[0]);nt.links.new(fo.outputs[0],e.inputs[1])
        for f in range(int(t0*60)-2,int((t0+3)*60),2):
            w=-(f/60)*4.2;o.data.shape_keys.key_blocks['s'].value=math.cos(w);o.data.shape_keys.key_blocks['c'].value=math.sin(w);[q.keyframe_insert('value',frame=f) for q in list(o.data.shape_keys.key_blocks)[1:]];mu.inputs[2].default_value=w;mu.inputs[2].keyframe_insert('default_value',frame=f)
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
    if nom=='salle':bloc(['Pourtant,','il reste une *place.*'],[5.3,6.05,6.2,6.35,6.5],7.8,(G['XS_']+G['DEC'].x,33.75-33.3,1.0),.52,IV,HAUTZ,inter=1.3)
    if nom=='champ':
        bloc(['Tu as entre','*16 et 25 ans ?*'],[9.1,9.3,9.4,9.57,9.8,9.93,10.15],None,(.1,15.5,3.25),1.12,EN,HAUTZ,inter=1.3,coule=(10.85,.95,4.7))
        bloc(["Tu n'es pas",'tout *seul.*'],[11.65,11.8,11.93,12.1,12.25],None,(.1,20,3.9),1.15,EN,HAUTZ,inter=1.3,coule=(13.8,.75,5.8))
    if nom=='france':
        A=((1,0,0),(0,1,0));marque((.2,29.9,.06),25.5,A,16.43,16.73,None);fr=bloc(['ouvre la politique','aux jeunes','de *toute la France.*'],[17.05,17.45,17.57,17.87,18.09,18.31,18.47,18.71,18.89],None,(.2,25.7,.06),2.95,IV,A,inter=1.24,apres=4.8);drapeau(fr+Vector((.95,.05,.02)),2.5,18.8)
    if nom=='escalier':
        cam=S.camera
        def ou(t):S.frame_set(int(t*60));return cam.matrix_world.translation.copy()
        for rg_,te,fin,ta in((['Tu fais des *missions*'],[22.38,22.48,22.6,22.72],23.6,.44),(['*Assister au*','*conseil municipal*'],[23.55]*4,24.75,.45),(['*Donner*','*ton avis*'],[24.7]*3,25.75,.53),(['*Aider*','*ta commune*'],[25.7]*3,26.7,.56)):
            c=ou((te[0]+fin)/2);bloc(rg_,te,fin,(0,c.y+6.4,c.z+2.0),ta,EN,HAUTZ,inter=1.18 if len(rg_)>1 else 1.4,ent=.38,sor=.22)
        bloc(['À chaque mission,','tu *montes.*'],[26.56,26.68,26.94,27.6,27.7],None,(0,17.5,G['zt']+3.7),.64,EN,HAUTZ)
    if nom=='salle2':
        bloc(['Gratuit.','Sans *étiquette.*'],[29.69,30.63,30.75],32.5,(0,-.2,3.45),.54,IV,HAUTZ)
        # écrit au sol, devant le siège : le sol se découvre, la phrase se redresse vers nous à mesure que la caméra monte
        e=bpy.data.objects.new('sol_txt',None);S.collection.objects.link(e);n0=set(bpy.data.objects);bloc(['Cette place,',"c'est la *tienne.*"],[33.88,34.04,34.8,35.1,35.2],36.95,(0,0,0),1.,IV,((1,0,0),(0,1,0)),inter=1.25,sor=.7);NV=[o for o in bpy.data.objects if o not in n0];Q=[]
        for f in range(2020,2226):
            S.frame_set(f);c=S.camera;m=c.matrix_world;fy=18/c.data.lens;d=(m.to_3x3()@Vector((0,-.50*fy,-1))).normalized();o=m.translation;ZS=.55+1.45*ss(34.1,35.7,f/60);k=(ZS-o.z)/d.z;Q.append((f,o+d*k,k*fy,.6*math.acos(min(1,-d.z))))
        for o in NV:o.parent=e
        for f,p_,k,w in Q:e.location=p_;e.rotation_euler=(w,0,0);e.scale=(k*.126,)*3;e.keyframe_insert('rotation_euler',frame=f);e.keyframe_insert('location',frame=f);e.keyframe_insert('scale',frame=f)
    decoupe();reglages()
