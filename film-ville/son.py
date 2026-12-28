"""Bande-son de « La fenêtre » : « Uprising » (Scott Buckley, CC BY 4.0), un seul extrait sans raccord, + bruitages fabriqués ici. son.py sortie.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;DUR=40;N=SR*DUR;r=np.random.default_rng(4);B=13.
x=wavfile.read('/tmp/claude-0/s/902918356511/scratchpad/son/upr.wav')[1].astype('f4')/32768;a=round((126.95-B)*SR);M=x[a:a+N].copy()
for q in range(0,DUR,2):print(q,round(20*np.log10(np.sqrt((M[q*SR:(q+2)*SR]**2).mean())+1e-9)),end=' | ')
M[:int(1.5*SR)]*=np.linspace(0,1,int(1.5*SR))[:,None];f=int(3.2*SR);M[-f:]*=np.linspace(1,0,f)[:,None]**1.3
F=np.zeros((N,2));filt=lambda y,b,t='low':sosfilt(butter(2,b,t,fs=SR,output='sos'),y,axis=0)
def pose(y,t,g,p=0):
    i=int(t*SR);y=y if y.ndim==2 else np.stack([y,y],1);n=min(len(y),N-i);F[i:i+n]+=(y*g*np.array([1-max(p,0),1+min(p,0)]))[:n]
T=lambda d:np.arange(int(d*SR))/SR;br=lambda d:r.normal(size=(int(d*SR),2))
pose(filt(br(.03),[900,5000],'band')*np.exp(-T(.03)*160)[:,None],.2,.5);t=T(1.2);pose(np.sin(2*np.pi*95*t)*np.exp(-t*4)*np.minimum(1,t/.01),.22,.12)      # l'interrupteur
t=T(4.2);pose(filt(br(4.2),[90,700],'band')*(np.sin(np.pi*np.minimum(1,t/4.2)**1.6)**2)[:,None],6.2,.30)      # la caméra monte
def surgit(a,n,g,p0=0):      # un mot sort de terre : grondement puis coups, lettre après lettre
    t=T(1.9);pose(np.sin(2*np.pi*(44*t+7*(1-np.exp(-t*11))))*np.exp(-t*2.4)*np.minimum(1,t/.003),a,.40*g);pose(filt(br(1.9),[60,500],'band')*(np.minimum(1,t/.04)*np.exp(-t*2.2))[:,None],a,.42*g)
    for j in range(n):t=T(.4);pose(np.sin(2*np.pi*(120+9*j)*t)*np.exp(-t*15)*np.minimum(1,t/.002),a+.07*j+.10,.13*g,(j/(n-1)-.5)*.9)
for a,n,g in((13,4,1.2),(17,4,.8),(17.5,9,.7),(19.5,7,.8),(22,8,.8)):surgit(a,n,g)
t=T(3.6);pose(filt(br(3.6),[150,1800],'band')*(np.sin(np.pi*t/3.6)**2)[:,None],27.2,.20)      # on s'envole
for i in range(46):t=T(.7);h=r.choice([1318.5,1568,1975.5,2349.3,2637]);pose(np.sin(2*np.pi*h*t)*np.exp(-t*9)*np.minimum(1,t/.004),28.8+3.3*(i/46)+r.uniform(0,.05),.016,r.uniform(-.8,.8))      # les lumières
t=T(3);pose(np.sin(2*np.pi*(40*t+6*(1-np.exp(-t*10))))*np.exp(-t*1.7)*np.minimum(1,t/.003),34.4,.30)
y=M*.92+F;L=int(.005*SR);p=np.abs(y).max(1);g=np.minimum(1,.80/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(p,(L,L-1)),2*L).max(1),1e-6));k=2*(L//2)+1;g=np.convolve(np.pad(g,L//2,mode='edge'),np.ones(k)/k,'valid');print('\nréduction',20*np.log10(g.min()))
wavfile.write(sys.argv[1],SR,(np.clip(y*g[:,None],-.97,.97)*32767).astype('i2'))
