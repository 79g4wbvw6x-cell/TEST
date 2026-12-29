"""Les phrases du film, en images transparentes."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
IV,EN=(247,243,234),(20,27,45)
P=[('f1',['Tu as entre','16 et 25 ans ?'],112,262,EN),('f2',["Tu n'es pas",'tout seul.'],112,262,EN),('f3',['Mandat Zéro ouvre','la politique aux jeunes','de toute la France.'],90,250,IV),('f4',['Tu fais','des missions.'],112,250,EN),('f5',['À chaque mission,','tu montes.'],112,250,EN),('f6',['Gratuit.','Sans étiquette.'],112,262,IV),('f7',['Cette place,',"c'est la tienne."],112,262,IV),('f8',['Ta première mission :','clique sur le compte.'],88,1290,IV)]
for n,L,c,y,col in P:
    F=ImageFont.truetype('../voyage/serif-r.ttf' if not os.path.exists('serif-r.ttf') else 'serif-r.ttf',c);a=Image.new('RGBA',(1080,1920),col+(0,));o=Image.new('L',a.size,0);t=Image.new('L',a.size,0)
    for i,l in enumerate(L):
        for q in(o,t):ImageDraw.Draw(q).text((540,y-22+i*c*1.17),l.replace("'",'’'),font=F,fill=255,anchor='ma')
    if col==IV:
        o=o.filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(150,int(v*1.0)));a=Image.composite(Image.new('RGBA',a.size,(8,8,14,255)),Image.new('RGBA',a.size,(8,8,14,0)),o)
        a=Image.new('RGBA',a.size,(8,8,14,0));a.putalpha(o)
    h=Image.new('RGBA',a.size,col+(0,));h.putalpha(t);Image.alpha_composite(a,h).save(n+'.png')
