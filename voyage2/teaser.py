"""Le teaser, 9 s : la porte claque, on fonce dans la serrure, noir juste avant de voir la salle. blender -b -P teaser.py -- images-film textes-film hauteur sortie.mp4 pas"""
import bpy,sys,os,json
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index('--')+1:];D,DT,h,OUT,K=os.path.abspath(A[0]),os.path.abspath(A[1]),int(A[2]),os.path.abspath(A[3]),int(A[4]);CUT,N=288,540;J=int(os.environ.get('APERCU','1'))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.resolution_x=h*9//32*2;S.render.resolution_y=h//2*2;S.render.fps=60//K;S.frame_start=0;S.frame_end=N//K-1;S.view_settings.view_transform='Standard';S.sequencer_colorspace_settings.name='sRGB';E=S.sequence_editor_create();Q=E.strips if hasattr(E,'strips') else E.sequences
def suite(d,ch,z0,a,b):
    L=[z0+(f-z0)//J*J for f in range(a,b,K)];s=Q.new_image(os.path.basename(d),os.path.join(d,f'{L[0]:05d}.png'),ch,a//K,fit_method='FIT')
    for f in L[1:]:s.elements.append(f'{f:05d}.png')
    s.blend_type='ALPHA_OVER'
suite(os.path.join(D,'salle'),1,170,170,CUT);suite(os.path.join(D,'porte'),2,0,0,CUT);suite(os.path.join(DT,'porte'),3,0,72,264)
def pose(p,ch,a,e):
    s=Q.new_image(p,os.path.join(H,'mots',p),ch,a//K,fit_method='FIT')
    if hasattr(s,'right_handle'):s.right_handle=N//K
    else:s.frame_final_end=N//K
    s.blend_type='ALPHA_OVER'
    for f in range(a//K,N//K+1):u=min(1,max(0,(f*K-a)/e));s.blend_alpha=u*u*(3-2*u);s.keyframe_insert('blend_alpha',frame=f)
pose('nom1.png',4,330,60);pose('nom2.png',5,352,60);pose('bientot.png',6,408,60)
Q.new_sound('son',os.path.join(H,'son-teaser.wav'),7,0)
r=S.render;i=r.image_settings
if hasattr(i,'media_type'):i.media_type='VIDEO'
i.file_format='FFMPEG';f=r.ffmpeg;f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS' if h<1000 else 'HIGH';f.ffmpeg_preset='GOOD';f.gopsize=30;f.audio_codec='AAC';f.audio_bitrate=256;r.use_sequencer=True;r.use_compositing=False;r.filepath=OUT;r.use_file_extension=False;bpy.ops.render.render(animation=True);print('VIDEO',os.path.exists(OUT))
