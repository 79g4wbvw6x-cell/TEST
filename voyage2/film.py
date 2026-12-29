"""Calcule tout le film puis le monte. Directement en 60 images par seconde. Peut être arrêté et relancé."""
import os,sys,time,subprocess,bpy
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import telecharge
h=os.environ.get('HAUT','1920');n=int(os.environ.get('ECH','32'));K=int(os.environ.get('PAS','1'));D=os.path.join(H,'images-film');E=dict(os.environ)
if os.environ.get('GPU')!='0':E['GPU']='1'
else:E.pop('GPU')
J=open(os.path.join(H,'resultat.txt'),'a',encoding='utf-8')
def dit(*a):print(*a,flush=True);print(*a,file=J,flush=True)
if os.name=='nt':
    import ctypes;ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # le PC ne se met pas en veille pendant le calcul
dit(time.strftime('%d/%m %H:%M'),'debut');print('Verification des matieres...',flush=True)
telecharge.tout([x+':2k' for x in 'beige_wall_001 marble_01 dark_wood velour_velvet floor_tiles_06 cobblestone_floor_04 fine_grained_wood grey_cartago_03 grass_path_2 belfast_sunset_puresky wasteland_clouds_puresky evening_museum_courtyard spruit_sunrise'.split()]+[x+':1k' for x in 'marble_bust_01 Chandelier_01 Chandelier_03 lion_head horse_statue_01 street_lamp_01 grass_medium_01 grass_medium_02 weed_plant_02 nettle_plant celandine_01'.split()])
P=[('porte',0,312,1),('salle',170,504,1),('champ',504,912,1.5),('france',912,1290,1),('escalier',1290,1740,1),('salle2',1740,2340,1),('logo2',2340,2700,1)]
import shutil
for q in('salle','salle2','logo2'):      # scènes modifiées depuis la première version : leurs anciennes images sont refaites
    d=os.path.join(D,q);v=os.path.join(d,'version-3.txt')
    if not os.path.exists(v):shutil.rmtree(d,ignore_errors=True);os.makedirs(d,exist_ok=True);open(v,'w').close()
def manque(q,a,b,p):return [f for f in range(a,b,p) if not os.path.exists(os.path.join(D,q,f'{f:05d}.png'))]
def passe(p):
    total=sum(len(range(a,b,p)) for _,a,b,_ in P);reste=lambda:sum(len(manque(q,a,b,p)) for q,a,b,_ in P);r0=reste();T=time.time()
    for q,a,b,m in P:
        for essai in(1,2):      # si une scène s'arrête en route, on la relance une fois
            if not manque(q,a,b,p):break
            t=os.path.join(H,'accroche.py' if q in('porte','salle') else q+'.py');r=subprocess.Popen([bpy.app.binary_path,'-b','-P',t,'--',q,h,str(max(1,int(n*m))),os.path.join(D,q),f'{a}:{b}:{p}'],env=E,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace');der=[]
            for l in r.stdout:
                der=(der+[l.rstrip()])[-25:]
                if l.startswith('CARTE'):dit(q,l.strip())
                if l.startswith('IMAGE'):R=reste();v=(time.time()-T)/max(1,r0-R);print(f'\r{total-R} / {total} images   reste environ {int(v*R//3600)} h {int(v*R%3600//60):02d}      ',end='',flush=True)
            r.wait()
            if manque(q,a,b,p):dit('\nPROBLEME',q,len(manque(q,a,b,p)),'images manquantes',*der,sep='\n')
        dit(f'\n{q} pas {p} : {time.strftime("%H:%M")}')
    dit(f'{total-reste()}/{total} images, {time.time()-T:.0f} s');return reste()==0
def monte(o,p,son='son-film.wav'):
    o=os.path.join(H,o);r=subprocess.run([bpy.app.binary_path,'-b','-P',os.path.join(H,'montage.py'),'--',D,h,o,str(p)],env=dict(E,SON=son),capture_output=True,text=True,encoding='utf-8',errors='replace');dit(f'VIDEO PRETE : {os.path.basename(o)}' if os.path.exists(o) else 'ECHEC montage\n'+(r.stdout+r.stderr)[-1800:])
if K>1:passe(K) and (monte('FILM-essai.mp4',K),monte('FILM-essai-B.mp4',K,'son-film-voix.wav'))
else:
    if passe(1):[monte(o,1,w) for o,w in(('FILM-B-wayfarer.mp4','son-film-voix.wav'),('FILM-C-wayfarer-fort.mp4','son-film-C.wav'),('FILM-D-escape-velocity.mp4','son-film-D.wav'))]
dit(time.strftime('%d/%m %H:%M'),'fin')
