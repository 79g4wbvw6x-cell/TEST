"""Corrige le flash à 16 s : le dernier nuage, coupé net à l'image 968, se déchire maintenant vers les bords. python3 voile.py film.mp4 sortie.mp4 [son.wav]"""
import sys,subprocess as sp,numpy as np,cv2
F,O=sys.argv[1:3];SON=sys.argv[3] if len(sys.argv)>3 else None;W,H,A,N=1080,1920,968,30
r=sp.Popen(['ffmpeg','-loglevel','error','-i',F,'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+bicubic','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE)
w=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-']+(['-i',SON] if SON else ['-i',F])+['-map','0:v','-map','1:a']+(['-c:a','aac','-b:a','320k'] if SON else ['-c:a','copy'])+['-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic','-movflags','+faststart',O],stdin=sp.PIPE)
g=np.random.default_rng(4);b=sum(cv2.resize(g.random((int(1.8*k)+2,k+2)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)/2**i for i,k in enumerate((3,6,12,24,48)));b=(b-b.min())/(b.max()-b.min())
y,x=np.mgrid[0:H,0:W].astype('f4');cx,cy=W/2,H*.44;R=np.hypot((x-cx)/W,(y-cy)/H)/.75
lit=lambda:np.frombuffer(r.stdout.read(W*H*3),'u1').reshape(H,W,3).astype('f4')
pre=None
for n in range(2700):
    q=r.stdout.read(W*H*3)
    if len(q)<W*H*3:print('fin a',n);break
    if n==A-1:pre=np.frombuffer(q,'u1').reshape(H,W,3).astype('f4')
    if A<=n<A+N:
        a=np.frombuffer(q,'u1').reshape(H,W,3).astype('f4')
        if n==A:      # à quel point le voile couvrait l'image, mesuré sur les deux images voisines
            P=[cv2.GaussianBlur(k,(0,0),6)[::12,::12].reshape(-1,3) for k in(a,pre)];s=[];c=[]
            for k in range(3):u,v=np.polyfit(P[0][:,k],P[1][:,k],1);s.append(u);c.append(v)
            s=np.array(s,'f4');c=np.array(c,'f4');print('reste visible',s.round(2),'voile',c.round(0))
        t=(n-A+1)/N;z=1+.9*t;M=np.array([[1/z,0,cx-cx/z],[0,1/z,cy-cy/z]],'f4');nu=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        m=np.clip((.55*nu+.45*R+.30-1.45*t)/.55,0,1);m=(m*m*(3-2*m))*(1-t)**.5;m=1-(1-m)*min(1,(n-A+1)/9)**1.3 if n<A+8 else m;m=m[...,None]
        q=(a*(1-m)+(a*s+c)*m).clip(0,255).round().astype('u1').tobytes()
    w.stdin.write(q)
w.stdin.close();w.wait()
