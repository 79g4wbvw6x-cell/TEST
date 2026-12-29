"""Monte le film entier. blender -b -P montage.py -- dossier hauteur sortie.mp4 pas   (pas 1 : 60 images par seconde, pas 2 : 30)"""
import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index('--')+1:];D,h,OUT,K=os.path.abspath(A[0]),int(A[1]),os.path.abspath(A[2]),int(A[3]);N=2700
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.resolution_x=h*9//32*2;S.render.resolution_y=h//2*2;S.render.fps=max(1,60//K);S.frame_start=0;S.frame_end=N//K-1;S.view_settings.view_transform='Standard';S.sequencer_colorspace_settings.name='sRGB';E=S.sequence_editor_create();Q=E.strips if hasattr(E,'strips') else E.sequences
def suite(nom,ch,a,b):
    d=os.path.join(D,nom);J=int(os.environ.get('APERCU','1'));L=[a+(f-a)//J*J for f in range(a,b,K)];s=Q.new_image(nom,os.path.join(d,f'{L[0]:05d}.png'),ch,a//K,fit_method='FIT')      # APERCU : essai rapide, chaque image calculée est tenue plusieurs instants
    for f in L[1:]:s.elements.append(f'{f:05d}.png')
    s.blend_type='ALPHA_OVER'
suite('porte',2,0,312)
for n,a,b in(('salle',170,504),('champ',504,912),('france',912,1290),('escalier',1290,1740),('salle2',1740,2340),('logo2',2340,2700)):suite(n,1,a,b)
import json
def mot(p,ch,a,b,ent=48,sor=30):      # chaque mot se révèle tout doucement, en montant à peine
    n=min(b,N);A,Z=round(a/K),round(n/K);s=Q.new_image(p,os.path.join(H,'mots',p),ch,A,fit_method='FIT')
    if hasattr(s,'right_handle'):s.right_handle=Z
    else:s.frame_final_end=Z
    s.blend_type='ALPHA_OVER';nom=p.startswith('nom');e=66 if nom else ent
    for f in range(A,Z+1):
        x=f*K;u=min(1,max(0,(x-a)/e));v=1 if b>N else min(1,max(0,(b-x)/sor));q=u*u*(3-2*u)*v*v*(3-2*v);s.blend_alpha=q;s.keyframe_insert('blend_alpha',frame=f)
        if x<=a+e+K:s.transform.offset_y=0 if nom else -16*(1-u)**3*h/1920;s.transform.keyframe_insert('offset_y',frame=f)
sys.path.insert(0,H)
from temps import TX
DT=os.environ.get('TEXTES')      # les textes dans le décor
if DT:
    J=int(os.environ.get('APERCU','1'))
    for q,R in TX.items():
        z0=dict(porte=0,salle=170,champ=504,france=912,escalier=1290,salle2=1740)[q]
        for a,b in R:
            a=a//K*K;L=[z0+(f-z0)//J*J for f in range(a,b,K)];cl=q not in('champ','escalier')
            def bande(ch,nom):
                s=Q.new_image(nom,os.path.join(DT,q,f'{L[0]:05d}.png'),ch,a//K,fit_method='FIT')
                for f in L[1:]:s.elements.append(f'{f:05d}.png')
                return s
            if cl:      # une ombre très douce derrière les lettres claires
                o=bande(4,'o'+q);o.color_multiply=0;o.blend_type='ALPHA_OVER';g=Q.new_effect('f'+q,'GAUSSIAN_BLUR',5,a//K,**({'length':len(L)} if 'length' in Q.bl_rna.functions['new_effect'].parameters else {'frame_end':a//K+len(L)}),input1=o);g.size_x=g.size_y=h*.012;g.blend_type='ALPHA_OVER';g.blend_alpha=.75;o.mute=False;o.blend_alpha=0
            t=bande(6,'t'+q);t.blend_type='ALPHA_OVER'
for i,(p,a,b,e,o) in enumerate(json.load(open(os.path.join(H,'mots','liste3d.json' if DT else 'liste.json')))):mot(p,8+i,a,b,e,o)
Q.new_sound('son',os.path.join(H,os.environ.get('SON','son-film.wav')),3,0)
r=S.render;i=r.image_settings
if hasattr(i,'media_type'):i.media_type='VIDEO'
i.file_format='FFMPEG';f=r.ffmpeg;f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS' if h<1000 else 'HIGH';f.ffmpeg_preset='GOOD';f.gopsize=30;f.audio_codec='AAC';f.audio_bitrate=256;r.use_sequencer=True;r.use_compositing=False;r.filepath=OUT;r.use_file_extension=False;bpy.ops.render.render(animation=True);print('VIDEO',os.path.exists(OUT))
