# vidéo TikTok : attend la fin du film vertical, puis calcule (reprend tout seul)
S=/tmp/claude-0/s/902918356511/scratchpad; cd /home/user/TEST/mission-film; OE=$S/tk; OJ=$S/tkj
while [ ! -s $S/film-vertical-plein.mp4 ] && pgrep -f v60.sh >/dev/null; do sleep 20; done; sleep 15
[ -s $S/film-vertical-plein.mp4 ] || { echo "film vertical interrompu, relancer"; exit 1; }
[ $(ls $OE/*.ok 2>/dev/null | wc -l) = 1500 ] || TH=4 blender -b -P film.py -- 1080 6 $OE 0:1500 > $S/tk.log 2>&1 </dev/null
export OMP_NUM_THREADS=1; seq 0 3 | xargs -P4 -I{} python3 etalon.py $OE $OJ 1080 {}/4
[ $(ls $OJ/*.jpg | wc -l) = 1500 ] || { echo RATE; exit 1; }
ffmpeg -v error -y -framerate 60 -i $OJ/%05d.jpg -i $S/son/mission.wav -vf "scale=in_range=pc:out_range=tv,noise=alls=1:allf=t,format=yuv420p" -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 256k -movflags +faststart $S/mission-tiktok.mp4 && echo TIKTOK FINI
