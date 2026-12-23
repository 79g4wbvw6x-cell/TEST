# ---- raccords : la fin d'une scène et le début de la suivante partagent exactement le même cadre
RC=dict(cam=(.24,4.78,2.55),vise=(.72,14.8,10.1),bille=(.62,11.3,7.7),foc=26.62)      # fin de la chambre (t=15.2) = début de la France
def ciel():
    """Le ciel partagé par la chambre et la France : dégradé et voie lactée, étoiles d'éclats très différents, croissant de lune, voiles de nuages."""
    L_=[]
    CI=mat('ciel','#16264F',1,em=1);T=CI.node_tree;K=T.links.new;tc=T.nodes.new('ShaderNodeTexCoord');sp_=T.nodes.new('ShaderNodeSeparateXYZ');rp=T.nodes.new('ShaderNodeValToRGB');K(tc.outputs['Generated'],sp_.inputs[0]);K(sp_.outputs[1],rp.inputs[0]);E_=rp.color_ramp.elements
    E_[0].position=.0;E_[0].color=lin('#5B6FB4');E_[1].position=.40;E_[1].color=lin('#0A1029')
    for p_,h_ in((.0615,'#3E5199'),(.1308,'#22336F'),(.2308,'#131D45')):e_=E_.new(p_);e_.color=lin(h_)
    # voie lactée : une bande oblique, très douce, creusée de poussières sombres
    def op(o,*a):
        n=T.nodes.new('ShaderNodeMath');n.operation=o
        for i,v in enumerate(a):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:K(v,n.inputs[i])
        return n.outputs[0]
    def bruit(sc,de,di=0):
        n=T.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=de;n.inputs['Distortion'].default_value=di;K(tc.outputs['Generated'],n.inputs['Vector']);return n.outputs[0]
    ba=op('SUBTRACT',op('SUBTRACT',sp_.outputs[1],op('MULTIPLY',sp_.outputs[0],.55)),-.02);ba=op('ADD',ba,op('MULTIPLY',op('SUBTRACT',bruit(5,3),.5),.10));g=op('EXPONENT',op('MULTIPLY',op('POWER',op('ABSOLUTE',op('DIVIDE',ba,.060)),2.),-1.))
    vl=op('MULTIPLY',g,op('MULTIPLY',op('MAXIMUM',op('SUBTRACT',bruit(16,7,.6),.36),0.),op('MAXIMUM',op('SUBTRACT',bruit(9,5,1.2),.34),0.)))
    mx=T.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='ADD';mx.inputs['Factor'].default_value=1;K(rp.outputs[0],mx.inputs['A']);cb=T.nodes.new('ShaderNodeCombineColor');K(op('MULTIPLY',vl,1.10),cb.inputs[0]);K(op('MULTIPLY',vl,1.22),cb.inputs[1]);K(op('MULTIPLY',vl,1.95),cb.inputs[2]);K(cb.outputs[0],mx.inputs['B'])
    I=T.nodes['Principled BSDF'].inputs;I['Base Color'].default_value=(0,0,0,1);I['Specular IOR Level'].default_value=0;K(mx.outputs['Result'],I['Emission Color']);I['Emission Strength'].default_value=.55
    m=bmesh.new();bmesh.ops.create_grid(m,x_segments=1,y_segments=1,size=1);me=bpy.data.meshes.new('ciel');m.to_mesh(me);o=add(me,CI,(0,260,305),(pi/2,0,0));o.scale=(420,325,1);L_.append(o);o.visible_diffuse=False;o.visible_glossy=False
    # étoiles : beaucoup de très faibles, quelques-unes vives, du bleu à l'ambre, plus serrées dans la voie lactée
    q=random.Random(7);NIV=(.16,.28,.5,.95,2.,5.);EM=[[mat('et%d%d'%(i,j),h,.5,em=v) for j,h in enumerate(('#C9D8FF','#EEF2FF','#FFE0B8'))] for i,v in enumerate(NIV)];n=0
    while n<1500:
        a,e=q.uniform(-1.25,1.25),math.asin(q.uniform(.14,.97));x,y,z=math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)
        u,v=(x/max(y,.05)*260+420)/840,(z/max(y,.05)*260+20)/650;dn=math.exp(-((v-.55*u+.02)/.085)**2)
        if q.random()>.34+.66*dn:continue
        r=q.random();k=0 if r<.50 else 1 if r<.76 else 2 if r<.90 else 3 if r<.965 else 4 if r<.993 else 5;s_=ball((.15,.15,.16,.17,.19,.24)[k],(200*x,200*y,200*z),EM[k][0 if q.random()<.6 else 1 if q.random()<.75 else 2]);L_.append(s_);n+=1
    # croissant de lune : une vraie boule éclairée de côté, et sa lumière cendrée
    LN=mat('lune','#FFF6E4',1,em=1);T=LN.node_tree;K=T.links.new;ge=T.nodes.new('ShaderNodeNewGeometry');vm=T.nodes.new('ShaderNodeVectorMath');vm.operation='DOT_PRODUCT';K(ge.outputs['Normal'],vm.inputs[0]);vm.inputs[1].default_value=Vector((-.80,.42,-.36)).normalized();mr=T.nodes.new('ShaderNodeMapRange');K(vm.outputs['Value'],mr.inputs[0]);mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=-.02;mr.inputs[2].default_value=.40;mr.inputs[3].default_value=.012;mr.inputs[4].default_value=1.55;K(mr.outputs[0],T.nodes['Principled BSDF'].inputs['Emission Strength']);m2=T.nodes.new('ShaderNodeMapRange');m2.interpolation_type='SMOOTHSTEP';K(vm.outputs['Value'],m2.inputs[0]);m2.inputs[1].default_value=-.05;m2.inputs[2].default_value=.16;m2.inputs[3].default_value=.0;tb=T.nodes.new('ShaderNodeBsdfTransparent');mm=T.nodes.new('ShaderNodeMixShader');bf=T.nodes.new('ShaderNodeMath');bf.operation='SUBTRACT';bf.use_clamp=True;K(m2.outputs[0],bf.inputs[0]);K(ge.outputs['Backfacing'],bf.inputs[1]);K(bf.outputs[0],mm.inputs[0]);K(tb.outputs[0],mm.inputs[1]);K(T.nodes['Principled BSDF'].outputs[0],mm.inputs[2]);K(mm.outputs[0],T.nodes['Material Output'].inputs[0]);T.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1);T.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
    L_.append(ball(5.2,(-52,150,84),LN))
    # voiles de nuages lointains
    for x,z,w,h,s_,d in((-78,88,130,52,1,.50),(74,122,150,60,2,.50),(0,168,150,56,6,.34),(120,62,110,40,8,.5),(-135,150,120,56,9,.42)):L_.append(nuage((x,185,z),w,h,s_,d,rot=(pi/2-.45,0,0)))
    return L_
HD=[]            # nœuds « direction de la bille » de tous les nuages : ils s'éclairent quand elle passe devant
def nuage(loc,w,h,graine,dens=.8,rot=(pi/2,0,0),ombre='#1A2656',clair='#93A6E2',flou=.34,ech=1.):
    """Un nuage : voile de bruit fractal, ombré vers la lune, réchauffé par la bille."""
    M=bpy.data.materials.new('nuage');M.use_nodes=True;T=M.node_tree;T.nodes.clear();K=T.links.new
    def N(t,**k):
        n=T.nodes.new('ShaderNode'+t)
        for a,b in k.items():setattr(n,a,b)
        return n
    def op(o,*a):
        n=N('Math',operation=o)
        for i,v in enumerate(a):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:K(v,n.inputs[i])
        return n.outputs[0]
    tc=N('TexCoord');sx=N('SeparateXYZ');K(tc.outputs['Object'],sx.inputs[0])
    def br(dx,dy):
        mp=N('Mapping');mp.inputs['Location'].default_value=(graine*7.3+dx,graine*3.1+dy,graine);mp.inputs['Scale'].default_value=(ech*w/h*.75,ech*.95,1);K(tc.outputs['Object'],mp.inputs[0]);n=N('TexNoise');n.inputs['Scale'].default_value=1.25;n.inputs['Detail'].default_value=7;n.inputs['Roughness'].default_value=.56;n.inputs['Distortion'].default_value=.35;K(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
    n0,n1=br(0,0),br(-.10,.16);r2=op('ADD',op('POWER',op('ABSOLUTE',sx.outputs[0]),2.2),op('POWER',op('ABSOLUTE',sx.outputs[1]),2.2));fo_=op('SUBTRACT',1.,r2)
    al=op('ADD',op('SUBTRACT',n0,.60),op('MULTIPLY',fo_,.30));mr=N('MapRange',interpolation_type='SMOOTHSTEP');K(al,mr.inputs[0]);mr.inputs[1].default_value=0;mr.inputs[2].default_value=flou;ed=N('MapRange',interpolation_type='SMOOTHSTEP');K(fo_,ed.inputs[0]);ed.inputs[1].default_value=0;ed.inputs[2].default_value=.45
    voile=N('Value');voile.outputs[0].default_value=1;A_=op('MULTIPLY',op('MULTIPLY',op('MULTIPLY',mr.outputs[0],ed.outputs[0]),dens),voile.outputs[0])
    sh=op('ADD',.42,op('MULTIPLY',op('SUBTRACT',n0,n1),3.4));sh=op('MINIMUM',op('MAXIMUM',op('ADD',sh,op('MULTIPLY',sx.outputs[1],.18)),0.),1.);cr=N('ValToRGB');cr.color_ramp.elements[0].color=lin(ombre);cr.color_ramp.elements[1].color=lin(clair);K(sh,cr.inputs[0])
    ge=N('NewGeometry');dv=N('VectorMath',operation='DOT_PRODUCT');K(ge.outputs['Incoming'],dv.inputs[0]);an=op('SUBTRACT',1.,op('MINIMUM',op('MULTIPLY',dv.outputs['Value'],-1.),1.));ga=op('ADD',op('MULTIPLY',op('EXPONENT',op('MULTIPLY',an,-520.)),1.5),op('MULTIPLY',op('EXPONENT',op('MULTIPLY',an,-70.)),.42));HD.append((dv,ga))
    ch=N('Emission');ch.inputs[0].default_value=lin('#FFB35C');K(op('MULTIPLY',ga,op('ADD',.55,op('MULTIPLY',sh,.8))),ch.inputs[1]);ba=N('Emission');K(cr.outputs[0],ba.inputs[0]);ba.inputs[1].default_value=.62;ad=N('AddShader');K(ch.outputs[0],ad.inputs[0]);K(ba.outputs[0],ad.inputs[1])
    tr=N('BsdfTransparent');mi=N('MixShader');K(A_,mi.inputs[0]);K(tr.outputs[0],mi.inputs[1]);K(ad.outputs[0],mi.inputs[2]);ou=N('OutputMaterial');K(mi.outputs[0],ou.inputs[0]);M.cycles.emission_sampling='NONE'
    m=bmesh.new();bmesh.ops.create_grid(m,x_segments=1,y_segments=1,size=1);me=bpy.data.meshes.new('nuage');m.to_mesh(me);o=add(me,M,loc,rot);o.scale=(w/2,h/2,1);o.visible_diffuse=o.visible_glossy=o.visible_shadow=False;o['voile']=0;VOI[o.name]=voile.outputs[0];c.transparent_max_bounces=24;return o
VOI={}
def eclaire(H):  # à chaque image, après la caméra : direction de la bille vue de la caméra
    d=(H.o.location-CAM.location).normalized()
    for n,_ in HD:n.inputs[1].default_value=d
# ===================== 1. LA CHAMBRE (16 s)
def scene_chambre():
    world('#16264F',.55);random.seed(2)
    MUR=mat('mur','#33456B',.85,bump=.05,bs=60);SOL=mat('parquet','#6B4527',.28,var=.5,bs=3,coat=.35);DRAP=mat('drap','#8FA2C8',.9,sheen=.4);COUV=mat('couette','#C2553A',.92,sheen=.5,bump=.05,bs=25);OREI=mat('oreiller','#EFE7D6',.9,sheen=.3);BOIS=mat('bois','#8A5A33',.5,var=.35,bs=4);NOIR=mat('noir','#0C0F18',.25,coat=.6)
    for i in range(16):box((.44,9,.08),(-3.4+i*.45,0,-.04),SOL,.008)
    # murs, percés d'une fenêtre (x -.9..1.1, z 1.25..3.05) sur le mur du fond y=3
    for sz,l in(((3.1,.2,4.2),(-2.45,3.1,2.1)),((2.9,.2,4.2),(2.55,3.1,2.1)),((2,.2,1.25),(.1,3.1,.62)),((2,.2,1.15),(.1,3.1,3.62))):box(sz,l,MUR,0)
    box((.2,8,4.2),(-3.6,-.5,2.1),MUR,0);box((.2,8,4.2),(3.7,-.5,2.1),MUR,0)
    BL=mat('blanc','#E9E3D6',.5)
    for sz,l in(((2.3,.16,.1),(.1,2.95,1.22)),((2.2,.1,.09),(.1,3,3.08)),((.09,.1,1.9),(-.93,3,2.15)),((.09,.1,1.9),(1.13,3,2.15))):box(sz,l,BL,.02)
    RID=mat('rideau','#C9983C',.9,sheen=.5,bump=.1,bs=50);cyl(.035,3.9,(.1,2.89,3.32),LAIT,0,(0,pi/2,0))
    RI=[]
    for sx in(-1,1):
        m=bmesh.new();bmesh.ops.create_grid(m,x_segments=90,y_segments=30,size=1)
        for v in m.verts:
            x,h=v.co.x,(v.co.y+1)/2;w=.36+.10*(1-h)**2-.10*math.exp(-((h-.38)/.12)**2);v.co=(sx*1.42+.1+x*w+sx*.10*math.exp(-((h-.38)/.16)**2),2.89+.04*math.sin(x*19+h*1.5)+.015*math.sin(x*7),.25+h*3.05)
        me=bpy.data.meshes.new('rid');m.to_mesh(me);o=add(me,RID);o.modifiers.new('s','SOLIDIFY').thickness=.02;RI.append((sx,me,[v.co.copy() for v in me.vertices]))
    # affiche au mur et guirlande lumineuse au-dessus du lit
    box((.03,1.0,1.35),(-3.48,.9,2.3),mat('aff','#EFE7D6',.7),.01);
    for rr,(n_,q_) in enumerate(((5,9.5),(9,16.5),(13,23.5))):
        for kk in range(n_):aa=pi-pi*kk/(n_-1);cyl(.026,.03,(-3.46,.9+q_*.0165*math.cos(aa),2.2+q_*.0165*math.sin(aa)),mat('pt','#1B2744',.6) if kk+rr==0 else bpy.data.materials['pt'],0,(0,pi/2,0),seg=24)
    GU=mat('guir','#FFC070',.5,em=7)
    for kk in range(15):
        u=kk/14;ball(.035,(-3.42,-1.6+u*4.4,3.35-.32*math.sin(pi*((u*2)%1))),GU)
    for kk in(2,7,12):light('POINT',(-3.2,-1.6+kk/14*4.4,3.1),5,'#FFB765',.15)
    for sz,l in(((7.2,.05,.16),(0,2.98,.08)),):box(sz,l,BL,.01)
    # lit
    box((2.3,4.1,.35),(-1.9,.6,.3),BOIS,.05);box((2.3,.16,1.5),(-1.9,2.68,.75),BOIS,.07);box((2.16,3.9,.42),(-1.9,.6,.66),DRAP,.14)
    m=bmesh.new();bmesh.ops.create_grid(m,x_segments=70,y_segments=80,size=1)
    for v in m.verts:
        x,y=v.co.x*1.27,v.co.y*1.45;e=max(0,abs(x)-1.02);z=.16+.10*noise.noise(Vector((x*1.5,y*1.1,3)))+.045*noise.noise(Vector((x*4,y*3,9)))+.03*math.sin(x*3+y*5+2*noise.noise(Vector((x,y,1))))-e*e*9-max(0,-y-1.3)**2*5
        z=z-.16+e*e*9+max(0,-y-1.3)**2*5;z=.17+math.log(1+math.exp((z+.06)*22))/22-max(0,abs(x)-1.0)**2*9-max(0,-y-1.3)**2*5     # plis toujours au-dessus du matelas
        k=math.exp(-(((x-.35)/.34)**2+((y+.3)/.44)**2)**2);z=z*(1-k)+.248*k       # creux net sous le téléphone
        v.co=(x,y,z)
    me=bpy.data.meshes.new('couette');m.to_mesh(me);o=add(me,COUV,(-1.9,-.05,.78));o.modifiers.new('s','SOLIDIFY').thickness=.09
    for x,r in((-2.38,.12),(-1.42,-.1)):
        o=box((.86,.62,.26),(x,2.1,1.0),OREI,.12,(.35,0,r));o.modifiers['b'].segments=6
    # téléphone posé sur la couette
    TEL=(-1.55,-.35,1.045);tel=box((.27,.56,.03),TEL,NOIR,.014,(0,0,-.35));ECR=mat('ecran','#BFD4FF',.3,em=3);ec=box((.25,.53,.004),(TEL[0],TEL[1],TEL[2]+.0145),ECR,0,(0,0,-.35))
    # bureau, livres, lampe, chaussures, sac
    box((1.5,2.3,.09),(2.75,.9,1.25),BOIS,.03)
    for x in(2.1,3.4):
        for y in(-.15,1.95):box((.09,.09,1.22),(x,y,.6),BOIS,.02)
    z=1.3
    for h,l,c_,r in((.12,.85,'#C9983C',.1),(.09,.8,'#2F6F73',-.12),(.13,.72,'#B9472F',.2),(.07,.66,'#EFE7D6',0)):box((.58,l,h),(2.7,1.45,z+h/2),mat('l'+c_,c_,.6),.012,(0,0,r));z+=h
    cyl(.17,.04,(2.9,.45,1.31),LAITM);cyl(.016,.62,(2.9,.45,1.62),LAIT,0);cyl(.2,.22,(2.86,.42,1.98),mat('abat','#22304F',.4),.01,(.15,.2,0),.09)
    o=box((.62,.4,.8),(1.55,2.55,.42),mat('sac','#2F6F73',.85,sheen=.3),.15,(-.12,0,.2));box((.44,.12,.34),(1.52,2.3,.3),mat('sac2','#28595D',.85),.06,(-.12,0,.2))
    MUG=mat('mug','#F1E8D6',.35,coat=.4);cyl(.10,.2,(2.28,.25,1.40),MUG,.02);text('0',.15,(2.262,.145,1.40),ORB,(pi/2,0,-.15),.002,'serif').data.bevel_depth=0
    # tapis
    cyl(1.35,.03,(.75,-.2,.015),mat('tapis','#D9CBA9',.95,sheen=.4,bump=.5,bs=60),.01)
    # clins d'œil : sous l'hémicycle de l'affiche, un « Zéro » et la place dorée ; un mug « 0 » sur le bureau
    ORA=mat('affor','#C98A1E',.35,1);text('Zéro',.30,(-3.455,.9,1.90),ORA,(pi/2,0,pi/2),.002,'serif').data.bevel_depth=0
    aa=pi-pi*2/8*3;cyl(.034,.05,(-3.455,.9+16.5*.0165*math.cos(pi/2-(aa-pi/2)*0-pi/8*1),2.2+16.5*.0165*math.sin(pi/2-pi/8)),ORA,0,(0,pi/2,0),seg=24)
    # globe terrestre sur le rebord de la fenêtre : il s'allume et tourne quand la bille s'éveille
    GX,GY,GZ=-.52,2.88,1.60;gr=.205;GM=mat('globe','#14284E',.32,coat=.5);T=GM.node_tree;im_=T.nodes.new('ShaderNodeTexImage');im_.image=bpy.data.images.load(D+'monde.png');im_.image.colorspace_settings.name='Non-Color';mx=T.nodes.new('ShaderNodeMix');mx.data_type='RGBA'
    mx.inputs[6].default_value=lin('#1D3A6E');mx.inputs[7].default_value=lin('#E3B25C');T.links.new(im_.outputs[0],mx.inputs[0]);bs_=T.nodes['Principled BSDF'];T.links.new(mx.outputs[2],bs_.inputs['Base Color']);T.links.new(mx.outputs[2],bs_.inputs['Emission Color'])
    m=bmesh.new();bmesh.ops.create_uvsphere(m,u_segments=96,v_segments=48,radius=gr);uv=m.loops.layers.uv.new('u')
    for fa_ in m.faces:
        L=[math.atan2(l.vert.co.y,l.vert.co.x)/(2*pi)+.5 for l in fa_.loops];pole=[math.hypot(l.vert.co.x,l.vert.co.y)<1e-5 for l in fa_.loops];ok=[a for a,b in zip(L,pole) if not b]
        for l,a,b in zip(fa_.loops,L,pole):
            if b:a=sum(q+(1 if max(ok)-q>.5 else 0) for q in ok)/len(ok)
            elif max(ok)-a>.5:a+=1
            l[uv].uv=(a,.5+math.asin(max(-1,min(1,l.vert.co.z/gr)))/pi)
    me=bpy.data.meshes.new('globe');m.to_mesh(me);incl=bpy.data.objects.new('axe_globe',None);S.collection.objects.link(incl);incl.location=(GX,GY,GZ);incl.rotation_euler=(0,.41,0);GL=add(me,GM,par=incl)
    cyl(.105,.03,(GX,GY,1.285),LAITM,.008);cyl(.016,.12,(GX,GY,1.345),LAIT,0)
    arc=[(gr+.028)*Vector((math.sin(a),0,math.cos(a))) for a in[pi*k/40 for k in range(41)]];cu=bpy.data.curves.new('meridien','CURVE');cu.dimensions='3D';cu.bevel_depth=.0085;cu.bevel_resolution=4;sp=cu.splines.new('POLY');sp.points.add(40)
    for q,v in zip(sp.points,arc):q.co=(*v,1)
    o=bpy.data.objects.new('meridien',cu);S.collection.objects.link(o);cu.materials.append(LAIT);o.parent=incl
    for s_ in(-1,1):cyl(.011,.05,(0,0,s_*(gr+.012)),LAIT,0,par=incl)
    # dehors : dégradé du ciel, Canigou enneigé, collines boisées, village éclairé, étoiles, lune
    ciel()
    def relief(n,Y,w,d,base,fz,M,seg=160):
        m=bmesh.new();bmesh.ops.create_grid(m,x_segments=seg,y_segments=36,size=1)
        for v in m.verts:x,y=v.co.x*w,v.co.y*d;v.co=(x,y,base+(1-abs(y/d)**1.6)*fz(x,y))
        me=bpy.data.meshes.new(n);m.to_mesh(me);return add(me,M,(0,Y,0))
    fb=lambda x,y,f,o_:sum(noise.noise(Vector((x*f*2**k,y*f*2**k,o_+k)))/2**k for k in range(5))
    # la montagne : roche bleutée, neige au sommet
    MO=mat('roche','#4E62A0',.95);T=MO.node_tree;g_=T.nodes.new('ShaderNodeNewGeometry');sp_=T.nodes.new('ShaderNodeSeparateXYZ');nz=T.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.16;nz.inputs['Detail'].default_value=6;ad=T.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=26;rp=T.nodes.new('ShaderNodeValToRGB');dv=T.nodes.new('ShaderNodeMath');dv.operation='DIVIDE';dv.inputs[1].default_value=60
    T.links.new(g_.outputs['Position'],sp_.inputs[0]);T.links.new(g_.outputs['Position'],nz.inputs['Vector']);T.links.new(nz.outputs[0],ad.inputs[0]);T.links.new(sp_.outputs[2],ad.inputs[2]);T.links.new(ad.outputs[0],dv.inputs[0]);T.links.new(dv.outputs[0],rp.inputs[0]);rp.color_ramp.elements[0].position=.52;rp.color_ramp.elements[0].color=lin('#3C4E8C');rp.color_ramp.elements[1].position=.66;rp.color_ramp.elements[1].color=lin('#E4EAFF');T.links.new(rp.outputs[0],T.nodes['Principled BSDF'].inputs['Base Color'])
    relief('canigou',150,170,46,-6,lambda x,y:max(2,33*math.exp(-abs((x-16)/34)**1.35)+17*math.exp(-abs((x+48)/36)**1.5)+13*math.exp(-abs((x-86)/40)**1.5)+9*fb(x,y,.035,2)+4),MO,260)
    CO=[mat('col%d'%i,h,.95,var=.45,bs=k) for i,(h,k) in enumerate((('#1F3A3C',.9),('#2A4560',.5),('#3A5284',.3)))]
    relief('c2',92,110,20,-5,lambda x,y:9+7*fb(x,y,.03,8),CO[2]);relief('c1',58,72,15,-4.5,lambda x,y:5.4+4.6*fb(x,y,.05,5),CO[1]);relief('c0',34,46,11,-4,lambda x,y:2.6+2.2*fb(x,y,.09,1),CO[0])
    box((60,26,.2),(0,16,-3.3),mat('sol2','#2B3352',.95,var=.4,bs=1.2),0)
    # maisons : murs chauds, toits à débord, volets, cheminées, fenêtres à croisillons
    MU=[mat('mu%d'%i,h,.92,bump=.12,bs=9,var=.22) for i,h in enumerate(('#C9A27E','#D8BE9A','#B98468','#CFC4B4'))];TU=[mat('tu%d'%i,h,.85,var=.4,bs=7,bump=.3) for i,h in enumerate(('#A9523A','#94462F','#B7664A'))];FE=[mat('fen%d'%i,h,.5,em=e) for i,(h,e) in enumerate((('#FFC36B',7),('#FFA94A',4.5),('#FFDCA0',8)))];ET_=[mat('eteint%d'%i,'#FFC36B',.3,em=.01,coat=.6) for i in range(7)];NE=[0]
    for m_ in ET_:m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=lin('#1B2546')
    VO_=[mat('vol%d'%i,h,.7) for i,h in enumerate(('#3F6F78','#6B7F5A','#8A4A3A'))];CAD=mat('cadre','#E6DCC8',.7);FER=mat('fer','#1B2036',.5,.6)
    def eteinte():NE[0]+=1;return ET_[NE[0]*3%7]
    def maison(x,y,w,d,h,r):
        z=-3.2;R_=Matrix.Rotation(r,4,'Z');g=lambda a,b,c:tuple(R_@Vector((a,b,c))+Vector((x,y,z)));M=random.choice(MU);T_=random.choice(TU);V=random.choice(VO_);p=w*random.uniform(.24,.32)
        box((w,d,h),g(0,0,h/2),M,.03,(0,0,r));prism([(-w/2,0),(w/2,0),(0,p)],d,M,g(0,d/2,h),0,(pi/2,0,r))
        a=math.atan2(p,w/2);l=math.hypot(p,w/2)+.22
        for s_ in(-1,1):box((l,d+.36,.09),g(s_*(w/4+.07),0,h+p/2-.02),T_,.02,(0,s_*a,r))
        box((.26,.3,.7),g(w*.24*random.choice((-1,1)),random.uniform(-.2,.3)*d,h+p*.75),M,.02,(0,0,r));n=max(1,int(h/1.05))
        for e in range(n):
            for u in((-.27,.27) if w<1.9 else(-.32,0,.32)):
                zf=.62+e*1.02
                if e==0 and u==0:box((.42,.06,.82),g(0,-d/2-.01,.41),V,.02,(0,0,r));continue
                box((.42,.05,.58),g(u*w,-d/2-.005,zf),CAD,.01,(0,0,r));box((.34,.05,.5),g(u*w,-d/2-.02,zf),random.choice(FE) if random.random()<.74 else eteinte(),0,(0,0,r));box((.03,.05,.5),g(u*w,-d/2-.035,zf),CAD,0,(0,0,r));box((.34,.05,.03),g(u*w,-d/2-.035,zf+.05),CAD,0,(0,0,r))
                for q in(-1,1):box((.17,.04,.56),g(u*w+q*.30,-d/2-.03,zf),V,.008,(0,0,r))
    random.seed(11);PL=[]
    for rg,(y0,nb,x0,x1) in enumerate(((11.5,7,-8,9),(14.6,8,-10,11),(17.8,9,-12,13),(21.2,10,-14,15),(24.6,10,-16,17))):
        for i in range(nb):
            x=x0+(x1-x0)*(i+.5)/nb+random.uniform(-.35,.35);y=y0+random.uniform(-.6,.6)
            if rg==2 and abs(x-3.2)<1.5:continue
            maison(x,y,random.uniform(1.5,2.15),random.uniform(1.5,2.0),random.choice((1.15,1.9,2.2,2.5))*(.62 if rg==0 else 1),random.uniform(-.16,.16));PL.append((x,y))
    # clocher catalan : tour carrée, baies éclairées, campanile en fer
    X,Y=3.2,17.8;box((1.5,1.5,5.4),(X,Y,-.5),MU[1],.03);box((1.7,1.7,.14),(X,Y,2.2),CAD,.03);box((1.66,1.66,.12),(X,Y,.5),CAD,.02)
    for q in(-.34,.34):box((.34,.06,.95),(X+q,Y-.75,1.4),FE[1],.0);cyl(.17,.06,(X+q,Y-.75,1.87),FE[1],0,(pi/2,0,0))
    cyl(.36,.05,(X,Y-.77,-.1),mat('cadran','#FFF1CF',.5,em=2.2),0,(pi/2,0,0));box((.03,.03,.24),(X,Y-.81,.0),FER,0);box((.17,.03,.03),(X+.07,Y-.81,-.1),FER,0)
    for q in range(8):a_=q*pi/4;path_=[(.62,2.3),(.6,2.75),(.42,3.15),(.12,3.4)];[cyl(.022,math.hypot(b[0]-a[0],b[1]-a[1])+.02,(X+math.cos(a_)*(a[0]+b[0])/2,Y+math.sin(a_)*(a[0]+b[0])/2,(a[1]+b[1])/2),FER,0,(0,math.atan2(b[0]-a[0],b[1]-a[1]),a_),seg=8) for a,b in zip(path_,path_[1:])]
    cyl(.02,.9,(X,Y,3.75),FER,0,seg=8);ball(.13,(X,Y,2.75),LAITM)
    # cyprès, pins et réverbères
    CY=[mat('cy%d'%i,h,.95,var=.5,bs=6) for i,h in enumerate(('#23402F','#2C4C38'))]
    for i in range(34):
        x,y=random.uniform(-15,16),random.choice((13.1,16.2,19.5,23,26.5))+random.uniform(-.3,.3)
        if min(math.hypot(x-a,y-b) for a,b in PL+[(3.2,17.8)])<1.35:continue
        k=random.uniform(.8,1.25);o=ball(.5,(x,y,-3.2+1.35*k),random.choice(CY));o.scale=(.62*k,.62*k,2.7*k) if random.random()<.6 else (1.5*k,1.5*k,1.25*k)
    RE=mat('reverb','#FFCE85',.4,em=16)
    for x,y in((-5.4,12.9),(-1.3,13.1),(2.0,12.9),(5.6,13.2),(-3.4,16.2),(.6,16.2),(7.4,16.4)):cyl(.03,1.7,(x,y,-2.35),FER,0,seg=8);ball(.10,(x,y,-1.45),RE);light('POINT',(x,y-.15,-1.5),42,'#FFB45E',.12)
    light('SUN',(0,0,50),1.1,'#9DB6FF',to=(22,30,-24),angle=.03)
    light('AREA',(2.2,9,7.5),1900,'#8FB0FF',2.2,(-1.2,0,.6));light('AREA',(.5,-5.5,4.4),95,'#7E98DA',5,(0,1,1));light('SUN',(0,0,50),1.5,'#8FB0FF',to=(8,40,0),angle=.05)
    le=light('AREA',(TEL[0],TEL[1],TEL[2]+.06),1,'#BFD4FF',.4);le.rotation_euler=(pi,0,0)
    H=Heros(.115,20)
    P=[(3.2,*TEL),(5,-1.5,-.35,1.75),(6.6,-1.1,-.5,1.9),(8,-.2,-.6,1.55),(9.6,.45,.9,1.5),(11.2,.05,2.15,1.86),(12.6,.12,3.0,2.15),(14.2,.3,7,3.1),(15.2,*RC['bille'])]
    def f(t):
        e=ss(2.2,3.0,t)*(1-.75*ss(3.6,5,t));em(ECR,.3+2.4*e);le.data.energy=1+16*e
        a=ss(3.0,4.0,t);H.a(path(P,t)+Vector((0,0,.03*math.sin(t*2.6)*ss(4,5,t)*(1-ss(13,15,t)))),a);H.o.hide_render=t<3.02;H.o.scale=(a,)*3 if a>0 else (.001,)*3
        c_=path([(0,2.35,-3.9,2.7),(4,1.75,-3.55,2.45),(8,1.35,-3.1,2.15),(10.8,.9,-1.6,2.0),(13,.35,1.3,2.15),(15.2,*RC['cam'])],t);g=path([(0,-1.0,.7,1.15),(4,-1.2,.2,1.35),(8,-.25,.6,1.5),(10.8,.3,2.6,1.95),(13,.3,8,2.6),(15.2,.72,14.8,5.88)],t);g=g+Vector((0,0,(RC['vise'][2]-5.88)*ss(12.6,15.2,t)))
        cam(c_,g,mix(path([(0,27.),(9,29.),(16,26.)],t),RC['foc'],ss(14,15.2,t)),H.o.location if t>4 else TEL,2.4 if t<9 else 4);eclaire(H)
        GL.rotation_euler=(0,0,-4.61+.10*t+1.5*(ss(4,11,t)*(t-4)*.16 if t>4 else 0));bs_.inputs['Emission Strength'].default_value=.02+.75*ss(4.6,7,t)
        for i,m_ in enumerate(ET_):em(m_,.01+5.5*ss(11.5+.24*i,11.85+.24*i,t))
        # la fenêtre est ouverte : l'air fait vivre les rideaux, et le passage de la bille les soulève
        for sx,me,V0 in RI:
            co_=[]
            for v in V0:
                b_=clamp((3.3-v.z)/3.05);w_=b_**1.6;br_=.030*math.sin(1.5*t-2.2*b_+v.x*2.5+sx)+.014*math.sin(2.7*t-4*b_+v.x*5);u_=t-10.9-.28*b_;go=0 if u_<0 else math.sin(min(u_,2.6)*pi/1.3)*math.exp(-1.25*u_)*ss(0,.35,u_)
                co_+=[v.x+sx*w_*.10*go,v.y+min(.03,-w_*(br_+.045)+w_*.30*(-go)),v.z+.05*w_*abs(go)]
            me.vertices.foreach_set('co',co_);me.update()
    return f
# ===================== 2. LA FRANCE (18 s)
def scene_france():
    q=json.load(open(D+'france.json'));world('#16244C',.8);random.seed(5)
    MER=mat('mer','#0A1226',.16,bump=.10,bs=3.2);TER=[mat('t%d'%i,h,.36,coat=.3,bump=.03,bs=9) for i,h in enumerate(('#33487E','#3B5390','#2C3F70'))];o=box((900,900,.1),(0,0,-.09),MER,0)
    T=MER.node_tree;K=T.links.new;cdn=T.nodes.new('ShaderNodeCameraData');mr=T.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';K(cdn.outputs['View Distance'],mr.inputs[0]);mr.inputs[1].default_value=11;mr.inputs[2].default_value=30;BRU=T.nodes.new('ShaderNodeMath');BRU.operation='MULTIPLY';K(mr.outputs[0],BRU.inputs[0]);eb=T.nodes.new('ShaderNodeEmission');hz=[(a+b)/2 for a,b in zip(lin('#5B6FB4'),lin('#3E5199'))];eb.inputs[0].default_value=hz;eb.inputs[1].default_value=.55;mb=T.nodes.new('ShaderNodeMixShader');K(BRU.outputs[0],mb.inputs[0]);K(T.nodes['Principled BSDF'].outputs[0],mb.inputs[1]);K(eb.outputs[0],mb.inputs[2]);K(mb.outputs[0],T.nodes['Material Output'].inputs[0]);MER.cycles.emission_sampling='NONE'
    NU=[nuage((x,y,h*.43),w,h,g_,d,ombre='#26356F',clair='#A9B7EC') for x,y,z,w,h,g_,d in((-14,24,1.6,34,9,11,.95),(15,27,2.2,38,11,12,.95),(1,33,3.4,46,12,13,.9),(-6,17,.2,24,5,14,.9),(12,15,-.1,22,4.6,15,.9),(-9,14.5,.2,30,3.0,31,.95),(9,13.6,.15,30,2.8,32,.95),(0,19,.6,44,4.4,33,.95))]+[nuage((x,y,h*.40),w,h,g_,d,ombre='#24346E',clair='#7F92D8',flou=.8,ech=.8) for x,y,z,w,h,g_,d in((-7,10,1.7,34,4.4,41,1.),(8,11.5,1.9,38,4.8,42,1.),(0,13.5,2.1,48,5.2,43,1.),(-3,8.6,1.2,30,3.4,44,.8))]
    TV=[nuage((x,y,z),w,h,g_,d,rot=(pi/2-.35,0,0),ombre='#222F68',clair='#9FB0EA',flou=.5) for x,y,z,w,h,g_,d in((1.2,-5.4,4.1,8,2.6,21,.75),(2.6,-4.6,3.2,8,2.2,22,.8),(1.0,-5.9,2.5,7,1.7,23,.7))]
    DEP=[]
    for i,d in enumerate(q['dep']):
        for p in d['p']:
            cx=sum(a for a,b in p)/len(p);cy=sum(b for a,b in p)/len(p);o=prism([(a-cx,b-cy) for a,b in p],.32,TER[(i*7)%3],(cx,cy,-.02),.012);o.scale=(.992,.992,1);DEP.append((o,cx,cy))
    pe,pa=Vector(q['perp']),Vector(q['paris']);PM=[mat('p%d'%i,'#FFC36B',.5,em=0.01) for i in range(24)];pts=sorted(q['pts'],key=lambda p:(Vector(p)-pe).length);B=[]
    for i,p in enumerate(pts):B.append((ball(.026,(*p,.345),PM[i%24]),p,2.2+7.5*(Vector(p)-pe).length/8+random.uniform(-.5,.5)))
    LU=mat('lumP','#FFC36B',.5,em=26);PL=[]
    for i in range(34):
        a=i*2.4;r=.035*i**.62;PL.append(ball(.024,(pa.x+r*math.cos(a),pa.y+r*math.sin(a),.34),LU))
    lp=light('POINT',(pa.x,pa.y,.9),1,'#FFB65A',.2);lp.visible_glossy=False
    light('AREA',(-9,7,11),900,'#8FB0FF',9,(0,0,0)).visible_glossy=False;light('AREA',(8,-9,5),160,'#FFD9A0',5,(0,0,0))
    H=Heros(.07,14);SK=ciel();O_=[o.location.copy() for o in SK];KS=.07/.115;C1,G1,B1=(Vector(RC[k]) for k in('cam','vise','bille'))
    def pos(t):
        u=ss(3.5,15.2,t);w=Vector((-1.05,.25));p=pe.lerp(pa,u)+w*math.sin(pi*u)*1.0;return Vector((p.x,p.y,mix(.55,.62,u)+1.15*math.sin(pi*u)))
    cu=bpy.data.curves.new('tr','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');n=160;sp.points.add(n);TR=mat('trace','#FFC36B',.5,em=7)
    for i in range(n+1):sp.points[i].co=(*pos(3.5+11.7*i/n),1)
    cu.bevel_depth=.011;cu.materials.append(TR);tro=bpy.data.objects.new('tr',cu);S.collection.objects.link(tro);cu.bevel_factor_mapping_end=cu.bevel_factor_mapping_start='SPLINE'
    TL=[sum((pos(3.5+11.7*(k+1)/n)-pos(3.5+11.7*k/n)).length for k in range(i)) for i in range(n+1)]
    def f(t):
        p=pos(t);H.a(p,1);u=clamp((t-3.5)/11.7)*n;i=min(int(u),n-1);L=mix(TL[i],TL[i+1],u-i)/TL[-1];cu.bevel_factor_end=max(L,.0001);r_=ss(12.3,14.9,t);cu.bevel_factor_start=min(L*r_,.9995);tro.hide_render=L<.002 or r_>.997      # la traînée rejoint la bille avant qu'on s'en approche
        for o,x,y in DEP:d=(x-p.x)**2+(y-p.y)**2;o.location.z=-.02+.16*math.exp(-d/.55)*ss(1,3.4,t)
        for j,(o,pt,t0) in enumerate(B):
            a=ss(t0,t0+.5,t);d=(pt[0]-p.x)**2+(pt[1]-p.y)**2;s=max(a*(1+.6*math.sin(pi*clamp((t-t0)/.9))),.001);o.scale=(s,)*3;o.location.z=.33+.16*math.exp(-d/.55)*ss(1,3.4,t)
        for j,m in enumerate(PM):em(m,6+2*math.sin(t*1.7+j*1.9))
        k=ss(8,14,t);em(LU,4+26*k);lp.data.energy=4+55*k
        c_=path([(0,1.7,-8.6,2.0),(4,.8,-9.0,4.2),(9,-1.4,-8.4,9.6),(13.4,-.8,-3.6,5.6),(18,.05,.9,1.7)],t);g=vmix(vmix((pe.x,pe.y,.4),(0,-1.1,.2),ss(0,8,t)),(pa.x,pa.y,.35),ss(8.5,14.5,t))
        fo=path([(0,34.),(9,33.),(18,38.)],t);e=ss(0,3.1,t);dep=Vector((1.7,-8.6,2.0))
        if t<3.1:                      # la caméra redescend du ciel en suivant la bille
            b_=dep+(B1-C1)*KS;q_=b_.lerp(p,ss(0,2.9,t));q_.z+=.5*math.sin(pi*ss(0,2.9,t));H.a(q_,1);c_=dep.lerp(c_,ss(1.2,3.1,t));d1=(G1-C1).normalized();d2=(vmix(q_,g,ss(1.6,3.1,t))-c_).normalized();g=c_+d1.lerp(d2,ss(.15,2.3,t))*5;fo=mix(RC['foc'],fo,e)
        for o,q_ in zip(SK,O_):o.location=q_-C1+c_;o.hide_render=t>3.3
        if t>15.0:                     # on plonge dans la bille
            v=ss(15.0,17.1,t);w=c_-p;n_=w.normalized();c_=p+n_*(w.length*(1-v)**1.6+.098*(1-(1-v)**1.6));g=vmix(g,p,ss(15,16.2,t))
        cam(c_,g,fo,H.o.location,2.8 if t<15.0 else 0);eclaire(H);BRU.inputs[1].default_value=1-ss(2.2,4.2,t)
        for o in NU+TV:VOI[o.name].default_value=(1-ss(2.6,3.6,t)) if o in NU else ss(.12,.8,t)*(1-ss(1.5,2.5,t));o.hide_render=t>3.7
    return f
# ===================== 3. LA MACHINE À PISTON (34 s)
def engr(R,n,M,loc,h=.26):       # couronne dentée ajourée, bras et moyeu
    o_,i_=[],[]
    for i in range(n):
        for a,r in((-.27,R*.0+R-.13),(-.15,R),(.15,R),(.27,R-.13)):b=2*pi*(i+a)/n;o_.append((r*math.cos(b),r*math.sin(b)));i_.append(((R-.34)*math.cos(b),(R-.34)*math.sin(b)))
    m=bmesh.new();A_=[m.verts.new((x,y,0)) for x,y in o_];B_=[m.verts.new((x,y,0)) for x,y in i_];N_=len(A_);F_=[m.faces.new((A_[k],A_[(k+1)%N_],B_[(k+1)%N_],B_[k])) for k in range(N_)]
    q=bmesh.ops.extrude_face_region(m,geom=F_);bmesh.ops.translate(m,vec=(0,0,h),verts=[v for v in q['geom'] if isinstance(v,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(m,faces=m.faces);me=bpy.data.meshes.new('roue');m.to_mesh(me)
    e=bpy.data.objects.new('axe',None);S.collection.objects.link(e);e.location=loc;e.rotation_euler=(pi/2,0,0);o=bev(add(me,M),.022,2);o.parent=e
    nb=5 if R>1 else 4
    for k in range(nb):b=2*pi*k/nb;l=R-.3;box((l,.17 if R>1 else .13,h*.55),(l/2*math.cos(b),l/2*math.sin(b),h/2),M,.03,(0,0,b),o)
    cyl(.24 if R>1 else .17,h+.12,(0,0,h/2),M,.04,par=o);cyl(.11,h+.24,(0,0,h/2),NUIT,.03,par=o);return o
def scene_machine():
    world('#101A38',.22);random.seed(8)
    PIER=marbre('pierre','#E9E2D3','#8F8470',.2,.34,.62);BLEU=mat('panneau','#263A68',.42,bump=.02,bs=30,coat=.12);SOMB=mat('fond','#0F1730',.8);CREUX=mat('creux','#182544',.45);DORU=mat('dorure','#E2AE52',.26,.62);CUIR=mat('cuir','#3A2318',.7);LAG=mat('laitong','#D9A650',.24,1);LAGM=mat('laitong2','#B4803A',.28,1);MARC=marbre('marche','#EFE8DA','#978B76',.2,.5,.6);BB=mat('bille','#E6DDCB',.28,coat=.7)
    box((22,2.9,.6),(-5.05,-.05,-.3),PIER,.06);box((22,2.5,7),(-5.05,0,-4.1),BLEU,.05);box((1.86,2.5,.9),(7.0,.35,-7.0),BLEU,0)
    box((24,.5,16),(-5.05,1.75,3.4),BLEU,0);box((60,.5,40),(0,5,5),SOMB,0)
    # boiseries : cadre en relief et panneau bombé
    for i in range(8):
        x=-14+i*2.72
        for z,h in((2.05,3.3),(5.55,3.0),(9.2,3.6)):box((2.46,.12,h),(x,1.48,z),BLEU,.05);box((2.1,.14,h-.36),(x,1.42,z),CREUX,.04);box((1.86,.16,h-.6),(x,1.36,z),BLEU,.09)
    for i in range(8):
        x=-14+i*2.72;box((2.4,.1,1.9),(x,-1.28,-1.75),CREUX,.04);box((2.16,.16,1.66),(x,-1.27,-1.75),BLEU,.08)
    if os.environ.get('VERT'):      # en vertical on voit plus haut : le mur continue
        box((24,.5,16),(-5.05,1.765,19.1),BLEU,0);box((16,.4,14),(15.05,2.565,21.6),BLEU,0)
        for i in range(8):
            for z in(13.0,16.8,20.6):x=-14+i*2.72;box((2.46,.12,3.5),(x,1.48,z),BLEU,.05);box((2.1,.14,3.14),(x,1.42,z),CREUX,.04);box((1.86,.16,2.9),(x,1.36,z),BLEU,.09)
        for x in(8.6,10.35,12.1,13.85,15.6):
            for z in(14.6,20.0):box((1.4,.12,5.0),(x,2.33,z),BLEU,.05);box((1.14,.14,4.7),(x,2.28,z),CREUX,.04);box((.94,.16,4.46),(x,2.22,z),BLEU,.08)
    # estrade : un grand bloc de pierre, porte lumineuse en arc
    X0=7.05;box((16,4,12),(X0+8,.65,0),PIER,.08);box((16.1,4.06,.07),(X0+8.03,.62,5.985),LAITM,.02)
    # façade classique : soubassement, pilastres, panneaux moulurés, frise et corniche
    yf=-1.35;fa=lambda x0,x1,z0,z1,d,b=.03,M=PIER:box((x1-x0,d+.2,z1-z0),((x0+x1)/2,yf-d/2+.1,(z0+z1)/2),M,b)
    for z0,z1,d in((5.70,5.95,.34),(5.52,5.70,.22),(5.40,5.52,.12),(4.02,4.16,.16),(3.90,4.02,.08),(-1.1,-.75,.26),(-1.3,-1.1,.18),(-6,-1.3,.12)):fa(X0+.02,X0+16,z0,z1,d)
    for i in range(5):
        x=X0+.18+i*3.5
        fa(x,x+.86,-.75,3.9,.12);fa(x-.07,x+.93,3.62,3.9,.2);fa(x-.07,x+.93,-.75,-.5,.2)
        for q in range(4):fa(x+.14+q*.165,x+.22+q*.165,-.35,3.45,.155,.03)
        a,b=x+1.24,x+3.12
        for e_,d in((0,.09),(.2,.05)):
            z0,z1=-.35+e_,3.45-e_;w=.09;fa(a+e_,b-e_,z0,z0+w,d,.025);fa(a+e_,b-e_,z1-w,z1,d,.025);fa(a+e_+.004,a+e_+w-.004,z0+.02,z1-.02,d-.012,.02);fa(b-e_-w+.004,b-e_-.004,z0+.02,z1-.02,d-.012,.02)
    # le mur continue derrière la porte
    box((16,.4,9),(X0+8,2.55,10.4),BLEU,0)
    for x in(8.6,10.35,16.65,18.4):box((1.4,.12,5.2),(x,2.33,9.0),BLEU,.05);box((1.14,.14,4.9),(x,2.28,9.0),CREUX,.04);box((.94,.16,4.66),(x,2.22,9.0),BLEU,.08)
    PORTE=mat('porte','#FFD08C',.5,em=2.3);PORTE.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1);PORTE.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0;xp=13.5
    T=PORTE.node_tree;tc=T.nodes.new('ShaderNodeTexCoord');im_=T.nodes.new('ShaderNodeTexImage');im_.image=bpy.data.images.load(D+('portailv.exr' if os.environ.get('VLONG') else 'portail.exr'));im_.image.colorspace_settings.name='Linear Rec.709';im_.extension='EXTEND';im_.interpolation='Cubic';eP=T.nodes.new('ShaderNodeEmission');mP=T.nodes.new('ShaderNodeMixShader');T.links.new(tc.outputs['Window'],im_.inputs[0]);T.links.new(im_.outputs[0],eP.inputs[0]);oP=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL');T.links.new(T.nodes['Principled BSDF'].outputs[0],mP.inputs[1]);T.links.new(eP.outputs[0],mP.inputs[2]);T.links.new(mP.outputs[0],oP.inputs[0]);mP.inputs[0].default_value=0
    pr=[(1.35*math.cos(a),1.9+1.35*math.sin(a)) for a in[pi*i/30 for i in range(31)]]+[(-1.35,0),(1.35,0)];prism(pr,.05,PORTE,(xp,2.0,6.03),0,(pi/2,0,0))
    for r,h in((1.62,.35),):
        for i in range(17):a=pi*i/16;box((.34,h,.36),(xp+r*math.cos(a),1.95,6.03+1.9+r*math.sin(a)),IVO,.03,(0,-a,0))
        for s in(-1,1):box((.4,.4,1.95),(xp+s*r,1.95,7.0),IVO,.03)
    lpo=light('AREA',(xp-.2,1.6,7.6),260,'#FFCB7D',1.8,(9,-1,6))
    to=text('LA POLITIQUE',1.12,(11.75,yf-.03,4.80),DORU,ext=.03,font='serif-r');to.data.space_character=1.12
    # piston : corps, tige, plateau, cadran, enseigne
    XP=6.05;cyl(1.02,3.4,(XP,-.45,-2.3),LAIT,.08);
    for z in(-.75,-2.2,-3.8):cyl(1.12,.22,(XP,-.45,z),LAITM,.05)
    tige=cyl(.26,8,(XP,-.45,-4.2),ACIER,.03);plat=cyl(.93,.22,(XP,-.45,-.11),LAIT,.07);pl2=cyl(.6,.3,(XP,-.45,-.3),LAITM,.05)
    box((3.9,.14,1.12),(1.55,1.26,7.0),LAGM,.06);box((3.62,.05,.86),(1.55,1.18,7.0),NUIT,.03);to=text('PISTON',.74,(1.55,1.15,6.98),DORU,ext=.02);to.data.space_character=1.1
    # voyant
    VO=mat('voyant','#FF3B22',.3,em=1);cyl(.055,1.9,(4.75,.95,.95),LAIT,.01);ball(.24,(4.75,.95,2.0),VO);cyl(.27,.1,(4.75,.95,1.78),LAITM,.02);lv=light('POINT',(4.75,.6,2.0),10,'#FF3B22',.24)
    # engrenages et tuyaux
    TH0=[-.42,.62];G1=Vector((-4.3,1.12,4.7));mm=.075;D_=lambda a,b:mm*(a+b)-.075;v_=lambda th,d:Vector((d*math.cos(th),0,d*math.sin(th)));G2=G1+v_(TH0[0],D_(22,13));G3=G2+v_(TH0[1],D_(13,10))
    G=[(engr(mm*22,22,LAG,G1),22),(engr(mm*13,13,LAGM,G2),13),(engr(mm*10,10,LAG,G3),10)]
    def tourne(a):
        f=[a];n=[22,13,10]
        for k in(0,1):f.append(TH0[k]+pi-(n[k]/n[k+1])*(f[k]-TH0[k])-pi/n[k+1])
        for (o,_),q in zip(G,f):o.rotation_euler=(0,0,q)
        for p_ in PO:p_.rotation_euler=(0,0,f[2])
    # la courroie relie la dernière roue au piston
    PO=[];zc=G3.z;x1,x2=G3.x,5.75
    for x in(x1,x2):e=bpy.data.objects.new('axe',None);S.collection.objects.link(e);e.location=(x,1.2,zc);e.rotation_euler=(pi/2,0,0);o=cyl(.36,.2,(0,0,-.02),LAGM,.03,par=e);PO.append(o);cyl(.09,.5,(0,0,0),NUIT,.02,par=o)
    for k in range(4):b=pi/2*k;cyl(.05,.24,(.2*math.cos(b),.2*math.sin(b),0),NUIT,.01,par=PO[1])
    for z in(-.375,.375):box((x2-x1,.11,.035),((x1+x2)/2,1.2,zc+z),CUIR,.01)
    for x,s_ in((x1,-1),(x2,1)):
        q=[(math.sin(a)*rr*s_,math.cos(a)*rr) for rr,rg in((.392,range(0,25)),(.358,range(24,-1,-1))) for a in[pi*k/24 for k in rg]];prism(q,.11,CUIR,(x,1.255,zc),0,(pi/2,0,0))
    # rails
    for y in(-.95,.05):cyl(.05,19,(-4.5,y,.09),LAIT,0,(0,pi/2,0))
    # goulotte de rejet devant le plateau
    # marches cachées dans le mur
    MM=[MARC.copy() for i in range(6)];MA=[box((1.02,2.5,.3),(1.0-.02+i*1.02-1.0,2.9,.85+i*.99),MM[i],.05) for i in range(6)]
    T0,PAS=24.7,.6;MIS=[T0+PAS*(k+2) for k in range(6)]        # une mission par marche : elle s'allume quand la bille s'y pose
    DEP=[27.0]+[28.5+.7*i for i in range(8)];TOR=27.75           # les autres suivent, et une bille dorée prend l'escalier comme tout le monde
    R=.42;YL=-.45;OR_=[ball(R,(0,0,0),ORB) for i in range(4)];BL_=[ball(R,(0,0,0),BB) for i in range(9)];H=Heros(R,45)
    cle=light('AREA',(-4,-9,9),1500,'#FFE3B8',3.5,(3,0,2));rim=light('AREA',(9,-6,12),500,'#8FB0FF',4,(5,0,3));fil=light('AREA',(-13,-7,3),260,'#7F9CFF',5,(0,0,1))
    fin=light('AREA',(2.5,-5,10),0,'#FFD9A0',5,(4,0,3))
    for l in(cle,rim,fil,fin,lpo):l.visible_glossy=False
    # calendrier : arrivées sur le plateau. or -> monte. blanc -> rouge, rejeté.
    CY=[(3.0,'o',0),(7.2,'o',1),(11.2,'h',0),(16.2,'o',2)]
    JAM=19.4;UP=6.05
    def piston(t):
        z=0
        for t0,k,_ in CY:
            if k=='o' and t0+.5<=t:
                u=t-t0-.5
                if u<.32:z=UP*(1-(1-u/.32)**3)
                elif u<1.35:z=UP
                elif k=='o' and t0==16.2:z=mix(UP,2*R+.24,clamp((u-1.35)/1.35)**2)
                elif u<2.3:z=UP*(1-ss(1.35,2.3,u))
                else:z=0
        if t>JAM-.15:
            v=t-JAM;z=2*R+.24+(.10*math.sin(v*26)*math.exp(-v*1.6) if v>0 else 0)
        return z
    def orpos(t,t0):
        xa=XP;d=t-t0
        if d<0:x=xa-ss_in(-d);return Vector((x,YL,R)),x
        if d<.5:return Vector((xa,YL,R)),xa
        if d<.95:return Vector((xa,YL,R+piston(t)+(.0))),xa
        v=d-.95;x=xa+3.0*v*min(1,v/.5)*.9;return Vector((x,mix(YL,.55,ss(0,1.8,v)),6.03+R+.35*abs(math.sin(clamp(v/.45)*pi))*(1 if v<.45 else 0))),x
    ss_in=lambda d:2.9*d*min(1,(d+.25)/.9)
    YF=.76
    HK=[(0,-8.6,YF,R),(5,-5.2,YF,R),(8.4,-.8,YF,R),(9.4,2.4,YF,R),(10.4,4.7,YL+.15,R),(11.2,XP,YL,R),(12.1,XP,YL,R),(12.7,XP-.9,YL+.1,R),(13.4,3.2,YF-.05,R),(14.3,1.2,YF,R),(15.4,.9,YF,R),(16.5,1.1,YF,R),(17.2,2.6,YF-.15,R),(18.0,4.9,YL+.05,R),(18.55,XP-.36,YL-.52,R),(23.0,XP-.36,YL-.52,R)]
    def marche(k):return Vector((-.02+k*1.02,-.45,1.0+k*.99+R))
    def monte(t,t0,x0,pas=.45,y0=None): # saute de marche en marche puis file vers la porte
        d=(t-t0)/pas;y0=y0 if y0 is not None else YL if x0>-1.3 else YF
        if d<0:return Vector((x0,y0,R))
        if d>7:d=7+(t-t0-7*pas)/.38
        P=[Vector((x0,y0,R)),Vector((-1.15,YL,R))]+[marche(k) for k in range(6)]+[Vector((7.6,-.3,6.03+R)),Vector((9.4,.1,6.03+R)),Vector((11.2,.5,6.03+R)),Vector((13.2,1.0,6.03+R)),Vector((13.5,2.4,6.03+R))]
        i=int(d)
        if i>=len(P)-1:return P[-1]
        u=d-i;u=ss(0,.72,u) if pas>.5 and 1<=i<=6 else u;p=P[i].lerp(P[i+1],u);p.z+= (.62*4*u*(1-u) if 1<=i<=7 else 0);return p
    def f(t):
        z=piston(t);plat.location.z=z-.11;pl2.location.z=z-.33;tige.location.z=z-4.3
        for t0,k,i in CY:
            if k=='o':p,x=orpos(t,t0);OR_[i].location=p;OR_[i].rotation_euler=(0,x/R,0);OR_[i].hide_render=x>xp or x<-16
        p=Vector((-2.3-9.5*(1-ss(TOR-3.4,TOR,t)),YL,R)) if t<TOR else monte(t,TOR,-2.3,.45,YL);OR_[3].location=p;OR_[3].rotation_euler=(0,p.x/R,0);OR_[3].hide_render=t<TOR-3.4 or p.y>2.2
        # billes blanches : file d'attente qui avance d'un cran
        for i,b in enumerate(BL_):
            x0=-1.75-i*1.02
            if t<DEP[i]:p=Vector((min(-1.75,x0-8.6*(1-ss(4.4+i*.06,10+i*.06,t))+1.02*sum(ss(q,q+.65,t) for q in DEP[:i])),YF,R))
            else:p=monte(t,DEP[i],-1.75)
            b.location=p;b.rotation_euler=(0,p.x/R,0);b.hide_render=p.y>2.2
        jam=ss(JAM-.1,JAM+1.2,t);p=path(HK,t)
        if t>23.0:p=vmix(p,(-1.15,YL,R),ss(22.6,24.2,t)) if t<T0 else monte(t,T0,-1.15,PAS)
        mi=sum(ss(q-.04,q+.22,t) for q in MIS);fl=sum(math.exp(-(t-q)*5) for q in MIS if t>=q)
        H.a(p,(1-.42*ss(JAM+.8,JAM+2.6,t))+1.5*math.exp(-abs(t-JAM)*1.3)*(t>JAM-.2)+.17*mi+.35*fl);
        for q,M_ in zip(MIS,MM):em(M_,(.85*ss(q-.04,q+.1,t)+1.1*math.exp(-(t-q)*4.5)*(t>=q)) if t>q-.04 else 0,(1,.40,.07,1))
        H.o.hide_render=p.y>2.2
        s=1-.12*math.exp(-abs(t-JAM)*5)-.10*sum(math.exp(-(t-q)*11) for q in MIS if t>=q);H.o.scale=(2-s,2-s,s)
        # voyant : vert pour l'or, rouge pour les autres
        vert=max([ss(t0-.35,t0-.1,t)*(1-ss(t0+1.4,t0+1.8,t)) for t0,k,_ in CY if k=='o']+[0]);rouge=ss(10.9,11.2,t)*(1-ss(13,13.4,t));bl=(.5+.5*math.sin(t*22))*ss(JAM,JAM+.2,t)*(1-ss(JAM+1.8,JAM+2.4,t));fi=ss(25,26,t);r=rouge+bl
        col=(1,.05,.02,1) if r>max(vert,fi) else (1,.6,.18,1) if fi>vert else (.30,.85,.38,1) if vert>.02 else (1,.6,.3,1);k=max(vert,r,fi*.8);em(VO,.05+1.9*k,col);lv.data.energy=34*k;lv.data.color=col[:3]
        a=t*.9 if t<JAM else JAM*.9+.45*(1-math.exp(-(t-JAM)*2.2))+.05*math.sin((t-JAM)*24)*math.exp(-(t-JAM)*2)
        tourne(-a*.75)
        nu=ss(JAM+.1,JAM+1.6,t)*(1-ss(26.6,30,t));cle.data.energy=1500*(1-.82*nu);rim.data.energy=500*(1-.4*nu);fil.data.energy=260*(1-.5*nu);fin.data.energy=1300*ss(26.5,30,t);lpo.data.energy=260+500*ss(26,30,t)
        for i,o in enumerate(MA):o.location.y=mix(2.9,.15,ss(23.3+i*.16,24.2+i*.16,t))
        c_=path([(0,-3.2,-17.5,4.6),(3.5,2.6,-18.5,4.4),(8,3.8,-18.5,4.6),(11.2,3.6,-10.5,2.7),(14.5,1.8,-11,2.6),(16.8,3.2,-17.5,4.2),(18.6,4.6,-9.0,2.0),(21.5,5.2,-6.4,1.3),(23.2,3.6,-10.5,2.0),(24.9,.9,-12.6,2.7),(27.4,3.3,-16.8,5.0),(30,5.0,-19,6.0),(34,11.2,-9.5,8.0)],t);v_=ss(29.6,33.15,t)
        g=path([(0,-2.5,0,1.8),(3.5,4.4,0,3.4),(8,5.0,0,3.6),(11.2,5.0,0,1.3),(14.5,3.2,0,1.2),(16.8,4.8,0,3.0),(18.6,5.6,0,1.1),(21.5,5.7,-.4,.8),(23.2,3.8,0,1.4),(24.9,1.1,0,2.0),(27.4,3.4,0,3.9),(30,5.4,0,4.4),(34,13.3,2,7.5)],t)
        c_=vmix(c_,(xp,.42,7.72),v_);g=vmix(g,(xp,4,7.72),ss(29.6,32.2,t));mP.inputs[0].default_value=ss(31.3,32.75,t);em(PORTE,2.3*(1-.6*ss(31.3,32.6,t)));IP=PORTE.node_tree.nodes['Principled BSDF'].inputs;kP=1-ss(29.6,31,t);0
        if t<2.2:
            h_=H.o.location;n_=(c_-h_).normalized();L_=(c_-h_).length;v=ss(0,2.1,t);c_=h_+n_*(R*1.4+(L_-R*1.4)*v**1.3);g=vmix(h_,g,ss(.7,2.1,t));H.o.scale=(1,1,1)
        cam(c_,g,32,H.o.location if 9.5<t<24 else g,0 if t<2.2 or t>31 else 5 if not 17.5<t<24 else 3.2)
    return f
# ===================== 4. L'HÉMICYCLE (44 s) puis LE LOGO
RN=[(5,9.5),(9,16.5),(13,23.5)];K=.3
def scene_hemi():
    wb=world('#1A2A5C',.35);random.seed(3)
    SOLH=marbre('solh','#141B2E','#55607F',.10,.5,.55,.6);GRAD=mat('grad','#2A3657',.55,bump=.05,bs=14);VEL=mat('velours','#A33A2A',.85,sheen=.8,bump=.08,bs=60);VELN=mat('veloursn','#27406F',.85,sheen=.8,bump=.08,bs=60);COL=marbre('colonne','#E8DFCC','#8C7F6A',.2,.5,.6);MURH=mat('murh','#5A2B22',.6,var=.12,bs=2);BOI=mat('boiserie','#4E2C19',.42,var=.45,bs=3,coat=.12)
    cyl(60 if os.environ.get('VERT') else 16,.2,(0,0,-.1),SOLH,0,seg=128)
    TH=(0,.55,1.1)
    def sec(r0,r1,h,M,z=0,e=1.0,b=.03):
        n=72;p=[(r1,-e)]+[(r1*math.cos(pi*i/n),r1*math.sin(pi*i/n)) for i in range(n+1)]+[(-r1,-e),(-r0,-e)]+[(r0*math.cos(pi-pi*i/n),r0*math.sin(pi-pi*i/n)) for i in range(n+1)]+[(r0,-e)];return prism(p,h,M,(0,0,z),b)
    RB=(9.5*K-1.05,16.5*K-1.05,23.5*K-1.05,23.5*K+1.35)
    for r in range(3):
        sec(RB[r],RB[3],.55 if r else .12,GRAD,TH[r-1] +.12 if r>1 else (.12 if r==1 else 0));sec(RB[r]-.02,RB[r]+.07,.05,LAIT,(0,.55,1.1)[r]+.10,1.01,.01)
    TZ=(.12,.67,1.22)
    # pupitres courbes derrière chaque rang
    for r in(1,2):sec(RB[r]+.02,RB[r]+.13,.42,BOI,TZ[r],1.0,.02)
    sec(RB[3]-.13,RB[3],1.1,BOI,TZ[2],1.0,.02)
    # fauteuil
    def fauteuil():
        ob=[box((1.24,1.0,.42),(0,.02,.26),VEL,.13),box((1.02,.86,.2),(0,-.04,.5),VEL,.09)]
        for s in(-1,1):ob.append(box((.22,.98,.62),(s*.6,0,.36),VEL,.1))
        p=[(.71*math.cos(a),.75+.62*math.sin(a)) for a in[pi*i/28 for i in range(29)]]+[(-.71,.1),(.71,.1)];ob.append(prism(p,.24,VEL,(0,.62,0),.09,(pi/2,0,0)));ob.append(prism([(1.06*x,1.0*(y-.1)*1.05+.1) for x,y in p],.05,LAIT,(0,.67,0),.02,(pi/2,0,0)))
        for s in(-1,1):ob.append(cyl(.115,.05,(s*.6,-.5,.62),LAIT,.015,(pi/2,0,0)))
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();m=bmesh.new();mi=[]
        for o in ob:
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);n0=len(m.faces);m.from_mesh(me);m.faces.ensure_lookup_table()
            for q in m.faces[n0:]:q.material_index=int(o.data.materials[0]==LAIT)
            bpy.data.objects.remove(o)
        me=bpy.data.meshes.new('fauteuil');m.to_mesh(me);me.materials.append(VEL);me.materials.append(LAIT);return me
    FM=fauteuil();R=.5;SI=[];MB=[]
    for r,(n,q) in enumerate(RN):
        for k in range(n):
            a=pi-pi*k/(n-1);x,y=q*K*math.cos(a),q*K*math.sin(a);add(FM,None,(x,y,TZ[r]),(0,0,a-pi/2))
            lit=(r==2 and k==3) or (r==0 and k==2) or (r==1 and k==6);SI.append((r,k,Vector((x-.03*math.cos(a),y-.03*math.sin(a),TZ[r]+.6+R)),lit,a))
    HS=next(i for i,s in enumerate(SI) if s[0]==1 and s[1]==6)
    BI=[]
    for i,s in enumerate(SI):
        M=mat('bi%d'%i,'#E9E0CE',.45,em=.02,coat=.2);MB.append(M);M.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.30;M.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.55;BI.append(ball(R,s[2],M))
    # mur courbe, colonnes, corniche, coupole ouverte
    DEC=bpy.data.objects.new('dec',None);S.collection.objects.link(DEC);n0=len(S.collection.objects)
    Rm=11.2
    def arc(r0,r1,h,M,z,b=.03):
        n=72;p=[(r1*math.cos(-.35+(pi+.7)*i/n),r1*math.sin(-.35+(pi+.7)*i/n)) for i in range(n+1)]+[(r0*math.cos(-.35+(pi+.7)*(1-i/n)),r0*math.sin(-.35+(pi+.7)*(1-i/n))) for i in range(n+1)];return prism(p,h,M,(0,0,z),b)
    L=[arc(Rm,Rm+.4,9,MURH,0,0),arc(Rm-.25,Rm+.1,1.4,BOI,0),arc(Rm-.9,Rm+.3,.35,COL,6.6),arc(Rm-1.05,Rm+.3,.18,LAIT,6.95),arc(Rm-.8,Rm+.3,.5,COL,7.15)]
    for i in range(13):
        a=-.2+(pi+.4)*i/12
        if i==6:pass
        x,y=(Rm-.55)*math.cos(a),(Rm-.55)*math.sin(a);L+=[cyl(.34,5.0,(x,y,3.9),COL,0,r2=.29),cyl(.48,.3,(x,y,6.45),LAITM,.05),cyl(.46,.25,(x,y,1.5),COL,.05)]
    NI=mat('niche','#FFC36B',.5,em=.3);T_=NI.node_tree;K_=T_.links.new;tc_=T_.nodes.new('ShaderNodeTexCoord');sz=T_.nodes.new('ShaderNodeSeparateXYZ');K_(tc_.outputs['Generated'],sz.inputs[0]);rn=T_.nodes.new('ShaderNodeMapRange');K_(sz.outputs[1],rn.inputs[0]);rn.inputs[3].default_value=1.5;rn.inputs[4].default_value=.42;nn=T_.nodes.new('ShaderNodeTexNoise');nn.inputs['Scale'].default_value=1.6;K_(tc_.outputs['Generated'],nn.inputs['Vector']);mu=T_.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';ad=T_.nodes.new('ShaderNodeMath');ad.operation='ADD';ad.inputs[1].default_value=.45;K_(nn.outputs[0],ad.inputs[0]);K_(rn.outputs[0],mu.inputs[0]);K_(ad.outputs[0],mu.inputs[1]);em_=T_.nodes.new('ShaderNodeEmission');NIE=em_.inputs[0];NIS=T_.nodes.new('ShaderNodeMath');NIS.operation='MULTIPLY';K_(mu.outputs[0],NIS.inputs[0]);K_(NIS.outputs[0],em_.inputs[1]);K_(em_.outputs[0],T_.nodes['Material Output'].inputs[0])
    CRO=mat('croisee','#D9CCB2',.4);PAN=mat('lambris','#6B3428',.5,coat=.2)
    for i in range(12):       # hautes fenêtres : embrasure de marbre, croisillons, appui
        a=-.2+(pi+.4)*(i+.5)/12;u=Vector((math.cos(a),math.sin(a),0));tg=Vector((-u.y,u.x,0));rz=(0,0,a-pi/2)
        P_=lambda d,x,z:tuple(u*(Rm-d)+tg*x+Vector((0,0,z)))
        L.append(prism([(.6*math.cos(b),2.5+.6*math.sin(b)) for b in[pi*q/20 for q in range(21)]]+[(-.6,0),(.6,0)],.03,NI,P_(.02,0,2.6),0,(pi/2,0,a-pi/2)))
        ext=[(.78*math.cos(pi*q/20),2.5+.78*math.sin(pi*q/20)) for q in range(21)]+[(-.78,-.05)];int_=[(.6*math.cos(pi*q/20),2.5+.6*math.sin(pi*q/20)) for q in range(20,-1,-1)]
        L.append(prism(ext[:-1]+[(-.78,-.05),(-.6,-.05)]+int_+[(.6,-.05),(.78,-.05)],.22,COL,P_(.0,0,2.6),.02,(pi/2,0,a-pi/2)))
        L.append(box((1.72,.34,.13),P_(.16,0,2.53),COL,.03,rz))
        L.append(box((.075,.06,3.06),P_(.09,0,4.12),CRO,.01,rz))
        for z in(3.75,5.0):L.append(box((1.2,.06,.065),P_(.09,0,z),CRO,.01,rz))
        L.append(box((1.5,.08,.62),P_(.05,0,2.02),PAN,.03,rz))
    for o in L:o.parent=DEC
    spot=light('SPOT',(SI[HS][2].x*.5,-1.5,11),0,'#FFE0AC',.25,SI[HS][2],spot_size=.21,spot_blend=.5)
    lune=light('AREA',(-7,-9,10),160,'#7F9CFF',6,(0,3,1));porte=light('AREA',(9,-8,3.5),60,'#FFC36B',2,(0,2,1))
    gen=light('AREA',(0,1.5,13),0,'#FFE6BE',9,(0,3,0));gen.visible_glossy=False;cov=[light('POINT',((Rm-1.6)*math.cos(a),(Rm-1.6)*math.sin(a),5.6),0,'#FFB45E',.5) for a in[pi*(i+.5)/7 for i in range(7)]]
    for l in cov+[lune,porte]:l.visible_glossy=False
    H=Heros(R*.62,38);PC=['#E4572E','#2E86AB','#F2B632','#3A9D6E','#E27BB1','#6C4AB6','#F28C28'];sp=SI[HS][2]
    SIT=19.0
    K0=[(5.5,3.6,-11,.33),(8,1.2,-6.4,.33),(10.4,-.5,-2.6,.33),(12.4,.2,-.5,.33),(14.0,1.3,.45,.33),(14.8,1.75,.75,.33)]
    def hop(a,b,u,h):p=vmix(a,b,u);p.z+=h*4*u*(1-u);return p
    AI=[Vector((1.75,.75,.33)),Vector((2.66,1.12,TZ[0]+.31)),Vector((3.2,2.35,TZ[1]+.42+.31)),sp-Vector((0,0,R*.38))]
    IVl=lin('#EFE7D6');GOl=lin('#E3AE4C')
    def f(t):
        if t<15.2:p=path(K0,t)
        elif t<16.0:p=hop(AI[0],AI[1],(t-15.2)/.8,.7)
        elif t<16.9:p=AI[1]
        elif t<17.7:p=hop(AI[1],AI[2],(t-16.9)/.8,.7)
        elif t<18.2:p=AI[2]
        else:p=hop(AI[2],AI[3],clamp((t-18.2)/.8),.9)
        g=ss(SIT,SIT+1.2,t);H.o.scale=(mix(1,1/.62,g),)*3;p=Vector(p);p.z+=R*.38*g*(t>18.2);fin_=ss(29,33,t)
        H.a(p,mix(1,1.5,g)*(1-.75*fin_));H.l.data.energy=38*mix(1,2.0,g)*(1-.9*fin_)
        if os.environ.get('ECLAT'):H.l.data.shadow_soft_size=H.r*1.02*H.o.scale[0]   # la lumière grandit avec la bille (voir eclat.py)
        gros=ss(27.5,32,t);H.o.scale=(H.o.scale[0]*(1+.4*gros),)*3
        for i,(r,k,q,lit,a) in enumerate(SI):
            d=(q-sp).length;al=ss(SIT+.5+d*.33,SIT+1.3+d*.33,t);I=MB[i].node_tree.nodes['Principled BSDF'].inputs
            wi=ss(33.2+.16*(k+3*r)*.6,33.9+.16*(k+3*r)*.6,t)*(1-ss(38.0+.03*k,39.0+.03*k,t));base=GOl if lit else IVl;pc=lin(PC[(k*3+r)%7])
            if not lit:base=IVl
            else:base=tuple(mix(u,v,ss(39,40.5,t)) for u,v in zip(IVl,GOl))
            c_=tuple(mix(u,v,wi) for u,v in zip(base,pc));I['Base Color'].default_value=c_;I['Emission Color'].default_value=tuple(u*v for u,v in zip(c_,(1,.93,.8,1)));I['Emission Strength'].default_value=.015+al*mix(.26,.72,fin_)
            if i==HS:BI[i].hide_render=t<34.06;H.o.hide_render=t>=34.06
            if BI[i]:BI[i].scale=(1+.4*gros,)*3;BI[i].location.z=q.z+.16*math.sin(pi*clamp((t-(SIT+.5+d*.33))/.7))
        spot.data.energy=2700*ss(1,4,t)*(1-g*.6)*(1-fin_);al=ss(SIT+1,SIT+6,t)
        gen.data.energy=(230*ss(0,2,t)+1300*al)*(1-.80*fin_);lune.data.energy=520*(1-.8*fin_);porte.data.energy=60*(1-fin_)
        for l in cov:l.data.energy=(34+146*al)*(1-fin_)
        NIS.inputs[1].default_value=.34+1.15*al*(1-fin_);NIE.default_value=tuple(mix(u,v,al) for u,v in zip(lin('#6C86CC'),lin('#FFCF8A')));wb.inputs[1].default_value=mix(.35,.05,fin_);ENV[-1].inputs[1].default_value=1-ss(26,29,t)
        DEC.location.z=-14*ss(27.8,31.2,t)
        c_=path([(0,-3.5,-11.5,5.4),(5,-.4,-8.4,3.6),(9.5,.6,-9.4,1.5),(13.5,-1.5,-4.6,1.9),(17,-.6,-1.9,3.0),(20,.2,-2.6,3.6),(25,-.6,-9.5,5.4),(29,-.2,-3.0,15),(32,0,1.9,25),(44,0,1.9,25)],t)
        u=ss(26,31.6,t);g_=path([(0,0,3.0,1.9),(5,2.6,3.4,1.6),(9.5,.6,1.5,1.4),(13.5,1.8,1.9,1.1),(17,3.1,2.9,1.6),(20,2.9,3.4,1.7),(25,0,4.2,2.0),(29,0,3.0,.8),(32,0,1.91,0),(44,0,1.91,0)],t)
        le=path([(0,26.),(5,34.),(9,28.),(17,34.),(25,25.),(32,36.),(44,36.)],t);foc=p if 6<t<24 else (sp if t<=6 else g_);cam(c_,g_,le,foc,3.0 if t<24 else 0)
        if t>=31.95:CAM.rotation_euler=(0,0,0)
    return f

# ===================== 5. LA PLACE D'APRÈS (8 s)
def scene_place():
    f0=scene_hemi();FA=bpy.data.meshes['fauteuil']
    for o in list(S.collection.objects):
        if o!=CAM:bpy.data.objects.remove(o)
    world('#0B1020',.10);SO=marbre('sol5','#1D2742','#5A6688',.14,.45,.5,.5);cyl(40,.2,(0,0,-.1),SO,0,seg=128);add(FA,None,(0,0,0),(0,0,-.30))
    sp=light('SPOT',(-1.6,-2.2,8.5),0,'#FFD9A0',.35,(0,.1,.4),spot_size=.44,spot_blend=.65);rim=light('AREA',(4,5,4.5),0,'#8FB0FF',3,(0,0,.8));rim.visible_glossy=False;H=Heros(.24,26)
    def f(t):
        k=ss(.5,.85,t);sp.data.energy=6500*k*(1+.25*math.exp(-max(0,t-.7)*3));rim.data.energy=130*k
        p=path([(3.3,-7.2,-2.6,.24),(5.0,-3.0,-1.75,.24),(6.1,-1.75,-1.35,.24),(8,-1.62,-1.3,.24)],t);H.a(p,1);H.o.hide_render=t<3.3;H.l.hide_render=t<3.3
        cam(path([(0,.5,-9.2,2.0),(8,.25,-7.9,1.75)],t),(-.35,0,.62),44,(0,-.3,.7),3.2)
    return f

# ===================== LA VERSION COURTE (20 s, verticale) : mêmes décors, caméras propres
# plan : (scène, images, temps source début -> fin, positions de caméra, visées, focale, ouverture)
CP=dict(
 c1=('machine',36,[(0,3.12),(1.5,4.7)],[(0,4.5,-12.4,2.2),(.35,4.5,-12.4,2.3),(1.5,7.8,-15.0,5.4)],[(0,4.35,0,3.0),(.35,4.4,0,3.3),(1.05,6.4,0,5.6),(1.5,7.9,0,6.1)],30,0),
 c2=('machine',58,[(0,10.15),(2.42,12.6)],[(0,5.3,-8.2,1.9),(2.42,5.5,-7.0,1.7)],[(0,5.0,0,1.35),(2.42,5.5,0,1.25)],30,3.2),
 c3=('machine',41,[(0,18.35),(.8,19.36),(1.71,20.5)],[(0,5.2,-6.8,1.5),(1.71,5.5,-5.6,1.25)],[(0,5.6,0,1.35),(1.71,5.75,0,1.15)],30,3.2),
 c4=('machine',96,[(0,23.3),(1.0,24.7),(4,30.1)],[(0,1.6,-15.0,3.0),(1.2,1.9,-15.6,3.7),(2.9,4.4,-17.4,5.8),(4,7.6,-17.8,7.0)],[(0,1.6,0,2.3),(1.2,1.9,0,2.9),(2.9,4.4,0,4.9),(4,8.0,0,6.4)],30,0),
 c5=('hemi',34,[(0,4.4),(1.42,5.45)],[(0,-1.2,-7.4,3.6),(1.42,-.4,-6.0,3.2)],[(0,2.0,2.4,1.5),(1.42,2.5,2.5,1.5)],30,2.8),
 c6=('hemi',82,[(0,15.0),(3.42,19.75)],[(0,.6,-3.6,2.5),(3.42,1.5,-2.2,2.7)],[(0,2.3,1.2,1.0),(1.6,2.9,1.9,1.3),(3.42,3.1,2.6,1.55)],30,2.8),
 c7=('hemi',133,[(0,19.75),(1.3,25.),(2.6,32.2),(2.75,38.9),(3.4,41.),(5.6,41.)],[(0,1.3,-3.2,3.6),(1.25,.4,-9.5,7.0),(2.65,0,-3.2,32),(5.6,0,-3.2,33)],[(0,3.0,2.6,1.5),(1.25,.3,3.0,1.6),(2.65,0,-3.2,0),(5.6,0,-3.2,0)],30,0))
def _plan(n):
    sc,nb,TM,CC,GG,le,fs=CP[n];f=globals()['scene_'+sc]()
    lin_=lambda K_,t:next((mix(a[1],b[1],(t-a[0])/(b[0]-a[0])) for a,b in zip(K_,K_[1:]) if t<=b[0]),K_[-1][1])
    def g(t):
        u=lin_(TM,t);f(u);q=path(GG,t);fo=q
        if n=='c1':fo=q
        elif n in('c2','c3','c6'):fo=H_[-1].o.location
        c_=path(CC,t)
        if n=='c7':
            w=ss(1.3,2.6,t);d=(q-c_).normalized();up=Vector((0,1,0))*w+Vector((0,0,1))*(1-w);z=-d;x=up.cross(z).normalized();y=z.cross(x);CAM.location=c_;CAM.rotation_euler=Matrix((x,y,z)).transposed().to_euler();cd_.lens=le;cd_.dof.use_dof=False
        else:cam(c_,q,le,fo,fs)
    return g
for _n in CP:globals()['scene_'+_n]=(lambda k:lambda:_plan(k))(_n)
