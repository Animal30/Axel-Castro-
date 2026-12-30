"""VW Tiguan (Allspace, 7 asientos) 2018 showcase (Golden Motors, 2026-12-29).
Cover: 155206 at 3.0 s (whole front 3/4 in the showroom); the body opens on that same clip (the camera orbits to the side) over the
song's intro, and the beat drops on the VW badge pull-back. Then the front 3/4, wheel -> side, interior (wheel, climate panel + DSG
lever, the three rows from the boot), the open boot, the TSI badge and, last, the sharp photo of the whole car from the front with
the headlights on and the address card (no logo outro, no fade to black). v2 2026-12-30 (Nahuel): the low front shot starts later
(the car was cut at its start), ÚNICO DUEÑO moved off the wheel onto the whole car, climatizador and DSG are separate labels at
separate moments, and the blurry rear photo f204304 at the end was replaced.
Music: Surfaces "Sunday Best" (Deezer preview 2493802811, 112 BPM) from 0 s, in one pass: drop at 3.678 s, beats every 0.5358 s.
Labels only for what Renzo says on camera (2018, 121.000 km, único dueño, crucero, climatizador, DSG de 6, 7 asientos, 1.4 turbo nafta).
python3 show.py pieces|cover|render|mix|final out.mp4     (work folder gen_show/, footage: see tkit.py)"""
import os, subprocess, sys
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'audi-q3-comparacion')]
from tkit import W, H, FPS, GOLD, WHITE, BF, piece, photo_piece, is_photo, still, lufs, ease
from q3kit import hook_title

OUT = os.path.join(HERE, 'gen_show')
MUS = ('/root/g7/mus/sunday.wav', 0.0)             # 48 kHz stereo wav of the preview; the beat drops at 3.678 s
COVER_S = 0.5
DROP, PER = 3.678, 0.5358
def beat(k): return DROP + k * PER

# clip, source start, beats (0 = until the drop), reversed, labels, label y, speed
# labels: None, 'END', or a list of (lines, t0, t1) in seconds from the shot start (t1 None = to the end of the shot).
# Nahuel 2026-12-30: two different features never stacked one under the other; each gets its own moment, one big white line.
SHOTS = [
    ('155206', 3.00, 0, False, [(['ÚNICO DUEÑO'], 1.05, None)], 330, 1.0),     # the cover frame, then the orbit toward the side (whole car)
    ('155304', 0.00, 5, False, None, 0, 1.0),                                   # DROP: VW badge, pull back to the whole front
    ('155252', 3.60, 6, False, [(['2018'], 0.0, 1.5), (['121.000 KM'], 1.6, None)], 330, 1.0),   # front 3/4 -> the whole front
    ('155334', 0.30, 6, False, None, 0, 1.0),                                   # wheel -> the whole side (155426 has a man behind the glass)
    ('155524', 0.00, 4, False, [(['VELOCIDAD', 'CRUCERO'], 0.0, None)], 330, 0.9),   # steering wheel with the cruise buttons (2.4 s clip, a bit slowed)
    ('155532', 0.00, 6, False, [(['CLIMATIZADOR'], 0.0, 1.15), (['CAJA DSG DE 6'], 1.25, None)], 330, 0.8),  # climate panel -> DSG lever -> dash
    ('160128', 4.60, 5, False, [(['7 ASIENTOS'], 0.0, None)], 330, 1.0),       # the three rows seen from the boot
    ('160224', 0.20, 5, False, None, 0, 1.0),                                   # open boot -> side
    ('154744', 0.00, 5, False, [(['MOTOR 1.4', 'TURBO NAFTA'], 0.0, None)], 330, 1.0),   # TSI badge, pull back to the rear (outside, sun)
    ('f204309', 0, 7, False, 'END', 0, 1.0),                                    # sharp photo: the whole car from the front, headlights on + address card
]
FLASH_AT = {1, 5, 8}
KB = []; k = 0
for s in SHOTS[1:]: KB.append(k); k += s[2]
KB.append(k)
CUT = [0.0] + [beat(b) - COVER_S for b in KB]               # body time where each shot starts (body starts at song 0.5 s), last = end
FR = [round(c * FPS) for c in CUT]
COVER = ('155206', 3.00, 'VOLKSWAGEN', 'TIGUAN', '2018 · 7 ASIENTOS', 285)

def pieces():
    os.makedirs(f'{OUT}/p', exist_ok=True); only = os.environ.get('REDO'); only = set(int(x) for x in only.split(',')) if only else None
    for i, (c, s0, nb, rev, _, _, sp) in enumerate(SHOTS):
        if only is not None and i not in only: continue
        d = (FR[i + 1] - FR[i]) / FPS
        if is_photo(c): photo_piece(f'{OUT}/p/{i:02d}.mp4', c, d, z1=1.0, crf=12)      # still: the push-in comes from render()
        else: piece(f'{OUT}/p/{i:02d}.mp4', c, s0, d, sp, 1.0, rev, crf=12)
    open(f'{OUT}/p/list.txt', 'w').write(''.join(f"file '{OUT}/p/{i:02d}.mp4'\n" for i in range(len(SHOTS))))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/p/list.txt', '-c', 'copy', f'{OUT}/cut.mp4'], check=True)

def cover():
    c, t, top, big, sub, y = COVER; y = int(os.environ.get('CY', y))
    img = still(c, t).convert('RGBA')
    lay, bot = hook_title(top, big, sub, y=y, big_size=int(os.environ.get('CS', 210)), top_size=60, sub_size=52, lines=True)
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
            ey = int(os.environ.get('EY', 1440))
            spaced(d, ey + int((1 - p) * 24), 'OCTAVIO PINTO 3181', BF('ExtraBold', 120), WHITE, 4, a, 4)
            spaced(d, ey + 155, 'CÓRDOBA', BF('SemiBold', 56), GOLD, 14, a, 2)
            continue
        for lines, a0, a1 in lab:
            u0 = t0 + a0; u1 = t1 if a1 is None else t0 + a1
            if not (u0 <= t < u1): continue
            p = ease((t - u0 - (0.15 if a0 == 0 else 0.0)) / 0.35); q = 1 - ease((t - (u1 - 0.3)) / 0.25); a = int(255 * p * q)
            if a <= 0: continue
            y = ly + int((1 - p) * 26)
            for k, ln in enumerate(lines):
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
    """the preview in one pass from 0 s (drop on the VW badge), short fade-in, 2 s fade-out, -14 LUFS, true peak under -1."""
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
