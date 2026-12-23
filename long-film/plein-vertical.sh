# film long vertical plein écran : tout reprend là où ça s'est arrêté
S=/tmp/claude-0/s/902918356511/scratchpad; cd $S/gelV; h(){ TZ=Europe/Paris date +%H:%M; }
python3 montagev.py plan rendu > $S/planv.txt; python3 montagev.py plan rife > $S/rifev.txt
for s in chambre machine hemi france place; do
  [ -f $S/$s.fini ] && continue
  if [ ! -f $S/$s.etalonne ]; then
    grep "^$s " $S/planv.txt | while read a q d; do mkdir -p $S/$d; ECLAT=1 VERT=1 VLONG=1 TH=4 blender -b -P decor.py -- $a 720 5 $S/$d $q > $S/rv.log 2>&1 < /dev/null; echo $a $q $(ls $S/$d/*.ok | wc -l) $(h); done
    grep "^$s " $S/planv.txt | while read a q d; do IFS=: read x y z <<< "$q"; c=post; [ "${q:0:3}" = 60/ ] && { c=post60; x=$y; y=$z; }; for i in $(seq $x 40 $((y-1))); do j=$((i+40)); [ $j -gt $y ] && j=$y; echo $c $a $i $j; done; done | OMP_NUM_THREADS=1 xargs -P4 -L1 python3 montagev.py
    A=$(ls $S/rv/$s/*.ok $S/rv60/$s/*.ok 2>/dev/null | wc -l); B=$(ls $S/pv/$s/*.jpg $S/pv60/$s/*.jpg 2>/dev/null | wc -l); echo etalonne $s $A $B $(h)
    [ $A -gt 0 ] && [ $A = $B ] || { echo RATE $s; exit 1; }
    touch $S/$s.etalonne; rm -f $S/rv/$s/*.exr $S/rv60/$s/*.exr
  fi
  python3 $S/rcv.py av $s
  (cd $S/rife/rife-ncnn*/; xargs -P4 -L1 sh -c '[ -s $3 ] || { ./rife-ncnn-vulkan -0 $0 -1 $1 -s $2 -o $3.tmp.jpg -m rife-v4.6 -g -1 2>/dev/null; mv $3.tmp.jpg $3; }' < $S/rifev-$s.txt)
  python3 $S/rcv.py ap $s; rm -rf $S/tr/$s $S/tr60/$s; touch $S/$s.fini; echo SCENE $s $(h)
done
export OMP_NUM_THREADS=1; mkdir -p $S/segv
seq 0 15 | xargs -P4 -I{} sh -c 'f='$S'/segv/{}.mp4; [ -s $f ] || { MORCEAU={}/16 python3 montagev.py film '$S'/segv/tmp-{}.mp4 && mv '$S'/segv/tmp-{}.mp4 $f; }'
[ $(ls $S/segv/[0-9]*.mp4 | wc -l) = 16 ] || { echo RATE montage; exit 1; }
for k in $(seq 0 15); do echo "file '$k.mp4'"; done > $S/segv/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $S/segv/l.txt -i $S/son/film4.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart $S/film-vertical-plein.mp4 && echo TOUT FINI $(h)
