S=/tmp/claude-0/s/902918356511/scratchpad; cd /home/user/TEST/domino-film; O=$S/dom; mkdir -p $O
for p in ${P:-A B C D}; do (rm -rf $O/$p; TH=${TH:-1} timeout 560 blender -b -P scene.py -- ${LG:-360} ${SP:-24} $O $p > $O/$p.log 2>&1 </dev/null; grep -E "Error|line [0-9]" $O/$p.log | grep -v "Not freed" | head -5; python3 etalon.py $O $p $O/$p.jpg) & done; wait
cd $O; montage A.jpg B.jpg C.jpg D.jpg -tile 4x1 -geometry x${HG:-900}+4+4 pl.jpg
