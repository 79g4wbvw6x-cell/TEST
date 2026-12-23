"""Débruitage (Intel OIDN), halo, étalonnage. post.py image.exr sortie.png [largeur]"""
import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import OpenEXR,cv2,numpy as np,ctypes as C,sys
D=os.environ.get('OIDN','/tmp/claude-0/s/902918356511/scratchpad/oidn/lib/');L=C.CDLL(D+'libOpenImageDenoise.so.2')
for f in('oidnNewDevice','oidnNewFilter'):getattr(L,f).restype=C.c_void_p
V=C.c_void_p;Z=C.c_size_t
L.oidnNewDevice.argtypes=[C.c_int];L.oidnCommitDevice.argtypes=[V];L.oidnNewFilter.argtypes=[V,C.c_char_p];L.oidnSetSharedFilterImage.argtypes=[V,C.c_char_p,V,C.c_int,Z,Z,Z,Z,Z];L.oidnSetFilterBool.argtypes=[V,C.c_char_p,C.c_bool];L.oidnCommitFilter.argtypes=L.oidnExecuteFilter.argtypes=L.oidnReleaseFilter.argtypes=[V]
dev=L.oidnNewDevice(1);L.oidnCommitDevice(dev)
def debruite(c,a,n):
    h,w=c.shape[:2];o=np.empty_like(c);f=L.oidnNewFilter(dev,b'RT')
    for k,x in((b'color',c),(b'albedo',a),(b'normal',n),(b'output',o)):L.oidnSetSharedFilterImage(f,k,x.ctypes.data,3,w,h,0,0,0)
    L.oidnSetFilterBool(f,b'hdr',True);L.oidnCommitFilter(f);L.oidnExecuteFilter(f);L.oidnReleaseFilter(f);return o
def lire(p):
    c=OpenEXR.File(p).channels();k=next((c[q] for q in c if q in('RGB','RGBA')),None)
    a=k.pixels if k is not None else np.stack([next(c[q].pixels for q in c if q.split('.')[-1]==z) for z in 'RGB'],-1)
    return np.ascontiguousarray(a[:,:,2::-1].astype('f4'))
def lit(p):return lire(p+'.exr'),np.clip(lire(p+'_a.exr'),0,1),lire(p+'_n.exr')
def grade(x,expo=1,bloom=.09,W=1920):
    x=x*expo;h,w=x.shape[:2];k=w/1280
    b=np.minimum(x,14);b=b*np.clip((b.max(2,keepdims=True)-.9)/.8,0,1);g=0
    q=cv2.resize(b,(w//4,h//4),interpolation=cv2.INTER_AREA)
    for s,p in((2.2,.5),(7,.32),(22,.18)):g=g+p*cv2.GaussianBlur(q,(0,0),s*k)
    x=x+bloom*4*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)*np.array([.22,.48,1],'f4')
    # courbe filmique (ACES simplifiée) avec un peu de désaturation des hautes lumières
    m=np.array([[.90,.08,.02],[.04,.90,.06],[.01,.09,.90]],'f4');x=np.maximum(x@m.T,0)*.82
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.clip(x,0,1)**(1/2.2)
    if W!=w:x=cv2.resize(x,(W,W*h//w),interpolation=cv2.INTER_LANCZOS4)
    h,w=x.shape[:2];y,u=np.mgrid[0:h,0:w].astype('f4');v=((u/w-.5)**2*1.1+(y/h-.5)**2)
    return np.clip(x*(1-.55*v)[...,None],0,1)
_t=lambda x:(255*np.clip(cv2.cvtColor(np.clip(x,0,4),cv2.COLOR_BGR2GRAY)/(1+cv2.cvtColor(np.clip(x,0,4),cv2.COLOR_BGR2GRAY)),0,1)).astype('u1')
def bord(mx,my,w,h):       # rejette ce qui vient du bord de l'image voisine (sinon : fins traits lumineux quand la caméra bouge vite)
    b=((mx>=4)&(mx<w-5)&(my>=4)&(my<h-5)).astype('u1');return cv2.erode(b,np.ones((9,9),'u1'),borderType=cv2.BORDER_REPLICATE).astype('f4')[...,None]
class Suite:
    # moyenne le bruit de 5 images voisines, recalées sur le mouvement, avant le débruitage final
    def __init__(s,d):s.d=d;s.m={};s.f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    def g(s,i):
        if i not in s.m:
            p=f'{s.d}/{i:05d}'
            if not os.path.exists(p+'.ok'):return None
            c,a,n=lit(p);d=debruite(c,a,n);s.m[i]=(c,a,n,d,_t(d))
            for k in[k for k in s.m if k<i-6]:del s.m[k]
        return s.m[i]
    def image(s,i,R=2):
        c,a,n,d,y=s.g(i);h,w=y.shape;Y,X=np.mgrid[0:h,0:w].astype('f4');S=d.copy();P=np.ones((h,w,1),'f4')
        for j in range(i-R,i+R+1):
            if j==i:continue
            v=s.g(j)
            if v is None:continue
            fl=s.f.calc(y,v[4],None);mx,my=X+fl[...,0],Y+fl[...,1];W=lambda q:cv2.remap(q,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(9,9,9))
            dj=W(v[3]);aj=W(v[1]);e=np.abs(dj-d).max(2,keepdims=True)/(d.max(2,keepdims=True)+.04);ea=np.abs(aj-a).max(2,keepdims=True)
            k=np.exp(-(e/.16)**2)*np.exp(-(ea/.1)**2);k=cv2.GaussianBlur(k,(0,0),1.2)[...,None]*bord(mx,my,w,h)
            k=k*(.9 if abs(j-i)==1 else .55);S+=k*np.maximum(dj,0);P+=k
        return (S/P).astype('f4')
def image(p,expo=1,bloom=.09,W=1920):return grade(debruite(*lit(p)),expo,bloom,W)
if __name__=='__main__':cv2.imwrite(sys.argv[2],(image(sys.argv[1],W=int(sys.argv[3]) if len(sys.argv)>3 else 1920)*255+.5).astype('u1'))
