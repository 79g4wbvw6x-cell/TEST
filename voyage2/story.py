"""La story d'annonce : l'accroche en haut, la serrure seule au centre, l'abonnement en bas. python3 story.py porte.png salle.png sortie.png"""
import sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P,Q,O=sys.argv[1:4];p=Image.open(P).convert('RGBA');bb=p.getchannel('A').point(lambda v:255-v).getbbox();print('serrure',bb)
b=Image.open(Q).convert('RGBA').resize((1080,1920),Image.LANCZOS);b.alpha_composite(p);a=np.asarray(b.convert('RGB')).astype('f4');y=np.arange(1920)
s=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1));a=a*(1-.62*s((620-y)/330)-.70*s((y-1330)/230))[:,None,None]
b=Image.fromarray(a.clip(0,255).astype('u1')).convert('RGBA');G=lambda n,c:ImageFont.truetype(n+'.ttf',c);t=Image.new('L',b.size,0);d=ImageDraw.Draw(t)
for M,Y,e in(([('Sans piston,',G('geist-600',92))],340,0),([('tu restes',G('geist-600',92)),('dehors.',G('serif-i',126))],462,25),([('On t’explique tout très bientôt.',G('geist-500',40))],1572,0),([('Abonne-toi pour voir la suite.',G('geist-600',40))],1634,0)):
    x=540-(sum(f.getlength(k) for k,f in M)+e*(len(M)-1))/2
    for k,f in M:d.text((x,Y),k,font=f,fill=255,anchor='ls');x+=f.getlength(k)+e
i=Image.new('RGBA',b.size,(247,243,234,0));i.putalpha(t);b.alpha_composite(i)
for n in(1,2):A=Image.open(f'mots/nom{n}.png').convert('RGBA');q=.46;z=A.resize((int(1080*q),int(1920*q)),Image.LANCZOS);b.alpha_composite(z,(int(540-540*q),1486-int(1140*q)))
b.convert('RGB').save(O)
