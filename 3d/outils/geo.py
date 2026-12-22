"""STL -> geo.json compact pour la page de visite"""
import trimesh,numpy as np,base64,json,glob,os,sys
D=os.path.dirname(os.path.abspath(__file__))+'/../stl/';o={}
for f in sorted(glob.glob(D+'*.stl')):
    n=os.path.basename(f)[:-4]
    if n.startswith('8-'): continue   # l'image cachée est redessinée par la page
    t=trimesh.load(f)
    if len(t.vertices)>40000:
        from manifold3d import Manifold,Mesh
        m=Manifold(Mesh(t.vertices.astype('f4'),t.faces.astype('u4'))).simplify(.2 if n[:2]=='13' else .06).to_mesh();t=trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts,process=False);print(n,len(t.vertices))
    v=np.round(t.vertices*150).astype('<i2');assert len(v)<65536,n
    o[n]=[base64.b64encode(x.tobytes()).decode() for x in(v,t.faces.astype('<u2').ravel())]
o['gradins']=json.load(open(D+'../gradins.json'))
o['trous']=json.load(open(D+'../lanterne-trous.json'))
json.dump(o,open(sys.argv[1],'w'),separators=(',',':'))
