"""Ford Focus 2017 showcase (Golden Motors, 2026-12-29).
Cover: 162530 at 9.9 s (whole front 3/4 under the Golden banner); the body opens on that same clip played backwards from the
cover frame (the orbit), then front (hood pull-back, headlight), side pass, wheel, interior (seats, wheel, screen), the Focus
badge, the taillight and, last, the photo of the whole car from the rear 3/4 with the address card (no logo outro, no fade to black).
Music: Kanye West "Flashing Lights" (upload cc63d54e), 26.605 s at the cover so the drop (27.105) lands on the first body frame;
every cut sits on a beat. Labels only for what Alejandro says on camera (2017, 102.000 km, 2 litros 170 caballos, freno a disco
en las 4 ruedas, tapizado de cuero, velocidad crucero, pantalla con GPS).
python3 show.py pieces|cover|render|mix|final out.mp4     (work folder gen_show/, footage: see fkit.py)"""
import os, subprocess, sys
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'audi-q3-comparacion')]
from fkit import W, H, FPS, GOLD, WHITE, BF, piece, photo_piece, is_photo, still, lufs, ease
from q3kit import hook_title

OUT = os.path.join(HERE, 'gen_show')
MUS = ('/root/focus/mus/flashing.wav', 26.605)      # 48 kHz stereo wav of the upload; the beat drops at 27.105 s
COVER_S = 0.5
BEATS = [27.105, 27.779, 28.429, 29.102, 29.752, 30.426, 31.076, 31.749, 32.423, 33.073, 33.746, 34.396, 35.07, 35.72, 36.393, 37.043,
         37.717, 38.367, 39.04, 39.714, 40.364, 41.037, 41.687, 42.361, 43.034, 43.684, 44.358, 45.008, 45.681, 46.331, 47.005, 47.655,
         48.328, 49.002, 49.652, 50.325, 50.975, 51.649, 52.299, 52.972, 53.646, 54.296, 54.923, 55.619]
STEP = (BEATS[-1] - BEATS[0]) / (len(BEATS) - 1)
def beat(k): return BEATS[k] if k < len(BEATS) else BEATS[-1] + (k - len(BEATS) + 1) * STEP

# clip, source start, beats, reversed, label lines (white, gold), label y
SHOTS = [
    ('162530', 9.90, 6, True, None, 0),                                      # the cover frame, then the orbit back toward the front corner
    ('163128', 6.40, 4, False, ['MOTOR 2 LITROS', '170 CABALLOS'], 330),      # Ford on the hood, pull back to the whole front
    ('162650', 1.64, 4, False, None, 0),                                     # windshield and mirror -> headlight (ends before the man behind the car at 4.5)
    ('162632', 0.72, 4, False, ['2017', '102.000 KM'], 330),                 # front 3/4 -> front wheel -> front door (a light flash whites out 3.45-3.62)
    ('163058', 0.00, 4, False, ['FRENO A DISCO', 'EN LAS 4 RUEDAS'], 330),   # wheel with the disc, pull back
    ('162718', 5.60, 4, False, ['TAPIZADO', 'DE CUERO'], 330),               # front seats (before 5.4 a white figure shows through the window)
    ('162748', 0.00, 4, False, ['VELOCIDAD', 'CRUCERO'], 330),               # steering wheel
    ('162948', 1.90, 4, False, ['PANTALLA', 'CON GPS'], 330),                # screen with the map and the climate panel
    ('162602', 0.00, 4, False, None, 0),                                     # Focus badge on the tailgate
    ('162552', 0.30, 4, False, None, 0),                                     # taillight -> rear
    ('f203157', 0, 6, False, 'END', 0),                                     # photo: the whole car from the rear 3/4 + address card
    # (162206, outside the shop in the sun, was the first idea: its rear 3/4 always has the nose cut by the frame or a post)
]
FLASH_AT = {1, 5, 8}
KB = []; k = 0
for s in SHOTS: KB.append(k); k += s[2]
KB.append(k)
FR = [round((beat(b) - BEATS[0]) * FPS) for b in KB]       # frame where each shot starts (on the beat), last = end
COVER = ('162530', 9.90, 'FORD', 'FOCUS', '2017 · 102.000 KM', 300)

def pieces():
    os.makedirs(f'{OUT}/p', exist_ok=True); only = os.environ.get('REDO'); only = set(int(x) for x in only.split(',')) if only else None
    for i, (c, s0, nb, rev, _, _) in enumerate(SHOTS):
        if only is not None and i not in only: continue
        d = (FR[i + 1] - FR[i]) / FPS
        if is_photo(c): photo_piece(f'{OUT}/p/{i:02d}.mp4', c, d, z1=1.0, crf=12)      # still: the push-in comes from render()
        else: piece(f'{OUT}/p/{i:02d}.mp4', c, s0, d, 1.0, 1.0, rev, crf=12)
    open(f'{OUT}/p/list.txt', 'w').write(''.join(f"file '{OUT}/p/{i:02d}.mp4'\n" for i in range(len(SHOTS))))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/p/list.txt', '-c', 'copy', f'{OUT}/cut.mp4'], check=True)

def cover():
    c, t, top, big, sub, y = COVER; y = int(os.environ.get('CY', y))
    img = still(c, t).convert('RGBA')
    lay, bot = hook_title(top, big, sub, y=y, big_size=int(os.environ.get('CS', 200)), top_size=60, sub_size=52, lines=True)
    img.alpha_composite(lay); os.makedirs(OUT, exist_ok=True); img.convert('RGB').save(f'{OUT}/portada-showcase.png'); print('title bottom', bot)

def spaced(d, y, text, font, fill, tr, alpha=255, stroke=0):
    ws = [d.textlength(ch, font=font) for ch in text]; tot = sum(ws) + tr * (len(text) - 1); x = W / 2 - tot / 2
    for ch, w in zip(text, ws):
        d.text((x, y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8))); x += w + tr

def text_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, s in enumerate(SHOTS):
        lab, ly = s[4], s[5]; t0, t1 = FR[i] / FPS, FR[i + 1] / FPS
        if not lab or not (t0 <= t < t1): continue
        if lab == 'END':                                              # stays to the last frame (no fade to black), address only
            p = ease((t - t0 - 0.9) / 0.6); a = int(255 * p)
            if a <= 0: continue
            ey = int(os.environ.get('EY', 1420))
            spaced(d, ey + int((1 - p) * 24), 'OCTAVIO PINTO 3181', BF('ExtraBold', 120), WHITE, 4, a, 4)
            spaced(d, ey + 155, 'CÓRDOBA', BF('SemiBold', 56), GOLD, 14, a, 2)
            continue
        p = ease((t - t0 - 0.15) / 0.35); q = 1 - ease((t - (t1 - 0.3)) / 0.25); a = int(255 * p * q)
        if a <= 0: continue
        y = ly + int((1 - p) * 26)
        for k, ln in enumerate(lab):
            sz = 140 if k == 0 else 92; f = BF('ExtraBold', sz)
            while sum(d.textlength(ch, font=f) for ch in ln) + 3 * (len(ln) - 1) > 940: sz -= 4; f = BF('ExtraBold', sz)
            spaced(d, y, ln, f, WHITE if k == 0 else GOLD, 3, a, 3); y += int(sz * 1.08)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3].astype(np.float32) * 0.5
    return lay, sa

def render():
    n = FR[-1]
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{OUT}/cut.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', f'{OUT}/body.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None; done = 0
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: print('short at frame', f); break
        done += 1; t = f / FPS
        if only and f not in only: enc.stdin.write(raw); continue
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        i = max(k for k in range(len(SHOTS)) if FR[k] <= f); p = (f - FR[i]) / (FR[i + 1] - FR[i])
        z = 1.0 + (0.025 if i == len(SHOTS) - 1 else 0.04) * p         # slow push-in through every shot (starts at 1: the cover frame); the last one keeps the whole car
        if i in FLASH_AT and f - FR[i] < 3: z += 0.04 * (1 - (f - FR[i]) / 3)
        if z > 1.0005:
            cw, ch = W / z, H / z; M = np.array([[z, 0, -(W - cw) / 2 * z], [0, z, -(H - ch) / 2 * z]], np.float32)
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if i in FLASH_AT and f - FR[i] < 3: k = 1 - (f - FR[i]) / 3; img = img * (1 - 0.35 * k) + 255 * 0.35 * k
        lay, sa = text_layer(t); la = np.array(lay).astype(np.float32); al = la[..., 3:4] / 255
        img = img * (1 - sa[..., None] / 255); img = img * (1 - al) + la[..., :3] * al
        out = np.clip(img, 0, 255).astype(np.uint8)
        if only: Image.fromarray(out).save(f'{OUT}/chk_{f:04d}.jpg', quality=88)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
    assert done == n, (done, n); print('frames', n, 'body', n / FPS)

def mix():
    """the song in one pass from 26.605 s (drop on the first body frame), short fade-in, 2 s fade-out, -14 LUFS, true peak under -1."""
    m, sr = sf.read(MUS[0]); total = COVER_S + FR[-1] / FPS; n = int(round(total * sr))
    y = m[int(MUS[1] * sr):int(MUS[1] * sr) + n].copy(); assert len(y) == n
    t = np.arange(n) / sr; y *= (np.clip(t / 0.12, 0, 1) * np.clip((total - t) / 2.0, 0, 1) ** 1.5)[:, None]
    sf.write(f'{OUT}/mus_raw.wav', y, sr, subtype='PCM_24'); I, TP = lufs(f'{OUT}/mus_raw.wav'); g = min(-14.0 - I, -1.2 - TP)
    sf.write(f'{OUT}/music.wav', y * 10 ** (g / 20), sr, subtype='PCM_24'); print('music', I, TP, 'gain', round(g, 2), '->', lufs(f'{OUT}/music.wav'))

def final(out):
    total = COVER_S + FR[-1] / FPS
    fc = (f"[0:v]scale={W}:{H}:out_color_matrix=bt709,setsar=1,fps={FPS},trim=0:{COVER_S},setpts=PTS-STARTPTS,format=yuv420p[c];"
          f"[1:v]setsar=1,format=yuv420p[b];[c][b]concat=n=2:v=1:a=0[v]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(FPS), '-i', f'{OUT}/portada-showcase.png', '-i', f'{OUT}/body.mp4',
                    '-i', f'{OUT}/music.wav', '-filter_complex', fc, '-map', '[v]', '-map', '2:a', '-t', f'{total:.3f}',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                    '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)

if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'final': final(sys.argv[2])
    else: {'pieces': pieces, 'cover': cover, 'render': render, 'mix': mix}[a]()
