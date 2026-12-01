"""Ford Ka SEL showcase - showcase, no talking, cut to the beat. python3 v2.py pieces|render|final"""
import os, subprocess, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from title_style import title_layer

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw'); AUD = os.path.join(HERE, 'aud')
OUTRO = '/mnt/project-files/golden-motors/outro-logo/golden-motors-outro-girando-con-sonido.mp4'
W, H, FPS = 1080, 1920, 30
OLD = [0, 4.46, 5.22, 7.48, 9.72, 11.72, 12.98, 13.48, 13.98, 14.48, 14.98, 15.48, 15.98, 16.48, 16.98, 17.48, 17.98, 18.48, 19.9]
S0 = 8.6   # Nahuel: the grave music enters only when the exhaust revving ends
CUTS = [0, 4.4, S0] + [round(x + S0, 2) for x in OLD[1:]]
GOLD = (242, 184, 36); WHITE = (255, 255, 255)
GRADE = 'eq=contrast=1.07:saturation=1.10:gamma=1.06:brightness=0.0,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03,vignette=PI/8'
# clip, src start, speed, label
SHOTS = [
    ('c', 0.0, 1.0, None),
    ('c', 4.4, 1.0, None),
    ('c', 9.0, 0.9, None),
    ('j', 0.5, 0.9, None),
    ('c', 7.5, 0.9, (['KIT JOHN', 'COOPER WORKS'], None)),
    ('i', 19.5, 0.85, (['2.0 TURBO', '192 CV'], None)),
    ('f', 20.3, 0.9, None),
    ('c', 33.0, 0.85, (['95.000 KM'], None)),
    ('c', 1.5, 1.0, None), ('i', 12.0, 1.0, None), ('f', 13.0, 1.0, None), ('c', 28.5, 1.0, None),
    ('i', 24.0, 1.0, None), ('f', 10.5, 1.0, None), ('c', 36.0, 1.0, None), ('i', 27.0, 1.0, None),
    ('c', 13.5, 1.0, None), ('f', 22.5, 1.0, None), ('i', 16.5, 1.0, None),
    ('c', 34.5, 1.0, None),
]
FX = ['flash', 'punch', 'whip', 'rgb', 'shake', 'dip']
def dur(i): return CUTS[i + 1] - CUTS[i]

def starts():
    return CUTS[:-1], CUTS[-1]

def pieces():
    os.makedirs('p3', exist_ok=True)
    for i, (c, s, sp, _) in enumerate(SHOTS):
        d = dur(i)
        vf = f"trim={s}:{s + d * sp + 0.3},setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:flags=lanczos,{GRADE},format=yuv420p"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/c{c}.mov', '-an', '-vf', vf, '-frames:v', str(round(d * FPS)),
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', f'p3/{i:02d}.mp4'], check=True)
    open('p3/list.txt', 'w').write(''.join(f"file '{os.path.abspath(f'p3/{i:02d}.mp4')}'\n" for i in range(len(SHOTS))))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p3/list.txt', '-c', 'copy', 'cut3.mp4'], check=True)

BF = lambda w, z: ImageFont.truetype('/home/user/Axel-Castro-/golden-motors/fonts/BarlowCondensed-' + w + '.ttf', z)
F_T1 = BF('ExtraBold', 250)
F_T2 = BF('Bold', 70)
F_L1 = BF('ExtraBold', 190)
F_L2 = BF('SemiBold', 44)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def spaced(d, xy_center_y, text, font, fill, tracking, alpha=255, stroke=0):
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1); x = W / 2 - total / 2
    for ch, w in zip(text, widths):
        d.text((x, xy_center_y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8)))
        x += w + tracking
    return total

def text_layer(t, st, total):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # opening title
    if False:   # Nahuel 2026-12-01: no opening title, the cover already shows it
        p = ease((t - 0.25) / 0.7); q = 1 - ease((t - (st[1] - 0.25)) / 0.35)
        if p * q > 0.01:
            tl, bot = title_layer(W, H, 'RENAULT', 'SANDERO', y=300 + int((1 - p) * 20), alpha=p * q)
            lay.alpha_composite(tl)
            spaced(d, bot + 28, 'VERSIÓN TOPE DE GAMA · 2023', F_T2, GOLD, 9, int(255 * p * q), 2)
    # spec labels
    for i, s in enumerate(SHOTS):
        if not s[3]: continue
        t0, t1 = st[i], st[i] + dur(i)
        if not (t0 <= t < t1): continue
        p = ease((t - t0 - 0.05) / 0.3); q = 1 - ease((t - (t1 - 0.18)) / 0.15)
        a = int(255 * p * q)
        if a <= 0: continue
        title, sub = s[3]
        y = 400 + int((1 - p) * 30)
        lines = title if sub is None else [title.upper()]
        for k, ln in enumerate(lines):
            sz = 190 if sub is not None else 165
            f = BF('ExtraBold', sz)
            while sum(d.textlength(ch, font=f) for ch in ln) + 2 * (len(ln) - 1) > 940: sz -= 4; f = BF('ExtraBold', sz)
            spaced(d, y, ln, f, WHITE if k == 0 else GOLD, 2, a, 3); y += int(sz * 1.12)
        if sub is not None: spaced(d, y + 6, sub.upper(), F_L2, GOLD, 14, a, 2)
    # end card
    i = len(SHOTS) - 1
    if t >= st[i]:
        p = ease((t - st[i] - 0.2) / 0.6); a = int(255 * p)
        spaced(d, 600, 'GOLDEN MOTORS', BF('ExtraBold', 150), WHITE, 6, a, 4)
        spaced(d, 780, 'OCTAVIO PINTO 3181 · CÓRDOBA', F_L2, GOLD, 8, a, 2)
        spaced(d, 840, 'CONSULTANOS POR MENSAJE', F_L2, WHITE, 8, int(a * 0.9), 2)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3].astype(np.float32) * 0.5
    return lay, sa

def render():
    st, total = starts(); n = int(round(total * FPS))
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cut3.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body3.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = f / FPS
        if only and f not in only: enc.stdin.write(raw); continue
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        i = max(k for k in range(len(SHOTS)) if st[k] <= t + 1e-6)
        p = (t - st[i]) / dur(i); lt = t - st[i]
        z = 1.0 + 0.05 * p
        fx = FX[(i - 1) % len(FX)] if i >= 1 else None
        D = 0.26; k = max(0.0, 1 - lt / D) if fx else 0.0
        if k > 0 and fx == 'punch': z += 0.12 * k
        if z > 1.0:
            cw, ch = int(W / z), int(H / z); x0, y0 = (W - cw) // 2, (H - ch) // 2
            img = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
        if k > 0:
            if fx == 'flash': img = img * (1 - 0.6 * k) + 255 * 0.6 * k
            elif fx == 'dip': img = img * (1 - 0.85 * k)
            elif fx == 'whip':
                sh = int(220 * k * k); ks = max(3, int(120 * k) | 1)
                img = cv2.blur(np.roll(img, sh, axis=1), (ks, 1))
            elif fx == 'rgb':
                o = int(26 * k); img = img.copy()
                img[..., 0] = np.roll(img[..., 0], o, axis=1); img[..., 2] = np.roll(img[..., 2], -o, axis=1)
            elif fx == 'shake':
                dx = int(30 * k * math.sin(lt * 90)); dy = int(24 * k * math.cos(lt * 110))
                img = np.roll(np.roll(img, dx, axis=1), dy, axis=0)
        if t < 0.35: img *= t / 0.35
        lay, sa = text_layer(t, st, total)
        la = np.array(lay).astype(np.float32); a = la[..., 3:4] / 255
        img = img * (1 - sa[..., None] / 255) ; img = img * (1 - a) + la[..., :3] * a
        out = np.clip(img, 0, 255).astype(np.uint8)
        if only: Image.fromarray(out).save(f'c2_{f:04d}.jpg', quality=88)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
    print('total', round(total, 2))

COVER_SRC = ('i', 28.5)
def cover():
    c, ts = COVER_SRC
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(ts), '-i', f'{RAW}/c{c}.mov', '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    a = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
    img = Image.fromarray(a).convert('RGBA')
    tl, bot = title_layer(W, H, 'MINI', 'COOPER S', y=480, size=190)
    img.alpha_composite(tl); d = ImageDraw.Draw(img)
    f2 = BF('SemiBold', 54); sub = 'JOHN COOPER WORKS · 2016 · 95.000 km'; tw = d.textlength(sub, font=f2); y0 = bot + 26
    d.rounded_rectangle((W / 2 - tw / 2 - 34, y0, W / 2 + tw / 2 + 34, y0 + 78), 22, fill=(12, 12, 12, 215), outline=GOLD + (255,), width=3)
    d.text((W / 2 - tw / 2, y0 + 4), sub, font=f2, fill=WHITE + (255,))
    img.convert('RGB').save('cover3.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover3.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover3.mp4'], check=True)

def withcover(body, out):
    fc = '[0:v]setsar=1[c];[1:v]setsar=1[b];[0:a]aresample=48000[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];[c][ca][b][ba]concat=n=2:v=1:a=1[v][a]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover3.mp4', '-i', body, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)

def mixaudio():
    import soundfile as sf
    g, sr = sf.read('../mus/grave.wav'); g = g if g.ndim > 1 else np.stack([g, g], 1)
    n = int(round((S0 + len(g) / sr) * sr)); out = np.zeros((n, 2)); rise = np.clip(np.arange(len(g)) / (4.4 * sr), 0, 1) ** 2.2; out[int(S0 * sr):int(S0 * sr) + len(g)] = g * 0.9 * rise[:, None]
    def lay(clip, a, b, at, gain, fi=0.05, fo=0.4):
        y, r = sf.read(f'../aud/clean_{clip}.wav'); y = y if y.ndim > 1 else np.stack([y, y], 1)
        seg = y[int(a * r):int(b * r)].copy(); m = len(seg)
        env = np.ones(m); fi_n = int(fi * r); fo_n = int(fo * r)
        env[:fi_n] = np.linspace(0, 1, fi_n); env[-fo_n:] = np.linspace(1, 0, fo_n)
        i0 = int(at * sr); seg = seg[:n - i0] * env[:n - i0, None] * gain
        out[i0:i0 + len(seg)] += seg
    lay('c', 0.0, 8.5, 0.0, 0.8, 0.05, 0.25); lay('c', 10.0, 12.2, 9.72 + S0, 0.5, 0.2, 0.3)
    out = out / max(1.0, np.abs(out).max() / 0.95)
    f = int(sr * 1.2); out[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write('mix3.wav', out, sr)

def final(out):
    mixaudio()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'body3.mp4', '-i', 'mix3.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)

if __name__ == '__main__':
    os.chdir(HERE)
    a = sys.argv[1]
    if a == 'cover': cover()
    elif a == 'withcover': withcover(sys.argv[2], sys.argv[3])
    else: {'pieces': pieces, 'render': render}.get(a, lambda: final(sys.argv[2]))()
