"""STL -> geo.json compact pour la page de visite"""
import trimesh,numpy as np,base64,json,glob,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/../stl/';o={}
for f in sorted(glob.glob(D+'*.stl')):
    n=os.path.basename(f)[:-4]
    if n.startswith('8-'): continue   # l'image cachée est redessinée par la page
    t=trimesh.load(f);v=np.round(t.vertices*150).astype('<i2');assert len(v)<65536,n
    o[n]=[base64.b64encode(x.tobytes()).decode() for x in(v,t.faces.astype('<u2').ravel())]
o['trous']=json.load(open(D+'../lanterne-trous.json'))
json.dump(o,open(sys.argv[1],'w'),separators=(',',':'))
