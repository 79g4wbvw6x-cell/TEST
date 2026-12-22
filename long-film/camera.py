"""Écrit camera.json (caméra et bille de l'hémicycle, image par image) : blender -b -P camera.py"""
import bpy,os,sys,json
D='/home/user/TEST/long-film/';sys.argv=['b','--','hemi','480','1','/tmp/claude-0/s/902918356511/scratchpad/camtmp','0']
exec(open(D+'decor.py').read().split("if ':' in TT:")[0].replace('__file__',repr(D+'decor.py')))
L=[]
for i in range(984):
    anim(i/24);bpy.context.view_layer.update();V=CAM.matrix_world.inverted();f=cd_.lens/36*1920;P=Matrix(((f,0,-960),(0,-f,-540),(0,0,-1)))@V.to_3x3();T=Matrix(((f,0,-960),(0,-f,-540),(0,0,-1)))@V.translation
    o=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0]==HER);L.append(dict(P=[[round(v,5) for v in P[k]]+[round(T[k],5)] for k in range(3)],H=[round(v,4) for v in o.matrix_world.translation],f=round(f,3),r=round(max(o.dimensions)/2,4)))
json.dump(L,open(D+'camera.json','w'),separators=(',',':'));print('OK',L[0])
