"""python3 montage.py post <scene> <debut> <fin>   -> images étalonnées (jpg 1920)   |   python3 montage.py film sortie.mp4 [verif]"""
import sys,os,math,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/902918356511/scratchpad/';D=os.path.dirname(os.path.abspath(__file__))+'/'
AC=[('chambre',0,384),('france',15.2,432),('machine',32.4,816),('hemi',65.6,984)];FPS=60;FP=113.4;FIN=121.5      # FP : dernier plan, la place d'après
if sys.argv[1]=='post':
    import post;s,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);q=post.Suite(f'{S}r/{s}');os.makedirs(f'{S}p/{s}',exist_ok=True);F0=post.file_
    # ciel étoilé : obturateur plus court, sinon les étoiles deviennent des traits de pluie
    ob=lambda i:np.interp(i,[285,300],[.42,.14]) if s=='chambre' else np.interp(i,[48,66],[.14,.42]) if s=='france' else .42
    for i in range(a,b):
        post.file_=lambda x,FL,i=i:F0(x,FL,float(ob(i)))
        o=f'{S}p/{s}/{i:05d}.jpg'
        if os.path.exists(o) or not os.path.exists(f'{S}r/{s}/{i:05d}.ok'):continue
        x=post.grade(q.image(i),W=1920);x=x+.55*(x-cv2.GaussianBlur(x,(0,0),1.3));cv2.imwrite(o,np.clip(x*255+.5,0,255).astype('u1'),[1,97])
    sys.exit()
# passage à 60 images/s : les plans rapides sont vraiment calculés à 60 (dossier r60), le reste est complété entre deux images voisines (RIFE)
DEB={'chambre':0,'france':365,'machine':778,'hemi':1574,'place':2722};NB={'chambre':366,'france':414,'machine':798,'hemi':790,'place':196}
VRAI=[('chambre',285,365),('france',0,66),('france',372,413),('machine',0,80),('machine',735,784)]
def vrais():return [(s,math.ceil((DEB[s]+a)*2.5),math.floor((DEB[s]+b)*2.5)+(0 if s=='chambre' else 1)) for s,a,b in VRAI]
if sys.argv[1]=='plan':            # liste des images à calculer, puis à compléter
    if sys.argv[2]=='rendu':
        for s,a,b in vrais():print(s,f'60/{DEB[s]}:{a}:{b}')
    else:
        V={(s,m) for s,a,b in vrais() for m in range(a,b)}
        for j,s in enumerate(DEB):
            fi=list(DEB.values())[j+1] if j<3 else DEB[s]+NB[s]
            for m in range(math.ceil(DEB[s]*2.5),math.ceil(fi*2.5)):
                x=m/2.5-DEB[s];i=int(x+1e-6);e=x-i
                if (s,m) not in V and e>.01 and i+1<NB[s]:print(f'{S}p/{s}/{i:05d}.jpg {S}p/{s}/{i+1:05d}.jpg {e:.1f} {S}p60/{s}/{m:05d}.jpg')
    sys.exit()
if sys.argv[1]=='post60':
    import post;s,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);q=post.Suite(f'{S}r60/{s}');os.makedirs(f'{S}p60/{s}',exist_ok=True);F0=post.file_
    for m in range(a,b):
        o=f'{S}p60/{s}/{m:05d}.jpg';i=m/2.5-DEB[s]
        if os.path.exists(o):continue
        ob=2.5*(np.interp(i,[285,300],[.42,.14]) if s=='chambre' else np.interp(i,[48,66],[.14,.42]) if s=='france' else .42);post.file_=lambda x,FL:F0(x,FL,float(ob))
        x=post.grade(q.image(m),W=1920);x=x+.55*(x-cv2.GaussianBlur(x,(0,0),1.3));cv2.imwrite(o,np.clip(x*255+.5,0,255).astype('u1'),[1,97])
    sys.exit()
TX=[(1.0,4.3,'Tu as 17 ans.'),(5.2,9.4,'Tu as des idées pour changer les choses.'),(10.6,14.6,'Mais tu ne connais aucun élu.'),
(17.4,21.4,'Partout en France, d’autres sont comme toi.'),(26.6,31.4,'Alors tu tentes ta chance.'),
(33.4,37.0,'Mais pour entrer, il faut un piston.'),(38.6,42.2,'Ceux qui en ont un passent devant.'),(44.0,48.0,'Toi, on te renvoie.'),
(53.4,56.6,'Et si on bloquait la machine ?'),(57.7,61.2,'À chaque mission, tu montes.'),(61.7,65.1,'Les mêmes marches, pour tout le monde.'),
(68.4,73.4,'Il reste une place.'),(86.6,91.0,'C’est la tienne.'),(115.2,119.9,'La prochaine est pour toi.')]
R='/home/user/TEST/my-video/public/teaser/'
f1=ImageFont.truetype(S+'serif-r.ttf',86);fs=ImageFont.truetype(S+'geist6.ttf',212);fi=ImageFont.truetype(S+'serif.ttf',244);f2=ImageFont.truetype(S+'serif-r.ttf',60)
def calque(fn):
    im=Image.new('L',(1920,1080),0);fn(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
def ombre(a):return np.clip(cv2.GaussianBlur(a,(0,0),16)*1.5+cv2.GaussianBlur(a,(0,0),3)*.5,0,1)
CT=[(a,b,calque(lambda d:d.text((960,925 if a>115 else 975),t,font=f1,fill=255,anchor='mm'))) for a,b,t in TX];CT=[(a,b,m,ombre(m)) for a,b,m in CT]
wa=fs.getlength('Mandat')-6*9;wb=fi.getlength('Zéro');g=54;x0=960-(wa+g+wb)/2
def mandat(d):
    x=x0
    for c in 'Mandat':d.text((x,800),c,font=fs,fill=255,anchor='ls');x+=fs.getlength(c)-9
M1=calque(mandat);M2=calque(lambda d:d.text((x0+wa+g,800),'Zéro',font=fi,fill=255,anchor='ls'));M3=calque(lambda d:d.text((960,930),'L’association qui ouvre la politique aux 16-25 ans.',font=f2,fill=255,anchor='mm'))
fc=ImageFont.truetype(S+'geist.ttf',24);CRE='Musique : Uprising et Special Ops (extraits), Scott Buckley, CC BY 4.0, scottbuckley.com.au'
MC=calque(lambda d:d.text((960,1036),CRE,font=fc,fill=255,anchor='mm'))
IV=np.array([228,239,244],'f4')/255;OR=np.array([122,188,216],'f4')/255
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
BAS=np.clip((np.arange(1080)-822)/60,0,1).astype('f4')[:,None,None]
BAS2=np.clip((np.arange(1080)-945)/40,0,1).astype('f4')[:,None,None]
# gravure au sol de l'hémicycle : dessinée dans le plan du sol, projetée avec la caméra du film (camera.json, écrit par camera.py)
def _gravure():
    n=1600;m=np.zeros((n,n),'u1');u=n/3.0;cx,cy=n//2,int(n*.56)      # 3 m de côté, centre du sol en (0,.35)
    for q in(1.32,1.02,.72,.42):cv2.ellipse(m,(cx,cy),(int(q*u),int(q*u)),0,180,360,255,int(.05*u),cv2.LINE_AA)
    for k in range(1,8):
        a=np.pi*k/8;cv2.line(m,(int(cx+.42*u*np.cos(a)),int(cy-.42*u*np.sin(a))),(int(cx+1.32*u*np.cos(a)),int(cy-1.32*u*np.sin(a))),255,int(.022*u),cv2.LINE_AA)
    im=Image.fromarray(m);d=ImageDraw.Draw(im);f=ImageFont.truetype(S+'geist6.ttf',int(.5*u));L='SÉNAT';w=sum(f.getlength(c) for c in L)+4*.13*u;x=cx-w/2
    for c in L:d.text((x,cy+.14*u),c,font=f,fill=255,anchor='lt');x+=f.getlength(c)+.13*u
    return np.asarray(im).astype('f4')/255
_gr=None
def graver(im,i):
    global _gr
    if _gr is None:import json;L=json.load(open(D+'camera.json'));_gr=(_gravure(),{k:np.array([q[k] for q in L]) for k in L[0]})
    g,q=_gr;j=int(i);e=i-j;q={k:v[j]*(1-e)+v[min(j+1,len(v)-1)]*e for k,v in q.items()};n=len(g);P=q['P']                                     # P : 3x4 monde -> pixels
    if (P@np.array([0,.35,0,1]))[2]<.3:return im
    A=np.array([[3/n,0,-1.5],[0,-3/n,.35+3*.56-.0*1-0.18],[0,0,0],[0,0,1]]);Hm=P@A
    al=ss(0,30,i)*(1-ss(735,767,i))
    def proj(dx,dy):
        T=A.copy();T[0,2]+=dx;T[1,2]+=dy;return cv2.warpPerspective(g,P@T,(1920,1080),flags=cv2.INTER_AREA)
    # points derrière la caméra : on masque
    Y,X=np.mgrid[0:1080,0:1920].astype('f4');w=np.linalg.inv(Hm);dz=1/(w[2,0]*X+w[2,1]*Y+w[2,2]);ok=(dz>0)
    c,l=proj(0,0)*ok,proj(.012,-.014)*ok
    h=P@np.append(q['H'],1);rh=q['f']*q['r']*1.06/max(h[2],.1)
    if h[2]>0:oc=np.clip((np.hypot(X-h[0]/h[2],Y-h[1]/h[2])-rh)/6,0,1);c*=oc;l*=oc
    creux=c;bord=np.clip(l-c,0,1);return im*(1-.30*al*creux)[...,None]+(im*.55+np.array([10,16,22],'f4'))*(.55*al*bord)[...,None]
_r=lambda i:float(np.interp(i,[694,706],[1000,903]))
_y,_x=np.mgrid[0:1080,0:1920].astype('f4');_l=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));CORN=lambda i:_l(_r(i),_r(i)+48,np.hypot(_x-960,_y-810))*(1-_l(600,760,_y))
_c={}
def lis(s,i,n):
    i=min(max(i,0),n-1);k=(s,round(i,3))
    if s=='hemi' and 766.01<i<766.99:return lis(s,766,n)*(767-i)+lis(s,767,n)*(i-766)      # les deux images n'ont pas la même inclinaison : fondu après redressement
    if k not in _c:
        if len(_c)>4:_c.pop(next(iter(_c)))
        p=f'{S}p60/{s}/{round((DEB[s]+i)*2.5):05d}.jpg'
        if not os.path.exists(p):
            assert abs(i-round(i))<.01,('manque',p);p=f'{S}p/{s}/{round(i):05d}.jpg'
        im=cv2.imread(p)
        if im is None:raise SystemExit('manque '+p)
        if s=='hemi' and i<767:im=np.clip(graver(im.astype('f4'),i),0,255).astype('u1')
        if s=='hemi' and 684<i<767:   # redresse en douceur l'inclinaison de la caméra avant la verticale
            w=ss(684,766.5,i);r=np.radians(-1.47*w);c_,s_=np.cos(r),np.sin(r)
            im=cv2.warpAffine(im,np.array([[c_,-s_,960-c_*960+s_*540],[s_,c_,540-s_*960-c_*540+2.9*w]]),(1920,1080),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        _c[k]=im.astype('f4')/255
        if s=='hemi' and 694<i<710.9:_c[k]=_c[k]*(1-.9*ss(694,709.6,i)*CORN(i))[...,None]      # la corniche s'assombrit avant que la caméra la traverse
    return _c[k]
# fin : la salle s'éteint, puis chaque place se rallume l'une après l'autre en partant de la tienne ; les trois dorées en dernier
def _sieges():
    a=lis('hemi',983,984);g=(a.max(2)*255>175).astype('u1');g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((15,15),'u1'));n,_,st,c=cv2.connectedComponentsWithStats(g);L=[(c[i][0],c[i][1],st[i][2]/2) for i in range(1,n) if st[i][4]>1500]
    assert len(L)==27,len(L);sat=[float((lambda v:v[2]-v[0])(a[int(y)-8:int(y)+8,int(x)-8:int(x)+8].mean((0,1)))) for x,y,q in L];o=sorted(range(27),key=lambda i:-sat[i])[:3];h=max(o[:3],key=lambda i:L[i][0])
    Y,X=np.mgrid[0:1080,0:1920].astype('f4');R=[];iv=a[int(L[13][1]),int(L[13][0])]
    for i,(x,y,q) in enumerate(L):
        d=np.hypot(X-x,Y-y);R.append((np.clip((q+2.5-d)/3,0,1),np.exp(-(np.maximum(d-q*.7,0)/(q*.75))**2),math.hypot(x-L[h][0],y-L[h][1]),i in o,np.clip((q-.5-d)/2.5,0,1)))
    return a,R,h
import math;_s=None
def fin(i):
    global _s
    if _s is None:_s=_sieges()
    a,R,h=_s;t=i/24;x=a.copy();ordre=sorted(range(27),key=lambda j:R[j][2]);e=np.ones((1080,1920),'f4');lu=np.zeros((1080,1920),'f4');orr=ss(38.9,40.3,t)
    for rg,j in enumerate(ordre):
        m,hal,_,do,_u=R[j];t0=33.9+.155*rg;k=1-ss(32.5,33.5,t)*(1-ss(t0,t0+.34,t)) if j!=h else 1;fl=math.exp(-max(0,t-t0)*3.2)*(t>t0)*(j!=h)
        e*=1-m*(1-(.10+.90*k));lu+=hal*(.10*k+.30*fl)*(1-m*.6)*ss(32.5,33.5,t)
        if do:                      # doré seulement à la toute fin (sauf la tienne, chaude dès le début)
            v=1 if j==h else orr;lum=x.mean(2,keepdims=True)*1.13;x=x+(np.clip(lum*IV*1.03,0,1)*1.0-x)*(m*(1-v))[...,None]
            lu+=hal*.34*math.exp(-abs(t-39.7)*1.8)
    U=np.max([r[4] for r in R],0);fo=(1-.86*ss(32.4,33.8,t))*(1-ss(37.6,40.2,t));e*=U+(1-U)*fo      # les fauteuils et le sol s'effacent : il ne reste que les places, comme dans le logo
    x=x*e[...,None]+np.array([.45,.74,1],'f4')*lu[...,None]*.55
    return x
CADRE=(np.clip(np.minimum(np.arange(1920),1919-np.arange(1920))/220,0,1)[None,:]*np.clip(np.minimum(np.arange(1080)+60,1079-np.arange(1080))/60,0,1)[:,None]).astype('f4')[...,None]   # aucun bord visible autour de la salle
def reduit(x,t):
    k=ss(103.6,106.4,t)
    if k<=0:return x
    x=x*(1-k*(1-CADRE));z=1-.46*k;return cv2.warpAffine(x.astype('f4'),np.array([[z,0,960*(1-z)],[0,z,(1-z)*450-150*k]]),(1920,1080),flags=cv2.INTER_AREA)
_dy,_dx=np.mgrid[0:1080,0:1920].astype('f4');_dr=np.hypot(_dx-960,np.minimum(_dy-712,0));_lis=lambda u:u*u*(3-2*u)
def DEMI(t):
    k=1+.45*(1-ss(94.4,97,t));return _lis(np.clip((930*k-_dr)/(210*k),0,1))*_lis(np.clip((712+190*k-_dy)/(130*k),0,1))
def pose(x,m,c,k):return x+(c-x)*(m*k)[...,None]
def image(t,TXT=True):
    fr=round(t*60)/2.5;x=None
    for j,(s,t0,n) in enumerate(AC):
        i=fr-DEB[s]
        if i<0 and i>-.01:i=0
        if i<0 or (j<3 and fr>=DEB[AC[j+1][0]]-.001) or fr>=DEB['place']-.001:continue
        y=None if s=='hemi' and i>=789 else lis(s,i,n)      # la fin est composée à partir de la dernière image : 792 à 979 ne sont pas calculées
        if s=='machine' and i<16:y=y+(lis('france',412,414)-lis('machine',0,n))*(1-ss(0,16,i))      # même teinte au raccord
        if s=='hemi' and i>768:y=y*(1-ss(768,786,i))+fin(max(i,769))*ss(768,786,i) if i<789 else fin(i)
        x=y                          # coupe franche : les deux scènes partagent le même cadre au raccord
    if fr>=DEB['place']-.001:x=lis('place',fr-DEB['place'],196)
    x=x*ss(0,1.4,t)
    if 97<t<FP:x=x*(1-ss(97.5,100.5,t)*BAS)   # sol parfaitement noir sous le logo
    if 94.8<t<FP:x=x*(1-ss(94.8,96.2,t)*BAS2)
    if 94.4<t<FP:x=x*(1-ss(94.4,96.3,t)*(1-DEMI(t)))[...,None]      # le sol autour de l'hémicycle fond dans le noir
    if t<FP:x=reduit(x,t)
    if not TXT:return x
    for a,b,m,o in CT:
        if a-.1<t<b+.1:k=ss(a,a+.7,t)*(1-ss(b-.6,b,t));x=x*(1-.72*o*k)[...,None];x=pose(x,m,IV,k)
    x=pose(x,MC,IV*.62,ss(116.4,117.3,t))
    if t<FP:nu=1-ss(112.3,FP-.15,t);x=pose(x,M1,IV,ss(106.2,107.2,t));x=pose(x,M2,OR,ss(106.7,107.9,t));x=pose(x,M3,IV*.9,ss(108.4,109.6,t));x=x*nu
    return (np.clip(x*(1-ss(FIN-1.3,FIN-.2,t)),0,1)*255+.5).astype('u1')
VERT=bool(os.environ.get('VERTICAL'))
if VERT:
    # centre horizontal du cadrage (0..1) et largeur visible, suivis à la main pour chaque acte
    CX=[(0,.40),(3,.40),(5,.40),(7,.48),(9.2,.48),(10.6,.43),(12.4,.42),(15.2,.50),(16.5,.52),(19,.53),(23,.50),(27,.50),(31,.50),(32.4,.52),(34.5,.55),(36,.64),(38.5,.60),(40.3,.64),(42.2,.62),(43.5,.66),(45.5,.45),(47.6,.45),(48.9,.66),(50.5,.62),(52,.58),(55,.52),(56.6,.45),(59,.48),(60.8,.62),(62,.62),(64,.70),(65.6,.55),(68,.56),(71,.60),(73.5,.60),(75.8,.45),(79,.47),(81,.60),(82.5,.66),(84.2,.57),(86,.55),(90,.52),(94,.50),(113.3,.50),(113.4,.455),(FIN,.455)]
    LX=[(0,900),(12,860),(15.2,900),(16.4,1180),(26,1180),(30,900),(32.4,1080),(34.5,1240),(41,1240),(43,900),(44,860),(48,900),(49.5,980),(52,860),(56,900),(57.5,1120),(62,1060),(64,860),(66,1000),(76,900),(86,1000),(90,1100),(94,1500),(97.4,1640),(103.6,1640),(106.6,1180),(113.3,1180),(113.4,1020),(FIN,1000)]
    def interp(K,t):
        i=max(0,min(len(K)-2,next((j for j in range(len(K)-1) if t<K[j+1][0]),len(K)-2)));a,b=K[i],K[i+1];return a[1]+(b[1]-a[1])*ss(0,1,(t-a[0])/(b[0]-a[0]))
    lisse=lambda K,t:sum(interp(K,min(FIN,max(0,t+d)))*w for d,w in((-.7,.12),(-.35,.22),(0,.32),(.35,.22),(.7,.12)))
    vf1=ImageFont.truetype(S+'serif-r.ttf',104);vs=ImageFont.truetype(S+'geist6.ttf',172);vi=ImageFont.truetype(S+'serif.ttf',198);v2=ImageFont.truetype(S+'serif-r.ttf',66)
    def vc(fn):im=Image.new('L',(1080,1920),0);fn(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
    def lignes(d,t,f,y,mx,h):
        W=t.replace(' ?','\u00a0?').split(' ');L=[t] if f.getlength(t)<=mx else min(([' '.join(W[:k]),' '.join(W[k:])] for k in range(1,len(W))),key=lambda q:max(map(f.getlength,q)))
        for k,l in enumerate(L):d.text((540,y+k*h),l,font=f,fill=255,anchor='mm')
    VT=[(a,b,vc(lambda d:lignes(d,t,vf1,1480,900,112))) for a,b,t in TX]
    wa_=vs.getlength('Mandat')-48;wb_=vi.getlength('Zéro');vx=540-(wa_+46+wb_)/2
    def vm(d):
        x=vx
        for c in 'Mandat':d.text((x,1260),c,font=vs,fill=255,anchor='ls');x+=vs.getlength(c)-8
    V1=vc(vm);V2=vc(lambda d:d.text((vx+wa_+46,1260),'Zéro',font=vi,fill=255,anchor='ls'));V3=vc(lambda d:lignes(d,'L’association qui ouvre la politique aux 16-25 ans.',v2,1400,860,84))
    fcv=ImageFont.truetype(S+'geist.ttf',29);VC=vc(lambda d:[d.text((540,1590+k*42),l,font=fcv,fill=255,anchor='mm') for k,l in enumerate(('Musique : Uprising et Special Ops (extraits)','Scott Buckley, CC BY 4.0, scottbuckley.com.au'))])
    FO=np.array([28,16,12],'f4')/255
    image0=image
    def vimage(t):
        dp=t>=FP-.02;li=interp if dp else lambda K,u:lisse(K,min(u,112.5) if u>108 else u)
        x=image0(t,False);w=li(LX,t);cx=np.clip(li(CX,t)*1920,w/2,1920-w/2);sc=1080/w;h=1080*sc;cy=760 if t<94 else 760+(780-760)*ss(94,97,t)
        im=cv2.warpAffine(x.astype('f4'),np.array([[sc,0,540-cx*sc],[0,sc,cy-540*sc]]),(1080,1920),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        Y=np.arange(1920,dtype='f4');fd=min(190,h*.17)*(1-.62*ss(95.3,97,t));al=np.clip((Y-(cy-h/2))/fd,0,1)*np.clip(((cy+h/2)-Y)/fd,0,1);al=al*al*(3-2*al);al=al+(((Y>cy-h/2)&(Y<cy+h/2))*1.-al)*(0 if dp else ss(98.7,99.8,t))
        fo=FO*(1-ss(93.4,95.6,t))*ss(0,1.4,t);am=cv2.GaussianBlur(cv2.resize(im,(135,240),interpolation=cv2.INTER_AREA),(0,0),26);am=cv2.resize(am,(1080,1920),interpolation=cv2.INTER_CUBIC)*.17*(1-ss(93.4,95.6,t))
        im=im*al[:,None,None]+(fo+am)*(1-al)[:,None,None]
        for a,b,m in VT:
            if a-.1<t<b+.1:im=pose(im,m,IV,ss(a,a+.7,t)*(1-ss(b-.6,b,t)))
        im=pose(im,VC,IV*.62,ss(116.4,117.3,t))
        if not dp:nu=1-ss(112.3,FP-.15,t);im=pose(im,V1,IV*nu,ss(106.2,107.2,t));im=pose(im,V2,OR*nu,ss(106.7,107.9,t));im=pose(im,V3,IV*.9*nu,ss(108.4,109.6,t));im=im*(nu if t>112 else 1)
        return (np.clip(im*(1-ss(FIN-1.3,FIN-.2,t)),0,1)*255+.5).astype('u1')
    image=vimage
if len(sys.argv)>3:
    for k,t in enumerate(map(float,sys.argv[3].split(','))):cv2.imwrite(f'{S}f/v{k:02d}.jpg',cv2.resize(image(t),(540,960) if VERT else (960,540),interpolation=cv2.INTER_AREA))
    sys.exit()
# montage par morceaux en parallèle : MORCEAU=k/n python3 montage.py film morceau.mp4 (le son est ajouté à la fin par film.sh)
k,n=map(int,os.environ.get('MORCEAU','0/1').split('/'));T=round(FIN*FPS);a,b=T*k//n,T*(k+1)//n
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920' if VERT else '1920x1080','-r','60','-i','-','-vf',f'noise=alls=2:allf=t:all_seed={k+1}','-c:v','libx264','-threads','2','-preset','medium','-crf','19','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
for i in range(a,b):p.stdin.write(image(i/FPS).tobytes())
p.stdin.close();sys.exit(p.wait())
