"""Ford Ka SEL 2018 - Alejandro voice-over over a cinematic showcase (Devil Eyes). python3 vo2.py voice|pieces|render|cover|final out.mp4"""
import os, sys, subprocess, json
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KA = os.path.dirname(HERE)
sys.path.insert(0, KA); sys.path.insert(0, HERE)
src = open(f'{KA}/v1.py').read(); exec(compile(src[:src.index("if __name__")].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = '{KA}'"), 'v1', 'exec'))
from title_style import title_layer
RAWD = f'{KA}/raw'
SH = 1.06       # "aire acondicionado" removed from the voice
GRADE2 = 'eq=contrast=1.08:saturation=1.06:gamma=1.05,colorbalance=rs=-0.01:bs=0.02:rh=0.02:bh=-0.02,vignette=PI/7'
# (end in original voice time, clip, src start, speed, label lines)
SH_ = [
 (3.3, '0034', 0.0, 0.60, None), (6.3, '0058', 0.0, 0.80, None), (9.3, '0041', 0.6, 0.60, None), (12.2, '0043', 0.3, 0.80, None),
 (13.3, '0050', 0.2, 0.60, None), (14.9, '0051', 0.0, 0.60, None), (18.9, '0053', 0.0, 0.65, ['1.5 SEL', '2018 · NAFTA · 90.000 KM']),
 (21.0, '0039', 0.2, 0.80, ['4 GOMAS', 'NUEVAS']), (22.5, '0042', 0.1, 0.70, ['FAROS', 'ANTINIEBLA']), (24.2, '0038', 1.5, 0.80, ['LLANTAS', 'DE ALEACIÓN']),
 (26.0, '0049', 0.1, 0.80, None), (27.3, '0045', 0.3, 0.70, None), (28.8, '0046', 0.2, 0.80, ['COMANDOS', 'AL VOLANTE']), (30.30, '0044', 0.5, 0.70, ['ESPEJOS', 'ELÉCTRICOS']),
 (32.8, '0048', 0.3, 0.70, ['DIRECCIÓN', 'ASISTIDA']), (36.0, '0048', 4.0, 0.60, None), (38.6, '0047', 0.3, 0.70, ['COMPUTADORA', 'DE A BORDO']),
 (40.5, '0049', 3.0, 0.80, None), (43.0, '0040', 0.3, 0.80, None), (45.3, '0044', 1.8, 0.80, None), (48.5, '0043', 2.5, 0.80, None), (99.0, '0057', 3.5, 0.80, ['RECIBIMOS TU USADO', 'FINANCIAMOS HASTA 50%']),
]
VOICE_T = 52.5667
CUTS = [(30.30, 31.36), (37.55, 40.65)]; SH = sum(b - a for a, b in CUTS)
def shift(t):
    o = 0.0
    for a, b in CUTS:
        if t >= b: o += b - a
        elif t > a: return a - o
    return t - o
def tl():
    out, prev = [], 0.0
    for end, c, s0, sp, lab in SH_:
        e = shift(min(end, VOICE_T)) if end < 90 else VOICE_T - SH
        if e - prev < 0.3: continue
        out.append((prev, e, c, s0, sp, lab)); prev = e
    return out, prev
TOTAL_VOICE = VOICE_T - SH
TAIL = 1.8                                           # picture runs a little past the last word
def voice():
    x, sr = sf.read('/tmp/voice_all.wav') if os.path.exists('/tmp/voice_all.wav') else sf.read(f'{KA}/voice_all.wav')
    n = int(0.02 * sr); r = np.linspace(0, 1, n)[:, None]; parts = []; p = 0.0
    for a0, b0 in CUTS + [(len(x) / sr, len(x) / sr)]:
        seg = x[int(p * sr):int(a0 * sr)].copy(); seg[:n] *= r; seg[-n:] *= (1 - r); parts.append(seg); p = b0
    y = np.concatenate(parts); sf.write('voice.wav', y, sr, subtype='PCM_24'); print('voice', len(y) / sr)
def words():
    ws = []
    for s, e, t in caption_words():
        if t.lower().strip('.,¿?') in ('bueno', 'aire', 'acondicionado'): continue
        if any(a - 0.05 <= s < b for a, b in CUTS): continue
        ws.append([shift(s), shift(e), t])
    return ws
def pieces():
    os.makedirs('p', exist_ok=True); st, total = tl(); only = os.environ.get('REDO')
    for i, (t0, t1, c, s0, sp, _) in enumerate(st):
        if only and str(i) not in only.split(','): continue
        d = t1 - t0 + (TAIL if i == len(st) - 1 else 0)
        vf = f"trim={s0}:{s0 + d * sp + 0.1},setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:flags=lanczos,{GRADE2},format=yuv420p"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAWD}/c{c}.mov', '-an', '-vf', vf, '-frames:v', str(round(d * FPS)),
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', f'p/{i:02d}.mp4'], check=True)
    open('p/list.txt', 'w').write(''.join(f"file '{os.path.abspath(f'p/{i:02d}.mp4')}'\n" for i in range(len(st))))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/list.txt', '-c', 'copy', 'cut.mp4'], check=True)
BF = lambda w, z: ImageFont.truetype('/home/user/Axel-Castro-/golden-motors/fonts/BarlowCondensed-' + w + '.ttf', z)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def spaced(d, y, text, font, fill, tr, alpha=255, stroke=0):
    ws_ = [d.textlength(ch, font=font) for ch in text]; tot = sum(ws_) + tr * (len(text) - 1); x = W / 2 - tot / 2
    for ch, w in zip(text, ws_):
        d.text((x, y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8))); x += w + tr
def fit(d, text, size, maxw, tr):
    f = BF('ExtraBold', size)
    while sum(d.textlength(ch, font=f) for ch in text) + tr * (len(text) - 1) > maxw: size -= 4; f = BF('ExtraBold', size)
    return f
LAB_Y = 330
def label_layer(t, st):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (t0, t1, c, s0, sp, lab) in enumerate(st):
        if not lab: continue
        a0 = t0 + 0.12; a1 = t1 + (TAIL if i == len(st) - 1 else 0) - 0.05
        if i == len(st) - 1: a0 = t0 + 0.8; a1 = t1 + TAIL - 0.5
        if not (a0 <= t < a1): continue
        p = ease((t - a0) / 0.3); q = 1 - ease((t - (a1 - 0.25)) / 0.22); a = int(255 * p * q)
        if a <= 0: continue
        y = LAB_Y + int((1 - p) * 24); f = fit(d, lab[0], 130, 940, 2)
        spaced(d, y, lab[0], f, WHITE, 2, a, 3)
        f2 = fit(d, lab[1], 56, 940, 6); spaced(d, y + int(f.size * 1.08), lab[1], f2, GOLD, 6, a, 2)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3].astype(np.float32) * 0.45
    return lay, sa
def render():
    st, total = tl(); total += TAIL; n = int(round(total * FPS)); ws = words(); groups = chunk(ws)
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    starts = [s[0] for s in st]
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = f / FPS
        if only and f not in only: enc.stdin.write(raw); continue
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        i = max(k for k in range(len(st)) if starts[k] <= t + 1e-6)
        if i % 2 == 1 and t - starts[i] < 0.2:
            k = 1 - (t - starts[i]) / 0.2; img = img * (1 - 0.28 * k) + 255 * 0.28 * k
        if t < 0.4: img *= t / 0.4
        lay, sa = label_layer(t, st); la = np.array(lay).astype(np.float32); a = la[..., 3:4] / 255
        img = img * (1 - sa[..., None] / 255); img = img * (1 - a) + la[..., :3] * a
        pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA'); draw_caption(pil, groups, t)
        pil = pil.convert('RGB'); out = np.array(pil)
        if only: pil.save(f'c2_{f:04d}.jpg', quality=88)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait(); print('total', round(total, 2))
def mix(total):
    v, sr = sf.read('voice.wav'); m, msr = sf.read(MUS); assert msr == sr
    n = int(total * sr); vv = np.zeros((n, 2)); vv[:min(n, len(v))] = v[:n]
    s0 = int(MUS0 * sr); mm = m[s0:s0 + n]
    if len(mm) < n: mm = np.pad(mm, ((0, n - len(mm)), (0, 0)))
    env = uniform_filter1d(np.abs(vv).mean(1), int(0.25 * sr)); vad = np.clip(env / (np.percentile(env, 90) * 0.35 + 1e-9), 0, 1)
    vad = uniform_filter1d(vad, int(0.3 * sr))
    vr = np.sqrt((vv[np.abs(vv).mean(1) > 0.01] ** 2).mean()); mr = np.sqrt((mm ** 2).mean())
    g = MUSG * vr / mr; duck = 10 ** (-3 * vad / 20); t = np.arange(n) / sr
    fade = np.clip(t / 1.2, 0, 1) * np.clip((total - t) / 2.5, 0, 1); lift = 1.0
    y = vv + mm * (g * duck * fade * lift)[:, None]
    y *= min(1, 0.95 / np.abs(y).max()); sf.write('mix.wav', y, sr, subtype='PCM_16'); print('mix peak ok', g)
MUS = '/root/reel-work/golden/c8/mus/devil.wav'; MUS0 = float(os.environ.get('MUS0', 0)); MUSG = float(os.environ.get('MUSG', 0.285))
COVER_SRC = ('0034', 0.1); COVER_Y = 215
def cover():
    t = 42.35
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'cut.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); tl_, bot = title_layer(W, H, 'BUSCANDO UN', 'PRIMER AUTO', y=COVER_Y, max_w=900)
    img.alpha_composite(tl_); d = ImageDraw.Draw(img); f2 = BF('SemiBold', 58); sub = '1.5 SEL · 2018 · 90.000 km'; tw = d.textlength(sub, font=f2); y0 = bot + 26
    d.rounded_rectangle((W / 2 - tw / 2 - 34, y0, W / 2 + tw / 2 + 34, y0 + 78), 22, fill=(12, 12, 12, 215), outline=GOLD + (255,), width=3)
    d.text((W / 2 - tw / 2, y0 + 4), sub, font=f2, fill=WHITE + (255,)); img.convert('RGB').save('cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '0.5', '-r', str(FPS),
                    '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'], check=True)
def final(out, music=True):
    st, total = tl(); total += TAIL
    if music: mix(total)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'body.mp4', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'body_a.mp4'], check=True)
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[2:v]setsar=1,fps=30[o];[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          '[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0:enable=\'lt(t,1.3)\'[oa];[c][ca][b][ba][o][oa]concat=n=3:v=1:a=1[v][a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', 'body_a.mp4', '-i', OUTRO, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
if __name__ == '__main__':
    os.chdir(HERE); a = sys.argv[1]
    if a == 'cover': cover()
    elif a == 'final': final(sys.argv[2])
    elif a == 'tl': print(tl(), words()[:5])
    else: {'voice': voice, 'pieces': pieces, 'render': render}[a]()
