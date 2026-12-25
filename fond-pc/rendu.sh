# fond d'écran PC : rendu 4K puis vidéo en boucle (reprend où il s'est arrêté)
S=/tmp/claude-0/s/902918356511/scratchpad; cd /home/user/TEST/fond-pc; O=$S/fpf; mkdir -p $O
for g in 1 2 3 4; do [ -s $O/$g.ok ] || { blender -b -P scene.py -- 3840 2160 26 $O/$g.exr $g > $O/$g.log 2>&1 && [ -s $O/$g.exr ] && date > $O/$g.ok; }; done
[ -s $O/l.npy ] || python3 melange.py prep $O/1.exr,$O/2.exr,$O/3.exr,$O/4.exr $O/l.npy || exit 1
python3 melange.py image $O/l.npy 3.6 $O/fond.png
export OMP_NUM_THREADS=1; seq 0 15 | xargs -P4 -I{} sh -c '[ -s '$O'/v{}.mp4 ] || { python3 melange.py video '$O'/l.npy '$O'/tmp{}.mp4 {}/16 && mv '$O'/tmp{}.mp4 '$O'/v{}.mp4; }'
for k in $(seq 0 15); do echo "file 'v$k.mp4'"; done > $O/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $O/l.txt -c copy -movflags +faststart $O/fond.mp4 && echo FOND FINI; ls -la $O
