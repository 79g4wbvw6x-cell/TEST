"""Montage final : images étalonnées, embruns, textes, logo. film.py dossier_exr dossier_jpg son.wav sortie.mp4 | film.py ... planche t1,t2,.. sortie.jpg"""
import sys,os,subprocess,numpy as np,cv2,json,math
from PIL import Image,ImageDraw,ImageFont
import etalon as E,temps as T
S='/tmp/claude-0/s/902918356511/scratchpad/';ex,jp=sys.argv[1:3];W,H=1080,1920;ss=T.ss;DER=math.ceil(T.TF*60)      # dernière image calculée en 3D : ensuite la scène ne bouge plus, seuls les embruns vivent
f=ImageFont.truetype(S+'serif-r.ttf',132);fs=ImageFont.truetype(S+'geist6.ttf',150);fi=ImageFont.truetype(S+'serif.ttf',172)
def masque(d_):im=Image.new('L',(W,H),0);d_(ImageDraw.Draw(im));return np.array(im).astype('f4')/255
def lignes(t,y):
    L=t.split('\n')
    def g(d):
        for i,l in enumerate(L):
            yy=y+(i-(len(L)-1)/2)*140
            if '^' in l:      # petit « e » en exposant
                a,b=l.split('^');e_=ImageFont.truetype(S+'serif-r.ttf',78);x=(W-f.getlength(a)-e_.getlength('e')-f.getlength(b)-4)/2;d.text((x,yy),a,font=f,fill=255,anchor='lm');x+=f.getlength(a)+2;d.text((x,yy-30),'e',font=e_,fill=255,anchor='lm');d.text((x+e_.getlength('e')+2,yy),b,font=f,fill=255,anchor='lm')
            else:d.text((W/2,yy),l,font=f,fill=255,anchor='mm')
    return masque(g)
def ombre(a):return np.clip(cv2.GaussianBlur(a,(0,0),30)*1.1+cv2.GaussianBlur(a,(0,0),7)*.45,0,1)
IV=np.array([228,239,244],'f4')/255;HAUT=(1-np.clip((np.arange(H,dtype='f4')-430)/520,0,1))[:,None];HAUT=HAUT*HAUT*(3-2*HAUT)
OR=np.array([92,172,222],'f4')/255
TX=[(.15,2.75,'Ce domino fait\n5 millimètres.',400),(3.3,6.0,'Il peut en faire tomber\nun plus grand que lui.',400),(6.6,9.2,'Qui en fait tomber\nun plus grand.',400),(14.4,17.3,'Le 29^ est plus haut\nque la tour Eiffel.',400),(21.9,23.75,'Tu te crois trop petit ?',470),(24.0,26.2,'Il en faut un premier.',470)]
VT=[(a,b,(m:=lignes(t,y)),ombre(m)) for a,b,t,y in TX]
def points(d,q):
    for r_,n,dq in((.62,7,(3,)),(.98,9,(7,)),(1.34,11,(1,))):
        for i in range(n):
            if (i in dq)==q:a=np.pi*i/(n-1);x,y,r=W/2-r_*np.cos(a)*165,560-r_*np.sin(a)*165,17.5;d.ellipse((x-r,y-r,x+r,y+r),fill=255)
w1,w2=fs.getlength('Mandat '),fi.getlength('Zéro');x0=(W-w1-w2)/2
def gros(g):      # ronds bien lissés
    im=Image.new('L',(W*3,H*3),0);d=ImageDraw.Draw(im);o=d.ellipse;d.ellipse=lambda b,fill:o([3*v for v in b],fill=fill);g(d);return cv2.resize(np.array(im),(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
LB=np.maximum(gros(lambda d:points(d,False)),masque(lambda d:d.text((x0,735),'Mandat ',font=fs,fill=255,anchor='ls')));LO=np.maximum(gros(lambda d:points(d,True)),masque(lambda d:d.text((x0+w1,735),'Zéro',font=fi,fill=255,anchor='ls')));LS=ombre(np.maximum(LB,LO))
_c={}
def fond(n):
    m=min(n,DER)
    if n<DER:x=cv2.imread(f'{jp}/{n:05d}.jpg')
    else:x=E.etalon(f'{ex}/{DER:05d}',None,n/60,_c)
    if x.shape[1]!=W:x=cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC)
    x=x.astype('f4')/255
    if n>DER:z=1+.035*ss(0,1,(n-DER)/(T.FIN*60-DER))*1.;z=1+.045*(1-math.exp(-((n-DER)/260)**1.6));x=cv2.warpAffine(x,np.array([[z,0,W*.42*(1-z)],[0,z,H*.55*(1-z)]],'f4'),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return x
def image(n):
    t=n/60;x=fond(n)*ss(-.1,.25,t)
    for a,b,m,o in VT:
        if a<t<b:k=ss(a,a+.35,t)*(1-ss(b-.3,b,t));x=x*(1-(1-(1-.60*k*o)*(1-.30*k*HAUT)))[...,None];x=x+(IV-x)*(m*k)[...,None]
    if t>26.3:k=ss(26.3,27.,t);x=x*(1-.5*k*LS)[...,None];x=x+(IV-x)*(LB*k)[...,None];x=x+(OR-x)*(LO*k)[...,None]
    return (np.clip(x*(1-ss(T.FIN-.35,T.FIN-.03,t)),0,1)*255+.5).astype('u1')
if __name__=='__main__':
    if sys.argv[3]=='planche':
        L=[cv2.resize(image(round(float(t)*60)),(360,640),interpolation=cv2.INTER_AREA) for t in sys.argv[4].split(',')];cv2.imwrite(sys.argv[5],np.hstack(L));sys.exit()
    k,q=map(int,os.environ.get('MORCEAU','0/1').split('/'));N=round(T.FIN*60);a,b=N*k//q,N*(k+1)//q
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-vf',f'noise=alls=2:allf=t:all_seed={k+1}','-c:v','libx264','-threads','2','-preset','medium','-crf','18','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
    for n in range(a,b):p.stdin.write(image(n).tobytes())
    p.stdin.close();sys.exit(p.wait())
