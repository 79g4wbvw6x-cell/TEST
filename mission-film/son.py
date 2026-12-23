"""Bande-son : « I Got a Stick » (Bryan Teoh, incompetech.com, CC BY 4.0) + bruitages synthétisés ici. son.py sortie.wav"""
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;N=25*SR;Z='/tmp/claude-0/s/902918356511/scratchpad/zic/I%20Got%20a%20Stick%20Arr%20Bryan%20Teoh.mp3';r=np.random.default_rng(3)
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',Z,'-ac','2','-ar',str(SR),'-af','atempo=%.6f'%(120/121),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2);k=121/120
T=lambda s:np.arange(int(s*SR))/SR
filt=lambda x,f,t='low',o=4:sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
M=np.zeros((N,2));A=lambda s:int(s*k*SR)
def pose(B,x,t,g=1,pan=0):
    i=int(round(t*SR));x=np.atleast_2d(x.T).T;x=x if x.shape[1]==2 else np.hstack([x*(1-max(0,pan)),x*(1+min(0,pan))]);i0=max(0,-i);n=min(len(x)-i0,N-max(i,0))
    if n>0:B[max(i,0):max(i,0)+n]+=g*x[i0:i0+n]
def coupe(x,a=.004,b=.02):x=x.copy();p,q=int(a*SR),int(b*SR);x[:p]*=np.linspace(0,1,p)[:,None];x[-q:]*=np.linspace(1,0,q)[:,None];return x
d=A(1.372)-int(.012*SR);seg=m[d:d+18*SR]
pose(M,coupe(seg[:15*SR]),0)
c=seg[15*SR:18*SR];lo=filt(c,240);t=T(3)[:,None];mid=filt(c,1400);w=np.clip((t-1.2)/1.7,0,1)**2;pose(M,coupe(lo*(1.25-.3*w)+mid*w*.7,.004,.008),15)      # la musique passe derrière la porte
f=A(27.15)-int(.012*SR)-4*SR;pose(M,coupe(m[f:f+int(5*SR)],.004,.25),20)
F=np.zeros((N,2))
def pop(f=520,d=.09,g=1.):t=T(d);return g*np.sin(2*np.pi*(f*t+f*3.2*t*t))*np.exp(-t*38)*np.minimum(1,t/.002)
def vent(d,a,b,pic=.7):
    t=T(d);x=r.normal(size=(len(t),2));o=np.zeros_like(x);K=14
    for q in range(K):u=(q+.5)/K;f=a*(b/a)**u;y=filt(x,[f*.7,f*1.4],'band',2);o+=y*np.exp(-((t/d-u)/.09)**2)[:,None]
    return o*(np.minimum(t/d/pic,(1-t/d)/(1-pic)).clip(0,1)**1.4)[:,None]*1.5
def coup(f=70,d=.35,g=1.):t=T(d);return g*(np.sin(2*np.pi*(f*t+f*.22*(1-np.exp(-t*28))))*np.exp(-t*11)+.25*filt(r.normal(size=len(t)),1800)*np.exp(-t*70))
def bois(f):t=T(.16);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*30))*np.exp(-t*30)*np.minimum(1,t/.001)
def cloche(f,d=.8):t=T(d);return sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-t*e) for q,a,e in((1,1,5),(2,.5,8),(3.01,.25,12)))*np.minimum(1,t/.002)
salle=filt(r.normal(size=(int(1.9*SR),2)),2600)*np.exp(-T(1.9)*3.2)[:,None];salle/=np.sqrt((salle**2).sum(0))
rev=lambda x,w:(lambda x:np.pad(x,((0,len(salle)-1),(0,0)))+w*fftconvolve(x,salle,axes=0))(np.repeat(x[:,None],2,1) if x.ndim==1 else x)
for i in range(4):pose(F,coup(82,.3),i*.5,.42);pose(F,pop(420+90*i),i*.5+.01,.22)
pose(F,vent(.55,300,5000,.85),1.48,.5)
for a in np.arange(2,4,.5):pose(F,coup(120,.18),a,.2)
pose(F,vent(.5,900,5000),3.55,.22);pose(F,vent(.6,700,2400),4.0,.16);pose(F,pop(300,.16),4.72,.3)
for i,a in enumerate((5.12,5.26,5.40)):pose(F,pop(560+150*i),a,.34,(-.5,.4,.5)[i])
for a in(5,6,7,20):pose(F,vent(.28,1200,6000,.35),a-.1,.22)
pose(F,coup(95,.3),6.0,.4)
for i in range(4):pose(F,coup(150+22*i,.2),7.2+.11*i,.46,(-.3,.3,0,0)[i])
pose(F,pop(760),7.6,.3)
for a,f in((8,1046.5),(9,1318.5)):pose(F,coup(85,.3),a,.45);pose(F,cloche(f),a+.02,.13);pose(F,cloche(f*1.5),a+.10,.13)
for i in range(8):pose(F,bois(392*2**(i*1.5/12)),10+.25*i,.36,-.35+.1*i)
pose(F,vent(.4,600,5000,.8),11.65,.35)
for i in range(4):pose(F,bois(210),12.22+.75*i,.30,-.2);pose(F,vent(.42,350,3600,.6),12.32+.75*i,.40)
for i in range(9):pose(F,cloche(1174.7*2**([0,2,4,7,9,12,14,16,19][i]/12),.6),15.3+.11*i,.045,-.4+.1*i)
t=T(1.8);gr=np.sin(2*np.pi*np.cumsum(46+20*(t/1.8)**2)/SR)*(t/1.8)**2*.5;pose(F,gr,16.18,.5);pose(F,vent(1.8,200,1500,.97),16.18,.35)
b=coup(48,.7,1.5);b[:int(.09*SR)]+=.9*filt(r.normal(size=int(.09*SR)),2600)*np.exp(-T(.09)*45);pose(F,rev(b,.55),17.995,.62)
t=T(.42);pose(F,filt(filt(r.normal(size=len(t)),2300,'high'),8500)*(np.minimum(t/.06,1)*np.exp(-np.maximum(t-.12,0)*13)),18.22,.13)
pose(F,rev(pop(480,.12),.3),19.0,.30);pose(F,rev(cloche(1568,.9),.4),19.25,.05)
for i in range(3):pose(F,coup(85,.3),20+.5*i,.4);pose(F,pop(460+90*i),20.01+.5*i,.25)
pose(F,vent(.3,900,5000,.4),21.68,.25);pose(F,pop(380,.14),21.87,.32)
for i in range(7):t=T(.045);pose(F,(filt(r.normal(size=len(t)),[1500,5200],'band')*1.5*np.exp(-t*120)+.5*np.sin(2*np.pi*(190+8*i)*t)*np.exp(-t*90)),22.25+.125*i,.55,-.3+.1*i)
pose(F,pop(620,.12),23.27,.34);pose(F,cloche(1318.5,.7),23.3,.08);pose(F,vent(.4,4000,500,.4),24.38,.3);pose(F,pop(340,.16),24.58,.34)
q=np.ones(N);q[int(18*SR):int(20*SR)]=0
x=M*.80+F*1.0;x/=1;pk=np.abs(x).max(1)
# limiteur doux
g=np.minimum(1,.80/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(pk,(240,239)),480).max(1),1e-6));g=np.convolve(np.pad(g,120,mode='edge'),np.ones(241)/241,'valid')
x=x*g[:,None];wavfile.write(sys.argv[1],SR,(np.clip(x,-.97,.97)*32767).astype('i2'))
for n,B in(('musique',M),('bruitages',F),('total',x)):print(n,[int(20*np.log10(np.sqrt(np.mean(B[i*SR:(i+1)*SR]**2))+1e-6)) for i in range(25)])
