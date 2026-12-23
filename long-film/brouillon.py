"""Brouillon rapide pour le lecteur : reprend le dernier film et ne refait que les passages modifiés.
python3 brouillon.py ancien.mp4 son.wav sortie.mp4 53-66,113-121.5      (VERTICAL=1 pour le vertical, images neuves dans $BROU/scene/)"""
import sys,os,subprocess,cv2
old,son,out,pl=sys.argv[1:5];PL=[tuple(map(float,x.split('-'))) for x in pl.split(',')];V=bool(os.environ.get('VERTICAL'));B=os.environ['BROU']
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'montage.py')).read()
def r(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
r("fr=round(t*60)/2.5","fr=round(t*24)")
r("        im=cv2.imread(p)\n",f"        q=f'{B}/{{s}}/{{round(i):05d}}.jpg';p=q if os.path.exists(q) else p\n        im=cv2.imread(p)\n")
s=s[:s.index("if len(sys.argv)>3:")].replace("__file__",repr(os.path.abspath(__file__)))
sys.argv=['montage.py','film','x'];exec(s)
W,Hh=(720,1280) if V else (1280,720);c=cv2.VideoCapture(old);n=0
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{Hh}','-r','24','-i','-','-i',son,'-c:v','libx264','-threads','2','-preset','medium','-crf','22','-maxrate','2M','-bufsize','4M','-g','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
while True:
    ok,f=c.read()
    if not ok:break
    if any(a<=n/24<b for a,b in PL):f=image(n/24)
    p.stdin.write(cv2.resize(f,(W,Hh),interpolation=cv2.INTER_AREA).tobytes());n+=1
p.stdin.close();print(n,p.wait())
