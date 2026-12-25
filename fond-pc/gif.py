"""Images 1920 sans grain pour le GIF : gif.py lum.npy dossier k/n (boucle accélérée 2x : 10 s à 12,5 i/s)"""
import sys,cv2,numpy as np,melange as m
L=np.load(sys.argv[1],mmap_mode='r');k,n=map(int,sys.argv[3].split('/'));P=np.stack([cv2.resize(np.asarray(l,'f4'),(1920,1080),interpolation=cv2.INTER_AREA) for l in L])
for i in range(k,125,n):cv2.imwrite(f'{sys.argv[2]}/{i:03d}.png',(m.image(P,i*.16)*255+.5).clip(0,255).astype('u1'))
