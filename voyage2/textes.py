"""Les phrases du film. Geist pour la phrase, la serif du logo pour LE mot fort (entre étoiles), un fichier par mot, chaque mot calé sur la voix."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import json,os,glob
H=os.path.dirname(os.path.abspath(__file__));IV,EN=(247,243,234),(20,27,45)
G,SE=66,88      # corps de la phrase, corps du mot fort
# nom, fin (images), ligne de base du premier rang, couleur, rangs, instants où la voix dit chaque mot (secondes)
P=[('a',262,330,IV,['Sans piston,','tu restes *dehors.*'],[1.65,2.0,2.87,3.03,3.25]),
('b',500,1420,IV,['Pourtant,','il reste une *place.*'],[5.7,6.55,6.71,6.91,7.07]),
('c',694,350,EN,['Tu as entre','*16 et 25 ans ?*'],[9.43,9.63,9.71,9.87,10.11,10.23,10.45]),
('d',842,350,EN,["Tu n'es pas",'tout *seul.*'],[11.95,12.1,12.23,12.41,12.55]),
('e',1236,455,IV,['ouvre la politique',"aux jeunes de *toute la France.*"],[17.35,17.75,17.87,18.17,18.39,18.61,18.77,19.01,19.19]),
('g',1734,400,EN,['À chaque mission,','tu *montes.*'],[26.86,26.98,27.24,27.9,28.0]),
('h',1938,690,IV,['Gratuit.','Sans *étiquette.*'],[29.99,30.93,31.05]),
('i',2226,1440,IV,['Cette place,',"c'est la *tienne.*"],[34.18,34.34,35.1,35.4,35.5]),
('j',9999,1370,IV,['Ta première *mission :*','clique sur le compte.'],[41.75,41.85,42.09,42.85,43.09,43.27,43.4])]
def fonte(s,c):return ImageFont.truetype(f"{H}/{'serif-i' if s else 'geist-500'}.ttf",c)
L=[]
def image(f,M,col):      # M : morceaux (x, ligne de base, texte, fonte) réunis dans un seul fichier
    t=Image.new('L',(1080,1920),0);d=ImageDraw.Draw(t)
    for x,y,m,F in M:d.text((x,y),m,font=F,fill=255,anchor='ls')
    A=Image.new('RGBA',t.size,col+(0,));A.putalpha(t)
    if col==IV:B=Image.new('RGBA',t.size,(8,8,14,0));B.putalpha(t.filter(ImageFilter.GaussianBlur(18)).point(lambda v:min(110,int(v*.9))));A=Image.alpha_composite(B,A)
    A.save(f'{H}/mots/{f}',optimize=True)
def rang(tx,g=G,s=SE):      # découpe en mots placés, centrés
    tx=tx.replace("'",'’').replace(' ?','\u00a0?').replace(' :','\u00a0:');R=[];x=0;fort=False
    for m in tx.split(' '):
        if m[0]=='*':fort=True;m=m[1:]
        fin=m[-1]=='*';m=m.rstrip('*');F=fonte(fort,s if fort else g);R.append([x,m,F]);x+=F.getlength(m)+g*.27
        if fin:fort=False
    x-=g*.27;assert x<960,(tx,x);return [(540-x/2+u,m,F) for u,m,F in R]
if __name__=='__main__':
    for f in glob.glob(H+'/mots/*.png'):
        if not os.path.basename(f).startswith('nom'):os.remove(f)
    for n,b,y,col,LI,T in P:
        k=0
        for tx in LI:
            for x,m,F in rang(tx):f=f'{n}{k:02d}.png';image(f,[(x,y,m,F)],col);L.append((f,round((T[k]-.3)*60),b,42,28));k+=1
            y+=98
        assert k==len(T),(n,k)
    # le nom dans la phrase : le tracé exact du logo, jamais réécrit
    for i,t in((1,16.73),(2,17.03)):
        A=Image.open(f'{H}/mots/nom{i}.png').convert('RGBA');q=.74;z=A.resize((int(1080*q),int(1920*q)),Image.LANCZOS);B=Image.new('RGBA',A.size,(8,8,14,0));B.alpha_composite(z,(int(540-540*q),345-int(1140*q)));o=B.getchannel('A').filter(ImageFilter.GaussianBlur(18)).point(lambda v:min(110,int(v*.9)));D=Image.new('RGBA',A.size,(8,8,14,0));D.putalpha(o);Image.alpha_composite(D,B).save(f'{H}/mots/e-nom{i}.png');L.append((f'e-nom{i}.png',round((t-.3)*60),1236,48,28))
    # les missions : la phrase reste, les exemples se succèdent au même endroit, un seul à la fois
    for k,((x,m,F),t) in enumerate(zip(rang('Tu fais des missions :',54),(22.68,22.78,22.9,23.02))):f=f'f{k}.png';image(f,[(x,330,m,F)],EN);L.append((f,round((t-.3)*60),1606,40,24))
    for k,(u,v,a,b) in enumerate((('Assister au','conseil municipal',1398,1478),('Donner','ton avis',1470,1542),('Aider','ta commune',1534,1606))):
        f=f'fx{k}.png';image(f,[(x,y,m,F) for y,l in((455,u),(565,v)) for x,m,F in rang('*'+l+'*',54,128)],EN);L.append((f,a,b,20,14))
    L+=[('nom1.png',2385,9999,66,1),('nom2.png',2415,9999,66,1)];[print('trop court',p) for p,a,b,e,o in L if b-o-a-e<20 and p[:2]!='fx'];json.dump(L,open(H+'/mots/liste.json','w'));print(len(L))
