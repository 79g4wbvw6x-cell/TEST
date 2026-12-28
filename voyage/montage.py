"""Montage : raccords, phrases, logo de la charte. montage.py dossier_images pas largeur sortie.mp4 son.wav [cadence]"""
import sys,os,cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
H0=os.path.dirname(os.path.abspath(__file__));D,PAS,W,OUT,SON=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5];FPS=int(sys.argv[6]) if len(sys.argv)>6 else 60//PAS;H=W*16//9;U=W/1080
PL=[('place',0,12),('desert',12,15.5),('prairie',15.5,19),('france',19,24.5),('escalier',24.5,34),('hemi',34,46)];X=.33;FIN=51
TX=[(.7,3.5,['Tu as entre','16 et 25 ans.']),(4.1,7.4,['Tu veux changer','des choses.']),(8.6,11.8,['Mais sans piston,','la porte se ferme.']),(12.6,14.9,['Alors tu te crois','tout seul.']),(15.9,18.6,["Tu ne l'es pas."]),(19.7,23.9,['Mandat Zéro ouvre','la politique aux jeunes','de toute la France.']),(25.4,29.0,['Tu fais des missions.']),(29.5,33.3,['À chaque mission,','tu montes.']),(34.7,37.0,['Gratuit.','Sans étiquette.']),(37.4,39.7,['Il reste','une place.']),(40.7,43.9,["C'est la tienne."])]
cl=lambda x:min(1,max(0,x));ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(cl((x-a)/(b-a)));F=lambda k:ImageFont.truetype(H0+'/serif-r.ttf',round(k*U))
def bloc(L,taille=92):
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);f=F(taille);y=H*.155-(len(L)-1)*taille*U*.35
    for l in L:d.text((W/2,y),l,font=f,fill=255,anchor='mm');y+=taille*1.17*U
    a=np.asarray(im).astype('f4')/255;o=cv2.GaussianBlur(a,(0,0),26*U)*1.1+cv2.GaussianBlur(a,(0,0),7*U)*.5;return a[...,None],np.clip(o,0,.62)[...,None]
BL=[(a,b,*bloc(l)) for a,b,l in TX];IV=np.array([234,243,247],'f4')/255;EN=np.array([45,27,20],'f4')/255      # ivoire et encre, en BVR
def image(p,f):
    for q in(f,f-PAS,f+PAS):
        x=cv2.imread(f'{D}/{p}/{q:05d}.png')
        if x is not None:return cv2.resize(x,(W,H),interpolation=cv2.INTER_LANCZOS4 if x.shape[0]<H else cv2.INTER_AREA).astype('f4')/255
    raise SystemExit(f'image manquante {p} {f}')
# le logo de la charte, posé exactement sur les boules vues du ciel
LG=cv2.imread(H0+'/logo.png',cv2.IMREAD_UNCHANGED).astype('f4')/255;A=LG[...,3];ys,xs=np.where(A>.5);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();lig=A[y0:y1+1].max(1)>.5;trou=next(i for i in range(int((x1-x0)*.25),len(lig)) if not lig[i:i+max(4,(y1-y0)//40)].any());sx=np.where(A[y0:y0+trou].max(0)>.5)[0];SX0,SX1,SY1=sx.min(),sx.max(),y0+trou
r1,r2=[float(v) for v in open(H0+'/repere.txt').read().split()[:2]];yb=float(open(H0+'/repere.txt').read().split()[2]);r_=2.45/47;l=(r2-r1)*W;k=l*(1+2*r_)/(SX1-SX0);cy=(1-yb)*H+l*r_
Mx=np.array([[k,0,r1*W-l*r_-SX0*k],[0,k,cy-SY1*k]],'f4');P_=cv2.warpAffine(LG*np.dstack([A]*3+[np.ones_like(A)]),Mx,(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);LA=np.clip(P_[...,3:],0,1);LC=P_[...,:3];print('échelle du logo',round(k,3))
im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);bas=int((cy+(y1-SY1)*k));[d.text((W/2,bas+(150+i*84)*U),s_,font=F(64),fill=255,anchor='mm') for i,s_ in enumerate(('Ta première mission :','clique sur le compte.'))];AP=np.asarray(im).astype('f4')[...,None]/255
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',SON,'-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for n in range(FIN*FPS):
    t=n/FPS;f=int(round(min(t,45.9)*60/PAS))*PAS;i=max(j for j,(p,a,b) in enumerate(PL) if t>=a);y=image(PL[i][0],f)
    if i and t<PL[i][1]+X:w=.5+.5*(t-PL[i][1])/X;w=w*w*(3-2*w);y=y*w+image(PL[i-1][0],f)*(1-w)
    if i<5 and t>PL[i][2]-X:w=.5*(1-(PL[i][2]-t)/X);w=w*w*(3-2*w);y=y*(1-w)+image(PL[i+1][0],f)*w
    for a,b,m,o in BL:
        if a<t<b+.4:e=ss(a,a+.5,t)*(1-ss(b,b+.4,t));y=y*(1-o*e)+EN*o*e;y=y*(1-m*e)+IV*m*e
    e=ss(45.0,46.3,t)
    if e:y=y*(1-e)+EN*e;q=ss(45.0,46.0,t);y=y*(1-LA*q)+LC*q;q=ss(46.9,47.6,t);y=y*(1-AP*q)+IV*AP*q
    ff.stdin.write((np.clip(y*(1-ss(50.6,51,t)),0,1)*255+.5).astype('u1').tobytes())
ff.stdin.close();ff.wait()
