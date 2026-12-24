"""Dos opciones más de música para el regalo navideño de iWeb Global.
  musica-impulso.mp3    motivación, pulso constante, va creciendo
  musica-horizonte.mp3  introspectiva al inicio, termina en grande
Sintetizado con numpy (sin samples ni licencias). Uso: python3 build_musica_opciones.py
"""
import numpy as np, subprocess, wave
SR = 44100
rng = np.random.default_rng(11)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def piano(m, dur, vel=0.6):
    n = int(SR * (dur + 2.2)); t = np.arange(n) / SR; f0 = hz(m); out = np.zeros(n)
    for k in range(1, 9):
        f = f0 * k * np.sqrt(1 + 0.0004 * k * k)
        if f > 9000: break
        amp = (1.0 / k ** (2.1 - 0.5 * vel)) * (1 + 0.5 * vel if k < 3 else vel)
        decay = (1.1 + 2.2 * (60 / max(m, 36))) / (1 + 0.45 * (k - 1))
        out += amp * np.exp(-t / decay) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    return out * np.minimum(1, t / 0.010) * np.clip((dur + 2.2 - t) / 0.5, 0, 1) * vel

def strings(m, dur, vel=0.12, att=1.2, rel=1.4):
    n = int(SR * dur); t = np.arange(n) / SR; f0 = hz(m); out = np.zeros(n)
    for det in (-0.08, 0.0, 0.07):
        f = f0 * 2 ** (det / 12)
        ph = 2 * np.pi * np.cumsum(f * (1 + 0.002 * np.sin(2 * np.pi * 4.8 * t + rng.uniform(0, 6)))) / SR
        out += np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph) + 0.07 * np.sin(4 * ph)
    return out * np.minimum(1, t / att) * np.clip((dur - t) / rel, 0, 1) * vel / 3

def kick(vel=0.5):
    n = int(SR * 0.45); t = np.arange(n) / SR
    f = 46 + 70 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16) * vel

def reverb(x, secs=2.8, seed=1, tau=0.75):
    r = np.random.default_rng(seed); n = int(SR * secs); t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t / tau); ir[: int(0.02 * SR)] = 0
    k = np.fft.rfftfreq(n, 1 / SR); ir = np.fft.irfft(np.fft.rfft(ir) / (1 + (k / 3800) ** 2), n)
    ir /= np.sqrt(np.sum(ir ** 2)); m = len(x) + n - 1; size = 1 << (m - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]

class Mix:
    def __init__(self, secs):
        self.N = int(SR * secs); self.L = np.zeros(self.N); self.R = np.zeros(self.N)
        self.dry = np.zeros(self.N)  # bombo, sin reverb
    def put(self, sig, t0, pan=0.0, g=1.0, dry=False):
        i = max(0, int(t0 * SR)); j = min(self.N, i + len(sig))
        if j <= i: return
        s = sig[: j - i] * g
        if dry: self.dry[i:j] += s; return
        self.L[i:j] += s * np.cos((pan + 1) * np.pi / 4); self.R[i:j] += s * np.sin((pan + 1) * np.pi / 4)
    def export(self, name, end, wet=0.3, tau=0.75, fade_out=4.5):
        L = self.L + wet * reverb(self.L, seed=1, tau=tau) + self.dry
        R = self.R + wet * reverb(self.R, seed=2, tau=tau) + self.dry
        mix = np.stack([L, R], 1); t = np.arange(self.N) / SR
        mix *= (np.minimum(1, t / 1.2) * np.clip((end - t) / fade_out, 0, 1))[:, None]
        mix = mix[: int(end * SR)]; mix = np.tanh(mix / np.max(np.abs(mix)) * 1.25) * 0.82
        with wave.open(name + ".wav", "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((mix * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", name + ".wav", "-af",
                        "highpass=f=32,lowpass=f=11500,loudnorm=I=-17:TP=-1.5", "-ar", "44100",
                        "-b:a", "96k", name + ".mp3"], check=True)
        subprocess.run(["rm", name + ".wav"]); print("OK", name, round(end, 1), "s")

# ============ IMPULSO: 96 bpm, Do mayor, Am-F-C-G, pulso constante que crece ============
def impulso():
    BEAT = 60 / 96; BAR = 4 * BEAT
    CH = {"Am": (45, [57, 60, 64]), "F": (41, [57, 60, 65]), "C": (48, [55, 60, 64]), "G": (43, [55, 59, 62])}
    prog = ["Am", "F", "C", "G"]
    BARS = 28; M = Mix(BARS * BAR + 8)
    mel1 = [(0,0,76,2),(0,2,72,2),(1,0,69,3),(1,3,72,1),(2,0,76,2),(2,2,79,2),(3,0,74,4)]
    mel2 = [(0,0,81,1.5),(0,1.5,84,2.5),(1,0,81,2),(1,2,77,2),(2,0,79,1.5),(2,1.5,84,2.5),(3,0,86,2),(3,2,83,2)]
    for b in range(BARS):
        c = prog[b % 4]; bass, tri = CH[c]; t0 = b * BAR
        sec = 0 if b < 4 else 1 if b < 12 else 2 if b < 24 else 3     # intro / sube / pleno / final
        lvl = (0.55, 0.75, 1.0, 0.7)[sec]
        if sec == 3 and b == BARS - 1:
            for i, m in enumerate([36, 48, 55, 60, 64, 72, 76]): M.put(piano(m, 6, 0.5), t0 + i * 0.05, pan=-0.3 + 0.1 * i)
            M.put(strings(48, BAR * 2, 0.2), t0); M.put(strings(64, BAR * 2, 0.14), t0, 0.3); M.put(strings(67, BAR*2, .12), t0, -.3)
            continue
        # piano: acordes en corcheas (pulso)
        for e in range(8):
            acc = 1.0 if e % 4 == 0 else 0.8 if e % 2 == 0 else 0.62
            for i, m in enumerate(tri):
                M.put(piano(m, BEAT * 0.45, 0.27 * acc * lvl + rng.uniform(-.015, .015)), t0 + e * BEAT / 2 + rng.uniform(-.006, .006), pan=-0.25 + 0.25 * i)
        M.put(piano(bass, BAR * 0.9, 0.5 * lvl), t0, -0.1); M.put(piano(bass - 12, BAR * 0.9, 0.4 * lvl), t0, 0)
        if sec >= 1:      # cuerdas largas + pulso de cuerdas
            for i, m in enumerate(tri): M.put(strings(m + 12, BAR + 1.0, 0.10 * lvl, att=0.9), t0, pan=(-.6, 0, .6)[i])
            M.put(strings(bass + 12, BAR + 0.8, 0.14 * lvl, att=0.6), t0)
        if sec == 2:
            for e in range(8):
                M.put(strings(tri[e % 3] + 24, BEAT * 0.42, 0.11, att=0.02, rel=0.12), t0 + e * BEAT / 2, pan=0.4 - 0.1 * (e % 3))
            for q in (0, 2): M.put(kick(0.55), t0 + q * BEAT, dry=True)
            M.put(kick(0.3), t0 + 3.5 * BEAT, dry=True)
        elif sec == 1 and b >= 8:
            M.put(kick(0.4), t0, dry=True)
    for start, mel, vel, oct_ in ((4, mel1, .5, 0), (8, mel1, .55, 0), (12, mel2, .62, 0), (16, mel2, .66, 12), (20, mel2, .7, 12), (24, mel1, .45, 0)):
        for bar, beat, m, d in mel:
            t0 = (start + bar) * BAR + beat * BEAT + rng.uniform(-.008, .01)
            M.put(piano(m, d * BEAT, vel), t0, 0.15)
            if oct_: M.put(piano(m - 12, d * BEAT, vel * 0.7), t0, -0.15)
    M.export("musica-impulso", BARS * BAR + 5, wet=0.26, tau=0.6)

# ============ HORIZONTE: 72 bpm, La mayor, F#m-D-A-E, de íntimo a grande ============
def horizonte():
    BEAT = 60 / 72; BAR = 4 * BEAT
    CH = {"F#m": (42, [57, 61, 66]), "D": (38, [57, 62, 66]), "A": (45, [57, 61, 64]), "E": (40, [56, 59, 64])}
    prog = ["F#m", "D", "A", "E"]
    BARS = 24; M = Mix(BARS * BAR + 9)
    melA = [(0,0,73,3),(0,3,76,1),(1,0,74,4),(2,0,73,2),(2,2,69,2),(3,0,71,4)]
    melB = [(0,0,78,2),(0,2,81,2),(1,0,78,3),(1,3,74,1),(2,0,76,2),(2,2,81,2),(3,0,83,3),(3,3,80,1)]
    melC = [(0,0,85,2),(0,2,81,2),(1,0,86,2),(1,2,81,2),(2,0,85,1.5),(2,1.5,88,2.5),(3,0,83,2),(3,2,88,2)]
    for b in range(BARS):
        c = prog[b % 4]; bass, tri = CH[c]; t0 = b * BAR
        sec = 0 if b < 8 else 1 if b < 16 else 2
        if b == BARS - 1:
            for i, m in enumerate([33, 45, 52, 57, 61, 64, 69, 73]): M.put(piano(m, 7, 0.5), t0 + i * 0.07, pan=-0.35 + 0.1 * i)
            for i, m in enumerate([45, 57, 64, 69]): M.put(strings(m, BAR * 2.2, 0.16), t0, pan=(-.5, -.2, .2, .5)[i])
            continue
        if sec == 0:      # piano solo, espaciado
            M.put(piano(bass, BAR, 0.4), t0, -0.2)
            for i, m in enumerate([tri[0], tri[1], tri[2], tri[1]]):
                M.put(piano(m, BEAT, 0.26 + rng.uniform(-.02, .02)), t0 + (i + (0.5 if i else 1)) * BEAT * 0.8 + rng.uniform(-.012, .012), pan=-0.1 + 0.12 * i)
            if b >= 4:
                for i, m in enumerate(tri): M.put(strings(m, BAR + 1.6, 0.05, att=2.0), t0, pan=(-.5, 0, .5)[i])
        else:
            lvl = 0.75 if sec == 1 else 1.0
            arp = [bass + 12, tri[0], tri[1], tri[2], tri[1] + 12, tri[2], tri[1], tri[0]]
            for i, m in enumerate(arp):
                M.put(piano(m, BEAT * 0.8, (0.3 + 0.07 * (i == 0)) * lvl + rng.uniform(-.02, .02)), t0 + i * BEAT / 2 + rng.uniform(-.008, .008), pan=-0.35 + 0.09 * i)
            M.put(piano(bass, BAR, 0.5 * lvl), t0, -0.1)
            if sec == 2: M.put(piano(bass - 12, BAR, 0.45), t0)
            for i, m in enumerate(tri): M.put(strings(m, BAR + 1.6, 0.11 * lvl), t0, pan=(-.6, 0, .6)[i])
            M.put(strings(bass + 12, BAR + 1.4, 0.15 * lvl), t0)
            if sec == 2:
                for i, m in enumerate(tri): M.put(strings(m + 12, BAR + 1.4, 0.08), t0, pan=(.5, 0, -.5)[i])
                M.put(kick(0.42), t0, dry=True); M.put(kick(0.28), t0 + 2 * BEAT, dry=True)
    for start, mel, vel, dbl in ((0, melA, .42, 0), (4, melA, .46, 0), (8, melB, .52, 0), (12, melB, .56, 0), (16, melC, .64, 1), (20, melC, .68, 1)):
        for bar, beat, m, d in mel:
            if start + bar >= BARS - 1: continue
            t0 = (start + bar) * BAR + beat * BEAT + rng.uniform(-.01, .014)
            M.put(piano(m, d * BEAT, vel), t0, 0.2)
            if dbl: M.put(piano(m - 12, d * BEAT, vel * 0.7), t0, -0.2)
    M.export("musica-horizonte", BARS * BAR + 6, wet=0.36, tau=0.9, fade_out=5)

impulso(); horizonte()
