import json,sys,os,urllib.request as U,concurrent.futures as F
R=os.environ.get('PH') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'ph');H={'User-Agent':'render-pipeline/1.0'}
g=lambda u:U.urlopen(U.Request(u,headers=H),timeout=120).read()
def one(a,res):
    d=json.loads(g('https://api.polyhaven.com/files/'+a));T=[]
    if 'hdri' in d:T.append((d['hdri'][res]['hdr']['url'],f'{R}/hdri/{a}.hdr'))
    elif 'gltf' in d and 'fbx' in d:
        q=d['gltf'][res]['gltf'];T.append((q['url'],f'{R}/mod/{a}/{a}.gltf'));T+=[(v['url'],f'{R}/mod/{a}/{k}') for k,v in q['include'].items()]
    else:
        for k,n in(('Diffuse','d'),('Rough','r'),('nor_gl','n'),('Displacement','h')):
            if k in d and 'jpg' in d[k][res]:T.append((d[k][res]['jpg']['url'],f'{R}/tex/{a}/{n}.jpg'))
    for u,p in T:
        if '..' in os.path.relpath(p,R):raise ValueError(p)
        if not os.path.exists(p):os.makedirs(os.path.dirname(p),exist_ok=True);b=g(u);q=p+'.tmp';h=open(q,'wb');h.write(b);h.close();os.replace(q,p)
    return a,sum(os.path.getsize(p) for _,p in T)//1024
def tout(L):
    with F.ThreadPoolExecutor(8) as X:return [r[0] for r in X.map(lambda x:one(*x.split(':')),L)]
