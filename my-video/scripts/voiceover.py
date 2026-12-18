"""Génère la voix off de la vidéo Explainer, scène par scène, et écrit les durées.

Moteur : Piper (libre, local). Les modèles de voix se téléchargent depuis
https://huggingface.co/rhasspy/piper-voices (dossier fr/fr_FR) dans scripts/.voices/.

Usage : python3 scripts/voiceover.py [nom-du-modele]
Modèle par défaut : fr_FR-siwis-medium (voix féminine). Autres : fr_FR-tom-medium, fr_FR-upmc-medium.
"""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "src/remotion/Explainer/script.ts"
OUT = ROOT / "public/explainer/vo"
DUR = ROOT / "src/remotion/Explainer/durations.ts"
MODEL = ROOT / "scripts/.voices" / f"{sys.argv[1] if len(sys.argv) > 1 else 'fr_FR-siwis-medium'}.onnx"

items = re.findall(r'id: "([^"]+)", text: "((?:[^"\\]|\\.)*)"', SCRIPT.read_text(encoding="utf-8"))


def speak(sid: str, text: str) -> None:
    wav = OUT / f"{sid}.wav"
    subprocess.run([sys.executable, "-m", "piper", "-m", str(MODEL), "-f", str(wav),
                    "--length-scale", "1.04", "--sentence-silence", "0.32", "--noise-scale", "0.6"],
                   input=text.replace('\\"', '"'), text=True, check=True, capture_output=True)
    # Voix un peu plus chaude, volume homogène d'une scène à l'autre.
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af",
                    "highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=4500:t=q:w=1:g=1.5,"
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-b:a", "192k",
                    str(OUT / f"{sid}.mp3")], check=True)
    wav.unlink()


def duration(p: pathlib.Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


OUT.mkdir(parents=True, exist_ok=True)
for sid, text in items:
    speak(sid, text)
lines = ["// Généré par scripts/voiceover.py : durée de chaque fichier de voix, en secondes.",
         "export const HAS_VOICE = true;", "export const DURATIONS: Record<string, number> = {"]
total = 0.0
for sid, _ in items:
    d = round(duration(OUT / f"{sid}.mp3"), 3)
    total += d
    lines.append(f'  "{sid}": {d},')
lines.append("};")
DUR.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{len(items)} fichiers, {total:.1f} s de voix ({MODEL.stem})")
