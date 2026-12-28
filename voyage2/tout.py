"""Calcule l'accroche puis la monte. Peut être arrêté et relancé : il reprend où il en était."""
import os,sys,time,subprocess,bpy
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import telecharge
h=os.environ.get('HAUT','1920');n=os.environ.get('ECH','32');p=os.environ.get('PAS','1');D=os.path.join(H,'images-accroche');E=dict(os.environ,GPU='1');J=open(os.path.join(H,'resultat.txt'),'a',encoding='utf-8')
def dit(*a):print(*a,flush=True);print(*a,file=J,flush=True)
if os.name=='nt':
    import ctypes;ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # le PC ne se met pas en veille pendant le calcul
print('Verification des matieres...',flush=True);telecharge.tout([x+':2k' for x in 'beige_wall_001 marble_01 dark_wood velour_velvet floor_tiles_06 cobblestone_floor_04 fine_grained_wood belfast_sunset_puresky wasteland_clouds_puresky'.split()]+[x+':1k' for x in 'marble_bust_01 Chandelier_01 Chandelier_03 lion_head horse_statue_01 street_lamp_01'.split()])
P=[('porte',0,312),('salle',170,450)];total=sum(len(range(a,b,int(p))) for _,a,b in P);T=time.time();faits0=None
compte=lambda:sum(len([f for f in os.listdir(os.path.join(D,q)) if f.endswith('.png') and '.tmp' not in f]) if os.path.isdir(os.path.join(D,q)) else 0 for q,_,_ in P)
deja=compte();erreur=False
for q,a,b in P:
    r=subprocess.Popen([bpy.app.binary_path,'-b','-P',os.path.join(H,'accroche.py'),'--',q,h,n,os.path.join(D,q),f'{a}:{b}:{p}'],env=E,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace');der=[]
    for l in r.stdout:
        der=(der+[l.rstrip()])[-25:]
        if l.startswith('CARTE'):dit(l.strip())
        if l.startswith('IMAGE'):
            c=compte();m=(time.time()-T)/max(1,c-deja);print(f'\r{c} / {total} images   reste environ {m*(total-c)/60:.0f} min      ',end='',flush=True)
    if r.wait() or compte()==0:dit('ECHEC',q,*der,sep='\n');erreur=True
c=compte();dit(f'\n{c}/{total} images, {time.time()-T:.0f} s, {(time.time()-T)/max(1,c-deja):.1f} s par image')
if c>=total and p=='1':
    o=os.path.join(H,'ACCROCHE.mp4');r=subprocess.run([bpy.app.binary_path,'-b','-P',os.path.join(H,'assemble.py'),'--',D,h,o],env=E,capture_output=True,text=True,encoding='utf-8',errors='replace');dit('VIDEO PRETE : ACCROCHE.mp4' if os.path.exists(o) else 'ECHEC montage\n'+(r.stdout+r.stderr)[-1800:])
