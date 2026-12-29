"""Bande-son du film : « Uprising » (Scott Buckley, CC BY 4.0) + uniquement de vrais enregistrements (Epidemic Sound). son_film.py musique.wav dossier_sons sortie.wav"""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import resample_poly
SR=48000;DUR=45;N=SR*DUR;B=33.;T0=float(sys.argv[4]) if len(sys.argv)>4 else 126.95;G=[float(v) for v in sys.argv[5].split(',')] if len(sys.argv)>5 else [1,1];r=np.random.default_rng(4);t=np.arange(N)/SR
x=wavfile.read(sys.argv[1])[1].astype('f4')/32768;a=round((T0-B)*SR);x=np.pad(x,((max(0,-a),0),(0,0)));a=max(0,a);M=x[a:a+N].copy();M*=np.interp(t,[0,B-.3,B,DUR],[G[0],G[0],G[1],G[1]])[:,None];M*=np.interp(t,[0,.8,.95,1.6,4.8,7.4,8.4,9.2,13.4,14.6,22,23,27.5,28.5,42.2,45],[.95,.95,.50,.72,.85,.88,.88,.80,.80,.92,.92,.84,.84,.98,.98,0] if len(sys.argv)>6 else [0,.30,.06,.14,.42,.70,.75,.62,.66,.92,.92,.78,.78,.95,.95,0])[:,None]
Q={};F=np.zeros((N,2));PIC=[]
def son(n):
    if n not in Q:Q[n]=wavfile.read(f'{sys.argv[2]}/{n}.wav')[1].astype('f4')/32768
    return Q[n]
db=lambda v:10**(v/20)
def pose(n,t0,niv,a=0.,b=None,fi=.01,fo=.05,caler=False,pan=0,vit=None):      # niveau = crête visée en décibels ; caler : le point le plus fort tombe à t0
    y=son(n)[int(a*SR):int(b*SR) if b else None].copy()
    if vit:y=resample_poly(y,vit[0],vit[1],axis=0)
    e=np.abs(y).max(1);y*=db(niv)/max(np.percentile(e,99.9),1e-5);k=int(fi*SR);y[:k]*=np.linspace(0,1,k)[:,None]**1.5;k=int(fo*SR);y[-k:]*=np.linspace(1,0,k)[:,None]**1.5
    i=int(t0*SR)
    if caler:c=np.convolve(np.abs(y).mean(1),np.ones(480)/480,'same');i-=int(c.argmax())
    if i<0:y=y[-i:];i=0
    n_=min(len(y),N-i);F[i:i+n_]+=(y*np.array([1-max(pan,0),1+min(pan,0)]))[:n_]
def nappe(n,t0,t1,niv,a,fi=.6,fo=.6):pose(n,t0,niv,a,a+t1-t0,fi,fo)
def coups(n,seuil,ecart):      # retrouve chaque choc dans un enregistrement
    y=np.abs(son(n)).max(1);e=np.convolve(y,np.ones(240)/240,'same');L=[];i=0;s=seuil*e.max()
    while i<len(e):
        if e[i]>s:j=i+int(e[i:i+2400].argmax());L.append(j/SR);i=j+int(ecart*SR)
        else:i+=1
    return L
# 1. la porte
pose('creak',0,-13,2.95,4.0,.05,.10);pose('slam',.95,-2.5,0,None,.01,.4,True);pose('boom',.62,-17,0,2.2,.02,1.4)
pose('creak',1.75,-24,6.2,8.2,.3,.6);nappe('hall',0,3.6,-34,10)
# 2. la serrure, la grande salle, le velours
pose('whoosh',4.62,-7,0,None,.05,.3,True);nappe('hall',4.5,8.5,-25,20,.5,.3);pose('whoosh2',8.30,-11,0,None,.05,.2,True);pose('velours',7.75,-19,8,9.1,.3,.3)
# 3. le champ
nappe('champ',8.35,15.6,-9,12,.25,1.4);nappe('herbe',8.35,15.2,-11,9.5,.25,1.2);pose('whoosh',14.75,-10,0,None,.05,.4,True);nappe('alti',13.6,17.4,-15,2.5,.9,1.2)
# 4. la France s'allume, on plonge
pose('lueur',16.7,-15,0,3.0,.02,.5,pan=-.2);pose('lueur',18.1,-14,4.6,8,.02,.5,pan=.25);pose('lueur',19.2,-18,0,2.5,.02,.5);pose('whoosh',21.35,-8,0,None,.05,.4,True)
# 5. l'escalier : un vrai rebond par marche
nappe('hall',21.5,29.2,-28,30);pose('roule',21.65,-20,.4,1.1,.05,.2);C=coups('rebond',.35,.30);print('rebonds',len(C))
for i in range(12):c=C[i%len(C)];pose('rebond',22.5+.5*i,-5-(i%2)*1.5,max(0,c-.05),c+.38,.01,.2,True,pan=(-1)**i*.12)
pose('roule',28.0,-20,.4,1.6,.1,.4);pose('whoosh2',29.0,-10,0,None,.05,.2,True)
# 6. la dernière place
nappe('hall',29.0,38.6,-24,40);pose('roule',29.4,-18,.3,2.6,.3,.5,vit=(4,3));pose('whoosh2',32.75,-20,0,None,.05,.2,True);pose('siege',33.0,-7,0,None,.02,.1,True);pose('rebond',33.0,-9,max(0,C[0]-.05),C[0]+.4,.01,.2,True);pose('boom',32.72,-11,0,5,.02,2)
for q,(dt,n_) in enumerate(((.10,-13),(.42,-18),(.80,-22),(1.2,-25))):pose('inter',33+dt,n_,0,3,.002,.8,pan=(-1)**q*.3)
pose('lueur',33.25,-23,0,3,.02,.6)
# 7. l'envol et le logo
pose('air',37.0,-10,2.9,6.0,.1,.4,True,pan=-.25);pose('air',37.75,-9,6.3,9.3,.1,.4,True,pan=.25);pose('air',38.45,-12,9.5,12.6,.1,.4,True);pose('inter',36.95,-16,0,3,.002,.8);G=coups('billes',.25,.09);print('billes',len(G))
for i in range(27):c=G[int(r.integers(len(G)))];pose('billes',37.95+.85*(i/26)**.8,-21,max(0,c-.01),c+.09,.003,.05,True,pan=r.uniform(-.6,.6))
pose('inter',39.42,-12,0,4,.002,1);pose('boom',39.45,-13,0,5,.02,2.5);pose('lueur',39.95,-22,4.6,8,.02,.6);nappe('hall',39,45,-32,50,.5,2)
e=np.abs(F).max(1);k=4800;e=np.convolve(np.lib.stride_tricks.sliding_window_view(np.pad(e,(k//2,k//2-1)),k).max(1) if False else e,np.ones(k)/k,'same');y=M*(1-np.minimum(.45,e*1.6))[:,None]+F
import os
R=lambda z,a,b:round(float(20*np.log10(np.sqrt((z[int(a*SR):int(b*SR)]**2).mean())+1e-9)),1)
if os.environ.get('VOIX'):      # la voix off : chaque phrase est posée sur sa scène, la musique s'efface doucement dessous
    v=wavfile.read(os.environ['VOIX'])[1].astype('f4')/32768;VO=np.zeros(N);W=np.zeros(N)
    # début et fin dans l'enregistrement, moment dans le film, niveau, résonance de la pièce
    for a_,b_,t0,g_,rv in((0,2.06,1.65,1,.10),(2.62,4.64,5.55,.95,.16),(5.14,6.70,9.25,1,.02),(7.28,8.34,11.95,1,.02),(8.62,11.76,16.55,1.05,.06),(11.90,13.70,22.5,1,.10),(13.83,15.92,26.65,1.05,.10),(16.12,16.95,29.95,1,.14),(18.31,20.12,34.15,1.12,.12),(20.70,21.56,40.2,1.05,.08),(21.94,24.03,41.75,1.08,.04)):
        z=v[int(a_*SR):int(b_*SR)].copy();e_=np.sqrt(np.convolve(z**2,np.ones(2400)/2400,'same'));z*=g_*.135/np.sqrt((z[e_>.02]**2).mean());k=int(.02*SR);z[:k]*=np.linspace(0,1,k);k=int(.05*SR);z[-k:]*=np.linspace(1,0,k);i=int(t0*SR);VO[i:i+len(z)]+=z;q=np.zeros(N);q[i:i+len(z)]=z*rv;W+=q
    from scipy.signal import fftconvolve
    lis=lambda a,k:fftconvolve(a,k,mode='same')
    act=(lis(np.abs(VO),np.ones(4800)/4800)>.004).astype(float);h=np.hanning(int(.45*SR));act=np.clip(lis((lis(act,np.ones(int(.3*SR)))>.5).astype(float),h/h.sum()),0,1)
    t_=np.arange(int(1.8*SR))/SR;ir=r.normal(size=(len(t_),2))*np.exp(-t_*4.2)[:,None]*np.minimum(1,t_/.02)[:,None];ir/=np.sqrt((ir**2).sum(0))
    from scipy.signal import fftconvolve
    P_=np.stack([VO,VO],1)+fftconvolve(np.stack([W,W],1),ir,axes=0)[:N]*1.6
    for a_,b_ in((1.7,3.6),(5.6,7.5),(9.3,10.7),(12,12.9),(16.6,19.6),(22.6,24.2),(26.6,28.4),(30,31.7),(34.2,35.9),(40.2,41),(41.8,43.7)):
        fond=y*(1-.62*act)[:,None];print('voix %.1f s : voix %.1f, fond %.1f'%(a_,R(P_,a_,b_),R(fond,a_,b_)))
    y=y*(1-.62*act)[:,None]+P_
L=int(.005*SR);p=np.abs(y).max(1);g=np.minimum(1,.84/np.maximum(np.lib.stride_tricks.sliding_window_view(np.pad(p,(L,L-1)),2*L).max(1),1e-6));k=2*(L//2)+1;g=np.convolve(np.pad(g,L//2,mode='edge'),np.ones(k)/k,'valid')
for a,b in((0,.9),(.9,1.6),(1.6,4),(4.2,5),(5,7.5),(8.5,13),(14,16),(16.7,20),(21,21.7),(22.5,28),(29.5,32),(32.9,34),(36.7,38.8),(39.4,41)):print(a,b,'musique',R(M,a,b),'bruitages',R(F,a,b))
print('réduction',round(20*np.log10(g.min()),1));wavfile.write(sys.argv[3],SR,(np.clip(y*g[:,None],-.97,.97)*32767).astype('i2'))
