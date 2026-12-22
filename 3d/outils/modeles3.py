"""Troisième série, à peindre au Posca. python3 3d/outils/modeles3.py"""
from modeles import *
from scipy.optimize import linear_sum_assignment
from manifold3d import Mesh
IT='instrument-serif-latin-400-italic.woff2'
def marque(h,gras=.12):
    """« Mandat Zéro » comme dans le logo, hauteur de capitale h, centré"""
    a=text('Mandat',h,'geist-sans-latin-600-normal.woff2',-.02);b=text('Zéro',h*1.06,IT).offset(gras,JoinType.Round,2,16)
    wa,wb=a.bounds(),b.bounds();b=b.translate((wa[2]-wb[0]+h*.32,0));c=a+b;x=c.bounds();return c.translate((-(x[0]+x[2])/2,0))
def bulle(r,e,x,y):  # calotte de rayon r et d'épaisseur e
    R=(r*r+e*e)/(2*e);return M.sphere(R,72).translate((x,y,e-R))^cyl(r+.01,e+1,x,y,-.02)
# 11. TON SIÈGE : le téléphone s'assoit dans un fauteuil dont le dossier est l'hémicycle
TUN=lambda yp:M.extrude(C([[(-5.5,-4),(5.5,-4),(5.5,5),(0,10.5),(-5.5,5)]]),80).rotate((90,0,0)).translate((0,yp+80,0))  # tunnel en ogive : pas de pont
def siege():
    inn,ar=88,13;W=inn+2*ar;R=W/2;seat=34;lean=15;ep=11
    dos=C.circle(R,256)^C.square((400,400)).translate((-200,0));bas=74
    pro=(dos+C.square((W,bas+.1)).translate((-R,-bas)))
    pro=pro.offset(-2,JoinType.Round,2,S).offset(2,JoinType.Round,2,S)
    cous=ext(pro,ep)
    bord=ext(pro.offset(-4.5,JoinType.Round,2,S),9,ep-1.4)       # galon : panneau rentré de 1,4 mm devant
    d=cous-bord;s=1.74;y0=3
    for x,y,l,_ in logo(s,y0): d-=bulle(DOT*s,1.9,x,y).mirror((0,0,1)).translate((0,0,ep-1.38))
    d-=ext(marque(9.5),5,ep-2.6).translate((0,-15,0))
    # arrière : mêmes boutons, en relief
    ar_=M()
    for x,y,l,_ in logo(s,y0): ar_+=bulle(DOT*s,1.8,x,y)
    ar_+=ext(marque(9.5),1.4,-.02).translate((0,-15,0))
    d+=ar_.rotate((0,180,0)).translate((0,0,.02))
    d=d.rotate((90,0,0)).rotate((0,0,180)) # dossier debout, avant vers +y -> on retourne
    d=d.rotate((0,0,180)) if d.bounding_box()[1]>0 else d
    # d : avant du dossier vers -y
    d=d.rotate((-lean,0,0)).translate((0,0,bas*math.cos(math.radians(lean))))
    prof=74
    pl=rrect(W,prof,3);y=-prof/2+6
    base=ext(pl,seat).translate((0,y,0))+M.hull(ext(pl.offset(-2.5,JoinType.Round,2,S),.1,-3)+ext(pl,.1,-.1)).translate((0,y,0))
    # accoudoirs roulés
    for sx in(-1,1):
        x=sx*(inn/2+ar/2)
        a=C.square((ar,30)).translate((-ar/2,0))+C.circle(ar/2+1.6,96).translate((0,31))
        a=M.extrude(a,prof-3).rotate((90,0,0)).translate((x,4.5,seat-1))
        base+=a
        for r,z in((ar/2+1.6-2.2,1.2),): base-=cyl(3.4,3).rotate((90,0,0)).translate((x,-prof+3+4.5+1.2,seat+30))
    # assise : coussin en pente vers le dossier + rebord qui retient le téléphone, passage de câble
    lip=M.hull(M.batch_boolean([M.sphere(4.5,48).translate((x,-prof+16,z)) for x in(-inn/2-1,inn/2+1) for z in(seat-2,seat+4)],__import__('manifold3d').OpType.Add));base+=lip
    # surpiqûre du coussin, puis puits et tunnel arrière pour le câble de charge
    base-=M.cube((W-14,1.5,1.5),True).rotate((45,0,0)).translate((0,-prof+6,seat-9))
    yp=-27;base-=ext(rrect(17,13,5),90,-10).translate((0,yp,0))+TUN(yp)
    m=base+(d-TUN(yp))
    m=m^M.cube((400,400,400),True).translate((0,0,197))
    save('11-siege',m,'papier');bb=m.bounding_box();print('  boite',[round(v,1) for v in bb],'morceaux',len(m.decompose()))
# 12. PLACE LIBRE : la plaque de rue, avec un hémicycle en guise de cartouche
def plaque():
    W,H_,e=190,104,4;Rc=47
    def forme(o): return (rrect(W,H_,9)+(C.circle(Rc,256).translate((0,H_/2-8)))).offset(-6,JoinType.Round,2,S).offset(6,JoinType.Round,2,S).offset(-o,JoinType.Round,2,S)
    f=forme(0);m=ext(f,e)+ext(forme(3)-forme(6),1.6,e-.01)
    s=1.38;cy=H_/2-3
    for x,y,l,_ in logo(s,cy): m+=bulle(DOT*s,2.0,x,y).translate((0,0,e-.02))
    m+=ext(marque(10),1.6,e-.01).translate((0,H_/2-18,0))
    a=text('PLACE',14,'geist-sans-latin-600-normal.woff2',.12);b=text('LIBRE',35,'geist-sans-latin-700-normal.woff2',.05)
    m+=ext(a,1.6,e-.01).translate((0,9,0))+ext(b,2,e-.01).translate((0,-24,0))
    for sx in(-1,1): m-=cyl(2.2,20,sx*(W/2-13),0,-5)+cyl(2.2,2.3,sx*(W/2-13),0,e-2.2,4.4)
    save('12-plaque',m,'papier')
# 13. LE FILM SCULPTÉ : 27 points forment M, Z, 0 puis le logo ; leur trajet, empilé, devient un objet
def film():
    n=27;K=1.62
    def suit(pts,ferme=False):
        P=np.array(pts+([pts[0]] if ferme else []),float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
        u=np.linspace(0,L[-1],n+1)[:-1] if ferme else np.linspace(0,L[-1],n);return np.stack([np.interp(u,L,P[:,k]) for k in(0,1)],1)
    Mm=suit([(-31,-32),(-31,32),(0,-9),(31,32),(31,-32)]);Z=suit([(-28,32),(28,32),(-28,-32),(28,-32)])
    O=suit([(27*math.cos(a),35*math.sin(a)) for a in np.linspace(0,2*math.pi,200)[:-1]],True)
    Lg=np.array([(x,y) for x,y,*_ in logo(K,-19)]);seq=[Mm,Z,O,Lg]
    o=[Lg]
    for q in seq[-2::-1]:
        c=((o[0][:,None]-q[None])**2).sum(-1);_,j=linear_sum_assignment(c);o.insert(0,q[j])
    hold,tr=[10,8,8,8],50;Zs=[];z=0;key=[]
    for i in range(4):
        key.append((z,z+hold[i]));z+=hold[i]+(tr if i<3 else 0)
    H_=z;N=301;zs=np.linspace(0,H_,N);P=np.zeros((N,n,2))
    for i,zz in enumerate(zs):
        for k in range(4):
            if key[k][0]<=zz<=key[k][1]: P[i]=o[k];break
            if k<3 and key[k][1]<zz<key[k+1][0]:
                t=(zz-key[k][1])/tr;u=t*t*t*(t*(6*t-15)+10);a=(1-u)*o[k]+u*o[k+1]
                w=math.sin(math.pi*t)**2*.32*(1 if k%2 else -1);c,s=math.cos(w),math.sin(w);P[i]=a@np.array([[c,s],[-s,c]]);break
    # les trajets s'écartent les uns des autres
    fix=np.array([any(a-.01<=q<=b+.01 for a,b in key) for q in zs])
    for it in range(160):
        D=P[:,:,None]-P[:,None];d=np.linalg.norm(D,axis=-1)+np.eye(n)*99;f=np.clip(6.0-d,0,None)[...,None]*D/np.maximum(d,.3)[...,None]*.18
        P+=f.sum(2)*(~fix)[:,None,None];Q=P.copy();Q[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:];P[~fix]=Q[~fix]
    sl=np.linalg.norm(np.diff(P,axis=0),axis=-1)/np.diff(zs)[:,None];print('  pente max',round(math.degrees(math.atan(sl.max())),1),'° / verticale ; écart mini',round(d.min(),1),'hauteur',H_)
    lit=[bool(l) for *_,l,_ in logo(1)]
    json.dump(dict(h=H_,key=key,lit=lit,p=np.round(P,2).tolist()),open(OUT+'../film.json','w'),separators=(',',':'))
    r,kk=2.6,20;an=np.linspace(0,2*math.pi,kk,endpoint=False);T=[]
    for j in range(n):
        q=P[::2,j];zq=zs[::2];v=np.concatenate([np.stack([x+r*np.cos(an),y+r*np.sin(an),np.full(kk,zz)],1) for (x,y),zz in zip(q,zq)]+[[[*q[0],0],[*q[-1],H_]]]);m=len(q);F=[];i=np.arange(kk);J=(i+1)%kk
        for a in range(m-1): F+=[np.stack([a*kk+i,a*kk+J,(a+1)*kk+i],1),np.stack([a*kk+J,(a+1)*kk+J,(a+1)*kk+i],1)]
        F+=[np.stack([J,i,np.full(kk,m*kk)],1),np.stack([(m-1)*kk+i,(m-1)*kk+J,np.full(kk,m*kk+1)],1)]
        T.append(M(Mesh(v.astype('f4'),np.concatenate(F).astype('u4'))).translate((0,0,4)))
    s=M.batch_boolean(T,__import__('manifold3d').OpType.Add)
    s+=ext(rrect(96,84,12),4.5)
    for (x,y,l,_) in logo(K,-19): s+=cyl(DOT*K,2.2,x,y,H_+2)
    s-=ext(marque(7),2,3.7).translate((0,-37.6,0))
    save('13-film-sculpte',s,'papier')
# 14. LE LOGO EN GRADINS : de face le logo exact, de côté un hémicycle qui monte ; trois places se lèvent
def bouton(r,h,x,y): # dessus plat à colorier, bord adouci
    return cyl(r,h-1.2,x,y)+M.cylinder(1.2,r,r-1.2,72).translate((x,y,h-1.2))
def gradins():
    s=3.15;r=DOT*s;W=176;B=34;e=5;pts=[]
    rang=lambda x,y:int(np.argmin([abs(math.hypot(x,y)/s-q) for q in(9.5,16.5,23.5)]))
    P=[(x,y,l) for x,y,l,*_ in logo(s,0)]
    fond=C()
    for x,y,l in P: fond+=C.circle(r+3.4,72).translate((x,y))
    fond=fond.offset(5,JoinType.Round,2,S).offset(-5,JoinType.Round,2,S)      # comble entre les sièges, garde le bord festonné
    fond=(fond+C.square((2*23.5*s+2*r+6.8,r+6)).translate((-23.5*s-r-3.4,-r-6))).offset(3,JoinType.Round,2,S).offset(-3,JoinType.Round,2,S)
    m=ext(fond,e)
    for x,y,l in P:
        h=21.5 if l else (10,13.5,17)[rang(x,y)]
        m+=bouton(r,h,x,y);pts.append([round(x,2),round(y,2),h,int(l),rang(x,y)])
    y0=-r-4-B
    m+=ext(rrect(W,B,5).translate((0,y0+B/2)),22)                             # socle : 22 mm de profondeur, tient debout
    w=marque(17,.35);bb=w.bounds();k=(W-16)/(bb[2]-bb[0]);w=w.scale((k,k)) if k<1 else w;bb=w.bounds()
    m+=ext(w,5,21.98).translate((0,y0+B/2-(bb[1]+bb[3])/2,0))
    # au dos : une encoche en trou de serrure pour l'accrocher à une vis
    a,b=23.5*s-3,23.5*s+3.5                                                   # cachée dans l'épaisseur du siège du haut
    m-=cyl(4.2,8,0,a,-1)+M.hull(cyl(2.1,4,0,a,-1)+cyl(2.1,4,0,b,-1))+M.hull(cyl(4.2,3.6,0,a,2)+cyl(4.2,3.6,0,b,2)+cyl(2.1,5.7,0,a,2)+cyl(2.1,5.7,0,b,2))
    save('14-logo-gradins',m,'papier');json.dump(dict(r=r,p=pts),open(OUT+'../gradins.json','w'))
    print('  boite',[round(v,1) for v in m.bounding_box()],'morceaux',len(m.decompose()))
if __name__=='__main__':
    gradins();siege();plaque();film()
    json.dump(PARTS,open(OUT+'../pieces3.json','w'),indent=1,ensure_ascii=False)
    for k,v in PARTS.items(): print(k,v)
