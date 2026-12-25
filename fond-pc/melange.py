"""Mélange des lumières. melange.py prep a.exr[,b.exr] lum.npy | image lum.npy t sortie.png | planche lum.npy t1,t2 sortie.jpg | video lum.npy sortie.mp4 k/n (+env LARG)"""
import sys,os,subprocess;sys.path.insert(0,'/tmp/claude-0/s/902918356511/scratchpad/gelV');import numpy as np,cv2
from math import pi
NL=20;DUR=20.;FPS=60
def prep(fs,o):
    import post,OpenEXR;s=0
    for f in fs:
        c={k.replace('ViewLayer.',''):v.pixels for k,v in OpenEXR.File(f).channels().items()};s=c if not s else {k:s[k]+c[k] for k in c}
    n=len(fs);g=lambda k:np.ascontiguousarray((s[k]/n)[...,2::-1].astype('f4'));al=np.ascontiguousarray(np.clip(g('Denoising Albedo'),0,1));no=np.ascontiguousarray(np.stack([s['Denoising Normal.'+a]/n for a in 'XYZ'],-1).astype('f4'))
    np.save(o,np.stack([post.debruite(g('Combined_'+k),al,no) for k in ['fixe','or']+[f'g{i:02d}' for i in range(NL)]]).astype('f2'))
def poids(t):      # boucle de 20 s : la lumière glisse d'un bord à l'autre puis revient, les trois places dorées respirent
    p=2*pi*t/DUR;x=(NL-1)/2-7.2*np.cos(p);i=np.arange(NL);w=1.0*np.exp(-((i-x)/1.05)**2)*1.5;x2=(NL-1)/2+8.5*np.cos(p-.7);w+=.35*np.exp(-((i-x2)/1.6)**2);w+=.02
    return np.r_[1.,.75+.45*np.sin(2*p-.6),w]
def image(L,t,expo=EX if 'EX' in globals() else 1.):
    w=poids(t);y=np.zeros(L.shape[1:],'f4')
    for k,l in zip(w,L):y+=np.asarray(l,'f4')*float(k)
    y*=expo;h,W=y.shape[:2];q=np.minimum(y,8)*np.clip((y.max(2,keepdims=True)-.8)/.8,0,1);p=cv2.resize(q,(W//8,h//8),interpolation=cv2.INTER_AREA);b=sum(a*cv2.GaussianBlur(p,(0,0),s*W/8/480) for a,s in((.05,2),(.035,9)));y+=cv2.resize(b,(W,h),interpolation=cv2.INTER_CUBIC)
    y=(y*(2.51*y+.03))/(y*(2.43*y+.59)+.14);y=np.sqrt(np.clip(y,0,1))**(1/1.1)
    return y*VIG(h,W)
_v={}
def VIG(h,W):
    if (h,W) not in _v:Y,X=np.mgrid[-1:1:h*1j,-1:1:W*1j];_v[h,W]=(1-.22*np.clip((X**2*.8+Y**2*.6),0,1.4)**1.5).astype('f4')[...,None]
    return _v[h,W]
_g=np.random.default_rng(1).normal(size=(1200,1200,1)).astype('f4')
def fini(y,s=0):      # grain infime : évite les paliers dans les dégradés sombres
    h,W=y.shape[:2];g=np.tile(np.roll(_g,(s*397%1200,s*211%1200),(0,1)),(h//1200+1,W//1200+1,1))[:h,:W];return (np.clip(y,0,1)*255+.5+g*.55).clip(0,255).astype('u1')
if __name__=='__main__':
    m=sys.argv[1]
    if m=='prep':prep(sys.argv[2].split(','),sys.argv[3]);sys.exit()
    L=np.load(sys.argv[2],mmap_mode='r')
    if m=='image':cv2.imwrite(sys.argv[4],fini(image(L,float(sys.argv[3]))))
    if m=='planche':
        I=[fini(image(L,float(t))) for t in sys.argv[3].split(',')];n=2;cv2.imwrite(sys.argv[4],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,92])
    if m=='video':
        k,n=map(int,sys.argv[4].split('/'));N=int(DUR*FPS);a,b=k*N//n,(k+1)*N//n;h,W=L.shape[1:3]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{h}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf',os.environ.get('CRF','17'),'-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','120','-threads','1',sys.argv[3]],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(fini(image(L,i/FPS)).tobytes())
        p.stdin.close();sys.exit(p.wait())
