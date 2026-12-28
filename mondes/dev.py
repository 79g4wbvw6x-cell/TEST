"""Développement d'une image : débruitage, halo doux, courbe AgX, grain très léger. dev.py entrée.exr sortie.png"""
import sys,numpy as np,cv2,OpenEXR,os
S='/tmp/claude-0/s/902918356511/scratchpad/';sys.path.insert(0,S+'gelV');import post
def lit(f):
    c=OpenEXR.File(f,separate_channels=True).channels();g=lambda suf,l:np.stack([c[next(k for k in c if k.endswith(suf+'.'+x))].pixels for x in l],-1).astype('f4')
    return g('Combined' if any('Combined.R' in k for k in c) else 'Noisy Image','RGB'),g('Denoising Albedo','RGB'),g('Denoising Normal','XYZ')
def agx(x,sat=1.24,contr=1.22):
    M=np.array([[.842479062253094,.0423282422610123,.0423756549057051],[.0784335999999992,.878468636469772,.0784336],[.0792237451477643,.0791661274605434,.879142973793104]],'f4');x=np.maximum(x@M,1e-10);x=np.clip((np.log2(x)+12.47393)/(4.026069+12.47393),0,1)
    x2=x*x;x4=x2*x2;y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    y=np.clip(y,0,1);y=np.clip(.5+(y-.46)*contr-.02,0,1)**1.02 if contr!=1 else y;l=(y@np.array([.2126,.7152,.0722],'f4'))[...,None];y=l+(y-l)*sat
    I=np.array([[1.19687900512017,-.0528968517574562,-.0529716355144438],[-.0980208811401368,1.15190312990417,-.0980434501171241],[-.0990297440797205,-.0989611768448433,1.15107367264116]],'f4');return np.clip(y@I,0,1)      # déjà prêt pour l'écran
def dev(f,o,expo=0):
    x=post.debruite(*lit(f));h,w=x.shape[:2];b=np.minimum(x,12);g=sum(k*cv2.GaussianBlur(b,(0,0),h*s) for k,s in((.030,.004),(.028,.014),(.030,.045)));x=x*.93+g;y=agx(x*2**expo)
    Y,X=np.mgrid[0:h,0:w];v=((X/w-.5)**2*.7+(Y/h-.5)**2)[...,None];y=y*(1-.35*v);y+=np.random.default_rng(1).normal(0,.006,(h,w,1));cv2.imwrite(o,(np.clip(y,0,1)[...,::-1]*255+.5).astype('u1'))
if __name__=='__main__':dev(sys.argv[1],sys.argv[2],float(open(sys.argv[1]+'.expo').read()) if os.path.exists(sys.argv[1]+'.expo') else 0)
