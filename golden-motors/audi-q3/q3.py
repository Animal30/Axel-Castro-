"""Mini Cooper S JCW cinematic showcase. 60 fps source in slow motion, cuts land on the accents of the music.
python3 v2.py pieces|render|cover|final v2_body.mp4|withcover v2_body.mp4 out.mp4"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
_D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _D if os.path.exists(os.path.join(_D, 'title_style.py')) else os.path.join(_D, '..'))
from title_style import title_layer

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw')
W, H, FPS = 1080, 1920, 30
GOLD = (242, 184, 36); WHITE = (255, 255, 255)
GRADE = 'eq=contrast=1.08:saturation=1.06:gamma=1.05,colorbalance=rs=-0.02:bs=0.03:rh=0.02:bh=-0.02,vignette=PI/7'
# music = Devil Eyes from 20.0 s; body time = music - 20. Drop at body 14.9, beats every ~0.79 s
# clip, source start, source length, output seconds, label (lines, sub)
SHOTS = [
    ('f', 0.0, 3.62, 6.10, None),                                  # 2.0T badge pulls back to the tail light
    ('b', 0.0, 3.32, 5.60, (['2.0 TFSI', '170 CV'], None)),        # steering wheel pull back
    ('a', 0.0, 1.85, 3.20, None),                                  # door switches
    ('d', 0.0, 3.68, 3.20, (['CAJA', 'AUTOMÁTICA'], None)),        # dash, screen, shifter
    ('g', 0.0, 4.28, 4.00, (['QUATTRO', 'TRACCIÓN INTEGRAL'], None)),
    ('e', 0.0, 4.35, 4.00, None),                                  # rear seats
    ('i', 2.9, 3.22, 4.0, None),                                   # exterior orbit from the door on (skips the reflection streaks), finale with the end card
]
FLASH_AT = {3, 4, 5, 6}
def starts():
    t, out = 0.0, []
    for s in SHOTS:
        out.append(t); t += s[3]
    return out, t

def pieces():
    os.makedirs('p', exist_ok=True)
    only = os.environ.get('REDO')
    for i, (c, s0, sl, d, _) in enumerate(SHOTS):
        if only and str(i) not in only.split(','): continue
        sp = sl / d
        slow = f',minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1' if sp < 0.8 else f',fps={FPS}'
        crop = 'crop=iw:ih/1.17:0:0,' if c == 'b' else ''   # hides the legs that enter the bottom of the wheel pull-back
        vf = f"trim={s0}:{s0 + sl + 0.05},setpts=(PTS-STARTPTS)/{sp},{crop}scale={W}:{H}:flags=lanczos{slow},{GRADE},format=yuv420p"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/{c}.mp4', '-an', '-vf', vf, '-frames:v', str(round(d * FPS)),
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', f'p/{i:02d}.mp4'], check=True)
    open('p/list.txt', 'w').write(''.join(f"file '{os.path.abspath(f'p/{i:02d}.mp4')}'\n" for i in range(len(SHOTS))))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/list.txt', '-c', 'copy', 'cut.mp4'], check=True)

BF = lambda w, z: ImageFont.truetype('/home/user/Axel-Castro-/golden-motors/fonts/BarlowCondensed-' + w + '.ttf', z)
F_T2 = BF('Bold', 66); F_L2 = BF('SemiBold', 44)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def spaced(d, y, text, font, fill, tracking, alpha=255, stroke=0):
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1); x = W / 2 - total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8)))
        x += w + tracking
    return total

def fit(d, text, size, maxw, tracking):
    f = BF('ExtraBold', size)
    while sum(d.textlength(ch, font=f) for ch in text) + tracking * (len(text) - 1) > maxw: size -= 4; f = BF('ExtraBold', size)
    return f

def text_layer(t, st, total):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, s in enumerate(SHOTS):
        if not s[4]: continue
        t0, t1 = st[i] + (1.8 if i == 1 else 0.0), st[i] + s[3]
        if not (t0 <= t < t1): continue
        p = ease((t - t0 - 0.08) / 0.35); q = 1 - ease((t - (t1 - 0.3)) / 0.25); a = int(255 * p * q)
        if a <= 0: continue
        y = 1260 + int((1 - p) * 26)
        for k, ln in enumerate(s[4][0]):
            f = fit(d, ln, 150, 940, 2)
            spaced(d, y, ln, f, WHITE if k == 0 else GOLD, 2, a, 3); y += int(f.size * 1.1)
    i = len(SHOTS) - 1
    if t >= st[i] + 0.6:
        p = ease((t - st[i] - 0.6) / 0.7); a = int(255 * p)
        spaced(d, 270, 'GOLDEN MOTORS', BF('ExtraBold', 150), WHITE, 6, a, 4)
        spaced(d, 450, 'OCTAVIO PINTO 3181 · CÓRDOBA', F_L2, GOLD, 8, a, 2)
        spaced(d, 510, 'CONSULTANOS POR MENSAJE', F_L2, WHITE, 8, int(a * 0.9), 2)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3].astype(np.float32) * 0.5
    return lay, sa

def render():
    st, total = starts(); n = int(round(total * FPS))
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = f / FPS
        if only and f not in only: enc.stdin.write(raw); continue
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        i = max(k for k in range(len(SHOTS)) if st[k] <= t + 1e-6)
        if i in FLASH_AT and t - st[i] < 0.25:
            k = 1 - (t - st[i]) / 0.25; amt = 0.65 if i == 3 else 0.3; img = img * (1 - amt * k) + 255 * amt * k
        if t < 0.4: img *= t / 0.4
        lay, sa = text_layer(t, st, total)
        la = np.array(lay).astype(np.float32); a = la[..., 3:4] / 255
        img = img * (1 - sa[..., None] / 255); img = img * (1 - a) + la[..., :3] * a
        out = np.clip(img, 0, 255).astype(np.uint8)
        if only: Image.fromarray(out).save(f'c2_{f:04d}.jpg', quality=88)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
    print('total', round(total, 2))

COVER_Y = 420
COVER_SRC = ('i', 6.0)
def cover():
    c, t = COVER_SRC
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', f'{RAW}/{c}.mp4', '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    tl, bot = title_layer(W, H, 'AUDI', 'Q3', y=COVER_Y)
    img.alpha_composite(tl); d = ImageDraw.Draw(img)
    f2 = BF('SemiBold', 58); sub = '2.0 TFSI · QUATTRO · 2013'; tw = d.textlength(sub, font=f2)
    y0 = bot + 26
    d.rounded_rectangle((W / 2 - tw / 2 - 34, y0, W / 2 + tw / 2 + 34, y0 + 78), 22, fill=(12, 12, 12, 215), outline=GOLD + (255,), width=3)
    d.text((W / 2 - tw / 2, y0 + 4), sub, font=f2, fill=WHITE + (255,))
    img.convert('RGB').save('cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'], check=True)

def withcover(body, out):
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          '[c][ca][b][ba]concat=n=2:v=1:a=1[v][a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', body, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)

def final(out):
    st, total = starts()
    fc = (f"[1:a]atrim=20:{20 + total},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.5,afade=t=out:st={total - 2.5:.2f}:d=2.5,"
          f"volume=-1dB,alimiter=limit=0.95,aformat=channel_layouts=stereo[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'body.mp4', '-i', 'mus/devil.wav', '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)

if __name__ == '__main__':
    os.chdir(HERE); a = sys.argv[1]
    if a == 'cover': cover()
    elif a == 'withcover': withcover(sys.argv[2], sys.argv[3])
    elif a == 'final': final(sys.argv[2])
    else: {'pieces': pieces, 'render': render}[a]()
