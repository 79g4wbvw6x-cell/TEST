"""Deuxième série : une seule couleur par impression. python3 3d/outils/modeles2.py"""
from modeles import *
from PIL import Image,ImageOps,ImageFilter
PHI=math.pi*(3-5**.5)
# 6. LE BLOC : M de face, Z de côté, les initiales de Mandat Zéro
def bloc():
    n=60
    def fit(c):
        b=c.bounds();return c.translate((-(b[0]+b[2])/2,-(b[1]+b[3])/2)).scale((n/(b[2]-b[0]),n/(b[3]-b[1])))
    e=11.5;h=n/2
    M_=C([[(-h,-h),(-h+e,-h),(-h+e,h-19),(0,-6),(h-e,h-19),(h-e,-h),(h,-h),(h,h),(h-e,h),(0,10),(-h+e,h),(-h,h)]])
    Z_=C([[(-h,-h),(h,-h),(h,-h+e),(-h+17,-h+e),(h,h-e),(h,h),(-h,h),(-h,h-e),(h-17,h-e),(-h,-h+e)]])
    O_=C.circle(h,160)
    a=ext(M_,200,-100).rotate((90,0,0));z=ext(Z_,200,-100).rotate((90,0,0)).rotate((0,0,90));o=ext(O_,200,-100)
    m=a^z^o
    for nom,t,ref in(('M',m.rotate((-90,0,0)),M_),('Z',m.rotate((0,0,-90)).rotate((-90,0,0)),Z_),('0',m,O_)):
        print('  ombre',nom,round(t.project().area()/ref.area()*100,1),'%')
    m=max(m.decompose(),key=lambda x:x.volume())
    print('  morceaux',[round(x.volume()) for x in m.decompose()])
    save('6-bloc-MZ0',m,'papier')
# 7. LA LANTERNE : un dôme percé de 348 places
def lanterne():
    R,Ht,w=52,112,2.0;N=70;prof=[]
    r=lambda z:R*max(0,1-(z/Ht)**1.9)**.62
    zs=[Ht*(1-(1-i/N)**1.8) for i in range(N+1)]
    out=C([[(0,0)]+[(r(z),z) for z in zs]]);inn=C([[(0,-1),(R-w,-1)]+[(max(0,r(z*Ht/(Ht-w*1.4))-w),z) for z in [q*(Ht-w*1.4)/Ht for q in zs]]])
    m=M.revolve(out,128)-M.revolve(inn,128);H=[];tr=[]
    # places réparties selon l'angle d'or, à densité constante
    z0,z1=9,Ht*.945;f=np.linspace(z0,z1,4000);rr=np.array([r(z) for z in f]);ds=np.hypot(np.gradient(rr),np.gradient(f))*rr;cum=np.cumsum(ds);cum/=cum[-1]
    pitch=(2*math.pi*np.sum(ds)/348)**.5
    for i in range(348):
        z=float(np.interp((i+.5)/348,cum,f));a=i*PHI;q=r(z);d=(r(z+.5)-r(z-.5))
        nrm=np.array([1,-d]);nrm/=np.hypot(*nrm);el=math.degrees(math.atan2(nrm[1],nrm[0]))
        k=.5+.5*math.cos(3*a+z*.05);rad=pitch*(.2+.105*k)
        tr.append(M.cylinder(12,rad*.8,rad*1.15,20).translate((0,0,-6)).rotate((0,90-el,0)).translate((q,0,z)).rotate((0,0,math.degrees(a))))
        H.append([round(q*math.cos(a),2),round(q*math.sin(a),2),round(z,2),round(rad,2)])
    m-=M.batch_boolean([M()]+tr,__import__('manifold3d').OpType.Add)
    save('7-lanterne',m,'papier')
    s=cyl(R+5,3)+cyl(R-w-.4,6)-cyl(20,20,0,0,1.6);save('7-lanterne-socle',s,'encre')
    json.dump(H,open(OUT+'../lanterne-trous.json','w'));print('  pas',round(pitch,2))
# 8. L'IMAGE CACHÉE : lithophanie, la photo n'apparaît qu'avec une lumière derrière
def cachee():
    W,Hh,st=150,95,.42;im=Image.open(H+'/../../my-video/public/teaser/photos/senat-hemicycle.jpg').convert('L')
    nx,nz=int(W/st),int(Hh/st);im=ImageOps.autocontrast(ImageOps.fit(im,(nx,nz),Image.LANCZOS),cutoff=1).filter(ImageFilter.UnsharpMask(2,90,2))
    L=(np.asarray(im)/255.)**1.0;t=.8+(1-L)*2.4;b=5
    t[:b]=3.4;t[-b:]=3.4;t[:,:b]=3.4;t[:,-b:]=3.4
    Image.fromarray(np.uint8((t-.8)/2.6*255)).save(H+'/cachee.png')   # épaisseur, pour les rendus
    Rr=120;ang=np.linspace(-W/2/Rr,W/2/Rr,nx);z=np.linspace(Hh,0,nz);V=[];
    def surf(rad): return np.stack([rad*np.sin(ang)[None,:],-rad*np.cos(ang)[None,:]+Rr,np.broadcast_to(z[:,None],(nz,nx))],-1)
    rf=np.full((nz,nx),float(Rr));A=surf(rf);B=surf(rf-t)
    v=np.concatenate([A.reshape(-1,3),B.reshape(-1,3)]);id_=np.arange(nx*nz).reshape(nz,nx);o=nx*nz;F=[]
    a,b_,c,d=id_[:-1,:-1].ravel(),id_[:-1,1:].ravel(),id_[1:,:-1].ravel(),id_[1:,1:].ravel()
    F+=[np.stack([a,c,b_],1),np.stack([b_,c,d],1),np.stack([a,b_,c],1)+o,np.stack([b_,d,c],1)+o]
    rim=np.concatenate([id_[0,:],id_[1:,-1],id_[-1,-2::-1],id_[-2:0:-1,0]]);q=np.roll(rim,-1);F+=[np.stack([rim,q,rim+o],1),np.stack([q,q+o,rim+o],1)]
    f=np.concatenate(F)
    mesh=trimesh.Trimesh(v,f,process=False);
    if mesh.volume<0: mesh.invert()
    m=M(__import__('manifold3d').Mesh(mesh.vertices.astype('f4'),mesh.faces.astype('u4')))
    # pied : une semelle courbe qui tient la plaque debout
    foot=(M.cylinder(3,Rr+9,Rr+9,256)-M.cylinder(9,Rr-13,Rr-13,256).translate((0,0,-1)))^M.cube((W*.93,400,20),True).translate((0,-200-60,0))
    m=m+foot.translate((0,Rr,0));save('8-image-cachee',m,'papier')
# 9. L'ÉVENTAIL : 8 lames qui s'entraînent, fermé dans la poche, ouvert en hémicycle
AL=34.;ST=(180-AL)/7;EP=1.6
def eventail():
    ro=98;c0=90;pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
    def sec(r0,r1,k=48):
        A=[c0-AL/2+AL*i/k for i in range(k+1)];return C([[pol(r1,a) for a in A]+[pol(r0,a) for a in A[::-1]]])
    base=(sec(4,ro)+C.circle(9.5,96)).offset(-1.5,JoinType.Round,2,S).offset(1.5,JoinType.Round,2,S)-C.circle(3.2,64)
    # places gravées : le motif se répète d'une lame à l'autre et la limite entre deux lames tombe entre deux points
    pts=C();mil=c0-AL/2+ST/2
    for r,k in((46,3),(54,4),(62.5,4),(71.5,5),(80.5,6),(90,6)):
        d=ST/k*math.pi/180*r*.33
        for j in range(-12,13):
            a=mil+(j-(k-1)/2)*ST/k
            if (AL/2-abs(a-c0))*math.pi/180*r>d+.8: pts+=C.circle(d,40).translate(pol(r,a))
    for nom,tet,rain in(('A',30,37.5),('B',37.5,30)):
        sl=C()
        for i in range(41): sl+=C.circle(1.85,28).translate(pol(rain,c0+ST/2-ST*i/40))
        x,y=pol(tet,c0+ST/2);save('9-eventail-lame-'+nom,ext(base-sl,EP)-ext(pts,2,.8)+cyl(1.5,1.4,x,y,EP-.01),'encre')
    save('9-eventail-axe',cyl(6.5,1.6)+cyl(2.95,8*EP+.5+1.8,0,0,1.5),'encre')
    save('9-eventail-capuchon',cyl(6.5,2.6)-cyl(3.03,3,0,0,.8),'encre')
# 10. LE VASE : 5, 9 puis 13 lobes, les trois rangs du logo
def vase():
    Hh,nz,nt=170,110,270
    def ring(z,off):
        u=z/Hh;R=34+15*math.sin(math.pi*min(1,u*1.05)**.85)-7*u+5*max(0,(u-.8)/.2)**2
        w=[max(0,1-abs(u-c)/.5) for c in(0,.5,1)];tw=1.05*u*u*(3-2*u)
        th=np.linspace(0,2*math.pi,nt,endpoint=False);rr=np.full(nt,R)
        for k,q,A in zip((5,9,13),w,(5.4,4.6,3.6)): q=q*q*(3-2*q);rr+=A*q*(np.abs(np.cos(k*(th-tw)/2))**1.15-.55)*2*.72
        x,y=rr*np.cos(th),rr*np.sin(th)
        if off:
            tx,ty=np.roll(x,-1)-np.roll(x,1),np.roll(y,-1)-np.roll(y,1);l=np.hypot(tx,ty);x,y=x-ty/l*off,y+tx/l*off
        return np.stack([x,y,np.full(nt,z)],1)
    def solid(zs,off):
        v=np.concatenate([ring(z if z<=Hh else Hh,off)+[0,0,z-min(z,Hh)] for z in zs]);n=len(zs);F=[]
        i=np.arange(nt);j=(i+1)%nt
        for k in range(n-1): F+=[np.stack([k*nt+i,k*nt+j,(k+1)*nt+i],1),np.stack([k*nt+j,(k+1)*nt+j,(k+1)*nt+i],1)]
        c0,c1=len(v),len(v)+1;v=np.concatenate([v,[[0,0,zs[0]],[0,0,zs[-1]]]]);F+=[np.stack([j,i,np.full(nt,c0)],1),np.stack([(n-1)*nt+i,(n-1)*nt+j,np.full(nt,c1)],1)]
        return M(__import__('manifold3d').Mesh(v.astype('f4'),np.concatenate(F).astype('u4')))
    m=solid(list(np.linspace(0,Hh,nz)),0)-solid(list(np.linspace(2,Hh,nz))+[Hh+2],1.6)
    save('10-vase',m,'encre')
if __name__=='__main__':
    bloc();lanterne();cachee();eventail();vase()
    json.dump(PARTS,open(OUT+'../pieces2.json','w'),indent=1,ensure_ascii=False)
    for k,v in PARTS.items(): print(k,v)
