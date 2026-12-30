"""VW Amarok Trendline (white) showcase on the song Nahuel sent 2026-12-11 (mus/reel2.wav, 123 BPM, beat 0.4848 s). python3 show.py cover|pieces|render|final out"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from title_style import title_layer
RAW = f'{HERE}/raw'; W, H, FPS = 1080, 1920, 30
GOLD = (242, 184, 36); WHITE = (255, 255, 255)
GRADE = 'eq=contrast=1.09:saturation=1.05:gamma=1.03,colorbalance=rs=-0.02:bs=0.03:rh=0.02:bh=-0.02,vignette=PI/7'
MUS = f'{HERE}/mus/reel2.wav'; MUS0 = 0.045; BEAT = 0.4848
# clip, src start, src length, out seconds, label, fx at the cut
B = lambda n: n * BEAT
SHOTS = [
    ('02', 0.3, 3.2, B(10), None, None),                                 # front, headlights on (opener title)
    ('14', 11.0, 3.3, B(7), None, 'flash'),                             # sweep along the side to the front
    ('15', 1.2, 1.6, B(3), None, 'flash'),                              # headlight to side
    ('03', 1.0, 3.0, B(6), (['TRENDLINE', '140 CV'], None), 'punch'),   # door slide
    ('04', 0.0, 1.6, B(4), None, 'rgb'),                                # wheel
    ('06', 0.0, 2.0, B(4), None, 'flash'),                              # steering wheel pull back
    ('05', 4.0, 2.6, B(5), None, 'punch'),                              # dash
    ('08', 1.4, 2.4, B(5), (['CAJA MANUAL', 'DE SEXTA'], None), 'rgb'), # console from the gear stick up
    ('10', 2.6, 2.0, B(5), (['ECO CUERO'], None), 'flash'),            # rear seats close, then through the open door
    ('13', 3.4, 3.0, B(5), None, 'punch'),                              # side walk to front
    ('11', 0.6, 1.8, B(4), None, 'rgb'),                                # AMAROK badge
    ('12', 0.0, 1.8, B(4), None, 'flash'),                              # VW rear
    ('04', 4.6, 2.7, B(11), None, 'flash'),                              # 3/4 rear pull away + end card
]
def starts():
    t, out = 0.0, []
    for s in SHOTS: out.append(t); t += s[3]
    return out, t
def pieces():
    os.makedirs('ps', exist_ok=True); only = os.environ.get('REDO')
    for i, (c, s0, sl, d, _, _) in enumerate(SHOTS):
        if only and str(i) not in only.split(','): continue
        sp = sl / d
        xb = ",eq=gamma=1.28:brightness=0.02:saturation=1.05" if c in ("05", "06", "07", "08") else (",eq=gamma=1.2:brightness=0.015" if c == "10" else "")
        vf = f"trim={s0}:{s0 + sl + 0.1},setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:flags=lanczos,{GRADE}{xb},format=yuv420p"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/a{c}.mp4', '-an', '-vf', vf, '-frames:v', str(round(d * FPS)),
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', f'ps/{i:02d}.mp4'], check=True)
    open('ps/list.txt', 'w').write(''.join(f"file '{os.path.abspath(f'ps/{i:02d}.mp4')}'\n" for i in range(len(SHOTS))))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'ps/list.txt', '-c', 'copy', 'scut.mp4'], check=True)

BF = lambda w, z: ImageFont.truetype(f'{HERE}/fonts/BarlowCondensed-{w}.ttf', z)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def spaced(d, y, text, font, fill, tr, alpha=255, stroke=0):
    ws = [d.textlength(ch, font=font) for ch in text]; tot = sum(ws) + tr * (len(text) - 1); x = W / 2 - tot / 2
    for ch, w in zip(text, ws):
        d.text((x, y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8))); x += w + tr
def fit(d, text, size, maxw, tr):
    f = BF('ExtraBold', size)
    while sum(d.textlength(ch, font=f) for ch in text) + tr * (len(text) - 1) > maxw: size -= 4; f = BF('ExtraBold', size)
    return f
def text_layer(t, st, total):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if 1.0 <= t < st[1] - 0.1:                                       # opener title
        p = ease((t - 1.0) / 0.8); q = 1 - ease((t - (st[1] - 0.45)) / 0.35); a = p * q
        tl, _ = title_layer(W, H, 'VOLKSWAGEN', 'AMAROK', y=330 + int((1 - p) * 30), alpha=a, max_w=820, size=200, brand_size=62)
        lay.alpha_composite(tl); spaced(d, 640 + int((1 - p) * 30), 'TRENDLINE', BF('SemiBold', 54), WHITE, 16, int(255 * a), 2)
        tl = Image.new('RGBA', (W, H))
        lay.alpha_composite(tl)
    for i, s in enumerate(SHOTS):
        if not s[4]: continue
        t0, t1 = st[i] + 0.15, st[i] + s[3]
        if not (t0 <= t < t1): continue
        p = ease((t - t0) / 0.35); q = 1 - ease((t - (t1 - 0.3)) / 0.25); a = int(255 * p * q)
        if a <= 0: continue
        y = 330 + int((1 - p) * 26)
        for k, ln in enumerate(s[4][0]):
            f = fit(d, ln, 140 if k == 0 else 90, 940, 2)
            spaced(d, y, ln, f, WHITE if k == 0 else GOLD, 3, a, 3); y += int(f.size * 1.08)
    i = len(SHOTS) - 1
    if t >= st[i] + 0.8:
        p = ease((t - st[i] - 0.8) / 0.7); a = int(255 * p)
        spaced(d, 300, 'GOLDEN MOTORS', BF('ExtraBold', 150), WHITE, 6, a, 4)
        spaced(d, 480, 'OCTAVIO PINTO 3181 · CÓRDOBA', BF('SemiBold', 44), GOLD, 8, a, 2)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3].astype(np.float32) * 0.5
    return lay, sa
def fx(img, kind, k):
    if kind == 'flash': return img * (1 - 0.6 * k) + 255 * 0.6 * k
    if kind == 'punch':
        z = 1 + 0.10 * k; h, w = img.shape[:2]; ch, cw = int(h / z), int(w / z); y0, x0 = (h - ch) // 2, (w - cw) // 2
        return cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)
    if kind == 'rgb':
        s = int(22 * k); out = img.copy(); out[:, s:, 0] = img[:, :w_(img) - s, 0] if s else img[:, :, 0]; out[:, :w_(img) - s, 2] = img[:, s:, 2] if s else img[:, :, 2]
        return out * (1 - 0.15 * k) + 255 * 0.15 * k
    return img
def w_(img): return img.shape[1]
def render():
    st, total = starts(); n = int(round(total * FPS))
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'scut.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'sbody.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = f / FPS
        if only and f not in only: enc.stdin.write(raw); continue
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        i = max(k for k in range(len(SHOTS)) if st[k] <= t + 1e-6)
        if SHOTS[i][5] and t - st[i] < 0.25: img = fx(img, SHOTS[i][5], 1 - (t - st[i]) / 0.25)
        if t < 0.5: img *= t / 0.5
        lay, sa = text_layer(t, st, total); la = np.array(lay).astype(np.float32); a = la[..., 3:4] / 255
        img = img * (1 - sa[..., None] / 255); img = img * (1 - a) + la[..., :3] * a
        out = np.clip(img, 0, 255).astype(np.uint8)
        if only: Image.fromarray(out).save(f'sc_{f:04d}.jpg', quality=85)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait(); print('total', round(total, 2))
def final(out):
    st, total = starts()
    fc = (f"[1:a]atrim={MUS0}:{MUS0 + total},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.6,afade=t=out:st={total - 2.5:.2f}:d=2.5,"
          f"volume=-1dB,alimiter=limit=0.95,aformat=channel_layouts=stereo[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'sbody.mp4', '-i', MUS, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'sbody_a.mp4'], check=True)
    fc2 = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
           '[c][ca][b][ba]concat=n=2:v=1:a=1[v][a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'scover.mp4', '-i', 'sbody_a.mp4', '-filter_complex', fc2, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
def cover(t=float(os.environ.get('CT', '15.1')), clip=os.environ.get('CC', '14')):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', f'{RAW}/a{clip}.mp4', '-frames:v', '1', '-vf', f'{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    im = Image.frombytes('RGB', (2160, 3840), raw)
    z = float(os.environ.get('CZ', '1.16')); cw, ch = int(2160 / z), int(3840 / z); x0 = int(os.environ.get('CX', str((2160 - cw) // 2 + 120))); y0 = int(os.environ.get('CY0', str((3840 - ch) // 2)))
    img = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS).convert('RGBA'); d = ImageDraw.Draw(img)
    tl, bot = title_layer(W, H, 'VOLKSWAGEN', 'AMAROK', y=int(os.environ.get('TY', '340')), max_w=820, size=200, brand_size=62); img.alpha_composite(tl)
    sh = Image.new('RGBA', (W, H)); spaced(ImageDraw.Draw(sh), bot + 24, 'TRENDLINE', BF('SemiBold', 54), (0, 0, 0), 16, 160, 3); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    spaced(d, bot + 24, 'TRENDLINE', BF('SemiBold', 54), WHITE, 16, 255, 0)
    img.convert('RGB').save('portada-showcase.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'portada-showcase.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '0.5', '-r', str(FPS),
                    '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'scover.mp4'], check=True)
if __name__ == '__main__':
    os.chdir(HERE); a = sys.argv[1]
    if a == 'final': final(sys.argv[2])
    else: {'pieces': pieces, 'render': render, 'cover': cover}[a]()
