"""Bande-son du voyage : « Uprising » (Scott Buckley, CC BY 4.0), un seul extrait sans raccord, + bruitages fabriqués ici. son.py sortie.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;DUR=51;N=SR*DUR;r=np.random.default_rng(4);B=40.      # l'explosion de la musique = la boule prend sa place
x=wavfile.read('/tmp/claude-0/s/902918356511/scratchpad/son/upr.wav')[1].astype('f4')/32768;a=round((126.95-B)*SR);M=x[a:a+N].copy()
for q in range(0,DUR,3):print(q,round(20*np.log10(np.sqrt((M[q*SR:(q+3)*SR]**2).mean())+1e-9)),end=' | ')
f=int(1.2*SR);M[:f]*=np.linspace(0,1,f)[:,None];f=int(3.5*SR);M[-f:]*=np.linspace(1,0,f)[:,None]**1.3
F=np.zeros((N,2));filt=lambda y,b,t='low':sosfilt(butter(2,b,t,fs=SR,output='sos'),y,axis=0);T=lambda d:np.arange(int(d*SR))/SR;br=lambda d:r.normal(size=(int(d*SR),2))
def pose(y,t,g,p=0):
    i=int(t*SR);y=y if y.ndim==2 else np.stack([y,y],1);n=min(len(y),N-i);F[i:i+n]+=(y*g*np.array([1-max(p,0),1+min(p,0)]))[:n]
def nappe(t0,d,bande,g,batt=.4):t=T(d);e=np.minimum(1,np.minimum(t,d-t)/.9)*(1-batt+batt*np.sin(2*np.pi*.31*t+1)**2);pose(filt(br(d),bande,'band')*e[:,None],t0,g)
def note(h,t0,g,p=0,c=4.):t=T(1.2);pose((np.sin(2*np.pi*h*t)+.25*np.sin(4*np.pi*h*t))*np.exp(-t*c)*np.minimum(1,t/.004),t0,g,p)
def grave(t0,g,h=44):t=T(2.4);pose(np.sin(2*np.pi*(h*t+7*(1-np.exp(-t*11))))*np.exp(-t*2.2)*np.minimum(1,t/.003),t0,g)
for i in range(3):[note(h,.25+.42*i,.05,0,2.6) for h in((659.3,830.6),(554.4,698.5),(440,554.4))[i]]      # le carillon du lycée
nappe(0,12.3,[250,1400],.05);nappe(11.8,4,[180,900],.16,.7);nappe(15,4.3,[1200,5200],.06,.8);nappe(19,5.6,[90,700],.17,.7);nappe(33.6,8,[120,800],.10,.6)      # ville, vent du désert, herbes, mer, altitude
t=T(1.15);pose(filt(br(1.15),[70,420],'band')*np.sin(np.pi*t/1.15)[:,None]**.6,9.9,.32);grave(10.98,.60,48);pose(filt(br(.5),[90,900],'band')*np.exp(-T(.5)*11)[:,None],10.98,.8)      # la porte glisse, puis claque
note(880,14.2,.035,.4);[note(r.choice([659.3,784,987.8,1174.7]),15.4+2.8*(i/22)+r.uniform(0,.05),.018,r.uniform(-.8,.8),6) for i in range(22)]
[note(r.choice([1318.5,1568,1975.5,2349.3]),19.6+3.4*(i/52)+r.uniform(0,.05),.014,r.uniform(-.9,.9),8) for i in range(52)]
for i in range(16):note([329.6,392,440,493.9,587.3,659.3,784,880][i%8]*(1 if i<8 else 2),25.5+.5*i,.075,(-1)**i*.25,5);t=T(.16);pose(np.sin(2*np.pi*150*t)*np.exp(-t*32),25.5+.5*i,.20)      # une marche, une note
for i in range(26):note(r.choice([329.6,392,493.9]),35.9+3.5*i/26,.026,r.uniform(-.8,.8),9)
grave(40,.45,40);[note(h,40.02,.05,0,1.8) for h in(659.3,987.8,1318.5)]
y=M*.95+F;L=int(.005*SR);p=np.abs(y).max(1);g=np.minimum(1,.80/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(p,(L,L-1)),2*L).max(1),1e-6));k=2*(L//2)+1;g=np.convolve(np.pad(g,L//2,mode='edge'),np.ones(k)/k,'valid');print('\nréduction',20*np.log10(g.min()))
wavfile.write(sys.argv[1],SR,(np.clip(y*g[:,None],-.97,.97)*32767).astype('i2'))
