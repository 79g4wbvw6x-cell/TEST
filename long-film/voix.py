"""Pose la voix off sur la bande-son du long film. voix.py voix.mp3 film.wav sortie.wav"""
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype('f8')
_,b=wavfile.read(sys.argv[2]);b=b.astype('f8')/(32768 if b.dtype.kind=='i' and b.dtype.itemsize==2 else 2147483648 if b.dtype.kind=='i' else 1)
# (début et fin approchés dans la voix, place dans le film)
P=[(0,3.95,1.9),(4.12,5.72,7.5),(5.86,7.50,12.0),(7.50,11.85,18.8),(12.10,13.72,28.1),(13.80,17.62,34.8),(17.72,20.02,45.4),(20.12,23.88,53.5),(23.90,26.40,58.6),(26.40,30.50,61.4),(30.55,31.70,69.2),(31.78,33.42,78.2),(33.54,34.52,88.2),(34.56,35.66,107.3),(35.70,37.40,116.0)]
en=np.convolve(v**2,np.ones(1440)/1440,'same')
def creux(t,r=.14):      # on coupe toujours dans le silence le plus proche
    a,z=max(0,int((t-r)*SR)),min(len(v),int((t+r)*SR));return a+int(np.argmin(en[a:z])) if t>0 else 0
v=sosfilt(butter(2,85,'high',fs=SR,output='sos'),v);v=v+.35*sosfilt(butter(2,2200,'high',fs=SR,output='sos'),v)
V=np.zeros(len(b)+3*SR);G=np.zeros(len(b))
for a,z,t in P:
    i,j=creux(a),creux(min(z,len(v)/SR-.01));x=v[i:j].copy();e=np.sqrt(np.maximum(fftconvolve(x**2,np.hanning(4800)/np.hanning(4800).sum(),'same'),0))+1e-5
    act=e>e.max()*.12;x*=.105/np.sqrt((x[act]**2).mean());e=e*.105/np.sqrt((v[i:j][act]**2).mean());x*=np.minimum(1.6,np.maximum(e,.03)/.105)**-.38      # les mots faibles remontent un peu
    fort=t in(45.4,88.2,107.3);x*=1.3 if fort else 1;n=int(.02*SR);x[:n]*=np.linspace(0,1,n);x[-n*3:]*=np.linspace(1,0,n*3);k=int(t*SR);V[k:k+len(x)]+=x;G[max(0,k-int(.25*SR)):k+len(x)]=1.35 if fort else 1;print('%5.1f -> %5.1f  (%.2f-%.2f)'%(t,t+len(x)/SR,i/SR,j/SR))
q=int(.45*SR);w=np.hanning(q);G=np.clip(fftconvolve(G,w/w.sum(),'same'),0,1.35)[:,None]
r=np.random.default_rng(1);tt=np.arange(int(1.1*SR))/SR;ir=sosfilt(butter(2,[300,5200],'band',fs=SR,output='sos'),r.normal(size=(len(tt),2)),axis=0)*np.exp(-tt*5.5)[:,None];ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(V,ir[:,c])[:len(b)] for c in(0,1)],1);V=V[:len(b)]
med=sosfiltfilt(butter(2,[1100,6500],'band',fs=SR,output='sos'),b,axis=0)
B=(b-med*(.45*G))*(1-.42*G)      # la musique s'efface doucement, surtout là où vit la voix
x=B+V[:,None]+.13*rv;pk=np.abs(x).max(1);g=np.minimum(1,.84/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(pk,(240,239)),480).max(1),1e-6));g=np.convolve(np.pad(g,120,mode='edge'),np.ones(241)/241,'valid');x*=g[:,None]
f=lambda y:sosfilt(butter(2,[1000,6000],'band',fs=SR,output='sos'),y,axis=0)
a_,b_=f(V),f(B.mean(1));
for _,_,t in P:s=slice(int(t*SR),int((t+1.4)*SR));print('voix/fond à %.1f s : %+.1f dB'%(t,10*np.log10((a_[s]**2).mean()/(b_[s]**2).mean())))
wavfile.write(sys.argv[3],SR,(x*32767).astype('i2'))
