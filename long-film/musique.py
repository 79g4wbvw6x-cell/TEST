"""Musique originale + bruitages, calés sur l'image. python3 musique.py sortie.wav"""
import mido,numpy as np,subprocess,random,sys,os
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
SR=48000;DUR=116.0;random.seed(7);np.random.seed(7)
C,F,M,H=0,15.2,32.4,65.6           # début des quatre actes dans le film
T={}                                # groupe -> notes (programme,t,durée,note,vélocité)
def n(g,pr,t,d,k,v):T.setdefault(g,[]).append((pr,max(0,t+random.gauss(0,.007)),d,k,int(max(1,min(127,v+random.gauss(0,3))))))
nom=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def P(s):o=int(s[-1]);k=nom[s[0]]+12*(o+1);return k+s.count('#')-s[1:].count('b')
def acc(g,pr,t,d,notes,v,arp=0):
    for i,x in enumerate(notes.split()):n(g,pr,t+i*arp,d-i*arp,P(x),v)
# --- 1. la chambre : piano seul, le thème en germe
th=[('D5',0,1.5),('A4',1.5,1.5),('F#5',3,1.5),('E5',4.5,1.5),('D5',6,1.0),('E5',7,1.0),('B4',8,2.2)]
for a,(t,d) in(('D3 A3 F#4',(1.0,3)),('B2 F#3 D4',(4.0,3)),('G2 D3 B3',(7.0,3)),('A2 E3 C#4',(10.0,3)),('G2 D3 B3 E4',(13.0,2.6))):acc('piano',0,t,d+.6,a,34,.22)
for k,t,d in th:n('piano',0,2.2+t,d+.8,P(k),50)
for k,t in(('F#5',12.0),('A5',12.8),('B5',13.6)):n('piano',0,t,1.6,P(k),48)
acc('nappe',49,3.2,6,'D4 A4',24);acc('nappe',49,9,6.6,'E4 A4 C#5',30);acc('nappe',89,2.8,12,'D3 A3',30)
# --- 2. la France : harpe en croches, cordes qui montent, une lumière = une note
ch=[('D3 A3 D4 F#4 A4 D5','D3 A3 F#4'),('B2 F#3 B3 D4 F#4 B4','B2 F#3 D4'),('G2 D3 G3 B3 D4 G4','G2 D3 B3'),('A2 E3 A3 C#4 E4 A4','A2 E3 C#4'),('F#3 A3 D4 F#4 A4 D5','F#2 A3 D4'),('G2 D3 G3 B3 D4 G4','G2 D3 B3 E4')]
for b,(ar,pa) in enumerate(ch):
    t0=F+.4+b*2.8;x=ar.split()
    for i in range(8):n('harpe',46,t0+i*.35,1.2,P(x[[0,2,3,4,5,4,3,2][i]]),46+b*4+(6 if i==0 else 0))
    acc('cordes',48,t0,2.95,pa,38+b*8)
    if b>1:n('basse',43,t0,2.8,P(pa.split()[0])-(12 if b!=4 else 0),50+b*5)
for k,t,d in(('F#5',2.8,2.6),('D5',5.6,1.4),('E5',7,1.4),('G5',8.4,2.7),('E5',11.2,1.4),('F#5',12.6,1.2),('A5',14,2.7)):n('cordes',48,F+.6+t,d,P(k),62+t*2);n('cor',60,F+.6+t,d,P(k)-12,40+t*3)
pent=[P(x) for x in('D6','E6','F#6','A6','B6','D7')]
for i in range(60):t=F+2.2+9.2*(i/60)**.85;n('etoiles',9 if i%3 else 8,t+random.random()*.1,.8,random.choice(pent),random.randint(20,38))
# --- 3. la machine : pizzicati mécaniques en mineur
tk=.3;JAM=M+19.4;rif=[0,None,3,None,7,None,3,2, 0,None,3,None,8,None,7,3];q=0;t=M+.6
while t<JAM-.1:
    r=rif[q%16];
    if r is not None:n('pizz',45,t,.25,P('B2')+12*(q%4==0 and 0 or 1)+r,58+10*(q%8==0));n('pizz',45,t,.2,P('B3')+12+r if q%8 in(2,6) else P('B2')+r,44)
    n('tic',115,t,.1,76 if q%2 else 70,26+(q%4==0)*12)
    if q%8==0:n('basse',70,t,.5,P('B1')+12+(0 if q%32<16 else -4),62);n('basse',43,t,.6,P('B1')+(0 if q%32<16 else -4),70)
    q+=1;t+=tk
for t0,g in((3.0,1),(7.2,1),(16.2,1)):
    for i,k in enumerate(('B3','D4','F#4','B4','D5','F#5','B5')):n('cor',61,M+t0+.42+i*.035,.35,P(k),72)
    acc('cor',61,M+t0+.72,.7,'B4 D5 F#5 B5',66)
for i,k in enumerate(('F4','E4','D#4','D4')):n('cor',58,M+11.35+i*.28,.3 if i<3 else .9,P(k)-12,78)   # refusé
for k,t in(('F#4',13.4),('D4',14.0),('B3',14.6)):n('piano',0,M+t,1.6,P(k)+12,40)
# silence : une seule note tenue
acc('nappe',49,JAM+.5,5.0,'B4 F#5',26);acc('nappe',52,JAM+1.2,4.6,'B3 F#4',26);n('basse',43,JAM+.05,4.5,P('B1'),52)
for i in range(5):n('piano',0,JAM+1.4+i*.9,1.5,P(['F#5','B5','F#5','A5','D6'][i]),36+i*3)
# les marches : une note par saut, tout s'élargit
E0=M+24.5
for i,k in enumerate(('D4','E4','F#4','A4','B4','D5')):n('harpe',46,E0+i*.17,1.5,P(k),62);n('etoiles',11,E0+i*.17,1.2,P(k)+12,44)
gam=['D4','F#4','A4','B4','D5','E5','F#5','A5','D6']
for j in range(10):
    s=M+26.36+(0 if j==0 else 1.5+(j-1)*.62)
    for i in range(1,8):n('saut',12,s+i*.36,.5,P(gam[(i+j%2)%9])+(12 if j==0 else 0),(62 if j==0 else 38)-i)
for b,(pa,m) in enumerate((('D3 A3 D4 F#4','D5'),('G2 D3 B3 G4','G5'),('A2 E3 C#4 A4','A5'),('B2 F#3 D4 B4','B5'))):
    s=E0+1.6+b*1.75;acc('cordes',48,s,1.85,pa,46+b*13);n('cordes',48,s,1.8,P(m),52+b*13);n('basse',43,s,1.7,P(pa.split()[0])-12,56+b*10)
    for i in range(6):n('harpe',46,s+i*.29,.8,P(pa.split()[i%4])+12,46+b*8)
    if b>1:acc('cor',60,s,1.8,pa,46+b*8)
# --- 4. l'hémicycle : le vide, puis la lumière
acc('nappe',52,H+.6,9,'D3 A3',36);acc('nappe',49,H+1.5,8,'D4 A4 E5',26);acc('nappe',52,H+9,10,'B2 F#3 D4',34);acc('nappe',49,H+9.4,9.3,'G3 D4 B4',28)
for k,t,d in(('D5',2.2,1.6),('A4',3.8,1.6),('F#5',5.4,1.8),('E5',7.2,2.4),('D5',10,1.4),('E5',11.4,1.2),('F#5',12.6,1.6),('G5',14.2,1.2)):n('piano',0,H+t,d+.9,P(k),46)
for t,k in((15.2,'A4'),(16.9,'B4'),(18.2,'D5')):n('saut',12,H+t,.6,P(k),60)
S=H+19.0                                                        # il s'assoit
for i in range(14):n('timb',47,S-.98+i*.07,.12,P('A2'),24+i*4)
acc('nappe',44,S-1.8,1.85,'A3 C#4 E4 G4',40)
BR=2.75;pr=[('D2 D3 A3 D4 F#4','F#5'),('B1 B2 F#3 D4 F#4','D5'),('G1 G2 D3 B3 D4','B5'),('A1 A2 E3 C#4 E4','A5'),('F#1 F#2 D3 A3 D4','D6'),('G1 G2 D3 B3 E4','B5'),('A1 A2 E3 A3 D4','A5'),('A1 A2 E3 A3 C#4','C#6')]
mel=[('F#5',0,1),('A5',1,1),('F#5',2,.7),('E5',2.7,1.3),('D5',4,1),('F#5',5,1),('E5',6,.7),('D5',6.7,1.3),('B5',8,1.5),('A5',9.5,.5),('G5',10,1),('F#5',11,1),('E5',12,2),('A5',14,2),('D6',16,1.5),('C#6',17.5,.5),('A5',18,2),('B5',20,1),('G5',21,1),('E5',22,2),('F#5',24,2),('D5',26,2),('E5',28,2),('A5',30,2)]
for b,(pa,m) in enumerate(pr):
    s=S+b*BR;v=88 if b<6 else 72;x=pa.split();n('basse',43,s,BR+.1,P(x[0])+12,v);n('basse',42,s,BR+.1,P(x[1]),v-12)
    for k in x[2:]:n('cordes',48,s,BR+.12,P(k),v-14);n('nappe',52,s,BR+.12,P(k),v-28)
    for k in x[1:4]:n('cor',60,s,BR,P(k),v-26)
    for i in range(8):n('harpe',46,s+i*BR/8,.9,P(x[2+i%3])+12*(1+(i//3)%2),52)
    if b in(0,2,4):n('timb',47,s,1.4,P('D2') if b!=2 else P('G2'),92);n('timb',49-49+47,s,1.4,P('D2')+12 if b!=2 else P('G2'),60)
for k,t,d in mel:
    s=S+t*BR/4;n('cordes',48,s,d*BR/4+.08,P(k),92 if t<24 else 76);n('cordes',48,s,d*BR/4+.08,P(k)-12,74);n('piano',0,s,d*BR/4+.6,P(k),64)
    if t<24:n('cor',60,s,d*BR/4,P(k)-12,66)
for r in range(3):                                              # la peinture : une note par siège
    for k in range((5,9,13)[r]):n('etoiles',12 if k%2 else 9,H+33.2+.16*(k+3*r)*.6,.7,pent[(k+r)%6]-12,40)
Z=S+8*BR                                                        # le nom apparaît
acc('cordes',48,Z,7.5,'D3 A3 D4 F#4 A4 D5',66);acc('nappe',52,Z,7.5,'D4 A4 D5',50);acc('basse',43,Z,7,'D2',74);acc('cor',60,Z,5.5,'D3 A3 F#4',46);acc('piano',0,Z,7,'D3 A3 F#4 D5 A5 D6',58,.13);n('timb',47,Z,2,P('D2'),66);n('piano',0,Z+3.6,4.5,P('F#6'),34);n('piano',0,Z+4.4,4.5,P('D6'),30)
# --- rendu
W=os.environ.get('TMPDIR','/tmp/claude-0/s/902918356511/scratchpad')+'/mus';os.makedirs(W,exist_ok=True)
def rendu(g,L):
    mf=mido.MidiFile(ticks_per_beat=960);ev=[];ps=sorted({x[0] for x in L});cn={p:(i if i<9 else i+1) for i,p in enumerate(ps)}
    for p,t,d,k,v in L:ev+=[(t,1,mido.Message('note_on',channel=cn[p],note=k,velocity=v)),(t+d,0,mido.Message('note_off',channel=cn[p],note=k))]
    ev.sort(key=lambda e:(e[0],e[1]));tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    for p in ps:tr.append(mido.Message('program_change',channel=cn[p],program=p))
    a=0
    for t,_,m in ev:q=round(t*1920);tr.append(m.copy(time=q-a));a=q
    mf.save(f'{W}/{g}.mid');subprocess.run(['fluidsynth','-ni','-q','-g','.6','-R','0','-C','0','-r',str(SR),'-F',f'{W}/{g}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'{W}/{g}.mid'],check=True,capture_output=True)
    x=wavfile.read(f'{W}/{g}.wav')[1].astype('f4')/32768;o=np.zeros((int(DUR*SR),2),'f4');m=min(len(x),len(o));o[:m]=x[:m];return o
filt=lambda x,f,b:sosfilt(butter(2,f,b,fs=SR,output='sos'),x,axis=0).astype('f4')
# réverbération de grande salle
L_=int(3.4*SR);t=np.arange(L_)/SR;ir=np.random.randn(L_,2).astype('f4')*np.exp(-t/.62)[:,None];ir=filt(filt(ir,5200,'low'),180,'high');ir[:int(.018*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
rev=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1).astype('f4')
MX=dict(piano=(1.35,.32,0),nappe=(.8,.55,0),harpe=(.95,.35,.25),cordes=(.95,.42,-.1),basse=(.85,.25,.12),cor=(.62,.5,.2),etoiles=(.42,.6,-.2),pizz=(1.2,.2,-.15),tic=(.35,.15,.3),saut=(.9,.35,.05),timb=(1.0,.4,0))
mix=np.zeros((int(DUR*SR),2),'f4')
for g,L in T.items():
    v,r,p=MX[g];x=rendu(g,L)*v;x*=np.array([1-max(p,0),1+min(p,0)],'f4');x=x+rev(x)*r
    if g in('cordes','cor'):x=filt(x,7500,'low')
    mix+=x
# --- bruitages
fx=np.zeros_like(mix)
def pose(x,t,v=1,p=0):
    i=int(t*SR);m=min(len(x),len(fx)-i)
    if m>0:fx[i:i+m,0]+=x[:m]*v*(1-max(p,0));fx[i:i+m,1]+=x[:m]*v*(1+min(p,0))
tt=lambda d:np.arange(int(d*SR))/SR
br=lambda d,lo,hi:filt(filt(np.random.randn(int(d*SR)).astype('f4'),hi,'low'),lo,'high')
def souffle(d,lo,hi,pic=.5):u=tt(d)/d;e=np.where(u<pic,(u/pic)**2,((1-u)/(1-pic))**1.6);return br(d,lo,hi)*e
nuit=br(17,200,900)*.05+br(17,3800,4600)*.03*(np.sin(2*np.pi*2.3*tt(17))>.2)*np.abs(np.sin(2*np.pi*21*tt(17)));nuit*=np.clip(np.minimum(tt(17)/2,(17-tt(17))/3),0,1);pose(nuit,0,.32)
x=tt(1.6);pose(np.sin(2*np.pi*(420*x+260*x**2))*np.sin(np.pi*x/1.6)**2,2.9,.05);pose(np.sin(2*np.pi*(1260*x+300*x**2))*np.sin(np.pi*x/1.6)**2,2.95,.018)
pose(np.sin(2*np.pi*1760*tt(.25))*np.exp(-tt(.25)*16),2.3,.05);pose(np.sin(2*np.pi*2637*tt(.3))*np.exp(-tt(.3)*14),2.42,.045)
pose(souffle(3.2,250,1400,.7),11.2,.16,-.2);pose(souffle(4,300,1200,.6),F+3.2,.12,.2);pose(souffle(3.6,200,1500,.85),F+13.6,.2)
thud=lambda f,d,k=1:np.sin(2*np.pi*(f*tt(d)+f*.5*.05*(1-np.exp(-tt(d)/.05))))*np.exp(-tt(d)*7*k)
def clang(fs,d,k):return sum(np.sin(2*np.pi*f*tt(d)+i)*np.exp(-tt(d)*(k+i*.8))/(1+i*.4) for i,f in enumerate(fs))
for t0 in(3.0,7.2,16.2):
    a=M+t0+.5;pose(thud(62,.6),a,.5);pose(souffle(.5,900,7000,.08),a,.28,.25);pose(clang((410,655,1130,1790),.8,6),a+.33,.10,.3)
    if t0<16:pose(souffle(.9,400,2600,.6),a+1.35,.10,.25)
    pose(thud(120,.2,2),M+t0,.22,.2);pose(br(2.2,90,420)*np.sin(np.pi*tt(2.2)/2.2),M+t0-2.3,.10)
x=tt(.32)
for i in(0,.36):pose((np.sign(np.sin(2*np.pi*146*x))*.6+np.sin(2*np.pi*139*x))*np.exp(-x*3),M+11.25+i,.10,.2)
pose(souffle(1.3,500,3000,.92),JAM-1.3,.22,.2);pose(thud(44,1.4,.5),JAM,.95);pose(clang((187,301,463,742,1171,1622),2.6,2.0),JAM,.24,.1);pose(clang((233,377,610),1.2,4),JAM+.23,.10);pose(clang((222,361,588),.9,5),JAM+.47,.06)
x=tt(2.6);f=190*np.exp(-x*1.1)+22;ph=2*np.pi*np.cumsum(f)/SR;pose((np.sin(ph)+.4*np.sin(2*ph)+.2*np.sin(3*ph))*np.exp(-x*.9)*np.clip(x*20,0,1),JAM+.25,.20);pose(souffle(2.6,900,6000,.05),JAM+.35,.13,.3)
for i in range(6):pose(br(.8,120,700)*np.sin(np.pi*tt(.8)/.8),E0+i*.17,.16,-.2+i*.1);pose(thud(92+i*8,.35,1.6),E0+.62+i*.17,.32,-.2+i*.1)
pose(souffle(2.4,150,1800,.95),M+31.8,.18);pose(thud(38,2.5,.35),S,.8);pose(souffle(1.6,300,4000,.9),S-1.55,.14)
for i in range(3):pose(thud(55+i*9,.7),S+1.1+i*1.0,.34);pose(souffle(1.0,1200,6000,.1),S+1.1+i*1.0,.05)
pose(souffle(4.2,150,1000,.6),H+27,.14)
fx=fx+rev(fx)*.35;mix/=np.abs(mix).max();mix=mix*1.0+fx*.55
# coupe franche juste avant le blocage, puis respiration
e=np.ones(len(mix),'f4');te=np.arange(len(mix))/SR;e*=np.clip((DUR-1-te)/4,0,1)
mix*=e[:,None];mix=filt(mix,28,'high')
# niveau : -15 LUFS environ, limiteur doux
r=np.sqrt(np.maximum(fftconvolve((mix**2).mean(1),np.hanning(2*SR).astype('f4')/SR,'same'),1e-9));q_=np.percentile(r,88);mix=mix*np.clip((q_/np.maximum(r,q_*.04))**.42,1,3.4)[:,None]
r=np.sqrt(np.maximum(fftconvolve((mix**2).mean(1),np.ones(SR//2,'f4')/(SR//2),'same'),0));k=.17/np.percentile(r,88);mix=np.tanh(mix*k*1.05)*.92
wavfile.write(sys.argv[1],SR,(mix*32767).astype('i2'))
for a,b,z in((0,F,'chambre'),(F,M,'france'),(M,JAM,'machine'),(JAM+1,E0,'silence'),(E0,H,'marches'),(H,S,'vide'),(S,Z,'lumière'),(Z,DUR,'fin')):print(z,'niveau %.3f'%np.sqrt((mix[int(a*SR):int(b*SR)]**2).mean()))
print('crête',np.abs(mix).max())
