"""Contours des lettres (Geist 700) et points de France → donnees.js"""
import json,random,math,io
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
R='/home/user/TEST/';f=TTFont(R+'docs/identite/src/fonts/geist-sans-latin-700-normal.woff2');g=f.getGlyphSet();c=f.getBestCmap();L={}
for ch in sorted(set('PISTONDESMISSIONSGRATUITSANSÉTIQUETTEAVECOUSANSRÉSEAU16-25')):
    p=DecomposingRecordingPen(g);g[c[ord(ch)]].draw(p);o=[]
    for k,a in p.value:o.append([{'moveTo':'M','lineTo':'L','qCurveTo':'Q','curveTo':'C','closePath':'Z','endPath':'Z'}[k]]+([[list(q) for q in a]] if a else []))
    L[ch]=[g[c[ord(ch)]].width,o]
d=json.load(open(R+'long-film/france.json'));random.seed(5);P=[]
def dans(x,y,r):
    k=False;j=len(r)-1
    for i in range(len(r)):
        if (r[i][1]>y)!=(r[j][1]>y) and x<(r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0]:k=not k
        j=i
    return k
for D in d['dep']:
    for r in D['p']:
        X=[p[0] for p in r];Y=[p[1] for p in r];b=(max(X)-min(X))*(max(Y)-min(Y));n=int(b*420)+4;C=[(random.uniform(min(X),max(X)),random.uniform(min(Y),max(Y)),random.random()**3) for _ in range(9)]
        for _ in range(n):
            if random.random()<.55:q=random.choice(C);s=.012+.075*q[2];x,y=random.gauss(q[0],s),random.gauss(q[1],s);w=.45+1.05*random.random()**2.5
            else:x,y=random.uniform(min(X),max(X)),random.uniform(min(Y),max(Y));w=.18+.35*random.random()**2
            if dans(x,y,r):P.append([round(x,3),round(y,3),round(w,2)])
B=[]
for D in d['dep']:
    for r in D['p']:B+=[[round(a,3),round(b,3)] for a,b in r[::2]]
open(R+'film-ville/donnees.js','w').write('window.LETTRES='+json.dumps(L,separators=(',',':'),ensure_ascii=False)+';window.FRANCE='+json.dumps(P,separators=(',',':'))+';');print(len(P),{k:v[0] for k,v in L.items()})
import base64
q=open(R+'docs/identite/logos/logo-vertical/logo-vertical-inverse.svg','rb').read()      # le logo : fichier de la charte
open(R+'film-ville/donnees.js','a').write('window.LOGO="data:image/svg+xml;base64,'+base64.b64encode(q).decode()+'";')
