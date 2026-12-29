"""Ajoute une couche de texte à la vidéo déjà montée. pose.py film.mp4 dossier_couche sortie.mp4 [début fin]"""
import sys,os,cv2,numpy as np,subprocess as sp
def couche(f,W=1080,H=1920):
    t=cv2.imread(f,-1).astype('f4');t/=65535. if t.max()>255 else 255.;return cv2.resize(t,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1) if t.shape[1]!=W else t
def ajoute(a,t):return (a*(1-t[...,3:])+t[...,:3]*255*t[...,3:]).clip(0,255).round().astype('u1')
if __name__=='__main__':
    F,D,O=sys.argv[1:4];a_,b_=[int(v) for v in sys.argv[4:6]] if len(sys.argv)>5 else (0,2700);W,H=1080,1920
    r=sp.Popen(['ffmpeg','-loglevel','error','-ss',str(a_/60),'-i',F,'-frames:v',str(b_-a_),'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+bicubic','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE)
    w=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-ss',str(a_/60),'-t',str((b_-a_)/60),'-i',F,'-map','0:v','-map','1:a','-c:a','aac','-b:a','320k','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic','-movflags','+faststart',O],stdin=sp.PIPE)
    for n in range(a_,b_):
        q=r.stdout.read(W*H*3)
        if len(q)<W*H*3:print('fin',n);break
        g=os.path.join(D,f'{n:05d}.png')
        if os.path.exists(g):q=ajoute(np.frombuffer(q,'u1').reshape(H,W,3).astype('f4'),couche(g)).tobytes()
        w.stdin.write(q)
    w.stdin.close();w.wait()
