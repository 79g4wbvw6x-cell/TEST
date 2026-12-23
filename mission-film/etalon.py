"""Débruitage + couleurs franches (sans vignette ni voile). etalon.py dossier_exr dossier_jpg [largeur] [k/n]"""
import sys,os,glob
S='/tmp/claude-0/s/902918356511/scratchpad/';sys.path.insert(0,S+'gelV');import post,cv2,numpy as np
def grade(x,W):
    h,w=x.shape[:2];b=np.minimum(x,8)*np.clip((x.max(2,keepdims=True)-1.1)/.9,0,1);q=cv2.resize(b,(w//4,h//4),interpolation=cv2.INTER_AREA);k=w/720
    x=x+.10*cv2.resize(.6*cv2.GaussianBlur(q,(0,0),4*k)+.4*cv2.GaussianBlur(q,(0,0),16*k),(w,h),interpolation=cv2.INTER_CUBIC)*np.array([.5,.75,1],'f4')
    x=x*1.22;L=x.max(2,keepdims=True);y=np.where(L<.55,L,.55+.45*(1-np.exp(-(L-.55)/.45)));x=x*y/np.maximum(L,1e-5);x=x+(1-x)*np.clip((L-1.6)/5,0,.75)      # épaule douce, teinte gardée
    x=np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,1e-6)**(1/2.4)-.055);g=x.mean(2,keepdims=True);x=g+(x-g)*1.06
    if W!=w:x=cv2.resize(x,(W,W*h//w),interpolation=cv2.INTER_LANCZOS4);x=x+.35*(x-cv2.GaussianBlur(x,(0,0),1.2))
    return (np.clip(x,0,1)*255+.5).astype('u1')
if __name__=='__main__':
    a,o=sys.argv[1:3];W=int(sys.argv[3]) if len(sys.argv)>3 else 1080;k,n=map(int,(sys.argv[4] if len(sys.argv)>4 else '0/1').split('/'));os.makedirs(o,exist_ok=True)
    for f in sorted(glob.glob(a+'/*.ok'))[k::n]:
        d=f'{o}/{os.path.basename(f)[:-3]}.jpg'
        if not os.path.exists(d):cv2.imwrite(d,grade(post.debruite(*post.lit(f[:-3])),W),[1,97])
