"""Assemble les images, les phrases et le son en vidéo. blender -b -P assemble.py -- dossier hauteur sortie.mp4"""
import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index('--')+1:];D,h,OUT=os.path.abspath(A[0]),int(A[1]),os.path.abspath(A[2]);N=450
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.resolution_x=h*9//16;S.render.resolution_y=h;S.render.fps=60;S.frame_start=0;S.frame_end=N-1;S.view_settings.view_transform='Standard';S.sequencer_colorspace_settings.name='sRGB';E=S.sequence_editor_create();Q=E.strips if hasattr(E,'strips') else E.sequences
def suite(nom,ch,a,b):
    d=os.path.join(D,nom);s=Q.new_image(nom,os.path.join(d,f'{a:05d}.png'),ch,a,fit_method='FIT')
    for f in range(a+1,b):s.elements.append(f'{f:05d}.png')
    s.blend_type='ALPHA_OVER';return s
suite('salle',1,170,N);suite('porte',2,0,312)
def phrase(p,ch,a,b,fo=24):
    s=Q.new_image(p,os.path.join(H,p),ch,a,fit_method='FIT')
    if hasattr(s,'right_handle'):s.right_handle=b
    else:s.frame_final_end=b
    s.blend_type='ALPHA_OVER'
    for f,v in((a,0),(a+fo,1),(b-fo,1),(b,0)):s.blend_alpha=v;s.keyframe_insert('blend_alpha',frame=f)
phrase('t1.png',3,72,212);phrase('t2.png',4,336,449,20);Q.new_sound('son',os.path.join(H,'son.wav'),5,0)
r=S.render;i=r.image_settings
if hasattr(i,'media_type'):i.media_type='VIDEO'
i.file_format='FFMPEG';f=r.ffmpeg;f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS';f.ffmpeg_preset='GOOD';f.gopsize=30;f.audio_codec='AAC';f.audio_bitrate=256;r.use_sequencer=True;r.use_compositing=False;r.filepath=OUT;r.use_file_extension=False;bpy.ops.render.render(animation=True);print('VIDEO',os.path.exists(OUT))
