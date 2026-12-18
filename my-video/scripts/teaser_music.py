"""Musique originale du teaser Mandat Zéro, synthétisée de zéro (aucun échantillon externe).
120 BPM, la mineur, 20 mesures (40 s) calées sur le montage. Sortie : public/teaser/musique.wav
Usage : python3 scripts/teaser_music.py
"""
import numpy as np, pathlib, subprocess
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100; BPM = 120; BEAT = 60 / BPM; BAR = 4 * BEAT; BARS = 20; TAIL = 3.0
N = int((BARS * BAR + TAIL) * SR)
rng = np.random.default_rng(7)
ROOT = pathlib.Path(__file__).resolve().parent.parent

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, x, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(x))
    if i < N: buf[i:j] += g * x[: j - i]
def saw(f, d, det=0.0):
    t = t_(d); ph = rng.random()
    return 2 * ((f * (1 + det) * t + ph) % 1) - 1
def supersaw(f, d, voices=5, spread=0.012):
    return sum(saw(f, d, (k - (voices - 1) / 2) * spread / voices) for k in range(voices)) / voices

def kick(big=1.0):
    t = t_(0.5); f = 44 + 120 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (6.5 / big))
    click = hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 400) * 0.25
    return np.tanh(1.6 * (s + click))
def clap():
    t = t_(0.25); n = bp(rng.standard_normal(len(t)), 900, 3200)
    e = np.zeros_like(t)
    for d in (0, 0.011, 0.022): e += (t >= d) * np.exp(-np.clip(t - d, 0, None) * (60 if d < 0.02 else 18))
    return n * e * 0.9
def hat(open_=False):
    t = t_(0.3 if open_ else 0.06)
    return hp(rng.standard_normal(len(t)), 8000) * np.exp(-t * (14 if open_ else 70)) * (0.35 if open_ else 0.28)
def snare():
    t = t_(0.2)
    return (bp(rng.standard_normal(len(t)), 1500, 6000) * 0.8 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 22)
def impact():
    t = t_(2.2)
    boom = np.sin(2 * np.pi * np.cumsum(30 + 70 * np.exp(-t * 6)) / SR) * np.exp(-t * 2.2)
    noise = lp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 4) * 0.5
    return np.tanh(1.4 * (boom + noise))
def riser(d):
    t = t_(d); x = t / d
    n = hp(rng.standard_normal(len(t)), 300) * (x ** 2.2) * 0.35
    s = np.sin(2 * np.pi * np.cumsum(220 + 900 * x ** 2) / SR) * (x ** 3) * 0.12
    return n + s
def whoosh(d=0.45):
    t = t_(d); x = t / d
    return bp(rng.standard_normal(len(t)), 400, 5000) * np.sin(np.pi * x) ** 2 * 0.3
def pluck(f, d=0.22):
    t = t_(d); s = saw(f, d) * 0.6 + np.sign(np.sin(2 * np.pi * f * t)) * 0.2
    return lp(s, 3500) * np.exp(-t * 16)
def blip(f=1320):
    t = t_(0.09); return np.sin(2 * np.pi * f * t) * np.exp(-t * 45) * 0.35

# Accords : la mineur, fa, do, sol (une mesure chacun)
CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
BASS = [45, 41, 48, 43]
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)

drums = np.zeros(N); bass = np.zeros(N); syn = np.zeros(N); pad = np.zeros(N); fx = np.zeros(N)
FULL = list(range(4, 12)) + list(range(13, 17))   # mesures pleines
for b in range(BARS):
    T = b * BAR; ch = CH[b % 4]; root = BASS[b % 4]
    if b == 0:  # quatre impacts : T'AS / PAS / DE / RÉSEAU ?
        for k in range(4): add(drums, kick(1.4), T + k * BEAT, 1.0); add(fx, impact()[: int(0.5 * SR)], T + k * BEAT, 0.5)
        add(pad, lp(supersaw(mtof(ch[0] - 12), BAR), 600) * 0.25, T)
    elif b in (1, 2):
        for k in (0, 2): add(drums, kick(), T + k * BEAT, 0.9)
        for k in range(8): add(drums, hat(), T + k * BEAT / 2, 0.8)
        for n in ch: add(pad, lp(supersaw(mtof(n), BAR), 900) * np.minimum(1, t_(BAR) * 2), T, 0.16)
        for k in range(8): add(syn, pluck(mtof(ch[k % 3] + 12)), T + k * BEAT / 2, 0.22)
    elif b == 3:  # montée
        add(fx, riser(BAR), T, 1.0)
        for k in range(16):
            step = BEAT / 4 if k >= 8 else BEAT / 2
        for k in range(4): add(drums, snare(), T + k * BEAT / 2, 0.35 + k * 0.05)
        for k in range(8): add(drums, snare(), T + 2 * BEAT + k * BEAT / 8 * 1.5, 0.45 + k * 0.05)
        for n in ch: add(pad, lp(supersaw(mtof(n), BAR * 0.85), 1600) * np.minimum(1, t_(BAR * 0.85)), T, 0.16)
    elif b in FULL:
        big = b >= 13
        for k in range(4): add(drums, kick(), T + k * BEAT, 1.0)
        for k in (1, 3): add(drums, clap(), T + k * BEAT, 0.8)
        for k in range(4): add(drums, hat(True), T + k * BEAT + BEAT / 2, 0.8)
        for k in range(16): add(drums, hat(), T + k * BEAT / 4, 0.45 if k % 2 else 0.25)
        for k in range(4):  # basse « house » sur les contretemps
            nb = lp(saw(mtof(root), BEAT / 2) * 0.7 + np.sin(2 * np.pi * mtof(root) * t_(BEAT / 2)) * 0.6, 420)
            add(bass, nb * np.exp(-t_(BEAT / 2) * 3), T + k * BEAT + BEAT / 2, 0.9)
        for k in range(4):  # accords piqués
            for n in ch: add(syn, lp(supersaw(mtof(n + 12), 0.2), 2600) * np.exp(-t_(0.2) * 9), T + k * BEAT + BEAT / 2, 0.22)
        arp = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[2], ch[1]]
        for k in range(16): add(syn, pluck(mtof(arp[k % 8] + (24 if big else 12))), T + k * BEAT / 4, 0.16 if big else 0.12)
        for n in ch: add(pad, lp(supersaw(mtof(n), BAR), 1400 if big else 1000), T, 0.11 if big else 0.08)
        if b in (4, 13): add(fx, impact(), T, 0.8)
    elif b == 12:  # respiration : « sans piston »
        add(drums, kick(1.3), T, 1.0); add(fx, impact(), T, 0.5)
        for n in ch: add(pad, lp(supersaw(mtof(n), BAR), 1800), T, 0.16)
        add(fx, riser(BEAT * 2), T + 2 * BEAT, 0.8)
    elif b == 17:
        add(fx, riser(BAR), T, 1.0)
        for k in range(4): add(drums, kick(), T + k * BEAT, 0.9)
        for k in range(16): add(drums, snare(), T + k * BEAT / 4, 0.2 + k * 0.03)
        for n in ch: add(pad, lp(supersaw(mtof(n), BAR), 2000), T, 0.14)
    elif b == 18:  # dernier coup
        add(drums, kick(1.6), T, 1.2); add(fx, impact(), T, 1.0)
        for n in CH[0]: add(pad, lp(supersaw(mtof(n), BAR * 2 + TAIL), 1600) * np.exp(-t_(BAR * 2 + TAIL) * 0.45), T, 0.22)
        for k in range(12): add(syn, pluck(mtof(CH[0][k % 3] + 24), 0.3), T + BEAT * 2 + k * BEAT / 2, 0.12 * np.exp(-k * 0.15))

# Effets calés sur le montage : souffles aux changements de scène, petits « pops » sur les points
for s in [1, 2, 3, 5, 6, 8, 10, 12, 13, 14, 15, 16, 19]: add(fx, whoosh(), s * BAR - 0.3, 0.9)
for at in [12.5, 13.0, 13.5, 14.0, 15.0, 15.5, 16.0, 16.5, 17.5, 18.0, 18.5, 19.0, 19.5, 20.5, 21.5, 22.5]: add(fx, blip(1320 if at % 1 else 990), at, 0.8)

# Respiration de la basse et des nappes sur la grosse caisse (sidechain)
t = np.arange(N) / SR; ph = (t % BEAT) / BEAT
duck = 1 - 0.65 * np.exp(-ph * 9)
active = np.isin(np.floor(t / BAR).astype(int), FULL)
duck = np.where(active, duck, 1.0)
bus = pad * duck + syn * duck + bass * duck
ir_t = t_(1.8); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2); ir /= np.abs(ir).sum() / 8
verb = fftconvolve(hp(syn + pad + fx * 0.5, 300), ir)[:N] * 0.18
mix = drums * 0.9 + bus + fx + verb
mix = hp(mix, 28)
mix = np.tanh(mix * 1.2) * 0.9
mix /= np.max(np.abs(mix)) * 1.05
out = ROOT / "public/teaser"; out.mkdir(parents=True, exist_ok=True)
raw = out / ".musique-brute.wav"
import wave
with wave.open(str(raw), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.2:LRA=9,aformat=channel_layouts=stereo", "-ar", "44100", str(out / "musique.wav")], check=True)
raw.unlink()
print("ok", out / "musique.wav")
