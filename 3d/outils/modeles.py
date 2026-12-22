"""Objets 3D Mandat Zéro (mm). python3 3d/outils/modeles.py -> 3d/stl/*.stl"""
import math,os,sys,json
import numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as C, JoinType
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
H=os.path.dirname(os.path.abspath(__file__));OUT=H+'/../stl/';F=H+'/../../docs/identite/src/fonts/'
os.makedirs(OUT,exist_ok=True)
S=64
# --- logo : mêmes valeurs que docs/identite/src/symbol.js
ROWS=[5,9,13];LIT={(2,3),(0,2),(1,6)}
SEATS=[(ri,k,9.5+7*ri,math.pi-math.pi*k/(n-1),(ri,k) in LIT) for ri,n in enumerate(ROWS) for k in range(n)]
DOT=2.45
def logo(s,cy=0): return [(r*math.cos(a)*s,r*math.sin(a)*s+cy,lit,ri) for ri,k,r,a,lit in SEATS]
# --- lettres
_f={}
def glyph(ch,font='geist-sans-latin-700-normal.woff2'):
    f=_f.setdefault(font,TTFont(F+font));gs=f.getGlyphSet();n=f.getBestCmap()[ord(ch)]
    p=DecomposingRecordingPen(gs);gs[n].draw(p);cs=[];c=[]
    def q(ps,fn):
        for i in range(1,9): c.append(fn(i/8))
    for op,a in p.value:
        if op=='moveTo': c=[a[0]]
        elif op=='lineTo': c.append(a[0])
        elif op=='curveTo':
            p0=c[-1];p1,p2,p3=a
            for i in range(1,9):
                t=i/8;u=1-t;c.append(tuple(u**3*p0[j]+3*u*u*t*p1[j]+3*u*t*t*p2[j]+t**3*p3[j] for j in(0,1)))
        elif op=='qCurveTo':
            pts=list(a);off=pts[:-1];end=pts[-1]
            for i,o in enumerate(off):
                p0=c[-1];e=end if i==len(off)-1 else tuple((o[j]+off[i+1][j])/2 for j in(0,1))
                for s in range(1,7):
                    t=s/6;u=1-t;c.append(tuple(u*u*p0[j]+2*u*t*o[j]+t*t*e[j] for j in(0,1)))
        elif op in('closePath','endPath'): cs.append(c)
    ar=sum(sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c))) for c in cs)
    if ar<0: cs=[c[::-1] for c in cs]
    return C(cs),gs[n].width,f['head'].unitsPerEm
def text(s,h,font='geist-sans-latin-700-normal.woff2',track=0):
    x=0;o=C()
    for ch in s:
        g,w,u=glyph(ch,font);o+=g.translate((x,0));x+=w+track*u
    cap=glyph('H',font)[0].bounds();k=h/(cap[3]-cap[1]);o=o.scale((k,k));b=o.bounds()
    return o.translate((-(b[0]+b[2])/2,-h/2))
def cyl(r,h,x=0,y=0,z=0,r2=None): return M.cylinder(h,r,r if r2 is None else r2,S).translate((x,y,z))
def ext(c,h,z=0): return M.extrude(c,h).translate((0,0,z))
def rrect(w,d,r): return C.square((w-2*r,d-2*r),True).offset(r,JoinType.Round,2,S)
PARTS={}
def save(name,m,color):
    g=m.to_mesh();t=trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts,process=True)
    b=t.bounds;t.apply_translation((0,0,-b[0][2]));t.export(OUT+name+'.stl')
    PARTS[name]=dict(color=color,size=[round(float(v),1) for v in t.extents],etanche=bool(t.is_watertight),morceaux=len(m.decompose()),cm3=round(float(t.volume)/1000,1))
    return m

# 1. LE MOT QUI CHANGE : PISTON vu de gauche, MANDAT vu de droite
def mot():
    w,h=20,27;p=w*2**.5+1.2
    def fit(ch):
        g=glyph(ch)[0];b=g.bounds();cap=glyph('H')[0].bounds()[3]
        if ch=='É':   # accent descendu pour qu'il tienne sur le E
            E=glyph('E')[0];acc=[q for q in g.decompose() if q.bounds()[1]>cap*1.0]
            a=acc[0];a=a.translate((0,cap-a.bounds()[1]-cap*.035));g=E+a;b=E.bounds()
        ww=w if ch!='I' else (b[2]-b[0])*h/cap*1.15
        g=g.translate((-(b[0]+b[2])/2,0)).scale((ww/(b[2]-b[0]),h/cap)); return g
    def pair(a,b):
        # vue de gauche : droite de l'image = (1,-1)/√2 ; vue de droite : (1,1)/√2
        A=M.extrude(fit(a),80).translate((0,0,-40)).rotate((90,0,0))   # normale -y, lecture +x
        B=M.extrude(fit(b),80).translate((0,0,-40)).rotate((90,0,0))
        return A.rotate((0,0,-45))^B.rotate((0,0,45))
    def rang(ga,dr):
        n=len(ga);o=M();e=2.4
        for i,(a,b) in enumerate(zip(ga,dr)): o+=pair(a,b).translate(((i-(n-1)/2)*p,0,e-.4))
        return o+ext(rrect(n*p+1,w*2**.5+3,3),e)
    r1=rang('PISTON','MANDAT');r2=rang('ZÉRO','ZÉRO')
    d=w*2**.5+5;hz=30;W=6*p+9
    base=ext(rrect(W,2*d+4,5),6)+ext(rrect(W,d+2,5),6+hz).translate((0,d/2+1,0))
    base-=ext(rrect(6*p+1.5,w*2**.5+3.5,3.2),10,6+hz-1.2).translate((0,d/2+1,0))
    base-=ext(rrect(4*p+1.5,w*2**.5+3.5,3.2),40,4.8).translate((0,-d/2-1+.6,0))^M.cube((400,400,100),True).translate((0,-200+0,0))
    save('1-mot-socle',base,'papier');save('1-mot-piston-mandat',r1,'encre');save('1-mot-zero',r2,'or')
    return dict(d=d,hz=hz)

# 2. L'HÉMICYCLE À HUIT : 8 porte-clés = 348 sièges
def huit():
    ri,ro=30,92;tot=0
    A=[3,4,4,5,6,6,7,8];B=[3,4,5,5,6,6,7,8]
    def wedge(gap):
        a0=math.pi/2-math.pi/16;a1=math.pi/2+math.pi/16;N=24
        pts=[(ro*math.cos(a0+(a1-a0)*i/N),ro*math.sin(a0+(a1-a0)*i/N)) for i in range(N+1)]
        pts+=[(ri*math.cos(a1-(a1-a0)*i/N),ri*math.sin(a1-(a1-a0)*i/N)) for i in range(N+1)]
        jt=JoinType.Round
        return C([pts]).offset(-gap-1.6,jt,2,S).offset(1.6,jt,2,S)
    gold=[(3,1),(5,3),(2,2),(6,4),(4,2),(7,5),(1,1),(5,2)]
    for k in range(8):
        rows=A if k%2==0 else B
        m=ext(wedge(.2),3)-cyl(2.1,9,0,88,-1)
        for r,n in enumerate(rows):
            R=35.5+r*6.7;sp=math.pi/8/n
            for j in range(n):
                a=math.pi/2+(j-(n-1)/2)*sp;x,y=R*math.cos(a),R*math.sin(a);tot+=1
                if (r,j)==gold[k]: m+=cyl(1.75,3.2,x,y,2.8)
                else: m+=cyl(1.65,1.8,x,y,2.8)
        # au dos, une lettre par pièce : retournées, elles écrivent ENSEMBLE
        L='ENSEMBLE'[7-k]
        t=text(L,17).mirror((1,0)).translate((0,64))
        m-=ext(t,1.6,-1)   # 0,6 mm : le fond de la lettre tombe sur une couche blanche
        save(f'2-piece-{k+1}',m,'encre')
    assert tot==348,tot
    R=ro+4
    half=lambda r,x=0:C.circle(r,180)^C.square((400,200),False).translate((-200,-x))
    pl=ext(half(R)+C.square((2*R,13)).translate((-R,-13+.01)),6.4)
    pl-=ext(half(ro+.35)-half(ri-.35),9,3)
    for k in range(8):
        a=math.pi*(k+.5)/8;pl-=cyl(8,9,62*math.cos(a),62*math.sin(a),-1)
    s=1.02
    for x,y,lit,_ in logo(s,2.5): pl+=cyl(DOT*s,1.4 if not lit else 2.4,x,y,6.2)
    pl+=ext(text('348 places. La tienne est dedans.',5.2,'geist-sans-latin-600-normal.woff2',.02).translate((0,-6.6)),1,6.2)
    save('2-socle',pl,'encre')

# 3. LE PROJECTEUR : le logo en lumière avec le flash du téléphone
def projo():
    s=80/52;h=80;R=46;t=1.2
    out=cyl(23,h,0,0,0,R)+cyl(24.5,3);inn=cyl(23-2,h-t+0,0,0,0,R-2)
    m=out+cyl(R,4,0,0,h-4)-((cyl(21,h-t-1.4,0,0,1.4,R-2.4)^M.cube((200,200,200),True).translate((0,0,117)))+cyl(8,15.61,0,0,1.4,25.3))-cyl(8,9,0,0,-2)
    for x,y,lit,_ in logo(s,-23.5*s/2): m-=cyl(DOT*s*(1.12 if lit else .96),9,-x,y,h-4) # miroir : on regarde le plafond depuis la source
    # retourné pour l'impression : le pochoir est posé sur le plateau
    save('3-projecteur',m.rotate((180,0,0)).translate((0,0,h)),'encre')

# 4. LE BADGE QUI OUVRE : logo en relief + puce NFC de 25 mm dedans
def badge():
    R=20;jt=JoinType.Round
    sil=(C.circle(R,128)+C.circle(5.2,64).translate((0,R+1.6))).offset(2,jt,2,S).offset(-2,jt,2,S)
    hole=C.circle(2.3,64).translate((0,R+2))
    f=ext(sil-hole,1.6);s=.66
    for x,y,lit,_ in logo(s,-23.5*s/2+.6): f+=cyl(DOT*s,1.0 if not lit else 2.0,x,y,1.4)
    save('4-badge-face',f,'encre')
    d=ext(sil-hole,2)-cyl(12.9,3,0,0,1)
    save('4-badge-dos',d,'papier')

# 5. LE POT À STYLOS : 27 tubes, le logo vu de dessus
def pot():
    s=2.62;jt=JoinType.Round;pts=logo(s,0);r=DOT*s+.15
    base=C()
    for x,y,l,_ in pts: base+=C.circle(r+3.2,64).translate((x,y))
    base=base.offset(6,jt,2,S).offset(-6,jt,2,S)
    m=ext(base,3);hh=[28,48,68];z=M()
    for x,y,l,q in pts:
        m+=cyl(r,hh[q],x,y)
    for x,y,l,q in pts: m-=cyl(r-1.4,200,x,y,3)
    save('5-pot',m,'papier')
    b=cyl(r+1.4,5)-cyl(r+.15,3.6,0,0,-.01)-cyl(r-1.4,9,0,0,-1)
    o=M()
    for i in range(3): o+=b.rotate((180,0,0)).translate((i*22,0,5))
    save('5-bagues',o,'or')
if __name__=='__main__':
    mot();huit();projo();badge();pot()
    json.dump(PARTS,open(OUT+'../pieces.json','w'),indent=1,ensure_ascii=False)
    for k,v in PARTS.items(): print(k,v)
