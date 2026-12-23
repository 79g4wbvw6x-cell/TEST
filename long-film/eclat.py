"""La bille s'assoit : son éclat retombe en douceur au lieu de chuter d'une image à l'autre.
Rendu à part : ECLAT=1 blender -b -P decor.py -- hemi 1280 4 <r/hemi_e> 459:512 ; puis python3 eclat.py (r/hemi + r/hemi_e -> r/hemi_f)"""
import OpenEXR,numpy as np,os,shutil,sys
R=os.environ.get('RENDUS','/tmp/claude-0/s/902918356511/scratchpad/r/');os.makedirs(R+'hemi_f',exist_ok=True)
for i in range(450,522):
    b=f'{i:05d}'
    for k in('_a.exr','_n.exr','.ok'):shutil.copy(R+'hemi/'+b+k,R+'hemi_f/'+b+k)
    f=OpenEXR.File(R+f'hemi/{b}.exr')
    if 461<=i<512:
        u=(i-460)/52;w=1-u*u*(3-2*u);g=OpenEXR.File(R+f'hemi_e/{b}.exr').channels()
        for n,c in f.channels().items():c.pixels=(c.pixels*(1-w)+g[n].pixels*w).astype(c.pixels.dtype)
    f.write(R+f'hemi_f/{b}.exr')
print('OK')
