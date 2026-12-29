"""Crédit de la musique, discret, en bas de la dernière image. credit.py dossier_couche [crédit de la voix]"""
import sys
from PIL import Image,ImageDraw,ImageFont
D=sys.argv[1];G=lambda c:ImageFont.truetype('geist-500.ttf',c);t=Image.new('L',(1080,1920),0);d=ImageDraw.Draw(t)
d.text((540,1572),'Musique : « Wayfarer » (extrait), Scott Buckley',font=G(27),fill=255,anchor='ms');d.text((540,1608),'scottbuckley.com.au  ·  licence CC BY 4.0',font=G(24),fill=255,anchor='ms')
if len(sys.argv)>2:d.text((540,1644),sys.argv[2],font=G(24),fill=255,anchor='ms')
for f in range(2484,2700):
    u=min(1,(f-2484)/45);u=u*u*(3-2*u);i=Image.new('RGBA',t.size,(247,243,234,0));i.putalpha(t.point(lambda v:int(v*.62*u)));i.save(f'{D}/{f:05d}.png',compress_level=1)
