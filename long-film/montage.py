"""python3 montage.py post <scene> <debut> <fin>   -> images étalonnées (jpg 1920)   |   python3 montage.py film sortie.mp4 [verif]"""
import sys,os,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/902918356511/scratchpad/';D=os.path.dirname(os.path.abspath(__file__))+'/'
AC=[('chambre',0,384),('france',15.2,432),('machine',32.4,816),('hemi',65.6,984)];FPS=24;FIN=114.5;XF=.8
if sys.argv[1]=='post':
    import post;s,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);q=post.Suite(f'{S}r/{s}');os.makedirs(f'{S}p/{s}',exist_ok=True)
    for i in range(a,b):
        o=f'{S}p/{s}/{i:05d}.jpg'
        if os.path.exists(o) or not os.path.exists(f'{S}r/{s}/{i:05d}.ok'):continue
        x=post.grade(q.image(i),W=1920);x=x+.55*(x-cv2.GaussianBlur(x,(0,0),1.3));cv2.imwrite(o,np.clip(x*255+.5,0,255).astype('u1'),[1,97])
    sys.exit()
TX=[(1.0,4.3,'Tu as 17 ans.'),(5.2,9.4,'Tu as des idées pour changer les choses.'),(10.6,14.6,'Mais tu ne connais aucun élu.'),
(17.4,21.4,'Partout en France, d’autres sont comme toi.'),(26.6,31.4,'Alors tu tentes ta chance.'),
(33.4,37.0,'Mais pour entrer, il faut un piston.'),(38.6,42.2,'Ceux qui en ont un passent devant.'),(44.0,48.0,'Toi, on te renvoie.'),
(53.4,56.6,'Et si on bloquait la machine ?'),(59.4,64.4,'Les mêmes marches, pour tout le monde.'),
(68.4,73.4,'Il reste une place.'),(86.6,91.0,'C’est la tienne.')]
R='/home/user/TEST/my-video/public/teaser/'
f1=ImageFont.truetype(S+'serif-r.ttf',86);fs=ImageFont.truetype(S+'geist6.ttf',112);fi=ImageFont.truetype(S+'serif.ttf',128);f2=ImageFont.truetype(S+'serif-r.ttf',60)
def calque(fn):
    im=Image.new('L',(1920,1080),0);fn(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
def ombre(a):return np.clip(cv2.GaussianBlur(a,(0,0),16)*1.5+cv2.GaussianBlur(a,(0,0),3)*.5,0,1)
CT=[(a,b,calque(lambda d:d.text((960,975),t,font=f1,fill=255,anchor='mm'))) for a,b,t in TX];CT=[(a,b,m,ombre(m)) for a,b,m in CT]
wa=fs.getlength('Mandat')-6*5;wb=fi.getlength('Zéro');g=30;x0=960-(wa+g+wb)/2
def mandat(d):
    x=x0
    for c in 'Mandat':d.text((x,918),c,font=fs,fill=255,anchor='ls');x+=fs.getlength(c)-5
M1=calque(mandat);M2=calque(lambda d:d.text((x0+wa+g,918),'Zéro',font=fi,fill=255,anchor='ls'));M3=calque(lambda d:d.text((960,1004),'Zéro piston. Une vraie chance.',font=f2,fill=255,anchor='mm'))
IV=np.array([228,239,244],'f4')/255;OR=np.array([122,188,216],'f4')/255
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
BAS=np.clip((np.arange(1080)-822)/60,0,1).astype('f4')[:,None,None]
BAS2=np.clip((np.arange(1080)-945)/40,0,1).astype('f4')[:,None,None]
_c={}
def lis(s,i,n):
    i=min(max(i,0),n-1);k=(s,i)
    if k not in _c:
        if len(_c)>4:_c.pop(next(iter(_c)))
        p=f'{S}p/{s}/{i:05d}.jpg';im=cv2.imread(p)
        if im is None:raise SystemExit('manque '+p)
        if s=='hemi' and 684<i<767:   # redresse en douceur l'inclinaison de la caméra avant la verticale
            w=ss(684,766.5,i);r=np.radians(-1.47*w);c_,s_=np.cos(r),np.sin(r)
            im=cv2.warpAffine(im,np.array([[c_,-s_,960-c_*960+s_*540],[s_,c_,540-s_*960-c_*540+2.9*w]]),(1920,1080),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        _c[k]=im.astype('f4')/255
    return _c[k]
def pose(x,m,c,k):return x+(c-x)*(m*k)[...,None]
def image(t):
    fr=round(t*FPS);x=None
    for j,(s,t0,n) in enumerate(AC):
        i=fr-round(t0*FPS)
        if i<0 or (i>=n and j<3):continue
        y=lis(s,i,n)
        if x is None:x=y
        else:
            k=ss(0,XF,t-t0);x=(x**2.2*(1-k)+y**2.2*k)**(1/2.2)
            if j==3:x=x+np.array([.55,.80,1],'f4')*.35*np.sin(np.pi*k)
    x=x*ss(0,1.4,t)
    if t>97:x=x*(1-ss(97.5,100.5,t)*BAS)   # sol parfaitement noir sous le logo
    if t>94.8:x=x*(1-ss(94.8,96.2,t)*BAS2)
    for a,b,m,o in CT:
        if a-.1<t<b+.1:k=ss(a,a+.7,t)*(1-ss(b-.6,b,t));x=x*(1-.72*o*k)[...,None];x=pose(x,m,IV,k)
    x=pose(x,M1,IV,ss(106.2,107.2,t));x=pose(x,M2,OR,ss(106.7,107.9,t));x=pose(x,M3,IV*.9,ss(108.6,109.8,t))
    return (np.clip(x*(1-ss(FIN-1.3,FIN-.2,t)),0,1)*255+.5).astype('u1')
if len(sys.argv)>3:
    for k,t in enumerate(map(float,sys.argv[3].split(','))):cv2.imwrite(f'{S}f/v{k:02d}.jpg',cv2.resize(image(t),(960,540),interpolation=cv2.INTER_AREA))
    sys.exit()
# montage par morceaux en parallèle : MORCEAU=k/n python3 montage.py film morceau.mp4 (le son est ajouté à la fin par film.sh)
k,n=map(int,os.environ.get('MORCEAU','0/1').split('/'));T=int(FIN*FPS);a,b=T*k//n,T*(k+1)//n
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-vf',f'noise=alls=2:allf=t:all_seed={k+1}','-c:v','libx264','-threads','2','-preset','medium','-crf','19','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
for i in range(a,b):p.stdin.write(image(i/FPS).tobytes())
p.stdin.close();sys.exit(p.wait())
