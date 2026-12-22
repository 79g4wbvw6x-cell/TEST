"""Bande-son : Grieg, Peer Gynt (Musopen Symphony, domaine public) + vrais bruitages. python3 son.py film.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
D='/tmp/claude-0/s/902918356511/scratchpad/son/';SR=48000;DUR=114.5;np.random.seed(3)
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
A=lis('matin');R=lis('roi');A/=np.sqrt((seg(A,45,75)**2).mean())/.12;R/=np.sqrt((seg(R,0,20)**2).mean())/.075
DEB=float(sys.argv[2]) if len(sys.argv)>2 else 0;CLI=float(sys.argv[3]) if len(sys.argv)>3 else 49.5;ROI=float(sys.argv[4]) if len(sys.argv)>4 else 0
def auto(x,t0,K):                      # niveau musical dessiné à la main : [(temps film, gain dB)]
    t=t0+np.arange(len(x))/SR;return x*(10**(np.interp(t,[k[0] for k in K],[k[1] for k in K])/20))[:,None].astype('f4')
a=seg(A,DEB,DEB+M+.9-1.6);pose(mus,auto(a,1.6,[(0,5),(F,5),(F+6,4),(M-2,2),(M,-2)]),1.6,1,0,.05,1.5)
r=seg(R,ROI,ROI+JAM-M);pose(mus,auto(r,M,[(M,0),(M+8,1.5),(JAM,4)]),M+.05,1,0,.02,.03)
b=seg(A,CLI-(S-E0),CLI-(S-E0)+DUR-E0);pose(mus,auto(b,E0,[(E0,3),(H,3),(H+4,0),(S-3,1),(S,2.5),(100,3.5),(NOM,4),(DUR,4)]),E0,1,0,1.2,.05)
# ------------------------------------------------ bruitages réels
G=lis('grillons');P=lis('piston');BL=lis('blocage');PI=norm(lis('pierre'));LU=norm(lis('lumiere'));BI=norm(lis('bille'));RO=lis('rouages');RE=norm(lis('refus'))
g=seg(G,5,22.5);t=np.arange(len(g))/SR;g=g*((.55+.75*ss(9.5,12.6,t))*(1-ss(15,17.4,t)))[:,None].astype('f4');pose(fx,g,0,4.2,0,1.5,.3)
def pic(x,a,b):y=seg(x,a,b);k=int(np.abs(y).max(1).argmax());return a+k/SR
for t0,(a,b) in((3.0,(3.6,4.4)),(7.2,(7.6,8.4)),(16.2,(11.5,12.6))):
    d=pic(P,a,b);x=norm(seg(P,d-.12,d+1.5));pose(fx,x,M+t0+.38,.62,.25,.005,.5);pose(fx,vit(x,.62),M+t0+.40,.34,.25,.005,.6)
    pose(fx,seg(BI,.3,2.4),M+t0-2.2,.13,-.1,.5,.25)
pose(fx,seg(BI,.3,3.3),M+8.6,.10,.1,.5,.4)
ro=np.concatenate([RO,RO])[:int((JAM-M)*SR)];pose(fx,filt(ro,2600,'low'),M,.75,-.15,1.2,.05)
# la machine cale : le même mécanisme qui ralentit, puis le vrai métal qui frotte
n=int(2.4*SR);v=np.cumsum(np.linspace(1,.12,n)**1.4);q=RO[int(3*SR):int(9*SR)];ra=np.stack([np.interp(v,np.arange(len(q)),q[:,c]) for c in(0,1)],1).astype('f4')*np.linspace(1,0,n)[:,None].astype('f4');pose(fx,ra,JAM,1.5,0)
pose(fx,seg(BL,9.2,15),JAM,.75,.1,.004,1.5);pose(fx,vit(norm(seg(P,pic(P,3.6,4.4)-.1,pic(P,3.6,4.4)+1)),.45),JAM-.03,.75,.1,.003,.8)
y=seg(RE,0,.42);pose(fx,filt(y,2200,'low'),M+11.22,.20,.2,.005,.08);pose(fx,filt(y,2200,'low'),M+11.68,.20,.2,.005,.12)
for i in range(6):pose(fx,vit(seg(PI,.25,1.25),1.12-.05*i),E0+i*.17,.24,-.25+i*.1,.03,.35)
cl=seg(LU,0,2.6);k=int(np.abs(cl).max(1).argmax());cl=cl[max(0,k-400):]
pose(fx,vit(cl,.72),S,.62,0,.002,1.2)
for i in range(3):pose(fx,vit(cl,.85+.06*i),S+1.05+i*1.0,.26,(-.3,.3,0)[i],.002,1)
for i in range(1,27):pose(fx,vit(seg(cl,0,.8),1.25+.012*i),H+33.9+.155*i,.085+.05*(i==26),.35-.026*i,.002,.4)
pose(fx,vit(cl,.62),H+39.6,.34,0,.002,1.5)
# grave sourd sous les grands moments
tt=np.arange(int(2.2*SR))/SR;gr=(np.sin(2*np.pi*(41*tt+2*(1-np.exp(-tt/.05))))*np.exp(-tt*2.2))[:,None].repeat(2,1).astype('f4')
for t0,v in((JAM,.42),(S,.40)):pose(fx,gr,t0,v,0,.004,.3)
# petite salle pour lier les bruitages à la musique
t=np.arange(int(1.6*SR))/SR;ir=np.random.randn(len(t),2).astype('f4')*np.exp(-t/.33)[:,None];ir=filt(filt(ir,4200,'low'),200,'high');ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(fx[:,c],ir[:,c])[:N] for c in(0,1)],1);tm=np.arange(N)/SR
fx=fx+w*(.22*ss(M-1,M,tm))[:,None]
x=mus+fx*.55;x=filt(x,28,'high')
# compression douce puis limite
e=np.sqrt(np.maximum(fftconvolve((x**2).mean(1),np.hanning(SR)/(SR/2),'same'),1e-9));c=np.percentile(e,85);x*=np.clip((c/np.maximum(e,c*.05))**.35,1,2.6)[:,None]
x*=.155/np.percentile(e*np.clip((c/np.maximum(e,c*.05))**.35,1,2.6),88);x=np.tanh(x*1.05)*.93;x*=(1-ss(DUR-2.6,DUR-.1,tm))[:,None]
wavfile.write(sys.argv[1],SR,(x*32767).astype('i2'));print('crête %.2f'%np.abs(x).max())
