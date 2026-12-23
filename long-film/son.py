"""Bande-son : musiques de Scott Buckley (CC BY 4.0, à créditer) + vrais bruitages. python3 son.py film.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
D='/tmp/claude-0/s/902918356511/scratchpad/son/';SR=48000;DUR=121.5;FP=113.4;np.random.seed(3)
F,M,H=15.2,32.4,65.6;JAM=M+19.4;E0=M+24.5;S=H+19;NOM=106.2
lis=lambda n:wavfile.read(D+n+'.wav')[1].astype('f4')/32768
N=int(DUR*SR);mus=np.zeros((N,2),'f4');fx=np.zeros((N,2),'f4')
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def pose(B,x,t,v=1,p=0,fi=.004,fo=.05):
    x=x.copy();n=len(x);a,b=int(fi*SR),int(fo*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[n-b:]*=np.linspace(1,0,b)[:,None]**1.5
    i=int(t*SR);m=min(n,N-i)
    if m>0:B[i:i+m]+=x[:m]*v*np.array([1-max(p,0),1+min(p,0)],'f4')
seg=lambda x,a,b:x[int(a*SR):int(b*SR)]
norm=lambda x:x/np.abs(x).max()
vit=lambda x,r:np.stack([np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x[:,c]) for c in(0,1)],1).astype('f4')
filt=lambda x,f,b:sosfilt(butter(2,f,b,fs=SR,output='sos'),x,axis=0).astype('f4')
# ------------------------------------------------ musique
# « Uprising » du début à la fin ; aucun changement audible entre les scènes.
A=lis('upr');rms=lambda x:np.sqrt((x**2).mean());DEC=126.68-S;SA,JU=131.0,46.0;D0=42.0
def saut(a,b,cf):                      # b reprend là où a s'arrête, fondu à puissance constante sur cf secondes, calé sur la mesure
    c=int(cf*SR);w=np.linspace(0,1,c,dtype='f4')[:,None];a=a.copy();a[-c:]=a[-c:]*np.cos(w*np.pi/2)+b[:c]*np.sin(w*np.pi/2);return np.concatenate([a,b[c:]])
# début : le tout début du morceau (celui que tu avais choisi), puis saut de 21 mesures pour tomber sur « tu t'assois »
T1=20.2;deb=DEC-D0;m=seg(A,deb,deb+T1+1.0);m=saut(m,seg(A,DEC+T1,SA+.06),1.0);m=saut(m,seg(A,SA+JU,204.5),.06)[:N];m=np.concatenate([m,np.zeros((N-len(m),2),'f4')])
m[:int(1.2*SR)]*=np.linspace(0,1,int(1.2*SR),dtype='f4')[:,None]**2
# la machine : la pulsation de « Special Ops », montée d'un demi-ton et ramenée à 120, posée sur les temps d'« Uprising » qui continue dessous
Oq=wavfile.read(D+'ops120.wav')[1].astype('f4')
def attaque(x):
    h=480;x=x.mean(1);F=np.log1p(20*np.abs(np.array([np.fft.rfft(x[i:i+2048]*np.hanning(2048)) for i in range(0,len(x)-2048,h)])));o=np.maximum(np.diff(F,axis=0),0).sum(1);return o-np.convolve(o,np.ones(50)/50,'same')
i0=int((M-2)*SR);nO=int((JAM-M+2)*SR);ou=attaque(m[i0:i0+nO]);best=max((float((ou*attaque(Oq[int(q_*SR):int(q_*SR)+nO])[:len(ou)]).sum()),q_) for q_ in np.arange(13,17.02,.02));print('calage pulsation',best)
o_=Oq[int(best[1]*SR):int(best[1]*SR)+nO].copy();o_=filt(o_,75,'high')/rms(o_)*rms(m[i0:i0+nO]);t=np.arange(nO)/SR+M-2;o_*=(np.interp(t,[M-2,M+.6,M+9,JAM-.05,JAM],[0,.72,.95,1.2,0]))[:,None].astype('f4');bas=np.interp(np.arange(N)/SR,[M-1,M+1,JAM-.1,JAM+.6],[1,.72,.72,1]);m=(m*bas[:,None]).astype('f4');m[i0:i0+nO]+=o_
# le dernier accord résonne comme dans une grande salle, jusqu'au bout du générique
i0=int(105.5*SR);q=np.random.RandomState(9);tr=np.arange(int(8*SR))/SR;ir=q.randn(len(tr),2)*(np.exp(-tr/1.9)*np.clip(tr/.03,0,1))[:,None];ir=filt(filt(ir,3200,'low'),120,'high');ir/=np.sqrt((ir**2).sum(0));z=m[i0:]*np.linspace(0,1,N-i0,dtype='f4')[:,None]**.35
m[i0:]+=np.stack([fftconvolve(z[:,c],ir[:,c])[:N-i0] for c in(0,1)],1).astype('f4')*.8
def lisse(x,f):return filt(filt(x,f,'low'),f,'low')
t=np.arange(N)/SR;K=[(0,0),(2.5,.6),(9.6,.72),(13,1.05),(F+4,1.12),(M,1.2),(JAM-.3,1.3),(JAM+.5,.42),(JAM+3,.5),(E0+1,1.12),(H,1.05),(H+4,.72),(S-6,.8),(S-1,.9),(S,1.18),(100,1.10),(105,1.12),(108.4,1.12),(DUR,1.0)]
k=ss(9.8,12.8,t)*(1-ss(JAM,JAM+.5,t)*(1-ss(E0-1.5,E0+1,t)))      # 0 = étouffé (dans la chambre, et quand la machine cale), 1 = grand ouvert
mus=(lisse(m,480)*1.25*(1-k)[:,None]+m*k[:,None])*np.interp(t,[q[0] for q in K],[q[1] for q in K])[:,None];mus=mus.astype('f4')
# ------------------------------------------------ bruitages réels
G=lis('grillons');P=lis('piston');BL=lis('blocage');PI=norm(lis('pierre'));LU=norm(lis('lumiere'));BI=norm(lis('bille'));RO=lis('rouages');RE=norm(lis('refus'))
pk=[np.abs(G[i*SR:i*SR+int(21*SR)]).max() for i in range(0,93)];g=seg(G,int(np.argmin(pk)),int(np.argmin(pk))+21);t=np.arange(len(g))/SR;o=ss(10,12.4,t)[:,None];g=(lisse(g,2600)*.8*(1-o)+g*2.1*o)*(1-ss(15.6,20.5,t))[:,None];pose(fx,g.astype('f4'),0,4.2,0,1.5,.3)   # derrière la vitre, puis dehors
def pic(x,a,b):y=seg(x,a,b);k=int(np.abs(y).max(1).argmax());return a+k/SR
for t0,(a,b) in((3.0,(3.6,4.4)),(7.2,(7.6,8.4)),(16.2,(11.5,12.6))):
    d=pic(P,a,b);x=norm(seg(P,d-.12,d+1.5));pose(fx,x,M+t0+.38,1.0,.25,.005,.5);pose(fx,vit(x,.62),M+t0+.40,.55,.25,.005,.6)
    pose(fx,seg(BI,.3,2.4),M+t0-2.2,.13,-.1,.5,.25)
pose(fx,seg(BI,.3,3.3),M+8.6,.10,.1,.5,.4)
ro=np.concatenate([RO,RO])[:int((JAM-M)*SR)];pose(fx,filt(ro,2600,'low'),M,.75,-.15,1.2,.05)
# la machine cale : le même mécanisme qui ralentit, puis le vrai métal qui frotte
n=int(2.4*SR);v=np.cumsum(np.linspace(1,.12,n)**1.4);q=RO[int(3*SR):int(9*SR)];ra=np.stack([np.interp(v,np.arange(len(q)),q[:,c]) for c in(0,1)],1).astype('f4')*np.linspace(1,0,n)[:,None].astype('f4');pose(fx,ra,JAM,1.5,0)
pose(fx,seg(BL,9.2,15),JAM,1.3,.1,.004,1.5);pose(fx,vit(norm(seg(P,pic(P,3.6,4.4)-.1,pic(P,3.6,4.4)+1)),.45),JAM-.03,1.25,.1,.003,.8)
y=seg(RE,0,.42);pose(fx,filt(y,2200,'low'),M+11.22,.20,.2,.005,.08);pose(fx,filt(y,2200,'low'),M+11.68,.20,.2,.005,.12)
for i in range(6):pose(fx,vit(seg(PI,.25,1.25),1.12-.05*i),M+23.35+i*.16,.26,-.25+i*.1,.03,.35)
cl=seg(LU,0,2.6);k=int(np.abs(cl).max(1).argmax());cl=cl[max(0,k-400):]
pose(fx,vit(cl,.72),S,.8,0,.002,1.2)
# les missions : chaque marche s'allume, une note plus haut que la précédente
for i,n_ in enumerate((0,2,4,7,9,12)):pose(fx,vit(seg(cl,0,1.6),.80*2**(n_/12)),M+25.9+.6*i,.30+.03*i,-.3+.12*i,.002,.6)
for i in range(3):pose(fx,vit(cl,.85+.06*i),S+1.05+i*1.0,.26,(-.3,.3,0)[i],.002,1)
for i in range(1,27):pose(fx,vit(seg(cl,0,.8),1.25+.012*i),H+33.9+.155*i,.085+.05*(i==26),.35-.026*i,.002,.4)
pose(fx,vit(cl,.62),H+39.6,.34,0,.002,1.5)
# grave sourd sous les grands moments
tt=np.arange(int(2.2*SR))/SR;gr=(np.sin(2*np.pi*(41*tt+2*(1-np.exp(-tt/.05))))*np.exp(-tt*2.2))[:,None].repeat(2,1).astype('f4')
for t0,v in((JAM,.42),(S,.40)):pose(fx,gr,t0,v,0,.004,.3)
# le souffle : dans le silence avant de s'asseoir, les criquets de la chambre reviennent, de très loin ; puis encore devant la place vide
for t0,t1,v in((S-4.6,S+.05,1.5),(FP-2.6,DUR-.2,1.7)):
    q_=lisse(seg(G,30,30+t1-t0),2400);u=np.arange(len(q_))/SR;q_=q_*(np.minimum(ss(0,2.2,u),1-ss(t1-t0-(.12 if t0<100 else 2),t1-t0,u)))[:,None];pose(fx,q_.astype('f4'),t0,4.2*v*.5,0,.05,.05)
pose(fx,vit(cl,.80),FP+.5,.55,.1,.002,1.4);pose(fx,seg(BI,.3,3.2),FP+3.4,.16,-.25,.6,.6)
# petite salle pour lier les bruitages à la musique
t=np.arange(int(1.6*SR))/SR;ir=np.random.randn(len(t),2).astype('f4')*np.exp(-t/.33)[:,None];ir=filt(filt(ir,4200,'low'),200,'high');ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(fx[:,c],ir[:,c])[:N] for c in(0,1)],1);tm=np.arange(N)/SR
fx=fx+w*(.22*ss(M-1,M,tm))[:,None]
x=mus+fx*.68;x=filt(x,28,'high')
# compression douce puis limite
e=np.sqrt(np.maximum(fftconvolve((x**2).mean(1),np.hanning(SR)/(SR/2),'same'),1e-9));c=np.percentile(e,85);x*=np.clip((c/np.maximum(e,c*.05))**.35,1,2.6)[:,None]
x*=.155/np.percentile(e*np.clip((c/np.maximum(e,c*.05))**.35,1,2.6),88);x=np.tanh(x*1.05)*.84;x*=(1-ss(DUR-2.6,DUR-.1,tm))[:,None]
wavfile.write(sys.argv[1],SR,(x*32767).astype('i2'));print('crête %.2f'%np.abs(x).max())
