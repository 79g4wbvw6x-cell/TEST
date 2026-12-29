"""Bande-son finale : « Wayfarer » (Scott Buckley, CC BY 4.0) + uniquement de vrais enregistrements (Epidemic Sound). La vie est derrière la porte ; à la fin, la serrure s'ouvre. [VOIX=voix.wav] son_final.py musique.wav dossier_sons sortie.wav début gains"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfiltfilt,fftconvolve
SR=48000;DUR=45;N=SR*DUR;B=33.;T0=float(sys.argv[4]) if len(sys.argv)>4 else 126.95;G=[float(v) for v in sys.argv[5].split(',')] if len(sys.argv)>5 else [1,1];r=np.random.default_rng(4);t=np.arange(N)/SR
x=wavfile.read(sys.argv[1])[1].astype('f4')/32768;a=round((T0-B)*SR);x=np.pad(x,((max(0,-a),0),(0,0)));a=max(0,a);M=x[a:a+N].copy();M*=np.interp(t,[0,B-.3,B,DUR],[G[0],G[0],G[1],G[1]])[:,None];bas=lambda z,f,o=4:sosfiltfilt(butter(o,f,'low',fs=SR,output='sos'),z,axis=0)
porte=np.interp(t,[0,.25,.95,4.45,4.85],[1,.9,0,0,1])[:,None]      # 1 : la porte est ouverte ; 0 : on entend à travers le bois
M=M*porte+bas(M,330)*(1-porte)*1.5
M*=np.interp(t,[0,.8,.98,1.7,4.4,4.8,7.4,8.4,9.2,13.4,14.6,22,23,27.5,28.5,32.45,32.8,32.99,33.02,42.2,45],[.42,.36,.10,.30,.40,.50,.70,.75,.62,.66,.92,.92,.78,.78,.95,.95,.42,.36,1,.95,0])[:,None]
Q={};F=np.zeros((N,2));E=np.zeros((N,2));PIC=[]
def son(n):
    if n not in Q:Q[n]=wavfile.read(f'{sys.argv[2]}/{n}.wav')[1].astype('f4')/32768
    return Q[n]
db=lambda v:10**(v/20)
def pose(n,t0,niv,a=0.,b=None,fi=.01,fo=.05,caler=False,pan=0,vit=None,piece=0.,sourd=None,vol=None):      # niveau = crête visée en décibels ; caler : le point le plus fort tombe à t0
    y=son(n)[int(a*SR):int(b*SR) if b else None].copy()
    if vit:y=resample_poly(y,vit[0],vit[1],axis=0)
    if sourd:y=bas(y,sourd)
    if vol:y*=np.interp(np.linspace(0,1,len(y)),np.linspace(0,1,len(vol)),vol)[:,None]
    e=np.abs(y).max(1);y*=db(niv)/max(np.percentile(e,99.9),1e-5);k=min(len(y),int(fi*SR));y[:k]*=np.linspace(0,1,k)[:,None]**1.5;k=min(len(y),int(fo*SR));y[-k:]*=np.linspace(1,0,k)[:,None]**1.5
    i=int(t0*SR)
    if caler:c=np.convolve(np.abs(y).mean(1),np.ones(480)/480,'same');i-=int(c.argmax())
    if i<0:y=y[-i:];i=0
    n_=min(len(y),N-i);p_=np.interp(np.linspace(0,1,len(y)),[0,1],pan)[:,None] if isinstance(pan,tuple) else np.full((len(y),1),pan);y=(y*np.hstack([1-np.maximum(p_,0),1+np.minimum(p_,0)]))[:n_];F[i:i+n_]+=y;E[i:i+n_]+=y*piece
def nappe(n,t0,t1,niv,a,fi=.6,fo=.6,**k):pose(n,t0,niv,a,a+t1-t0,fi,fo,**k)
def coups(n,seuil,ecart):      # retrouve chaque choc dans un enregistrement
    y=np.abs(son(n)).max(1);e=np.convolve(y,np.ones(240)/240,'same');L=[];i=0;s=seuil*e.max()
    while i<len(e):
        if e[i]>s:j=i+int(e[i:i+2400].argmax());L.append(j/SR);i=j+int(ecart*SR)
        else:i+=1
    return L
# 1. la porte
pose('creak',0,-13,2.95,4.0,.05,.10,piece=.3);pose('slam',.95,-2.5,0,None,.01,.4,True,piece=.5);pose('verrou',1.10,-11,0,None,.002,.3,piece=.6)
nappe('murmure',0,1.0,-13,18,.02,.06);nappe('murmure',.9,4.9,-20,19,.1,.4,sourd=420)      # on parle là-dedans, sans toi;pose('boom',.62,-17,0,2.2,.02,1.4)
pose('creak',1.75,-24,6.2,8.2,.3,.6);nappe('hall',0,3.6,-34,10)
# 2. la serrure : on passe au travers, les voix s'ouvrent, puis se taisent devant la place vide
nappe('murmure',4.5,7.5,-19,23,.25,.5,vol=(1,1,.75,.4,.12,0),piece=.2)
#, la grande salle, le velours
pose('whoosh',4.62,-7,0,None,.05,.3,True);nappe('hall',4.5,8.5,-25,20,.5,.3);pose('whoosh2',8.30,-11,0,None,.05,.2,True);pose('velours',7.75,-19,8,9.1,.3,.3)
# 3. le champ
nappe('champ',8.35,15.6,-22,12,.25,1.4,sourd=6000);nappe('herbe',8.35,15.2,-15,9.5,.25,1.2,sourd=7500);pose('whoosh',14.75,-10,0,None,.05,.4,True);nappe('alti',13.6,17.4,-15,2.5,.9,1.2)
nappe('alouette',8.7,14.9,-17,33,.5,1.2,pan=.35);nappe('ailes',12.5,15.3,-15,0,.9,.7,vol=(.25,.6,1,.8,.3),pan=(-.75,.7))
# 4. la France s'allume, on plonge
pose('lueur',16.7,-20,0,3.0,.02,.5,pan=-.2);pose('lueur',18.1,-19,4.6,8,.02,.5,pan=.25);pose('lueur',19.2,-18,0,2.5,.02,.5);pose('whoosh',21.35,-8,0,None,.05,.4,True)
# chaque jeune qui s'allume : un vrai verre qu'on effleure, accordé sur la musique, de plus en plus nombreux
ACCORD=(2,7,11,14,19,21,23);VERRES=((.30,958),(9.43,602),(17.68,602),(21.71,958));NOTES=[440*2**(k/12) for k in ACCORD]
for i in range(34):
    a_,f_=VERRES[int(r.integers(4))];c_=[n for n in NOTES if .72<n/f_<1.9];k_=c_[int(r.integers(len(c_)))]/f_;pose('verre',16.35+3.3*(i/33)**.62+r.uniform(-.03,.03),-22+4*(i/33)+r.uniform(-3,1),a_-.004,a_+1.5,.002,1.1,pan=r.uniform(-.8,.8),vit=(100,int(round(100*k_))),piece=.5)
# 5. l'escalier : un vrai rebond par marche
nappe('hall',21.5,29.2,-28,30);pose('roule',21.65,-20,.4,1.1,.05,.2);C=coups('rebond',.35,.30);print('rebonds',len(C))
for i in range(12):c=C[i%len(C)];pose('rebond',22.5+.5*i,-9-(i%2)*1.5,max(0,c-.05),c+.38,.01,.2,True,pan=(-1)**i*.12,piece=.25)
for i in range(2,12):      # les autres montent aussi, de plus en plus nombreux
    for q in range(1+i//3):c=C[int(r.integers(len(C)))];pose('rebond',22.5+.5*i+r.uniform(.12,.40),-20+.5*i+r.uniform(-2,1),max(0,c-.05),c+.38,.01,.2,True,pan=float(r.choice([-1,1])*r.uniform(.45,.85)),vit=(100,int(r.integers(88,125))),piece=.5)
# derrière chaque mission, son bruit : la salle du conseil, le papier du vote, le clocher
nappe('murmure',23.75,24.95,-22,5,.3,.35,piece=.5);nappe('papier',24.95,25.6,-20,1.4,.05,.3,pan=.2);nappe('cloche',25.75,28.2,-18,4.55,.02,1.4,sourd=2600,pan=-.3);nappe('ailes',27.1,28.9,-22,7,.4,.6,sourd=5000,pan=(-.2,.4),piece=.4)
pose('roule',28.0,-20,.4,1.6,.1,.4);pose('whoosh2',29.0,-10,0,None,.05,.2,True)
# 6. la dernière place
nappe('hall',29.0,38.6,-24,40);nappe('murmure',29.1,32.95,-20,34,.4,.12,piece=.25);nappe('papier',30.45,31.9,-25,2.0,.2,.5,pan=(-.4,.4),piece=.3)      # tout le monde se tait quand tu t'assois
pose('roule',29.4,-18,.3,2.6,.3,.5,vit=(4,3));pose('whoosh2',32.75,-20,0,None,.05,.2,True);pose('siege',33.0,-7,0,None,.02,.1,True,piece=.35);pose('rebond',33.0,-9,max(0,C[0]-.05),C[0]+.4,.01,.2,True);pose('boom',32.72,-11,0,5,.02,2)
for q,(dt,n_) in enumerate(((.10,-13),(.42,-18),(.80,-22),(1.2,-25))):pose('inter',33+dt,n_,0,3,.002,.8,pan=(-1)**q*.3)
pose('lueur',33.25,-23,0,3,.02,.6)
# 7. l'envol et le logo
pose('air',37.0,-10,2.9,6.0,.1,.4,True,pan=-.25);pose('air',37.75,-9,6.3,9.3,.1,.4,True,pan=.25);pose('air',38.45,-12,9.5,12.6,.1,.4,True);pose('inter',36.95,-16,0,3,.002,.8);G=coups('billes',.25,.09);print('billes',len(G))
for i in range(27):c=G[int(r.integers(len(G)))];pose('billes',37.95+.85*(i/26)**.8,-21,max(0,c-.01),c+.09,.003,.05,True,pan=r.uniform(-.6,.6))
pose('inter',39.42,-12,0,4,.002,1);pose('boom',39.45,-13,0,5,.02,2.5);pose('lueur',39.95,-22,4.6,8,.02,.6);nappe('hall',39,45,-32,50,.5,2)
pose('verrou',43.95,-13,0,None,.002,.3,piece=.8)      # la même serrure qu'au début : cette fois, elle s'ouvre
t_=np.arange(int(2.4*SR))/SR;RI=bas(r.normal(size=(len(t_),2)),4200,2)*np.exp(-t_*3.1)[:,None]*np.minimum(1,t_/.015)[:,None];RI/=np.sqrt((RI**2).sum(0));F+=fftconvolve(E,RI,axes=0)[:N]*.55
e=np.abs(F).max(1);k=4800;e=np.convolve(np.lib.stride_tricks.sliding_window_view(np.pad(e,(k//2,k//2-1)),k).max(1) if False else e,np.ones(k)/k,'same');y=M*(1-np.minimum(.45,e*1.6))[:,None]+F
import os
R=lambda z,a,b:round(float(20*np.log10(np.sqrt((z[int(a*SR):int(b*SR)]**2).mean())+1e-9)),1)
if os.environ.get('VOIX'):      # la voix off : chaque phrase est posée sur sa scène, la musique s'efface doucement dessous
    v=wavfile.read(os.environ['VOIX'])[1].astype('f4')/32768;VO=np.zeros(N);W=np.zeros(N);v=bas(v,6500,1)*.3+v*.7;v=v+.25*(bas(v,260,2)-bas(v,95,2));v=np.tanh(v*2.2/max(1e-6,np.abs(v).max()))*np.abs(v).max()/np.tanh(2.2)
    # début et fin dans l'enregistrement, moment dans le film, niveau, résonance de la pièce
    PH=((.07,.86,1.48,1,.10),(.88,2.08,2.40,1,.10),(2.12,3.26,5.72,.97,.16),(3.28,4.59,9.28,1,.02),(4.585,5.53,11.82,1,.02),(5.54,8.63,16.50,1.05,.06),(8.63,10.29,22.55,1,.10),(10.31,11.19,26.62,1.03,.10),(11.20,11.92,27.62,1.05,.10),(11.93,12.58,29.80,1,.14),(12.61,13.60,30.55,1,.14),(13.68,14.395,33.95,1.08,.12),(14.40,15.25,34.85,1.10,.12),(15.33,16.08,40.2,1.05,.08),(16.10,17.02,41.75,1.05,.04),(17.04,17.88,42.82,1.05,.04))
    for a_,b_,t0,g_,rv in PH:
        z=v[int(a_*SR):int(b_*SR)].copy();e_=np.sqrt(np.convolve(z**2,np.ones(2400)/2400,'same'));z*=g_*.135/np.sqrt((z[e_>.02]**2).mean());k=int(.012*SR);z[:k]*=np.linspace(0,1,k);k=int(.03*SR);z[-k:]*=np.linspace(1,0,k);i=int(t0*SR);VO[i:i+len(z)]+=z;q=np.zeros(N);q[i:i+len(z)]=z*rv;W+=q
    from scipy.signal import fftconvolve
    lis=lambda a,k:fftconvolve(a,k,mode='same')
    act=(lis(np.abs(VO),np.ones(4800)/4800)>.004).astype(float);h=np.hanning(int(.45*SR));act=np.interp(t,[33.6,34,36,36.4],[1,1.22,1.22,1])*np.clip(lis((lis(act,np.ones(int(.3*SR)))>.5).astype(float),h/h.sum()),0,1)
    t_=np.arange(int(1.8*SR))/SR;ir=r.normal(size=(len(t_),2))*np.exp(-t_*4.2)[:,None]*np.minimum(1,t_/.02)[:,None];ir/=np.sqrt((ir**2).sum(0))
    from scipy.signal import fftconvolve
    k_=int(.09*SR);tp=np.arange(k_)/SR;pi=r.normal(size=(k_,2))*np.exp(-tp*42)[:,None];pi[:int(.004*SR)]=0;pi/=np.sqrt((pi**2).sum(0));P_=np.stack([VO,VO],1)+fftconvolve(np.stack([VO,VO],1),bas(pi,6000,2),axes=0)[:N]*.20+fftconvolve(np.stack([W,W],1),ir,axes=0)[:N]*1.6
    for a_,b_ in[(p[2]+.05,p[2]+p[1]-p[0]-.08) for p in PH]:
        fond=y*(1-.62*act)[:,None];print('voix %.1f s : voix %.1f, fond %.1f'%(a_,R(P_,a_,b_),R(fond,a_,b_)))
    y=y*(1-.62*act)[:,None]+P_
L=int(.005*SR);p=np.abs(y).max(1);g=np.minimum(1,.84/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(p,(L,L-1)),2*L).max(1),1e-6));k=2*(L//2)+1;g=np.convolve(np.pad(g,L//2,mode='edge'),np.ones(k)/k,'valid')
for a,b in((0,.9),(.9,1.6),(1.6,4),(4.2,5),(5,7.5),(8.5,13),(14,16),(16.7,20),(21,21.7),(22.5,28),(29.5,32),(32.9,34),(36.7,38.8),(39.4,41)):print(a,b,'musique',R(M,a,b),'bruitages',R(F,a,b))
print('réduction',round(20*np.log10(g.min()),1));wavfile.write(sys.argv[3],SR,(np.clip(y*g[:,None],-.97,.97)*32767).astype('i2'))
