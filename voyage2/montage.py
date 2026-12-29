"""Monte le film entier. blender -b -P montage.py -- dossier hauteur sortie.mp4 pas   (pas 1 : 60 images par seconde, pas 2 : 30)"""
import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index('--')+1:];D,h,OUT,K=os.path.abspath(A[0]),int(A[1]),os.path.abspath(A[2]),int(A[3]);N=2700
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.resolution_x=h*9//32*2;S.render.resolution_y=h//2*2;S.render.fps=max(1,60//K);S.frame_start=0;S.frame_end=N//K-1;S.view_settings.view_transform='Standard';S.sequencer_colorspace_settings.name='sRGB';E=S.sequence_editor_create();Q=E.strips if hasattr(E,'strips') else E.sequences
def suite(nom,ch,a,b):
    d=os.path.join(D,nom);L=list(range(a,b,K));s=Q.new_image(nom,os.path.join(d,f'{L[0]:05d}.png'),ch,a//K,fit_method='FIT')
    for f in L[1:]:s.elements.append(f'{f:05d}.png')
    s.blend_type='ALPHA_OVER'
suite('porte',2,0,312)
for n,a,b in(('salle',170,504),('champ',504,912),('france',912,1290),('escalier',1290,1740),('salle2',1740,2340),('logo2',2340,2700)):suite(n,1,a,b)
def phrase(p,ch,a,b,fo=18):      # la phrase monte légèrement en apparaissant
    a,b,fo=a//K,b//K,max(1,fo//K);s=Q.new_image(p,os.path.join(H,p+'.png'),ch,a,fit_method='FIT')
    if hasattr(s,'right_handle'):s.right_handle=b
    else:s.frame_final_end=b
    s.blend_type='ALPHA_OVER'
    for f,v,y in((a,0,-26),(a+fo,1,0),(b-fo,1,0),(b,0,14)):s.blend_alpha=v;s.keyframe_insert('blend_alpha',frame=f);s.transform.offset_y=y*h/1920;s.transform.keyframe_insert('offset_y',frame=f)
for i,(p,a,b) in enumerate((('t1',72,212),('t2',336,452),('f1',555,690),('f2',708,836),('f3',1000,1222),('f4',1350,1500),('f5',1522,1688),('f6',1800,1935),('f7',1990,2150),('f8',2490,2760))):phrase(p,3+i%2,a,min(b,N) if p!='f8' else b)
Q.new_sound('son',os.path.join(H,'son-film.wav'),5,0)
r=S.render;i=r.image_settings
if hasattr(i,'media_type'):i.media_type='VIDEO'
i.file_format='FFMPEG';f=r.ffmpeg;f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS' if h<1000 else 'HIGH';f.ffmpeg_preset='GOOD';f.gopsize=30;f.audio_codec='AAC';f.audio_bitrate=256;r.use_sequencer=True;r.use_compositing=False;r.filepath=OUT;r.use_file_extension=False;bpy.ops.render.render(animation=True);print('VIDEO',os.path.exists(OUT))
