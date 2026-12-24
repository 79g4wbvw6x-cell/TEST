"""Débruitage, brume (selon la distance et la hauteur), couleurs. etalon.py dossier plan [sortie.jpg]"""
import sys,json;S='/tmp/claude-0/s/902918356511/scratchpad/';sys.path.insert(0,S+'gelV');import post,cv2,numpy as np,OpenEXR
d,n=sys.argv[1:3];b=f'{d}/{n}/'
x=post.debruite(post.lire(b+'c0000.exr'),np.clip(post.lire(b+'a0000.exr'),0,1),post.lire(b+'n0000.exr'));c=OpenEXR.File(b+'z0000.exr').channels();z=next(iter(c.values())).pixels;z=z[...,0] if z.ndim>2 else z
J=json.load(open(f'{d}/{n}.json'));h,w=x.shape[:2];Y,X=np.mgrid[0:h,0:w].astype('f4');u=(X+.5-w/2)/(J['f']*36/36*h if 0 else J['f']*h);v=-(Y+.5-h/2)/(J['f']*h);R=np.array(J['R']);r=u[...,None]*R[:,0]+v[...,None]*R[:,1]-R[:,2];L=np.linalg.norm(r,axis=2);dist=np.minimum(z,1e9)/J['k'];zc=J['o'][2]/J['k'];dz=r[...,2]*1.;dn=r/L[...,None]
E_=dict(A=.006,B=1.0,C=14.,D=210.)[n];D,H=E_*40,E_*7      # la brume grandit avec l'échelle du plan
t=np.where(z>1e8,3e5,dist*L);a=dn[...,2]*t/H;od=np.exp(-zc/H)*t/D*np.where(abs(a)<1e-3,1,(1-np.exp(-np.clip(a,-60,60)))/np.where(abs(a)<1e-3,1,a));T=np.exp(-np.clip(od,0,30))[...,None]
az=np.radians(J['az']);cs=np.clip(dn@np.array([np.sin(az),np.cos(az),.1])/1.005,0,1)[...,None]
F=np.array([.40,.34,.38],'f4')*.62+np.array([.30,.62,1.18],'f4')*(.30*cs**6+.75*cs**60)      # BGR : brume mauve, dorée vers le soleil
y=x*T+F*(1-T);y=np.maximum(y,0)
q=np.minimum(y,10)*np.clip((y.max(2,keepdims=True)-1)/1.,0,1);k=w/540
for s,p in((3,.05),(14,.05),(46,.05)):y=y+p*cv2.GaussianBlur(q,(0,0),s*k)
y=y*1.05;y=(y*(2.51*y+.03))/(y*(2.43*y+.59)+.14);y=np.clip(y,0,1)**(1/2.2);g=y.mean(2,keepdims=True);y=g+(y-g)*1.16
y=y+.10*(y-.45)*(1-abs(2*y-1));y=cv2.resize(y,(w*3//4,h*3//4),interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[3],(np.clip(y,0,1)*255+.5).astype('u1'),[1,95]);print(n,x.mean(),np.percentile(dist[z<1e8],[5,50,95]))
