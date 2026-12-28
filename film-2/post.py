"""post.py dossier plan1,plan2 largeur sortie.jpg : débruitage, brume, halo, couleurs"""
import sys,json;sys.path.insert(0,'/tmp/claude-0/s/902918356511/scratchpad/gelV');import numpy as np,cv2,OpenEXR,importlib.util
s=importlib.util.spec_from_file_location('oidn','/tmp/claude-0/s/902918356511/scratchpad/gelV/post.py');O=importlib.util.module_from_spec(s);s.loader.exec_module(O)
def image(f):
    c={k.split('.',1)[1]:v.pixels for k,v in OpenEXR.File(f+'.exr').channels().items()};J=json.load(open(f+'.json'));g=lambda k:np.ascontiguousarray(c[k][...,2::-1].astype('f4'))
    x=O.debruite(g('Combined'),np.ascontiguousarray(np.clip(g('Denoising Albedo'),0,1)),np.ascontiguousarray(np.stack([c['Denoising Normal.'+a] for a in 'XYZ'],-1).astype('f4')));z=np.minimum(c['Denoising Depth.Z'].astype('f4'),400);z=np.where(z<=0,400,z);h,w=z.shape
    Y,X=np.mgrid[0:h,0:w].astype('f4');R=np.array(J['R'],'f4');a=(X+.5-w/2)/(J['f']*h);b=-(Y+.5-h/2)/(J['f']*h);rz=(a*R[2,0]+b*R[2,1]-R[2,2])/np.sqrt(1+a*a+b*b);D,H=J['br'];q=rz*z/H;q=np.where(abs(q)<1e-3,1e-3,q);od=np.exp(-J['z']/H)*z/D*(1-np.exp(-np.clip(q,-40,40)))/q;T=np.exp(-np.clip(od,0,20))[...,None]
    amb=np.array([.040,.024,.017],'f4');y=x*T+amb*(1-T)
    q=np.minimum(y,12);l=q.max(2,keepdims=True);q=q*np.clip((l-.7)/.8,0,1);p=cv2.resize(q,(w//4,h//4),interpolation=cv2.INTER_AREA);k=w/540/4;b=sum(m*cv2.GaussianBlur(p,(0,0),s*k) for m,s in((.05,2.5),(.035,12),(.030,48)));y=y+cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC)
    y=y*1.5;y=(y*(2.51*y+.03))/(y*(2.43*y+.59)+.14);y=np.clip(y,0,1)**(1/2.2);return y
if __name__=='__main__':cv2.imwrite(sys.argv[4],np.hstack([np.clip(cv2.resize(image(f'{sys.argv[1]}/{p}'),(int(sys.argv[3]),int(sys.argv[3])*16//9),interpolation=cv2.INTER_AREA)*255+.5,0,255).astype('u1') for p in sys.argv[2].split(',')]),[1,94])
