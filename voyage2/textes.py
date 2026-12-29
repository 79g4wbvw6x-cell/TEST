"""Les phrases du film : police de la charte (Geist), un fichier par mot pour qu'ils apparaissent en douceur, l'un après l'autre."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import json,os
H=os.path.dirname(os.path.abspath(__file__));IV,EN=(247,243,234),(20,27,45)
# nom, début, fin (images à 60 par seconde), haut du texte, couleur, lignes : (texte, taille, graisse, décalage d'apparition)
P=[('a',72,222,270,IV,[('Sans piston,',104,600,0),('tu restes dehors.',104,600,16)]),
('b',334,476,1330,IV,[('Pourtant,',104,600,0),('il reste une place.',104,600,10)]),
('c',552,694,270,EN,[('Tu as entre',104,600,0),('16 et 25 ans ?',104,600,18)]),
('d',704,842,270,EN,[("Tu n'es pas",104,600,0),('tout seul.',104,600,18)]),
('e',990,1236,250,IV,[('Mandat Zéro ouvre',84,600,0),('la politique aux jeunes',84,600,22),('de toute la France.',84,600,48)]),
('f',1346,1588,235,EN,[('Tu fais des missions :',84,600,0),('assister à un conseil municipal,',62,500,48),('donner ton avis,',62,500,84),('aider ta commune.',62,500,114)]),
('g',1590,1712,270,EN,[('À chaque mission,',96,600,0),('tu montes.',96,600,18)]),
('h',1792,1938,600,IV,[('Gratuit.',104,600,0),('Sans étiquette.',104,600,24)]),
('i',1990,2156,270,IV,[('Cette place,',104,600,0),("c'est la tienne.",104,600,20)]),
('j',2466,9999,1300,IV,[('Ta première mission :',70,500,0),('clique sur le compte.',70,600,26)])]
if __name__=='__main__':
    L=[]
    for n,a,b,y,col,LI in P:
        k=0
        for tx,c,g,dl in LI:
            tx=tx.replace("'",'’').replace(' ?','\u00a0?').replace(' :','\u00a0:');F=ImageFont.truetype(f'{H}/geist-{g}.ttf',c);x=540-F.getlength(tx)/2
            for i,m in enumerate(tx.split(' ')):
                X=x+F.getlength(' '.join(tx.split(' ')[:i])+(' ' if i else ''));t=Image.new('L',(1080,1920),0);ImageDraw.Draw(t).text((X,y),m,font=F,fill=255);A=Image.new('RGBA',t.size,col+(0,));A.putalpha(t)
                if col==IV:o=t.filter(ImageFilter.GaussianBlur(20)).point(lambda v:min(120,int(v*.9)));B=Image.new('RGBA',t.size,(8,8,14,0));B.putalpha(o);A=Image.alpha_composite(B,A)
                f=f'{n}{k:02d}.png';A.save(f'{H}/mots/{f}',optimize=True);L.append((f,a+dl+i*7,b));k+=1
            y+=int(c*1.2)+(14 if n=='f' and k<=4 else 0)
    L+=[('nom1.png',2385,9999),('nom2.png',2415,9999)];json.dump(L,open(H+'/mots/liste.json','w'));print(len(L))
