import cv2,sys,os
from concurrent.futures import ThreadPoolExecutor as P
S='/tmp/claude-0/s/902918356511/scratchpad/';s=sys.argv[2];L=[l.split() for l in open(S+'rifev.txt') if f'/{s}/' in l];cv2.setNumThreads(1)
ra=lambda p:p.replace('/pv/','/tr/').replace('.jpg','.png');rb=lambda p:p.replace('/pv60/','/tr60/')
def rot(a):
    i,o,k=a
    if os.path.exists(o):return
    im=cv2.imread(i);assert im is not None,i
    t=o[:-4]+'.t'+o[-4:];cv2.imwrite(t,cv2.rotate(im,k),[1,97] if o.endswith('jpg') else [16,1]);os.replace(t,o)
for d in('tr','tr60','pv60'):os.makedirs(f'{S}{d}/{s}',exist_ok=True)
L=[l for l in L if not os.path.exists(l[3])] if sys.argv[1]=='av' else [l for l in L if os.path.exists(rb(l[3]))]
if sys.argv[1]=='av':J=[(p,ra(p),0) for p in {x for l in L for x in l[:2]}];open(S+f'rifev-{s}.txt','w').write(''.join(f'{ra(a)} {ra(b)} {e} {rb(o)}\n' for a,b,e,o in L))
else:J=[(rb(l[3]),l[3],2) for l in L]
print(s,sys.argv[1],len(list(P(4).map(rot,J))))
