"""Bande-son du film : « Uprising » (Scott Buckley, CC BY 4.0) + bruitages fabriqués ici. son_film.py musique.wav son.wav sortie.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;DUR=45;N=SR*DUR;r=np.random.default_rng(4);B=33.;x=wavfile.read(sys.argv[1])[1].astype('f4')/32768;a=round((126.95-B)*SR);M=x[a:a+N].copy()
for q in range(0,DUR,3):print(q,round(20*np.log10(np.sqrt((M[q*SR:(q+3)*SR]**2).mean())+1e-9)),end=' | ')
t=np.arange(N)/SR;M*=np.interp(t,[0,.8,1.0,4.8,7.4,8.4,42.2,45],[0,.35,.12,.45,.75,1,1,0])[:,None];F=np.zeros((N,2));V=np.zeros((N,2));h=wavfile.read(sys.argv[2])[1].astype('f4')/32768;F[:len(h)]+=h
T=lambda d:np.arange(int(d*SR))/SR;br=lambda d:r.normal(size=(int(d*SR),2));filt=lambda y,b,k='band':sosfilt(butter(2,b,k,fs=SR,output='sos'),y,axis=0)
def pose(y,t,g,p=0,rev=.35):
    i=int(t*SR);y=y if y.ndim==2 else np.stack([y,y],1);n=min(len(y),N-i);z=(y*g*np.array([1-max(p,0),1+min(p,0)]))[:n];F[i:i+n]+=z;V[i:i+n]+=z*rev
def nappe(t0,d,b,g,bat=.4):t=T(d);e=np.minimum(1,np.minimum(t,d-t)/.9)*(1-bat+bat*np.sin(2*np.pi*.31*t+1)**2);pose(filt(br(d),b)*e[:,None],t0,g)
def note(h,t0,g,p=0,c=4.):t=T(1.4);pose((np.sin(2*np.pi*h*t)+.25*np.sin(4*np.pi*h*t))*np.exp(-t*c)*np.minimum(1,t/.004),t0,g,p,.9)
def grave(t0,g,h=44):t=T(2.4);pose(np.sin(2*np.pi*(h*t+7*(1-np.exp(-t*11))))*np.exp(-t*2.2)*np.minimum(1,t/.003),t0,g)
def souffle(t0,d,b,g,pic=.6):t=T(d)/d;e=np.where(t<pic,(t/pic)**2.2,((1-t)/(1-pic))**1.5);pose(filt(br(d),b)*e[:,None],t0,g)
souffle(7.5,1.3,[150,1500],.30,.7);nappe(8.4,6.4,[1200,5200],.055,.8);nappe(8.4,6.4,[120,700],.06)
for i in range(26):      # oiseaux du matin
    f0=r.uniform(2600,4300);t=T(r.uniform(.05,.11));pose(np.sin(2*np.pi*(f0*t+r.uniform(-2500,2500)*t*t))*np.sin(np.pi*t/t[-1]),8.8+r.uniform(0,4.6),.012,r.uniform(-.9,.9),1.5)
souffle(13.5,2.9,[140,1800],.34,.55)
for i in range(60):note(r.choice([1318.5,1568,1975.5,2349.3]),16.7+2.6*(i/60)**.8+r.uniform(0,.05),.013,r.uniform(-.9,.9),8)
souffle(20.0,1.7,[160,2400],.36,.85)
for i in range(12):note([329.6,392,440,493.9,587.3,659.3,784,880][i%8]*(1 if i<8 else 2),22.5+.5*i,.07,(-1)**i*.25,5);t=T(.16);pose(np.sin(2*np.pi*150*t)*np.exp(-t*32),22.5+.5*i,.20)
souffle(28.2,1.4,[120,1300],.34,.6);grave(33,.45,40);[note(q,33.02,.05,0,1.8) for q in(659.3,987.8,1318.5)]
for i in range(26):note(r.choice([329.6,392,493.9,659.3]),33.2+1.6*i/26,.02,r.uniform(-.8,.8),7)
souffle(36.5,2.4,[180,2600],.34,.7)
for i in range(27):note(r.choice([784,987.8,1174.7,1568]),38.0+.8*i/27,.03,r.uniform(-.7,.7),9)
grave(39.75,.42,42);[note(q,39.76+.03*i,.05,0,1.5) for i,q in enumerate((493.9,659.3,987.8,1318.5))]
t=T(2.6);R=filt(br(2.6),[90,5200])*np.exp(-t*2.6)[:,None];R/=np.sqrt((R**2).sum(0));y=M*.95+F+fftconvolve(V,R,axes=0)[:N]*.5
L=int(.005*SR);p=np.abs(y).max(1);g=np.minimum(1,.80/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(p,(L,L-1)),2*L).max(1),1e-6));k=2*(L//2)+1;g=np.convolve(np.pad(g,L//2,mode='edge'),np.ones(k)/k,'valid');print('\nréduction',20*np.log10(g.min()));wavfile.write(sys.argv[3],SR,(np.clip(y*g[:,None],-.97,.97)*32767).astype('i2'))
