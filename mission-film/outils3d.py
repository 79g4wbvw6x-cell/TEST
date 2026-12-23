"""blender -b -P decor.py -- scene largeur samples dossier t1,t2,... | debut:fin(images)[:pas]   (24 images/s)"""
import bpy,bmesh,sys,math,os,json,random
from mathutils import Vector,Euler,Matrix,noise
A=sys.argv[sys.argv.index('--')+1:];W,SM,OUT,TT=int(A[0]),int(A[1]),A[2],A[3]
FN='/tmp/claude-0/s/902918356511/scratchpad/'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;pi=math.pi
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=SM;c.use_denoising=False;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.sample_clamp_indirect=3;c.sample_clamp_direct=30;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=3;c.adaptive_min_samples=4;c.use_light_tree=True;c.transmission_bounces=2;c.caustics_reflective=c.caustics_refractive=False;c.blur_glossy=.3
S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('TH','4'));S.render.use_persistent_data=True;S.render.resolution_x=W;S.render.resolution_y=W*16//9 if os.environ.get('VERT') else W*9//16;S.render.image_settings.file_format='OPEN_EXR';S.view_settings.view_transform='Raw'
VL=S.view_layers[0];VL.cycles.denoising_store_passes=True
S.use_nodes=True;N=S.node_tree;N.nodes.clear();rl=N.nodes.new('CompositorNodeRLayers');co=N.nodes.new('CompositorNodeComposite');N.links.new(rl.outputs['Image'],co.inputs[0])
fo=N.nodes.new('CompositorNodeOutputFile');fo.base_path=OUT;fo.format.file_format='OPEN_EXR';fo.format.color_depth='16';fo.file_slots.clear()
for a,b in(('c','Image'),('a','Denoising Albedo'),('n','Denoising Normal')):fo.file_slots.new(a);N.links.new(rl.outputs[b],fo.inputs[a])
REFL=1.;ENV=[];H_=[]
# --- outils
lin=lambda h:tuple((int(h[i:i+2],16)/255)**2.2 for i in(1,3,5))+(1,)
clamp=lambda x,a=0,b=1:max(a,min(b,x))
def ss(a,b,x):x=clamp((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
mix=lambda a,b,t:a+(b-a)*t
vmix=lambda a,b,t:Vector(a).lerp(Vector(b),t)
def path(K,t): # points clés (t,valeurs...) reliés par une courbe douce (Catmull-Rom, vitesse continue)
    if t<=K[0][0]:return Vector(K[0][1:]) if len(K[0])>2 else K[0][1]
    if t>=K[-1][0]:return Vector(K[-1][1:]) if len(K[0])>2 else K[-1][1]
    i=next(i for i in range(len(K)-1) if t<K[i+1][0]);a,b=K[i],K[i+1];h=b[0]-a[0];u=(t-a[0])/h;o=[]
    for j in range(1,len(a)):
        m=lambda q:0 if q in(0,len(K)-1) else (K[q+1][j]-K[q-1][j])/(K[q+1][0]-K[q-1][0])
        o.append((2*u**3-3*u*u+1)*a[j]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*b[j]+(u**3-u*u)*h*m(i+1))
    return Vector(o) if len(o)>1 else o[0]
def mat(n,h,r=.5,m=0,em=0,sheen=0,bump=0,bs=8,coat=0,var=0):
    M=bpy.data.materials.new(n);M.use_nodes=True;T=M.node_tree;b=T.nodes['Principled BSDF'];I=b.inputs;I['Base Color'].default_value=lin(h);I['Roughness'].default_value=r;I['Metallic'].default_value=m;I['Sheen Weight'].default_value=sheen;I['Coat Weight'].default_value=coat
    if em:I['Emission Color'].default_value=lin(h);I['Emission Strength'].default_value=em
    M.cycles.emission_sampling='NONE' if em else 'AUTO'
    if m>=.7:      # métal poli à la main : la brillance varie légèrement
        x=T.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=1.7;x.inputs['Detail'].default_value=2;tc=T.nodes.new('ShaderNodeTexCoord');T.links.new(tc.outputs['Object'],x.inputs['Vector']);q=T.nodes.new('ShaderNodeMapRange');T.links.new(x.outputs[0],q.inputs[0]);q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=r*.8;q.inputs[4].default_value=r*1.2;T.links.new(q.outputs[0],I['Roughness'])
    if bump or var:
        x=T.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=bs;x.inputs['Detail'].default_value=4;tc=T.nodes.new('ShaderNodeTexCoord');T.links.new(tc.outputs['Object'],x.inputs['Vector'])
        if bump:bp=T.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.05;T.links.new(x.outputs[0],bp.inputs['Height']);T.links.new(bp.outputs[0],I['Normal'])
        if var:
            rp=T.nodes.new('ShaderNodeValToRGB');q=lin(h);rp.color_ramp.elements[0].position=.35;rp.color_ramp.elements[1].position=.7;rp.color_ramp.elements[0].color=tuple(v*(1-var) for v in q[:3])+(1,);rp.color_ramp.elements[1].color=q;T.links.new(x.outputs[0],rp.inputs[0]);T.links.new(rp.outputs[0],I['Base Color'])
    return M
def marbre(n,h='#EDE7DB',v='#8E8577',r=.16,e=.55,k=.75,coat=.3):   # marbre poli : grandes veines, veinules, nuages
    M=mat(n,h,r,coat=coat);T=M.node_tree;K=T.links.new;tc=T.nodes.new('ShaderNodeNewGeometry');o=None
    def N(t,**q):
        a=T.nodes.new('ShaderNode'+t)
        for i,j in q.items():setattr(a,i,j)
        return a
    def m(op,a,b=0):
        z=N('Math',operation=op)
        for i,j in enumerate((a,b)):
            if isinstance(j,(int,float)):z.inputs[i].default_value=j
            else:K(j,z.inputs[i])
        return z.outputs[0]
    def vein(sc,di,w,g):
        x=N('TexNoise');mp=N('Mapping');mp.inputs['Rotation'].default_value=(.4,.7,.5+g);mp.inputs['Scale'].default_value=(1,.45,1);mp.inputs['Location'].default_value=(g*9,g*5,g);K(tc.outputs['Position'],mp.inputs[0]);K(mp.outputs[0],x.inputs['Vector']);x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=5;x.inputs['Roughness'].default_value=.48;x.inputs['Distortion'].default_value=di
        q=N('MapRange',interpolation_type='SMOOTHSTEP');K(m('ABSOLUTE',m('SUBTRACT',x.outputs[0],.5)),q.inputs[0]);q.inputs[1].default_value=0;q.inputs[2].default_value=w;q.inputs[3].default_value=1;q.inputs[4].default_value=0;return q.outputs[0],x.outputs[0]
    a,na=vein(e*.8,.35,.055,1);b,nb=vein(e*1.9,.5,.028,2);f=m('ADD',m('MULTIPLY',a,m('MULTIPLY',nb,1.25)),m('MULTIPLY',b,.22));f=m('ADD',f,m('MULTIPLY',m('SUBTRACT',na,.4),.55));f=m('MULTIPLY',m('MAXIMUM',m('MINIMUM',f,1.),0.),k)
    x=N('Mix',data_type='RGBA');K(f,x.inputs['Factor']);x.inputs['A'].default_value=lin(h);x.inputs['B'].default_value=lin(v);K(x.outputs['Result'],T.nodes['Principled BSDF'].inputs['Base Color']);return M
def em(M,s,h=None):
    I=M.node_tree.nodes['Principled BSDF'].inputs;I['Emission Strength'].default_value=s
    if h:I['Emission Color'].default_value=h if len(h)==4 else lin(h)
def add(me,M,loc=(0,0,0),rot=(0,0,0),par=None,smooth=True):
    o=bpy.data.objects.new(me.name,me);S.collection.objects.link(o)
    if M and not me.materials:me.materials.append(M)
    if smooth:
        for p in me.polygons:p.use_smooth=True
        me.use_auto_smooth=True;me.auto_smooth_angle=.6
    o.location=loc;o.rotation_euler=rot;o.parent=par;return o
def bev(o,w,s=3):b=o.modifiers.new('b','BEVEL');b.width=w;b.segments=s;b.limit_method='ANGLE';b.angle_limit=.6;return o
def box(sz,loc,M,b=.05,rot=(0,0,0),par=None):
    m=bmesh.new();bmesh.ops.create_cube(m,size=1);bmesh.ops.scale(m,vec=sz,verts=m.verts);me=bpy.data.meshes.new('b');m.to_mesh(me);o=add(me,M,loc,rot,par);return bev(o,b) if b else o
def cyl(r,h,loc,M,b=.04,rot=(0,0,0),r2=None,seg=64,par=None):
    m=bmesh.new();bmesh.ops.create_cone(m,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h);me=bpy.data.meshes.new('c');m.to_mesh(me);o=add(me,M,loc,rot,par);return bev(o,b) if b else o
_b={}
def ball(r,loc,M):
    k=(r,M.name)
    if k not in _b:
        m=bmesh.new();bmesh.ops.create_uvsphere(m,u_segments=48,v_segments=28,radius=r);me=bpy.data.meshes.new('s');m.to_mesh(me);_b[k]=me
    return add(_b[k],M,loc)
def prism(pts,h,M,loc=(0,0,0),b=.03,rot=(0,0,0)):
    m=bmesh.new();f=m.faces.new([m.verts.new((x,y,0)) for x,y in pts]);f.normal_update()
    if f.normal.z<0:f.normal_flip()
    r=bmesh.ops.extrude_face_region(m,geom=[f]);bmesh.ops.translate(m,vec=(0,0,h),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(m,faces=m.faces);me=bpy.data.meshes.new('p');m.to_mesh(me);o=add(me,M,loc,rot);return bev(o,b,2) if b else o
def light(kind,loc,p,col='#ffffff',size=1,to=None,**k):
    l=bpy.data.lights.new('l',kind);l.energy=p;l.color=lin(col)[:3]
    if kind=='AREA':l.size=size
    elif kind!='SUN':l.shadow_soft_size=size
    for a,b in k.items():setattr(l,a,b)
    o=bpy.data.objects.new('l',l);S.collection.objects.link(o);o.location=loc
    if to is not None:o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def world(h,v):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin(h);b.inputs[1].default_value=v
    T=w.node_tree;K=T.links.new;tc=T.nodes.new('ShaderNodeTexCoord');lp=T.nodes.new('ShaderNodeLightPath');ac=None
    for d,a0,a1,col,p in(((-.55,-.62,.56),.80,.90,'#FFE9CB',3.2),((.80,-.55,.22),.91,.96,'#A9C0FF',2.0),((.1,-.25,.96),.90,.98,'#FFF3DF',1.6),((0,-1,.12),.05,1.,'#A08C70',.62)):
        n=T.nodes.new('ShaderNodeVectorMath');n.operation='DOT_PRODUCT';K(tc.outputs['Generated'],n.inputs[0]);n.inputs[1].default_value=Vector(d).normalized();q=T.nodes.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';K(n.outputs['Value'],q.inputs[0]);q.inputs[1].default_value=a0;q.inputs[2].default_value=a1;q.inputs[4].default_value=p*REFL;e=T.nodes.new('ShaderNodeBackground');e.inputs[0].default_value=lin(col);K(q.outputs[0],e.inputs[1])
        if ac is None:ac=e.outputs[0]
        else:z=T.nodes.new('ShaderNodeAddShader');K(ac,z.inputs[0]);K(e.outputs[0],z.inputs[1]);ac=z.outputs[0]
    z=T.nodes.new('ShaderNodeAddShader');K(ac,z.inputs[0]);K(b.outputs[0],z.inputs[1]);x=T.nodes.new('ShaderNodeMixShader');gk=T.nodes.new('ShaderNodeMath');gk.operation='MULTIPLY';gk.inputs[1].default_value=1;w['_']=0;ENV.append(gk);K(lp.outputs['Is Glossy Ray'],gk.inputs[0]);K(gk.outputs[0],x.inputs[0]);K(b.outputs[0],x.inputs[1]);K(z.outputs[0],x.inputs[2]);K(x.outputs[0],T.nodes['World Output'].inputs[0]);w.cycles.sampling_method='NONE'
    return b
def text(s,size,loc,M,rot=(pi/2,0,0),ext=.03,font='geist'):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.extrude=ext;c.bevel_depth=.008;c.align_x='CENTER';c.align_y='CENTER';c.font=bpy.data.fonts.load(FN+font+'.ttf');o=bpy.data.objects.new('t',c);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;c.materials.append(M);return o
cd_=bpy.data.cameras.new('cam');CAM=bpy.data.objects.new('cam',cd_);S.collection.objects.link(CAM);S.camera=CAM;cd_.sensor_width=36;cd_.clip_end=2000;cd_.clip_start=.02
def cam(loc,to,lens=40,focus=None,f=0,up='Y'):
    loc,to=Vector(loc),Vector(to);CAM.location=loc;CAM.rotation_euler=(to-loc).to_track_quat('-Z',up).to_euler();cd_.lens=lens;cd_.dof.use_dof=f>0
    if f:cd_.dof.aperture_fstop=f;cd_.dof.focus_distance=(Vector(focus if focus is not None else to)-loc).length
