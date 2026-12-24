"""Débruitage, brume (selon distance et hauteur), couleurs. etalon.py dossier_exr dossier_jpg [largeur] [k/n]"""
import sys,json,os,glob;S='/tmp/claude-0/s/902918356511/scratchpad/';sys.path.insert(0,S+'gelV');import post,cv2,numpy as np,OpenEXR
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from temps import TF,ss
_rn=np.random.default_rng(3);BR=[cv2.GaussianBlur(np.tile(_rn.random((256,256)).astype('f4'),(3,3)),(0,0),s)[256:512,256:512] for s in(3,7,18,40)];BR=sum(w*(b-b.mean())/b.std() for w,b in zip((.18,.3,.4,.5),BR))
def bruit(x,y):return cv2.remap(BR,(x%256).astype('f4'),(y%256).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def embruns(y,J,r,t,cs):      # la chute du dernier domino chasse un mur d'embruns sur l'eau
    h,w=y.shape[:2];q=4;R=cv2.resize(r,(w//q,h//q),interpolation=cv2.INTER_AREA);tt=cv2.resize(t.astype('f4'),(w//q,h//q),interpolation=cv2.INTER_NEAREST);s=J['t']-TF+.05;k=J['k'];L=426*k;c=np.array(J['im'][:2]);d=np.array(J['dir'][:2]);n=np.array([d[1],-d[0]]);oz=J['o'][2]
    av=L*(.02+.95*(1-np.exp(-s/1.5)));ep=L*(.035+.075*(1-np.exp(-s/1.2)));ht=L*(.03+.20*(1-np.exp(-s/.8)));fo=min(1,s/.12)*np.exp(-s/1.7)*1.3
    sol=(abs(R[...,2]*tt+oz)<L*.004)&(R[...,2]<0);al=np.zeros(tt.shape,'f4');N=44;t0,t1=L*.7,L*5.2
    for i in range(N):
        u=t0+(t1-t0)*(i+.5+.5*np.sin(np.arange(tt.shape[1])*12.9898+np.arange(tt.shape[0])[:,None]*78.233))/N;X=R*u[...,None];px,py,z=X[...,0]-c[0],X[...,1]-c[1],X[...,2]+oz;z=abs(z)      # sous l'eau : le reflet des embruns
        a,b=px*d[0]+py*d[1],px*n[0]+py*n[1];g=np.hypot(np.maximum(abs(a)-L*.42,0),np.maximum(abs(b)-L*.2,0))      # distance au bord de la dalle
        B=.8*bruit(px/L*62+s*2,py/L*62+z/L*50-s*5)+.4*bruit(px/L*130+z/L*60-s*6,py/L*130+z/L*120-s*9);hh=ht*np.exp(.38*B)
        av2=av*(1+.16*B);x_=(g-av2)/ep;de=np.where(x_>0,np.exp(-(x_/2.1)**2),np.exp(-(x_/1.5)**2))*np.exp(-np.maximum(z,0)/hh)*np.clip(.8+.4*B,.05,3);al+=np.where(u<tt,de,np.where(sol,de*.6,0))*(t1-t0)/N/L
    al=1-np.exp(-cv2.GaussianBlur(al,(0,0),1.2*w/1080+.3)*3.6*fo);al=cv2.resize(al,(w,h),interpolation=cv2.INTER_CUBIC)[...,None].clip(0,1);C=np.array([.60,.62,.70],'f4')*.85+np.array([.35,.75,1.35],'f4')*(.55*cs**5+.7*cs**50);return y*(1-al)+C*al
def lit_(f):
    x=post.debruite(*post.lit(f));c=OpenEXR.File(f+'_z.exr').channels();z=next(iter(c.values())).pixels;return x,np.clip(z[...,0] if z.ndim>2 else z,0,1).astype('f4'),json.load(open(f+'.ok'))
def etalon(f,W=None,temps=None,cache=None):
    if cache:x,z,J=cache['v']
    else:x,z,J=lit_(f)
    if cache is not None:cache['v']=(x,z,J)
    if temps is not None:J=dict(J,t=temps)
    h,w=x.shape[:2];Y,X=np.mgrid[0:h,0:w].astype('f4');k=J['k'];H0=J['h'];u=J['u'];R=np.array(J['R'],'f4')
    a=(X+.5-w/2)/(J['f']*h);b=-(Y+.5-h/2)/(J['f']*h);r=a[...,None]*R[:,0]+b[...,None]*R[:,1]-R[:,2];r/=np.linalg.norm(r,axis=2)[...,None]
    t=300*z/np.maximum(1.0001-z,1e-4)**.0;t=np.where(z>.995,300+3e5*(z-.995)/.005,300*z);zc=J['o'][2]      # unités de la scène : le domino suivi mesure 0,5
    D,H=J['br']
    q=r[...,2]*t/H;od=np.exp(-zc/H)*t/D*np.where(abs(q)<1e-3,1,(1-np.exp(-np.clip(q,-60,60)))/np.where(abs(q)<1e-3,1,q));T=np.exp(-np.clip(od,0,30))[...,None]
    az=np.radians(J['az']);cs=np.clip(r@np.array([np.sin(az),np.cos(az),.1],'f4')/1.005,0,1)[...,None]
    F=np.array([.40,.34,.38],'f4')*.62+np.array([.30,.62,1.18],'f4')*((.30-.08*ss(23.5,26.8,u))*cs**6+(.75-.35*ss(23.5,26.8,u))*cs**60);y=np.maximum(x*T+F*(1-T),0)
    el=np.radians(8);so=np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)],'f4');an=np.degrees(np.arccos(np.clip(r@so,-1,1)));vu=(z>.995)[...,None];vu=cv2.GaussianBlur(vu.astype('f4'),(0,0),.7)[...,None]
    y=y+vu*(np.array([5.2,8.2,10.],'f4')*np.clip((1.25-an)/.10,0,1)[...,None]+np.array([.25,.52,.95],'f4')*(.55*np.exp(-an/2.6))[...,None])      # le disque du soleil et sa lueur
    y=embruns(y,J,r,t,cs) if J['t']>TF-.05 else y
    q=np.minimum(y,10)*np.clip((y.max(2,keepdims=True)-1),0,1);k_=w/540;p=cv2.resize(q,(w//4,h//4),interpolation=cv2.INTER_AREA);g=0
    for s in(3,14,46):g=g+.05*cv2.GaussianBlur(p,(0,0),s*k_/4)
    y=y+cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)
    y=y*(1.05-.40*ss(23.5,26.8,u));y=(y*(2.51*y+.03))/(y*(2.43*y+.59)+.14);y=np.clip(y,0,1)**(1/2.2);g=y.mean(2,keepdims=True);y=g+(y-g)*1.16;y=y+.10*(y-.45)*(1-abs(2*y-1))
    if W and W!=w:y=cv2.resize(y,(W,W*h//w),interpolation=cv2.INTER_LANCZOS4)
    return (np.clip(y,0,1)*255+.5).astype('u1')
if __name__=='__main__':
    a,o=sys.argv[1:3];W=int(sys.argv[3]) if len(sys.argv)>3 else None;k,n=map(int,(sys.argv[4] if len(sys.argv)>4 else '0/1').split('/'));os.makedirs(o,exist_ok=True)
    for f in sorted(glob.glob(a+'/*.ok'))[k::n]:
        d=f'{o}/{os.path.basename(f)[:-3]}.jpg'
        if not os.path.exists(d):cv2.imwrite(d,etalon(f[:-3],W),[1,97])
