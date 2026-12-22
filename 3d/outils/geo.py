"""STL -> geo.json compact pour la page de visite"""
import trimesh,numpy as np,base64,json,glob,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/../stl/';o={}
for f in sorted(glob.glob(D+'*.stl')):
    t=trimesh.load(f);v=np.round(t.vertices*150).astype('<i2');i=t.faces.astype('<u2').ravel();assert len(v)<65536
    o[os.path.basename(f)[:-4]]=[base64.b64encode(x.tobytes()).decode() for x in(v,i)]
json.dump(o,open(sys.argv[1],'w'),separators=(',',':'))
