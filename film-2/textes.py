import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/902918356511/scratchpad/';W,H=1080,1920;IV=np.array([234,241,246],'f4')/255;OR=np.array([92,178,233],'f4')/255
def ph(im,L,y,t=118):      # une phrase, deux lignes au plus
    f=ImageFont.truetype(S+'serif-r.ttf',t);m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
    for i,l in enumerate(L):d.text((W/2,y+i*t*1.08),l,font=f,fill=255,anchor='mm')
    m=np.array(m).astype('f4')/255;o=cv2.GaussianBlur(m,(0,0),28);o=np.clip(o*2.2,0,1)*.55;return im*(1-o[...,None])*(1-m[...,None])+IV*m[...,None]
def nom(im,y,t=150):
    fs=ImageFont.truetype(S+'geist6.ttf',t);fi=ImageFont.truetype(S+'serif.ttf',int(t*1.16));w1=fs.getlength('Mandat ');x=(W-w1-fi.getlength('Zéro'))/2
    for tx,xx,f,c in(('Mandat ',x,fs,IV),('Zéro',x+w1,fi,OR)):
        m=Image.new('L',(W,H),0);ImageDraw.Draw(m).text((xx,y),tx,font=f,fill=255,anchor='ls');m=np.array(m).astype('f4')[...,None]/255;im=im*(1-m)+c*m
    return im
