"""Version courte, 20 s, verticale. court.py post c1 | court.py film sortie.mp4 [texte|muet] | court.py vues t1,t2"""
import sys,os,cv2,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/902918356511/scratchpad/';PL=[('c1',36),('c2',58),('c3',41),('c4',96),('c5',34),('c6',82),('c7',133)]
if sys.argv[1]=='post':
    import post;s=sys.argv[2];q=post.Suite(f'{S}r/{s}');os.makedirs(f'{S}p/{s}',exist_ok=True)
    for i in range(dict(PL)[s]):
        o=f'{S}p/{s}/{i:05d}.jpg'
        if os.path.exists(o):continue
        x=post.grade(q.image(i),W=1080);x=x+.5*(x-cv2.GaussianBlur(x,(0,0),1.3));cv2.imwrite(o,np.clip(x*255+.5,0,255).astype('u1'),[1,97])
    sys.exit()
def plan60():                # images à 60 i/s : (plan, position en 24e de s) pour chaque image du film
    for n in range(1200):
        k=n/2.5
        for s,m in PL:
            if k<m-.01:break
            k-=m
        yield n,s,min(k,m-1),m
if sys.argv[1]=='rife':
    for n,s,k,m in plan60():
        i=int(k+1e-6);e=k-i
        if e>.01:os.makedirs(f'{S}p60/{s}',exist_ok=True);print(f'{S}p/{s}/{i:05d}.jpg {S}p/{s}/{i+1:05d}.jpg {e:.1f} {S}p60/{s}/{n:05d}.jpg')
    sys.exit()
P60=list(plan60())
TXT=[(.02,1.42,'Lui, il a un piston.',540,340),(1.62,3.80,'Toi, non.',540,590),(4.95,5.60,'Alors on l’a bloqué.',462,440),(6.1,9.5,'Les mêmes marches|pour tout le monde.',540,310),(9.75,11.9,'Il reste une place.',540,1400),(12.9,14.7,'La tienne.',330,1530)]
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
f=ImageFont.truetype(S+'serif-r.ttf',118);vs=ImageFont.truetype(S+'geist6.ttf',160);vi=ImageFont.truetype(S+'serif.ttf',184);v2=ImageFont.truetype(S+'serif-r.ttf',64)
IV=np.array([228,239,244],'f4')/255;OR=np.array([122,188,216],'f4')/255
def cq(fn):im=Image.new('L',(1080,1920),0);fn(ImageDraw.Draw(im));return np.asarray(im).astype('f4')/255
def om(a):return np.clip(cv2.GaussianBlur(a,(0,0),26)*1.7+cv2.GaussianBlur(a,(0,0),4)*.6,0,1)
def li(t,X,Y):
    L=t.split('|')
    def fn(d):
        for k,l in enumerate(L):d.text((X,Y+k*126),l,font=f,fill=255,anchor='mm')
    return fn
T=[(a,b,cq(li(t,X,Y))) for a,b,t,X,Y in TXT];T=[(a,b,m,om(m)) for a,b,m in T]
wa=vs.getlength('Mandat')-48;wb=vi.getlength('Zéro');x0=540-(wa+42+wb)/2;NY=1120
def mn(d):
    x=x0
    for c in 'Mandat':d.text((x,NY),c,font=vs,fill=255,anchor='ls');x+=vs.getlength(c)-8
M1=cq(mn);M2=cq(lambda d:d.text((x0+wa+42,NY),'Zéro',font=vi,fill=255,anchor='ls'));M3=cq(lambda d:d.text((540,NY+110),'Le mérite avant le réseau.',font=v2,fill=255,anchor='mm'))
fc=ImageFont.truetype(S+'geist.ttf',29);M4=cq(lambda d:[d.text((540,1590+k*42),l,font=fc,fill=255,anchor='mm') for k,l in enumerate(('Musique : Uprising (extrait), Scott Buckley','CC BY 4.0, scottbuckley.com.au'))])
def image(n,TX=True):
    t=n/60;_,s,k,_=P60[n];i=int(k+1e-6);x=cv2.imread(f'{S}p/{s}/{i:05d}.jpg' if k-i<.01 else f'{S}p60/{s}/{n:05d}.jpg').astype('f4')/255
    if TX:
        for a,b,m,o in T:
            if a<=t<b:q=ss(a-.04,a+.14,t)*(1-ss(b-.14,b,t));x=x*(1-.70*o*q)[...,None];x=x+(IV-x)*(m*q)[...,None]
    for m,c,a,b in((M1,IV,17.15,17.6),(M2,OR,17.35,17.9),(M3,IV*.92,18.0,18.5),(M4,IV*.6,17.2,17.7)):
        q=ss(a,b,t)
        if q>0:x=x+(c-x)*(m*q)[...,None]
    return (np.clip(x*(1-ss(19.55,19.96,t)),0,1)*255+.5).astype('u1')
if sys.argv[1]=='vues':
    os.makedirs(S+'vc',exist_ok=True)
    for i,t in enumerate(sys.argv[2].split(',')):cv2.imwrite(f'{S}vc/{i:02d}.jpg',cv2.resize(image(round(float(t)*60)),(540,960),interpolation=cv2.INTER_AREA))
else:
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-i',S+'son/court.wav','-vf','noise=alls=2:allf=t','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',sys.argv[2]],stdin=subprocess.PIPE)
    for n in range(1200):p.stdin.write(image(n,sys.argv[3]!='muet').tobytes())
    p.stdin.close();sys.exit(p.wait())
