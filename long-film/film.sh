# bash film.sh sortie.mp4  -> assemble les images étalonnées, les textes et le son
S=/tmp/claude-0/s/902918356511/scratchpad/seg; mkdir -p $S; cd "$(dirname "$0")"; [ -f film.wav ] || python3 musique.py film.wav
seq 0 3 | xargs -P4 -I{} sh -c "MORCEAU={}/4 OMP_NUM_THREADS=1 python3 montage.py film $S/{}.mp4" || exit 1
for i in 0 1 2 3; do echo "file '$S/$i.mp4'"; done > $S/l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i $S/l.txt -i film.wav -t 114.5 -c:v copy -c:a aac -b:a 256k -movflags +faststart "$1"
