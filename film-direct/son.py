"""Bande-son du film en direct : « Uprising » (Scott Buckley, CC BY 4.0) + bruitages fabriqués ici. son.py sortie.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;DUR=48.;N=int(SR*DUR);r=np.random.default_rng(4)
x=wavfile.read('/tmp/claude-0/s/902918356511/scratchpad/son/upr.wav')[1].astype('f4')/32768;m=x.mean(1)
e=np.array([np.sqrt((m[int((a-.0)*SR):int((a+.25)*SR)]**2).mean()) for a in np.arange(124.45,131,.5)]);k=int(np.argmax(e[1:]/e[:-1]))+1;D=124.45+.5*k;print('explosion',D,(20*np.log10(e)).round(0))
seg=lambda a,b:x[round(a*SR):round(a*SR)+round((b-a)*SR)].copy()
A=seg(D-37,D-37+DUR);I=seg(.45,.45+17);n0,n1=int(14.*SR),int(16*SR);w=np.linspace(0,np.pi/2,n1-n0)[:,None];M=A.copy();M[:n0]=I[:n0]*1.25;M[n0:n1]=I[n0:n1]*1.25*np.cos(w)+A[n0:n1]*np.sin(w)
M[:int(1.*SR)]*=np.linspace(0,1,int(1.*SR))[:,None];f=int(3.*SR);M[-f:]*=np.linspace(1,0,f)[:,None]**1.3
F=np.zeros((N,2),'f4');filt=lambda y,b,t='low':sosfilt(butter(2,b,t,fs=SR,output='sos'),y,axis=0)
def pose(y,t,g,p=0):
    i=int(t*SR);y=y if y.ndim==2 else np.stack([y,y],1);n=min(len(y),N-i);F[i:i+n]+=(y*g*np.array([1-max(p,0),1+min(p,0)]))[:n]
T=lambda d:np.arange(int(d*SR))/SR;br=lambda d:r.normal(size=(int(d*SR),2))
t=T(1.6);pose(np.sin(2*np.pi*(90*t))*np.exp(-t*3)*np.minimum(1,t/.02)+.25*np.sin(2*np.pi*660*t)*np.exp(-t*4)*np.minimum(1,t/.01),.32,.16)      # la lumière s'allume
t=T(3.6);pose(filt(br(3.6),[60,420],'band')*(np.sin(np.pi*t/3.6)**.7)[:,None],8.5,.30);pose(np.sin(2*np.pi*(52+14*t)*t)*np.sin(np.pi*t/3.6),8.5,.07)      # l'ascenseur
t=T(2.2);pose(np.sin(2*np.pi*(46*t+6*(1-np.exp(-t*12))))*np.exp(-t*2.6)*np.minimum(1,t/.003),13.1,.42);pose(filt(br(2.2),260)*np.exp(-t*6)[:,None],13.1,.9)      # la porte
t=T(2.6);pose(np.sin(2*np.pi*(40*t+7*(1-np.exp(-t*11))))*np.exp(-t*2)*np.minimum(1,t/.003),4.95,.40);pose(filt(br(2.6),[120,900],'band')*np.exp(-t*3)[:,None],4.95,.25)      # la porte s'allume
for i in range(34):      # chaque marche sort, puis la bille s'y pose
    a=16+i*.5;p=.5*np.sin(i*.6)
    if i<9:t=T(1.1);pose(filt(br(1.1),[500,4200],'band')*(np.minimum(1,t/.05)*np.exp(-t*4.5))[:,None],a-min(2.9,1.55+i*.16)+.1,.10,p)
    t=T(.35);pose(np.sin(2*np.pi*(150+2.2*i)*t*(1+.12*np.exp(-t*60)))*np.exp(-t*17)*np.minimum(1,t/.0015),a,.17,p);pose(filt(br(.05),[1800,7000],'band')*np.exp(-T(.05)*90)[:,None],a,.09,p)
t=T(2.4);pose(filt(br(2.4),[200,2400],'band')*((t/2.4)**2.5)[:,None],34.6,.20)      # l'air se lève
t=T(3.5);pose(np.sin(2*np.pi*(38*t+7*(1-np.exp(-t*10))))*np.exp(-t*1.5)*np.minimum(1,t/.002),37,.45);pose(filt(br(3.5),[2500,9000],'band')*np.exp(-t*2)[:,None],37,.05)
y=M*.86+F;L=int(.005*SR);p=np.abs(y).max(1);g=np.minimum(1,.80/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(p,(L,L-1)),2*L).max(1),1e-6));g=np.convolve(np.pad(g,L//2,mode='edge'),np.ones(2*(L//2)+1)/(2*(L//2)+1),'valid');print('réduction',20*np.log10(g.min()));y=y*g[:,None]
wavfile.write(sys.argv[1],SR,(np.clip(y,-.97,.97)*32767).astype('i2'))
