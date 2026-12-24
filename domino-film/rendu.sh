# vidéo domino, rendu final : reprend là où il s'est arrêté
S=/tmp/claude-0/s/902918356511/scratchpad; cd /home/user/TEST/domino-film; O=$S/dk; J=$S/dkj; h(){ TZ=Europe/Paris date +%H:%M; }
NB=$(python3 -c "import temps as T,math;print(math.ceil(T.TF*60)+1)")
rm -f $O/x*.exr; [ $(ls $O/*.ok 2>/dev/null | wc -l) = $NB ] || TH=4 blender -b -P scene.py -- 972 5 $O 0:$NB > $S/dk.log 2>&1 </dev/null
[ $(ls $O/*.ok | wc -l) = $NB ] || { echo RATE rendu; exit 1; }; echo RENDU $(h)
export OMP_NUM_THREADS=1; seq 0 3 | xargs -P4 -I{} python3 etalon.py $O $J 1080 {}/4; [ $(ls $J/*.jpg | wc -l) = $NB ] || { echo RATE etalon; exit 1; }
python3 son.py $S/son/domino.wav; mkdir -p $S/segd; seq 0 11 | xargs -P4 -I{} sh -c 'f='$S'/segd/{}.mp4; [ -s $f ] || { MORCEAU={}/12 python3 film.py '$O' '$J' x '$S'/segd/tmp-{}.mp4 && mv '$S'/segd/tmp-{}.mp4 $f; }'
[ $(ls $S/segd/[0-9]*.mp4 | wc -l) = 12 ] || { echo RATE montage; exit 1; }
for k in $(seq 0 11); do echo "file '$k.mp4'"; done > $S/segd/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $S/segd/l.txt -i $S/son/domino.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $S/domino.mp4 && echo DOMINO FINI $(h)
