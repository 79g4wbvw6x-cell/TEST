"""Étape 2 : calcule les textes dans le décor, puis monte le teaser et le film. Les images déjà faites ne sont pas touchées. Reprend où il en était."""
import os,sys,time,subprocess,bpy
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);from temps import TX
h=os.environ.get('HAUT','1920');n=os.environ.get('ECH','24');K=int(os.environ.get('PAS','1'));D=os.path.join(H,'images-film');DT=os.path.join(H,'textes-film');E=dict(os.environ)
if os.environ.get('GPU')!='0':E['GPU']='1'
else:E.pop('GPU')
J=open(os.path.join(H,'resultat.txt'),'a',encoding='utf-8')
def dit(*a):print(*a,flush=True);print(*a,file=J,flush=True)
if os.name=='nt':
    import ctypes;ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
im=lambda q,a,b:list(range(a//K*K,b,K));reste=lambda:sum(not os.path.exists(os.path.join(DT,q,f'{f:05d}.png')) for q,R in TX.items() for a,b in R for f in im(q,a,b))
def calcule(q,T,r0):
    for a,b in TX[q]:
        for essai in(1,2):
            if all(os.path.exists(os.path.join(DT,q,f'{f:05d}.png')) for f in im(q,a,b)):break
            t=os.path.join(H,'accroche.py' if q in('porte','salle') else q+'.py');r=subprocess.Popen([bpy.app.binary_path,'-b','-P',t,'--',q,h,n,os.path.join(DT,q),f'{a//K*K}:{b}:{K}'],env=dict(E,TEXTE='1'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace');der=[]
            for l in r.stdout:
                der=(der+[l.rstrip()])[-25:]
                if l.startswith('IMAGE'):R=reste();v=(time.time()-T)/max(1,r0-R);print(f'\r{R} textes a calculer   reste environ {int(v*R//3600)} h {int(v*R%3600//60):02d}      ',end='',flush=True)
            if r.wait() or not all(os.path.exists(os.path.join(DT,q,f'{f:05d}.png')) for f in im(q,a,b)):dit('\nPROBLEME textes',q,*der,sep='\n')
def monte(o,arg,**e):
    o=os.path.join(H,o);r=subprocess.run([bpy.app.binary_path,'-b','-P']+[x if x!='OUT' else o for x in arg],env=dict(E,**e),capture_output=True,text=True,encoding='utf-8',errors='replace');dit(f'\nVIDEO PRETE : {os.path.basename(o)}' if r.returncode==0 and 'VIDEO True' in r.stdout else '\nECHEC montage '+o+'\n'+(r.stdout+r.stderr)[-1800:])
dit(time.strftime('%d/%m %H:%M'),'textes : debut');T=time.time();r0=reste();ok=lambda *Q:all(os.path.exists(os.path.join(DT,q,f'{f:05d}.png')) for q in Q for a,b in TX[q] for f in im(q,a,b))
calcule('porte',T,r0)
if ok('porte'):monte('TEASER.mp4',[os.path.join(H,'teaser.py'),'--',D,DT,h,'OUT',str(K)])
for q in list(TX)[1:]:calcule(q,T,r0)
if ok(*TX):
    for o,w in(('FILM-avec-voix.mp4','son-voix-B.wav'),('FILM-sans-voix.mp4','son-film-voix.wav')):monte(o,[os.path.join(H,'montage.py'),'--',D,h,'OUT',str(K)],SON=w,TEXTES=DT)
dit(time.strftime('%d/%m %H:%M'),'textes : fin')
