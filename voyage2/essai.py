"""Essai de vitesse : télécharge les matières libres (Poly Haven), calcule 3 images, écrit resultat.txt"""
import os,sys,time,subprocess,bpy
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import telecharge
h=os.environ.get('HAUT','1920');n=os.environ.get('ECH','64');print('Telechargement des matieres (environ 100 Mo)...',flush=True)
telecharge.tout([x+':2k' for x in 'beige_wall_001 marble_01 dark_wood velour_velvet floor_tiles_06 cobblestone_floor_04 fine_grained_wood belfast_sunset_puresky wasteland_clouds_puresky evening_museum_courtyard'.split()]+[x+':1k' for x in 'marble_bust_01 Chandelier_01 Chandelier_03 lion_head horse_statue_01 street_lamp_01'.split()])
L=[f'Blender {bpy.app.version_string}, {h} px, {n} echantillons'];os.makedirs(H+'/images',exist_ok=True);E=dict(os.environ,GPU='1')
for nom,f,v in(('porte','facade.py','choc'),('palais','facade.py','large'),('salle','salle.py','salle')):
    print('Image',nom,'...',flush=True);t=time.time();r=subprocess.run([bpy.app.binary_path,'-b','-P',f'{H}/{f}','--',f'{H}/images/{nom}.png',h,n,v],env=E,capture_output=True,text=True,errors='replace');ok=os.path.exists(f'{H}/images/{nom}.png');L.append(f'{nom} : {time.time()-t:.0f} s '+('OK' if ok else 'ECHEC'));L+=[q for q in r.stdout.splitlines() if q.startswith(('CARTE','PRET','FINI')) or 'Time:' in q[-40:]][-4:]
    if not ok:L+=(r.stdout+r.stderr).splitlines()[-12:]
open(H+'/resultat.txt','w',encoding='utf-8').write('\n'.join(L));print('\n'.join(L))
