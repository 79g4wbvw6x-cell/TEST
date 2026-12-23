"""Son de la version courte (20 s). python3 son_court.py court.wav"""
import re
_s=open(__file__.replace('son_court','son')).read()
exec(_s[:_s.index("# début : le tout début")].replace("DUR=121.5","DUR=20.0"))      # mêmes outils, mêmes prises
ASS=13.92                                  # la bille s'assoit : le sommet du morceau
m=seg(A,126.68-ASS,128.68+.6);m=saut(m,seg(A,128.68+66,204.5),.6)[:N];m=np.concatenate([m,np.zeros((N-len(m),2),'f4')])      # 33 mesures sautées : le dernier accord tombe avec le nom
t=np.arange(N)/SR;lisse=lambda x,f:filt(filt(x,f,'low'),f,'low')
i0=int(17.0*SR);q=np.random.RandomState(9);tr=np.arange(int(5*SR))/SR;ir=q.randn(len(tr),2)*(np.exp(-tr/1.6)*np.clip(tr/.03,0,1))[:,None];ir=filt(filt(ir,3200,'low'),120,'high');ir/=np.sqrt((ir**2).sum(0));z=m[i0:]*np.linspace(0,1,N-i0,dtype='f4')[:,None]**.35
m[i0:]+=np.stack([fftconvolve(z[:,c],ir[:,c])[:N-i0] for c in(0,1)],1).astype('f4')*.7
k=1-ss(4.70,4.80,t)*(1-ss(5.45,5.75,t));g=np.interp(t,[0,.15,1.5,4.7,5.7,9.6,11,13.6,ASS,20],[0,1.0,.95,1.0,1.1,1.05,.85,.95,1.25,1.15])
mus=((lisse(m,420)*.55*(1-k)[:,None]+m*k[:,None])*g[:,None]).astype('f4')
P=lis('piston');BL=lis('blocage');PI=norm(lis('pierre'));LU=norm(lis('lumiere'));BI=norm(lis('bille'));RE=norm(lis('refus'))
def pic(x,a,b):y=seg(x,a,b);k=int(np.abs(y).max(1).argmax());return a+k/SR

d=pic(P,3.6,4.4);x=norm(seg(P,d-.05,d+1.5));pose(fx,x,.30,1.5,.1,.003,.5);pose(fx,vit(x,.62),.32,1.0,.1,.003,.6)
pose(fx,seg(BI,.3,1.5),1.5,.16,-.1,.1,.3)
y=seg(RE,0,.42)
for t0 in(2.50,2.96):pose(fx,filt(y,2200,'low'),t0,.30,.1,.005,.1)
pose(fx,seg(BL,9.2,12.2),4.72,1.3,.05,.004,1.2);pose(fx,vit(norm(seg(P,d-.1,d+1)),.45),4.71,1.5,.05,.003,.8)
for i in range(6):pose(fx,vit(seg(PI,.25,1.25),1.12-.05*i),5.625+(.10+.16*i)/1.4,.30,-.25+i*.1,.03,.35)
cl=seg(LU,0,2.6);k_=int(np.abs(cl).max(1).argmax());cl=cl[max(0,k_-400):]
for i,n_ in enumerate((0,2,4,7,9,12)):pose(fx,vit(seg(cl,0,1.2),.80*2**(n_/12)),5.625+1+(1.2+.6*i)/1.8,.34+.03*i,-.2+.08*i,.002,.4)      # les missions
pose(fx,vit(cl,.72),ASS,.8,.05,.002,1.2)
for i in range(3):pose(fx,vit(cl,1.0+.08*i),17.22+i*.12,.30,(-.3,.3,0)[i],.002,1)
tt=np.arange(int(2.2*SR))/SR;gr=(np.sin(2*np.pi*(41*tt+2*(1-np.exp(-tt/.05))))*np.exp(-tt*2.2))[:,None].repeat(2,1).astype('f4')
for t0,v in((.33,.35),(4.72,.5),(ASS,.42)):pose(fx,gr,t0,v,0,.004,.3)
x=filt(mus+fx*.62,28,'high');rr=np.sqrt((x[int(6*SR):int(17*SR)]**2).mean());x=np.tanh(x*(.17/rr))*.86;x*=(1-ss(19.0,19.95,t))[:,None]
wavfile.write(sys.argv[1],SR,(x*32767).astype('i2'));print('crete %.2f'%np.abs(x).max())
