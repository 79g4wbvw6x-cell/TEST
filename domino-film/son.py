"""Bande-son : Grieg, « Hall of the Mountain King » (Kevin MacLeod, incompetech.com, CC BY 4.0) calé sur les chutes + bruitages synthétisés ici. son.py sortie.wav"""
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import temps as T_
SR=48000;N=int(T_.FIN*SR);Z='/tmp/claude-0/s/902918356511/scratchpad/son/grieg/roi.mp3';r=np.random.default_rng(5)
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',Z,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype('f8')
T=lambda s:np.arange(int(s*SR))/SR
filt=lambda x,f,t='low',o=2:sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
def pose(B,x,t,g=1,pan=0):
    i=int(round(t*SR));x=np.atleast_2d(x.T).T;x=x if x.shape[1]==2 else np.hstack([x*(1-max(0,pan)),x*(1+min(0,pan))]);i0=max(0,-i);n=min(len(x)-i0,N-max(i,0))
    if n>0:B[max(i,0):max(i,0)+n]+=g*x[i0:i0+n]
M=np.zeros((N,2));AV=.022      # on coupe juste avant l'attaque du temps, raccords de 20 ms
for (a,b,t),g in zip(T_.COUPES,(2.7,1.25,1.25,1.35)):
    x=m[int((a-AV)*SR):int((b-AV+.02)*SR)].copy();n=int(.02*SR);q=np.sin(np.linspace(0,np.pi/2,n))[:,None]
    x[:n]*=q;x[-n:]*=q[::-1];e=np.linspace(0,1,len(x))[:,None];pose(M,x*(g*(1+.12*e)),t-AV)
F=np.zeros((N,2))
salle=filt(r.normal(size=(int(4.5*SR),2)),1800)*np.exp(-T(4.5)*1.35)[:,None]*np.minimum(1,T(4.5)/.03)[:,None];salle/=np.sqrt((salle**2).sum(0))
rev=lambda x,w:np.pad(x,((0,len(salle)-1),(0,0)))+w*fftconvolve(x,salle,axes=0)
S2=lambda x:np.repeat(x[:,None],2,1)
def pierre(f,d,br):      # deux blocs de pierre qui se touchent : partiels inharmoniques + grain du contact
    t=T(d);x=sum(a*np.sin(2*np.pi*f*q*t+q)*np.exp(-t*(5.+2.2*q)/d) for q,a in((1,1),(1.52,.6),(2.31,.45),(3.17,.28),(4.63,.16)));n=filt(r.normal(size=len(t)),[min(9000,f*2),min(16000,f*7+900)],'band');return (x+br*n*np.exp(-t*(9/d+30)))*np.minimum(1,t/.0006)
for i,t in enumerate(T_.TI[1:]):      # le choc de i sur i+1 : de plus en plus grave et long
    u=i/27;f=3400*(46/3400)**u;d=.07+1.5*u**2;x=S2(pierre(f,d,.9));pose(F,rev(x,.10+.5*u) if u>.35 else x,t,.13+.15*u**1.5,.3*(1-u))
x=pierre(3900,.06,.7);pose(F,x,T_.T0-.012,.12)
t=T(1.3);y=filt(r.normal(size=len(t)),[900,3200],'band')*(t/1.3)**2*(.7+.3*np.sin(2*np.pi*13*t*(1+t)));pose(F,y,.2,.035)      # le point de lumière roule
# le géant : la pierre gémit en basculant, puis l'impact
D=T_.TF-T_.ROUL;t=T(D);gr=filt(r.normal(size=(len(t),2)),[28,170],'band')*((t/D)**2.2)[:,None]*3.;pose(F,gr,T_.ROUL,.5)
t=T(4.);bm=np.sin(2*np.pi*(34*t+9*(1-np.exp(-t*9))))*np.exp(-t*1.5)+.6*np.sin(2*np.pi*(61*t+7*(1-np.exp(-t*20))))*np.exp(-t*3.2);bm=S2(np.tanh(1.7*bm))+filt(r.normal(size=(len(t),2)),420)*np.exp(-t*5)[:,None]*2.4;pose(F,rev(bm*np.minimum(1,t/.002)[:,None],.5),T_.TF-.004,.52)
t=T(8.);ec=filt(r.normal(size=(len(t),2)),[500,5200],'band')*(np.minimum(1,t/.35)*np.exp(-t*.75))[:,None];pose(F,ec,T_.TF+.03,.16)      # les embruns
# l'air et l'eau, très bas
t=T(T_.FIN);k=len(t);av=filt(r.normal(size=(k,2)),[180,900],'band')*(.6+.4*np.sin(2*np.pi*t/7.3))[:,None];pose(F,av*(np.interp(t,[0,1.4,2.2,20.7,22.,27.2,T_.FIN],[.8,1,.25,.25,1.1,1,0]))[:,None],0,.035)
pose(F,rev(S2(pierre(3400,.09,.9)),.35),24.0,.17)      # « Il en faut un premier. » : le tout petit tic du début
pose(F,rev(S2(pierre(2500,.10,.9)),.35),24.5,.17)
x=M*.72+F;L=int(.005*SR);p=np.abs(x).max(1);g=np.minimum(1,.72/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(p,(L,L-1)),2*L).max(1),1e-6));g=np.convolve(np.pad(g,L//2,mode='edge'),np.ones(2*(L//2)+1)/(2*(L//2)+1),'valid')
x=x*g[:,None];wavfile.write(sys.argv[1],SR,(np.clip(x,-.97,.97)*32767).astype('i2'))
for n,B in(('musique',M*.72),('bruitages',F),('total',x)):print(n,[int(20*np.log10(np.sqrt(np.mean(B[i*SR:(i+1)*SR]**2))+1e-6)) for i in range(int(T_.FIN))])
print('réduction max',round(20*np.log10(g.min()),1))
