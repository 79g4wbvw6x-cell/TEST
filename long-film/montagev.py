"""Film long, vertical plein écran (images calculées en 9:16 avec VERT=1 VLONG=1).
montagev.py plan rendu|rife   post <scene> a b   post60 <scene> a b   film sortie.mp4 [t1,t2]   (MORCEAU=k/n)"""
import sys,os;os.environ['VERTICAL']='1'
D=os.path.dirname(os.path.abspath(__file__))+'/';src=open(D+'montage.py').read();c=sys.argv[1]
if c in('post','post60'):
    for a,b in(('{S}r/','{S}rv/'),('{S}p/','{S}pv/'),('{S}r60/','{S}rv60/'),('{S}p60/','{S}pv60/'),('W=1920','W=1080')):src=src.replace(a,b)
    exec(compile(src,'m','exec'));sys.exit()
if c=='plan':
    exec(compile(src[:src.index("if sys.argv[1]=='plan'")],'m','exec'))
    if sys.argv[2]=='rendu':
        for s in DEB:      # les images déjà calculées à 60 i/s ne sont pas refaites à 24
            j=0
            for a,b in sorted((a,b) for q,a,b in VRAI if q==s)+[(NB[s]+9,0)]:
                e=min(NB[s],a+3)
                if e>j:print(s,f'{j}:{e}',f'rv/{s}')
                j=max(0,b-3)
        for s,a,b in vrais():print(s,f'60/{DEB[s]}:{a}:{b}',f'rv60/{s}')
    else:
        src=src.replace('{S}p/','{S}pv/').replace('{S}p60/','{S}pv60/');exec(compile(src,'m','exec'))
    sys.exit()
_a=sys.argv;sys.argv=[_a[0],'film'];exec(compile(src[:src.index("if len(sys.argv)>3:\n    for k,t in")],'m','exec'));sys.argv=_a
import cadre as K_;vieux=image;_v={};n1,n0=np.ones(1),np.zeros(1)
def aff(t):w,cx,cy=K_.cadre(t);sc=1080/w;return sc,cx,cy,np.array([[sc,0,540-cx*sc],[0,sc,cy-540*sc],[0,0,1.]])
VY,VX=np.mgrid[0:1920,0:1080].astype('f4')
def gravv(im,i,sc,A):      # la gravure au sol, projetée directement dans l'image verticale
    global _gr
    if _gr is None:import json;L=json.load(open(D+'camera.json'));_gr=(_gravure(),{k:np.array([q[k] for q in L]) for k in L[0]})
    g,q=_gr;j=int(i);e=i-j;q={k:v[j]*(1-e)+v[min(j+1,len(v)-1)]*e for k,v in q.items()};n=len(g);P=q['P']
    if (P@np.array([0,.35,0,1]))[2]<.3:return im
    P=A@P;M=np.array([[3/n,0,-1.5],[0,-3/n,.35+3*.56-0.18],[0,0,0],[0,0,1]]);al=ss(0,30,i)*(1-ss(735,767,i))
    if al<=0:return im
    def proj(dx,dy):
        T=M.copy();T[0,2]+=dx;T[1,2]+=dy;return cv2.warpPerspective(g,P@T,(1080,1920),flags=cv2.INTER_AREA)
    w=np.linalg.inv(P@M);ok=(1/(w[2,0]*VX+w[2,1]*VY+w[2,2]))>0;c,l=proj(0,0)*ok,proj(.012,-.014)*ok
    h=P@np.append(q['H'],1);rh=sc*q['f']*q['r']*1.06/max(h[2],.1)
    if h[2]>0:oc=np.clip((np.hypot(VX-h[0]/h[2],VY-h[1]/h[2])-rh)/6,0,1);c*=oc;l*=oc
    b=np.clip(l-c,0,1);return im*(1-.30*al*c)[...,None]+(im*.55+np.array([10,16,22],'f4')/255)*(.55*al*b)[...,None]
def lv(s,i,n):
    i=min(max(i,0),n-1);k=(s,round(i,3))
    if s=='hemi' and 766.01<i<766.99:return lv(s,766,n)*(767-i)+lv(s,767,n)*(i-766)
    if k not in _v:
        if len(_v)>4:_v.pop(next(iter(_v)))
        p=f'{S}pv60/{s}/{round((DEB[s]+i)*2.5):05d}.jpg'
        if not os.path.exists(p):assert abs(i-round(i))<.01,('manque',p);p=f'{S}pv/{s}/{round(i):05d}.jpg'
        im=cv2.imread(p)
        if im is None:raise SystemExit('manque '+p)
        im=im.astype('f4')/255
        if s=='hemi' and i<767:
            sc,cx,cy,A=aff((DEB[s]+i)/24);im=gravv(im,i,sc,A)
            if i>684:
                w=ss(684,766.5,i);r=np.radians(-1.47*w);c_,s_=np.cos(r),np.sin(r);M=np.array([[c_,-s_,960-c_*960+s_*540],[s_,c_,540-s_*960-c_*540+2.9*w],[0,0,1]])
                im=np.maximum(cv2.warpAffine(im,(A@M@np.linalg.inv(A))[:2],(1080,1920),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT),0)
            if 694<i<750:im=im*(1-.94*ss(694,709.6,i)*(1-ss(712,750,i))*_l(_r(i),_r(i)+48,np.hypot((VX-540)/sc+cx-960,(VY-cy)/sc+540-810)))[...,None]
        _v[k]=im
    return _v[k]
_mer=None
def brume(x,t):      # fin de la chambre : la mer de nuages de la scène suivante monte devant la montagne
    global _mer
    if _mer is None:
        f=lv('france',0,NB['france']).copy();r=cv2.GaussianBlur(f[...,2],(0,0),5);m=np.clip((r-.13)/.24,0,1);m=m*m*(3-2*m)*np.clip((VY-1470)/90,0,1)
        g=np.clip((VY-1640)/170,0,1);_mer=(f,np.maximum(m,g*g*(3-2*g)))
    e=ss(13.7,15.2,t);d=520*(1-e);f,m=_mer;T=np.array([[1,0,0],[0,1,d]],'f4')
    if d>.01:f=cv2.warpAffine(f,T,(1080,1920),borderMode=cv2.BORDER_REPLICATE);m=cv2.warpAffine(m,T,(1080,1920))
    m=np.maximum(m,ss(14.75,15.2,t)*np.clip((VY-1380)/120,0,1));return x*(1-m[...,None])+f*m[...,None]
OMB=np.clip((VY[:,:1]-1240)/230,0,1);OMB=OMB*OMB*(3-2*OMB);VO=[(a,b,ombre(m)) for a,b,m in VT]
def image(t):
    fr=round(t*60)/2.5;i=fr-DEB['hemi'];dp=fr>=DEB['place']-.001
    if i>=789 and not dp:return vieux(t)
    if dp:x=lv('place',fr-DEB['place'],196)
    else:
        s=next(s for s in('hemi','machine','france','chambre') if fr>=DEB[s]-.001);j=max(0,fr-DEB[s]);x=lv(s,j,NB[s])
        if s=='chambre' and t>13.7:x=brume(x,t)
        if s=='machine' and j<16:x=x+(lv('france',412,414)-lv('machine',0,798))*(1-ss(0,16,j))
    x=x*ss(0,1.4,t)
    if 94.4<t and not dp:      # le sol autour de l'hémicycle fond dans le noir
        sc,cx,cy,_=aff(t);X,Y=(VX-540)/sc+cx,(VY-cy)/sc+540;dr=np.hypot(X-960,np.minimum(Y-712,0));k=1+.45*(1-ss(94.4,97,t))
        dm=_lis(np.clip((930*k-dr)/(210*k),0,1))*_lis(np.clip((712+190*k-Y)/(130*k),0,1));x=x*(1-ss(94.4,96.3,t)*(1-dm))[...,None]
    if 768<i<789:q=ss(768,786,i);x=x*(1-q)+vieux(t).astype('f4')/255*q
    for (a,b,m),(_,_,o) in zip(VT,VO):
        if a-.1<t<b+.1:k=ss(a,a+.7,t)*(1-ss(b-.6,b,t));x=x*(1-k*(1-(1-.38*OMB)*(1-.55*o)))[...,None];x=pose(x,m,IV,k)
    x=pose(x,VC,IV*.62,ss(116.4,117.3,t))
    return (np.clip(x*(1-ss(FIN-1.3,FIN-.2,t)),0,1)*255+.5).astype('u1')
if len(sys.argv)>3:
    os.makedirs(S+'fv',exist_ok=True)
    for k,t in enumerate(map(float,sys.argv[3].split(','))):cv2.imwrite(f'{S}fv/{k:02d}.jpg',cv2.resize(image(t),(540,960),interpolation=cv2.INTER_AREA))
    sys.exit()
k,n=map(int,os.environ.get('MORCEAU','0/1').split('/'));T=round(FIN*FPS);a,b=T*k//n,T*(k+1)//n
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-vf',f'noise=alls=2:allf=t:all_seed={k+1}','-c:v','libx264','-threads','2','-preset','medium','-crf','19','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
for i in range(a,b):p.stdin.write(image(i/FPS).tobytes())
p.stdin.close();sys.exit(p.wait())
