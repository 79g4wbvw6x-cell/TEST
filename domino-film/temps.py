"""Le temps du film : quand chaque domino part, son inclinaison, la hauteur suivie par la caméra. Partagé par l'image et le son."""
import math
N=29;EP,GA=.17,.42;R_=1.5;PC=math.asin(GA);
T0=1.5
# chaque domino part sur un temps de la musique (Grieg, « Dans l'antre du roi de la montagne ») : (temps du morceau, début dans le film)
COUPES=[(.42,4.91,1.5),(88.53,91.84,5.99),(125.33,130.17,9.30),(137.95,146.9,14.14)]      # extrait de..à.., posé à..
TEMPS=[(0,(.42,.98,1.52,2.08,2.62,3.20,3.76,4.34)),(1,(88.53,88.94,89.35,89.79,90.19,90.61,91.01,91.43)),(2,(125.33,125.64,125.95,126.25,126.55,127.20,127.80,128.40,129.0,129.58)),(3,(137.95,138.66,139.85))]
TI=[round(x-COUPES[c][0]+COUPES[c][2],3) for c,L in TEMPS for x in L]
SIL,ROUL,TF=[x-137.95+14.14 for x in(142.,143.,144.56)];FIN=28.8     # silence, roulement de timbales, accord final = le dernier touche l'eau
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def suit(p):return p+math.asin(max(-1,min(1,(GA+EP*R_)*math.cos(p)-EP*R_)))      # appuyé sur le suivant
def dernier(t):      # il penche, hésite dans le silence, puis bascule sur le roulement
    if t<=TI[-1]:return 0.
    a=math.radians(6.5)*ss(TI[-1]-.3,SIL,t)+math.radians(1.5)*ss(SIL,ROUL+.4,t);u=max(0,(t-ROUL+.15)/(TF-ROUL+.15));return min(math.pi/2,a+(math.pi/2-math.radians(8))*u**2.7)
def angles(t):
    A=[0.]*N;c=next((i for i in range(N-1,-1,-1) if t>=TI[i]),-1)
    if c<0:return A
    if c==N-1:A[c]=dernier(t)
    else:s=(t-TI[c])/(TI[c+1]-TI[c]);A[c]=PC*(.35*s+.65*s**2.2)
    for i in range(c-1,-1,-1):A[i]=suit(A[i+1])
    return A
def _i(t):
    if t<=T0:return 0.
    if t>=TI[-1]:return N-1.
    k=next(i for i in range(N-1) if t<TI[i+1]);return k+(t-TI[k])/(TI[k+1]-TI[k])
_W=[(j/40,math.exp(-.5*(j/40/.75)**2)) for j in range(-100,101)];_SW=sum(w for _,w in _W)
def suivi(t):return sum(w*min(27.,max(0.,_i(t+d)-.75)) for d,w in _W)/_SW      # hauteur suivie par la caméra, très lissée
