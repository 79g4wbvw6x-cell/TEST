"""Son de l'accroche : grincement, choc de la porte, souffle dans la serrure, grande salle. son.py sortie.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;DUR=7.5;N=int(SR*DUR);r=np.random.default_rng(3);F=np.zeros((N,2));V=np.zeros((N,2));T=lambda d:np.arange(int(d*SR))/SR;br=lambda d:r.normal(size=(int(d*SR),2));filt=lambda y,b,t='band':sosfilt(butter(2,b,t,fs=SR,output='sos'),y,axis=0)
def pose(y,t,g,rev=.4):
    i=int(t*SR);y=y if y.ndim==2 else np.stack([y,y],1);n=min(len(y),N-i);F[i:i+n]+=y[:n]*g;V[i:i+n]+=y[:n]*g*rev
def rev(d,c):t=T(d);h=filt(br(d),[90,c])*np.exp(-t*6.9/d)[:,None];return h/np.sqrt((h**2).sum(0))
t=T(.95);pose(filt(br(.95),[60,380])*(t/.95)[:,None]**1.5,0,.55);ph=2*np.pi*np.cumsum(70+55*(t/.95)**2+9*np.sin(2*np.pi*11*t))/SR;pose(np.tanh(3*np.sin(ph))*(r.random(len(t))>.3)*np.sin(np.pi*t/.95)*.12,0,.5)      # le battant qui tourne
t=T(2.2);pose(np.sin(2*np.pi*(41*t+9*(1-np.exp(-t*16))))*np.exp(-t*3.2),.95,1.25,.8);pose(filt(br(.5),[70,1300])*np.exp(-T(.5)*15)[:,None],.95,1.7,1);pose(filt(br(.12),[900,6500])*np.exp(-T(.12)*60)[:,None],.95,.7,1)
for k,h in enumerate((311,523,871)):t=T(.8);pose(np.sin(2*np.pi*h*t)*np.exp(-t*(9+3*k)),1.02,.09,.8)      # la serrure résonne
t=T(1.1);pose(filt(br(1.1),[2200,8000])*(np.exp(-t*4)*np.minimum(1,t/.05))[:,None],1.0,.07)      # la poussière
t=T(1.9);pose(filt(br(1.9),[250,2600])*(np.sin(np.pi*(t/1.9)**2.2)**2)[:,None],3.4,.32,.3)      # on file dans la serrure
for h,g in((110,.16),(164.8,.12),(220,.10),(277.2,.075),(329.6,.06),(440,.035)):
    t=T(2.6)
    for d in(-.35,.35):pose(np.stack([np.sin(2*np.pi*(h+d)*t+q)*np.minimum(1,t/.35)**1.5 for q in(0,1)],1),4.9,g,1.2)      # la grande salle
y=F+fftconvolve(V,rev(2.8,5200),axes=0)[:N]*.55;f=int(.35*SR);y[-f:]*=np.linspace(1,0,f)[:,None];y=np.tanh(y*.95)*.86;wavfile.write(sys.argv[1],SR,(y*32767).astype('i2'));print('crête',np.abs(y).max())
