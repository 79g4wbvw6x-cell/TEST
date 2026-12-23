import cv2,numpy as np,shutil,os
S='/tmp/claude-0/s/902918356511/scratchpad/'
A,B=[cv2.imread(f'{S}p/c7/{i:05d}.jpg') for i in(63,68)]
g=[cv2.cvtColor(x,6) for x in(A,B)];o=cv2.ORB_create(4000);a,d=o.detectAndCompute(g[0],None);b,e=o.detectAndCompute(g[1],None);m=cv2.BFMatcher(6,True).match(d,e)
M,_=cv2.estimateAffinePartial2D(np.float32([a[x.queryIdx].pt for x in m]),np.float32([b[x.trainIdx].pt for x in m]),ransacReprojThreshold=1.5);print(M)
F=np.vstack([M,[0,0,1]]);I=np.eye(3)
def im(k):
    u=(k-63)/5;P=I+(F-I)*u;Q=P@np.linalg.inv(F)
    W=lambda x,T:cv2.warpAffine(x,T[:2],(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')
    v=u*u*(3-2*u);return np.clip(W(A,P)*(1-v)+W(B,Q)*v+.5,0,255).astype('u1')
def w(p,k):
    q=S+'sauv7/'+p.replace('/','_')
    if os.path.exists(S+p) and not os.path.exists(q):shutil.copy(S+p,q)
    cv2.imwrite(S+p,im(k),[1,97])
for i in range(64,68):w(f'p/c7/{i:05d}.jpg',i)
L=[l.split() for l in open(S+'rifec.txt') if '/c7/' in l]
for a_,_b,e_,o_ in L:
    k=int(a_[-9:-4])+float(e_)
    if 63<k<68:w(o_.replace(S,''),k);print(o_[-9:],k,end=' ')
