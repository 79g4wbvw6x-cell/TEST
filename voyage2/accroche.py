"""L'accroche : la porte claque, la caméra passe par la serrure et débouche dans la grande salle, sans fondu.
blender -b -P accroche.py -- porte|salle hauteur échantillons dossier début:fin:pas   (60 images par seconde)"""
import sys,os;H0=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H0);AR=sys.argv[sys.argv.index('--')+1:];QUI,Hh_,SP_,DOS,TR=AR[0],int(AR[1]),int(AR[2]),AR[3],AR[4]
H1=os.path.dirname(os.path.abspath(__file__));sys.argv=[sys.argv[0],'--','-','100','1','anim'];f_=os.path.join(H0,'facade.py' if QUI=='porte' else 'salle.py');__file__=f_;exec(compile(open(f_,encoding='utf-8').read(),f_,'exec'))
D=504;YM_=19.4;zp_=1.87;Zs=zp_+2.3;XS_=.105;DEC=Vector((-XS_,-33.3,2.25-Zs));SY,SZ=37.337,3.34      # la salle commence juste derrière la serrure
def cle(K,t):
    if t<=K[0][0]:return np.array(K[0][1],'f8')
    if t>=K[-1][0]:return np.array(K[-1][1],'f8')
    i=max(k for k in range(len(K)-1) if K[k][0]<=t);a,b=K[i],K[i+1];h=b[0]-a[0];u=(t-a[0])/h;P=lambda q:np.array(q[1],'f8')
    def pente(p,q,r):d1=(P(q)-P(p))/(q[0]-p[0]);d2=(P(r)-P(q))/(r[0]-q[0]);return np.where(d1*d2<=0,0,2*d1*d2/np.where(np.abs(d1+d2)<1e-9,1,d1+d2))
    ma=pente(K[i-1],a,b) if i else (P(b)-P(a))/h;mb=pente(a,b,K[i+2]) if i<len(K)-2 else 0*P(a);return (2*u**3-3*u*u+1)*P(a)+(u**3-2*u*u+u)*h*ma+(-2*u**3+3*u*u)*P(b)+(u**3-u*u)*h*mb
# caméra : position, point visé, focale, mise au point, ouverture
KC=[(0,(-.78,11.1,zp_+.42, .05,19.6,zp_+3.35, 29,6.6,2.0)),(.95,(-.74,11.45,zp_+.42, .05,19.6,zp_+3.25, 29,7.2,2.0)),(2.7,(-.55,12.5,zp_+.62, .08,19.7,zp_+2.75, 29,5.2,2.0)),(3.6,(-.22,15.0,zp_+1.75, .10,19.8,Zs, 29,4.7,2.4)),(4.4,(.075,18.75,Zs-.01, XS_,21.5,Zs, 27,.95,3.2)),(4.95,(XS_,19.78,Zs, XS_,23.5,Zs+.03, 25,1.5,8)),(5.5,(XS_,20.9,Zs+.02, XS_,27,Zs+.25, 25,9,5)),(7.5,(XS_,28.3,Zs-.45, XS_,36.9,Zs-.72, 29,8.3,2.0)),(8.4,(XS_,SY-.075,SZ+.03, XS_,SY+1,SZ, 34,.09,8))]
def suit(o,ch,v,f):setattr(o,ch,v);o.keyframe_insert(ch,frame=f)
c=bpy.data.cameras.new('ca');CA=lie(bpy.data.objects.new('ca',c));c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_start=.003;c.clip_end=5000;c.dof.use_dof=True;S.camera=CA;S.render.fps=60;dec=DEC if QUI=='salle' else Vector((0,0,0));prec=None
for f in range(-2,D+3):
    k=cle(KC,max(0,f/60));p=Vector(k[:3]);v=Vector(k[3:6]);e=(v-p).to_track_quat('-Z','Y').to_euler();suit(CA,'location',p+dec,f);suit(CA,'rotation_euler',e,f);c.lens=k[6];c.keyframe_insert('lens',frame=f);c.dof.focus_distance=k[7];c.dof.keyframe_insert('focus_distance',frame=f);c.dof.aperture_fstop=k[8];c.dof.keyframe_insert('aperture_fstop',frame=f)
if QUI=='porte':
    CL=.95;KB=[(0,(.10,13.9)),(.5,(.05,16.7)),(.93,(0,18.55)),(1.5,(.06,17.95)),(2.2,(.20,17.42)),(3.0,(.24,17.34)),(4,(.24,17.36))];B_,L_=BOU;B_.rotation_mode='QUATERNION';qr=B_.rotation_quaternion.copy();pp=None
    from mathutils import Quaternion
    for f in range(-2,D+3,1):
        t=f/60;x,y=cle(KB,t) if t>0 else (.10,13.9+5.8*t);p=Vector((x,y,zp_+.52))
        if pp is not None and (p-pp).length>1e-6:d=p-pp;qr=Quaternion(Vector((-d.y,d.x,0)).normalized(),d.length/.52)@qr
        pp=p;suit(B_,'location',p,f);suit(B_,'rotation_quaternion',qr,f);suit(L_,'location',p,f)
        u=min(1,max(0,t/CL));ou=.98*(1-u**1.9)+(.016*sin(min(1,(t-CL)/.13)*pi) if t>CL else 0)
        for s_,o in POR:suit(o,'rotation_euler',(0,0,ou if s_<0 else -ou),f)
    # la poussière chassée par le choc
    pm=boule_mat(.8,nom='pous');bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);g=bpy.context.object;g.data.materials.append(pm);G_=groupe([g],'grain')
    for i in range(520):
        if i<330:b=rg.random();p0=np.array([rg.normal(0,.10),YM_+.2,zp_+7.3*b]) if b>.35 else np.array([rg.uniform(-2.2,2.2),YM_+.2,zp_+.05]);v=np.array([rg.normal(0,1.5),-rg.gamma(2.,1.7),rg.normal(.45,.7)]);t0=CL
        else:p0=np.array([rg.uniform(-2.5,2.5),rg.uniform(12,19),zp_+rg.uniform(.1,5)]);v=np.array([rg.normal(0,.1),rg.normal(0,.1),rg.normal(0,.06)]);t0=-3
        kd=rg.uniform(1.4,2.6);w=rg.uniform(0,6);o=pose(G_,(0,0,0),0,(rg.uniform(.0025,.009) if i%4 else rg.uniform(.009,.017)) if i<330 else rg.uniform(.001,.0025))
        for f in list(range(-2,56,29))+list(range(57,76,3))+list(range(76,330,9)):
            t=f/60-t0;q=p0+v/kd*(1-math.exp(-kd*max(t,0)))+np.array([.05*sin(w+t*.9),.04*cos(w*2+t*.7),-.07*max(t,0)]);q[2]=max(q[2],zp_+.01) if t>0 or i>=330 else -30;suit(o,'location',q,f)
    # derrière le trou : la salle, ajoutée au montage
    hm_=bpy.data.materials.new('vide');hm_.use_nodes=True;nt=hm_.node_tree;nt.nodes.clear();h_=nt.nodes.new('ShaderNodeHoldout');q=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(h_.outputs[0],q.inputs[0]);pl=mail('vide',[(XS_-.3,YM_+.80,Zs-.4),(XS_+.3,YM_+.80,Zs-.4),(XS_+.3,YM_+.80,Zs+.4),(XS_-.3,YM_+.80,Zs+.4)],[(0,1,2,3)],hm_)
    for a in('diffuse','glossy','shadow','transmission','volume_scatter'):setattr(pl,'visible_'+a,False)
    pl.hide_render=True;pl.keyframe_insert('hide_render',frame=170);pl.hide_render=False;pl.keyframe_insert('hide_render',frame=171);S.render.film_transparent=True
for A_ in bpy.data.actions:
    try:FC=A_.fcurves
    except AttributeError:FC=[q for l in A_.layers for st in l.strips for cb in st.channelbags for q in cb.fcurves]
    for fc in FC:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR' if fc.data_path!='hide_render' else 'CONSTANT'
S.render.use_motion_blur=True;S.render.motion_blur_shutter=.5;S.render.use_persistent_data=True;os.makedirs(DOS,exist_ok=True)
rend('x',Hh_,SP_,.9 if QUI=='porte' else .35,calcule=False);S.render.image_settings.color_mode='RGBA' if QUI=='porte' else 'RGB'
__import__('texte3d').pose_textes(QUI,globals()) if os.environ.get('TEXTE') else None
a,b,p=[int(x) for x in TR.split(':')];T1=time.time();n=0
for f in range(a,b,p):
    o=os.path.join(DOS,f'{f:05d}.png')
    if os.path.exists(o):continue
    S.frame_set(f);S.render.filepath=o+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(o+'.tmp.png',o);n+=1;print('IMAGE',QUI,f,round((time.time()-T1)/n,1),flush=True)
