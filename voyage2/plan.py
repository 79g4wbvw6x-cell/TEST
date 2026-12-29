"""Outils d'animation communs à tous les plans (60 images par seconde, temps en secondes du film)."""
import sys,os,time
from modeles import *
from mathutils import Quaternion,Matrix
H0=os.path.dirname(os.path.abspath(__file__));A_=sys.argv[sys.argv.index('--')+1:]
NOM,HAUT,ECH,DOS,TR=A_[0],int(A_[1]),int(A_[2]),A_[3],A_[4]
cl=lambda u,a=0.,b=1.:min(b,max(a,u));ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(cl((t-a)/(b-a)));s5=lambda a,b,t:(lambda u:u**3*(u*(u*6-15)+10))(cl((t-a)/(b-a)));mix=lambda a,b,k:a+(b-a)*k
def cle(K,t):
    if t<=K[0][0]:return np.array(K[0][1],'f8')
    if t>=K[-1][0]:return np.array(K[-1][1],'f8')
    i=max(k for k in range(len(K)-1) if K[k][0]<=t);a,b=K[i],K[i+1];h=b[0]-a[0];u=(t-a[0])/h;P=lambda q:np.array(q[1],'f8')
    def pente(p,q,r):d1=(P(q)-P(p))/(q[0]-p[0]);d2=(P(r)-P(q))/(r[0]-q[0]);return np.where(d1*d2<=0,0,2*d1*d2/np.where(np.abs(d1+d2)<1e-9,1,d1+d2))
    ma=pente(K[i-1],a,b) if i else (P(b)-P(a))/h;mb=pente(a,b,K[i+2]) if i<len(K)-2 else (P(b)-P(a))/h;return (2*u**3-3*u*u+1)*P(a)+(u**3-2*u*u+u)*h*ma+(-2*u**3+3*u*u)*P(b)+(u**3-u*u)*h*mb
def suit(o,ch,v,f):setattr(o,ch,v);o.keyframe_insert(ch,frame=f)
def camera(KC,t0,t1,dec=(0,0,0),haut=None):      # clés : position, point visé, focale, distance de netteté, ouverture
    c=bpy.data.cameras.new('ca');o=lie(bpy.data.objects.new('ca',c));c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_start=.002;c.clip_end=5000;c.dof.use_dof=True;S.camera=o;o.rotation_mode='QUATERNION';q0=None
    for f in range(int(t0*60)-2,int(t1*60)+3):
        t=f/60;k=cle(KC,t);p=Vector(k[:3]);v=Vector(k[3:6]);z=(p-v).normalized();h=Vector(haut(t)) if haut else Vector((0,0,1));x=h.cross(z).normalized();y=z.cross(x);q=Matrix((x,y,z)).transposed().to_quaternion()
        if q0 is not None:q.make_compatible(q0)
        q0=q;suit(o,'location',p+Vector(dec),f);suit(o,'rotation_quaternion',q,f);c.lens=k[6];c.keyframe_insert('lens',frame=f);c.dof.focus_distance=k[7];c.dof.keyframe_insert('focus_distance',frame=f);c.dof.aperture_fstop=k[8];c.dof.keyframe_insert('aperture_fstop',frame=f)
    return o
def roule(o,l,pos,t0,t1,R,pas=1):      # la boule roule vraiment : elle tourne selon le chemin parcouru
    o.rotation_mode='QUATERNION';q=o.rotation_quaternion.copy();pp=None
    for f in range(int(t0*60)-2,int(t1*60)+3,pas):
        p=Vector(pos(f/60))
        if pp is not None:
            d=p-pp;d.z=0
            if d.length>1e-6:q=Quaternion(Vector((-d.y,d.x,0)).normalized(),d.length/R)@q
        pp=p;suit(o,'location',p,f);suit(o,'rotation_quaternion',q,f)
        if l:suit(l,'location',p,f)
def cle_val(prop,idx,v,f):prop.default_value=v;prop.keyframe_insert('default_value',frame=f)
def force(M):return next(n for n in M.node_tree.nodes if n.type=='MATH' and n.label=='force').inputs[1]
def seme(c,P,ech,nom='seme',incl=.0):      # sème une collection : chaque petit triangle porte une copie, tournée au hasard
    P=np.asarray(P,'f8');n=len(P);a=rg.uniform(0,2*pi,n);k=np.asarray(ech)*np.ones(n);r=k*.877383;V=np.stack([P+np.stack([r*np.cos(a+j*2*pi/3),r*np.sin(a+j*2*pi/3),0*a],-1) for j in range(3)],1)
    if incl:V[:,:,2]+=rg.normal(0,incl,(n,1))*k[:,None]*np.array([1,-.5,-.5])
    o=mail(nom,V.reshape(-1,3),np.arange(3*n).reshape(n,3));o.instance_type='FACES';o.use_instance_faces_scale=True;o.instance_faces_scale=1;o.show_instancer_for_render=False
    e=lie(bpy.data.objects.new(c.name+'_i',None));e.instance_type='COLLECTION';e.instance_collection=c;e.parent=o;return o
def nuages(p,taille,n,ecart,col='#EBC6A6',dens=.62,plein=None,lum=1.):      # couches de nuage traversées par la caméra
    M=bpy.data.materials.new('nuage');M.use_nodes=True;nt=M.node_tree;N=nt.nodes;L=nt.links;N.clear();tc=N.new('ShaderNodeTexCoord');no=N.new('ShaderNodeTexNoise');no.noise_dimensions='4D';no.inputs['Scale'].default_value=.16;no.inputs['Detail'].default_value=9;no.inputs['Roughness'].default_value=.58;oi=N.new('ShaderNodeObjectInfo');L.new(tc.outputs['Object'],no.inputs['Vector']);m=N.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=40;L.new(oi.outputs['Random'],m.inputs[0]);L.new(m.outputs[0],no.inputs['W']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.62-.32*dens;mr.inputs[2].default_value=.80-.25*dens;L.new(no.outputs[0],mr.inputs[0]);e=N.new('ShaderNodeEmission');e.inputs[0].default_value=hexa(col);cr=N.new('ShaderNodeMapRange');cr.inputs[1].default_value=.3;cr.inputs[2].default_value=.8;cr.inputs[3].default_value=.75*lum;cr.inputs[4].default_value=1.05*lum;L.new(no.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],e.inputs[1]);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');cd=N.new('ShaderNodeCameraData');pr=N.new('ShaderNodeMapRange');pr.interpolation_type='SMOOTHSTEP';pr.inputs[1].default_value=22;pr.inputs[2].default_value=42;pr.inputs[3].default_value=1;pr.inputs[4].default_value=0;L.new(cd.outputs['View Distance'],pr.inputs[0]);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(mr.outputs[0],mu.inputs[0]);L.new(pr.outputs[0],mu.inputs[1]);L.new(mu.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);o_=N.new('ShaderNodeOutputMaterial');L.new(mx.outputs[0],o_.inputs[0])
    if plein is not None:      # la couche pleine : c'est là, en plein nuage, que l'on change de décor
        E2=bpy.data.materials.new('plein');E2.use_nodes=True;q=E2.node_tree;q.nodes.clear();e2=q.nodes.new('ShaderNodeEmission');e2.inputs[0].default_value=hexa(col);e2.inputs[1].default_value=.92*lum;o2=q.nodes.new('ShaderNodeOutputMaterial');t2=q.nodes.new('ShaderNodeBsdfTransparent');c2=q.nodes.new('ShaderNodeCameraData');p2=q.nodes.new('ShaderNodeMapRange');p2.interpolation_type='SMOOTHSTEP';p2.inputs[1].default_value=14;p2.inputs[2].default_value=34;m2=q.nodes.new('ShaderNodeMixShader');q.links.new(c2.outputs['View Distance'],p2.inputs[0]);q.links.new(p2.outputs[0],m2.inputs[0]);q.links.new(e2.outputs[0],m2.inputs[1]);q.links.new(t2.outputs[0],m2.inputs[2]);q.links.new(m2.outputs[0],o2.inputs[0])
    for i in range(n+(plein is not None)):
        o=mail('nu',[(-taille,-taille,0),(taille,-taille,0),(taille,taille,0),(-taille,taille,0)],[(0,1,2,3)],M if i<n else E2);o.location=(p[0],p[1],p[2]+i*ecart if i<n else plein)
        for a in('diffuse','glossy','shadow','transmission','volume_scatter'):setattr(o,'visible_'+a,False)
def lineaire():
    for q in bpy.data.actions:
        try:FC=list(q.fcurves)
        except AttributeError:FC=[x for l in q.layers for st in l.strips for cb in st.channelbags for x in cb.fcurves]
        for fc in FC:
            k='CONSTANT' if 'hide' in fc.data_path or 'visible' in fc.data_path else 'LINEAR'
            for kp in fc.keyframe_points:kp.interpolation=k
def calcule(expo,alpha=False):
    lineaire();S.render.fps=60;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.5;S.render.use_persistent_data=True;os.makedirs(DOS,exist_ok=True);rend('x',HAUT,ECH,expo,calcule=False);C.transparent_max_bounces=24;S.render.image_settings.color_mode='RGBA' if alpha else 'RGB';(__import__('texte3d').pose_textes(NOM,sys.modules['__main__'].__dict__) if os.environ.get('TEXTE') else None);a,b,p=[int(x) for x in TR.split(':')];T1=time.time();n=0
    for f in range(a,b,p):
        o=os.path.join(DOS,f'{f:05d}.png')
        if os.path.exists(o):continue
        S.frame_set(f);S.render.filepath=o+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(o+'.tmp.png',o);n+=1;print('IMAGE',NOM,f,round((time.time()-T1)/n,1),flush=True)
