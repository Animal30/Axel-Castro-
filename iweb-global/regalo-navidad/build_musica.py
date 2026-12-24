"""Música original para el regalo navideño de iWeb Global.
Piano suave + colchón de cuerdas, sintetizado con numpy (sin samples ni licencias).
Uso: python3 build_musica.py  ->  musica.mp3
"""
import numpy as np, subprocess, wave

SR = 44100
BPM = 60
BEAT = 60 / BPM
rng = np.random.default_rng(7)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def piano(m, dur, vel=0.6):
    n = int(SR * (dur + 2.5)); t = np.arange(n) / SR
    f0 = hz(m); out = np.zeros(n)
    B = 0.0004
    for k in range(1, 9):
        f = f0 * k * np.sqrt(1 + B * k * k)
        if f > 9000: break
        amp = (1.0 / k ** 1.9) * (1 + 0.5 * vel if k < 3 else vel)
        decay = (1.1 + 2.2 * (60 / max(m, 36))) / (1 + 0.45 * (k - 1))
        out += amp * np.exp(-t / decay) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    att = np.minimum(1, t / 0.012)
    rel = np.clip((dur + 2.5 - t) / 0.6, 0, 1)
    return out * att * rel * vel

def pad(m, dur, vel=0.12):
    n = int(SR * dur); t = np.arange(n) / SR
    f0 = hz(m); out = np.zeros(n)
    for det in (-0.07, 0.0, 0.06):
        f = f0 * 2 ** (det / 12)
        vib = 1 + 0.002 * np.sin(2 * np.pi * 4.6 * t + rng.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        out += np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = np.minimum(1, t / 1.6) * np.clip((dur - t) / 1.8, 0, 1)
    return out * env * vel / 3

# Progresión en Re mayor, 8 compases de 4 tiempos, se repite 2 veces con variación
# (bajo, acorde para el colchón, arpegio de piano, melodía)
D, A, Bm, G, Fsm, Em = "D", "A", "Bm", "G", "F#m", "Em"
CH = {
    "D":  dict(bass=38, pad=[57, 62, 66], arp=[50, 57, 62, 66, 69, 66, 62, 57]),
    "A":  dict(bass=45, pad=[57, 61, 64], arp=[45, 52, 57, 61, 64, 61, 57, 52]),
    "Bm": dict(bass=47, pad=[59, 62, 66], arp=[47, 54, 59, 62, 66, 62, 59, 54]),
    "G":  dict(bass=43, pad=[55, 59, 62], arp=[43, 50, 55, 59, 62, 59, 55, 50]),
    "F#m":dict(bass=42, pad=[57, 61, 66], arp=[42, 49, 54, 57, 61, 57, 54, 49]),
    "Em": dict(bass=40, pad=[55, 59, 64], arp=[40, 47, 52, 55, 59, 55, 52, 47]),
}
PROG = [D, A, Bm, G, D, Fsm, G, A]
# melodía: (compás, tiempo, nota midi, duración en tiempos)
MEL_A = [(0,0,78,2),(0,2,81,2),(1,0,76,3),(1,3,73,1),(2,0,74,2),(2,2,78,2),(3,0,71,4),
         (4,0,78,1.5),(4,1.5,81,.5),(4,2,86,2),(5,0,85,2),(5,2,81,2),(6,0,83,2),(6,2,79,2),(7,0,76,4)]
MEL_B = [(0,0,86,2),(0,2,81,2),(1,0,85,2),(1,2,88,2),(2,0,86,3),(2,3,83,1),(3,0,79,2),(3,2,83,2),
         (4,0,81,2),(4,2,78,2),(5,0,76,2),(5,2,73,2),(6,0,74,2),(6,2,79,2),(7,0,76,2),(7,2,73,2)]

BAR = 4 * BEAT
INTRO = 2  # compases de introducción solo colchón+arpegio
TOTAL_BARS = INTRO + 16 + 2
N = int(SR * (TOTAL_BARS * BAR + 6))
L = np.zeros(N); R = np.zeros(N)

def put(sig, t0, pan=0.0, g=1.0):
    i = max(0, int(t0 * SR)); j = min(N, i + len(sig)); s = sig[: j - i] * g
    L[i:j] += s * np.cos((pan + 1) * np.pi / 4); R[i:j] += s * np.sin((pan + 1) * np.pi / 4)

seq = [D, D] + PROG + PROG + [D, D]
for b, c in enumerate(seq):
    t0 = b * BAR; ch = CH[c]
    last = b >= TOTAL_BARS - 2
    for i, m in enumerate(ch["pad"]):
        put(pad(m, BAR + 1.6), t0, pan=(-0.5, 0, 0.5)[i], g=0.9 if not last else 0.6)
    put(pad(ch["bass"], BAR + 1.2, 0.16), t0)
    if last and b == TOTAL_BARS - 1:
        for i, m in enumerate([38, 50, 57, 62, 66, 74]):
            put(piano(m, 5, 0.42), t0 + i * 0.09, pan=-0.3 + i * 0.12)
        continue
    for i, m in enumerate(ch["arp"]):
        hum = rng.uniform(-0.012, 0.012)
        put(piano(m, BEAT * 0.9, 0.30 + 0.06 * (i == 0) + rng.uniform(-0.03, 0.03)),
            t0 + i * BEAT / 2 + hum, pan=-0.35 + 0.08 * i)

for rep, mel in enumerate((MEL_A, MEL_B)):
    for bar, beat, m, d in mel:
        t0 = (INTRO + rep * 8 + bar) * BAR + beat * BEAT + rng.uniform(-0.01, 0.015)
        put(piano(m, d * BEAT, 0.46 + rng.uniform(-0.04, 0.04)), t0, pan=0.2)

# Reverb de sala: convolución con ruido que decae
def reverb(x, secs=2.8, seed=1):
    r = np.random.default_rng(seed); n = int(SR * secs); t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t / 0.75)
    ir[: int(0.02 * SR)] = 0
    k = np.fft.rfftfreq(n, 1 / SR); IR = np.fft.rfft(ir) / (1 + (k / 3800) ** 2)
    ir = np.fft.irfft(IR, n); ir /= np.sqrt(np.sum(ir ** 2))
    m = len(x) + n - 1; size = 1 << (m - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]

L2 = L + 0.32 * reverb(L, seed=1); R2 = R + 0.32 * reverb(R, seed=2)
mix = np.stack([L2, R2], 1)
t = np.arange(N) / SR; end = TOTAL_BARS * BAR + 5
mix *= (np.minimum(1, t / 1.5) * np.clip((end - t) / 4.5, 0, 1))[:, None]
mix = mix[: int(end * SR)]
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.15) * 0.82

with wave.open("musica.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "musica.wav",
                "-af", "highpass=f=35,lowpass=f=11000,loudnorm=I=-17:TP=-1.5",
                "-ar", "44100", "-b:a", "112k", "musica.mp3"], check=True)
print("OK", round(len(mix) / SR, 1), "s")
