"""Audi Q3 showcases for the crema vs blanca comparison (Golden Motors, 2026-12-14).
CAR=crema   blanco crema, caja manual:  Devil Eyes from 20.0 s, drop at body 6.06 s, then the 808 hits measured from the track
CAR=blanca  blanco tiza, S tronic:      Yah Yah from 11.186 s, drop at body 4.0 s, one bar (4 beats at 129.2 BPM) = 1.858 s
CAR=crema python3 show.py pieces|cover|render|final out.mp4      (footage and which car is which: see q3kit.py)
Rules kept: orbit opener, front/sides/wheels/details first and the rear near the end, no people in the shots, cover shot never in the body,
end card GOLDEN MOTORS + address (no logo outro), Barlow Condensed, labels only for what Renzo or Alejandro say on camera."""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from q3kit import W, H, FPS, GRADE, GOLD, WHITE, src, src_fps, BF, hook_title

CAR = os.environ.get('CAR', 'crema')
DARK = ',eq=gamma=1.25:brightness=0.02:saturation=1.05'          # the 2026-12-03 interiors were shot in a dark showroom
BAR = 4 * 60 / 129.2
TOPCROP = ',crop=iw/1.12:ih/1.12:(iw-iw/1.12)/2:0,scale=1080:1920:flags=lanczos'   # zoom 1.12 keeping the top: drops the bottom 206 px
# shot: (clip, src start, src seconds, label lines, fx at the cut, extra filter); shot i runs from cuts[i] to cuts[i + 1]
CARS = {
    'crema': dict(
        mus=('devil.wav', 20.0), sub='BLANCO CREMA', title_y=322, title_in=2.4, end_delay=1.6,
        cover=('153944', 16.2, 'BLANCO CREMA · CAJA MANUAL', 322),       # 153248/153304 show someone inside the car
        cuts=[0, 6.06, 7.26, 9.26, 11.26, 13.66, 15.66, 17.66, 18.86, 20.06, 22.06, 24.06, 25.26, 28.46, 33.5],
        shots=[
            ('153944', 8.6, 6.06, None, None, ''),                                     # orbit from the front wheel to the front (opener title)
            ('153338', 1.8, 1.6, None, 'flash', ''),                                    # DROP: the four rings -> 3/4 front
            ('153424', 0.2, 2.2, ['FULL LED', 'BIXENÓN'], 'punch', ''),                 # headlight and grille (Alejandro: "full LED, bixenón")
            ('153514', 1.5, 2.5, None, 'punch', ''),                                    # fender -> mirror -> front door (1.25x)
            ('153514', 4.0, 3.0, None, 'punch', ''),                                    # same move on the beat: doors -> rear wheel (153944 4.9 had a pedestrian)
            ('153544', 0.15, 1.3, ['88.000 KM', 'SERVICES OFICIALES'], 'flash', TOPCROP),  # steering wheel and dials (Renzo); crop hides fingers at the bottom from 1.0 s
            ('153600', 0.3, 2.2, ['CAJA MANUAL'], 'punch', ''),                         # gear stick -> console
            ('153600', 4.4, 1.4, None, 'punch', ''),                                    # screen
            ('153652', 2.2, 1.4, None, 'punch', ''),                                    # rear seats
            ('153620', 0.3, 2.3, ['CUERO', 'Y ALCÁNTARA'], 'flash', ''),                # front seats
            ('153702', 1.6, 2.1, ['TECHO', 'DE VIDRIO'], 'punch', ''),                  # tilt up to the glass roof
            ('153854', 0.5, 1.6, None, 'punch', ''),                                    # Q3 badge
            ('153914', 0.29, 3.2, ['2.0 TFSI', 'QUATTRO'], 'flash', ''),                # 2.0T quattro badge
            ('153450', 0.0, 2.65, None, 'flash', ''),                                   # hood -> pull back to the whole car + end card
        ]),
    'blanca': dict(
        mus=('yahyah.wav', 11.186), gain=-3.2, sub='BLANCO TIZA', title_y=322, title_in=0.8, end_delay=0.4,
        # cover 2026-12-14 (Nahuel): only "AUDI Q3", and the whole front with both headlights (w155326 cut the right one).
        # The only full-front take of the blanca is 155632; the cover uses its end (3.2 s, at the shop door), which the body
        # never shows (the drop uses 0.4-2.27 s), cropped from the 4K frame, with the windshield tinted so the driver is hidden.
        cover=('155632', 3.2, None, 372), cover_size=210,
        cover_crop=(475, 684, 1600),                                                # x, y, width in the 2160x3840 frame (9:16)
        cover_tint=[(221, 716), (380, 689), (576, 678), (706, 771), (430, 812), (225, 854)],   # windshield, in cover pixels
        cuts=[0, 4.0] + [round(4.0 + BAR * k, 3) for k in (1, 2, 3, 4, 5, 7, 8, 9, 11, 13)],
        # 2026-12-14 Nahuel: the showroom tube lights flicker, and with rolling shutter their reflections on the hood and windshield
        # turn into dashed white lines. w160014 (0-1.9 s) and w155336 show them clearly, so they are out; the orbit starts at 1.25 s,
        # after its dashed S on the hood. The drop is now the blanca backing into the shop (his pick, also used in the talking videos).
        shots=[
            ('w155552', 1.25, 4.0, None, None, ''),                                     # orbit from the 3/4 front along the side (opener title under the lamp)
            ('155632', 0.4, BAR, None, 'flash', ''),                                    # DROP: the blanca backing into the shop, front on (2026-12-10, daylight)
            ('w155610', 0.0, 1.4, None, 'punch', ''),                                   # wheel (slow motion)
            ('w155630', 0.0, BAR, None, 'punch', ''),                                   # mirror -> door handle
            ('w155742', 0.0, BAR, None, 'punch', DARK),                                 # door panel, window switches lit red -> open door
            ('w155800', 0.0, 1.6, ['95.000 KM', 'ÚNICO DUEÑO'], 'flash', DARK),         # steering wheel and dials (Renzo)
            ('155312', 0.2, 3.0, ['CAJA AUTOMÁTICA', 'S TRONIC'], 'punch', ''),         # selector (2026-12-10, daylight)
            ('w155852', 0.0, BAR, None, 'punch', DARK),                                 # screen -> selector
            ('w155648', 0.0, BAR, None, 'flash', ''),                                   # taillight with the Q3 badge
            ('w155720', 0.0, 3.5, ['2.0 TFSI', 'QUATTRO'], 'punch', ''),                # 2.0T quattro badge
            ('w155706', 2.55, 3.85, None, 'flash', ''),                                 # rear with the plate -> 3/4 rear + end card (before 2.5 s two people stand in the doorway)
        ]),
}
CFG = CARS[CAR]; SHOTS = CFG['shots']; CUTS = CFG['cuts']
assert len(CUTS) == len(SHOTS) + 1
FR = [round(c * FPS) for c in CUTS]                   # frame where each shot starts (no rounding drift)
OUT = f'{HERE}/gen_show_{CAR}'

def pieces():
    os.makedirs(f'{OUT}/ps', exist_ok=True); only = os.environ.get('REDO')
    for i, (c, s0, sl, _, _, xf) in enumerate(SHOTS):
        if only and str(i) not in only.split(','): continue
        n = FR[i + 1] - FR[i]; sp = sl / (n / FPS)
        if src_fps(c) == 30 and sp < 0.95:              # 30 fps source in slow motion: interpolate after scaling down
            vf = f"scale={W}:{H}:flags=lanczos,setpts=(PTS-STARTPTS)/{sp},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
        else:
            vf = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:flags=lanczos"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{s0:.3f}', '-t', f'{sl + 0.3:.3f}', '-i', src(c), '-an',
                        '-vf', f'{vf},{GRADE}{xf},format=yuv420p', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast',
                        f'{OUT}/ps/{i:02d}.mp4'], check=True)
    open(f'{OUT}/ps/list.txt', 'w').write(''.join(f"file '{OUT}/ps/{i:02d}.mp4'\n" for i in range(len(SHOTS))))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/ps/list.txt', '-c', 'copy', f'{OUT}/scut.mp4'], check=True)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def spaced(d, y, text, font, fill, tr, alpha=255, stroke=0):
    ws = [d.textlength(ch, font=font) for ch in text]; tot = sum(ws) + tr * (len(text) - 1); x = W / 2 - tot / 2
    for ch, w in zip(text, ws):
        d.text((x, y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8))); x += w + tr
def fit(d, text, size, maxw, tr, weight='ExtraBold'):
    f = BF(weight, size)
    while sum(d.textlength(ch, font=f) for ch in text) + tr * (len(text) - 1) > maxw: size -= 4; f = BF(weight, size)
    return f
def opener(alpha, y, sub):
    """same compact lockup as the cover (white line + gold AUDI Q3), so it sits above the car instead of on it"""
    return hook_title(sub, 'AUDI Q3', None, y=y, big_size=160, top_size=46, alpha=alpha)[0]

def text_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); st = CUTS
    t_in = CFG['title_in']
    if t_in <= t < st[1] - 0.1:                                      # opener title, once the car has settled under it
        p = ease((t - t_in) / 0.8); q = 1 - ease((t - (st[1] - 0.45)) / 0.35); a = p * q
        lay.alpha_composite(opener(a, CFG['title_y'] + int((1 - p) * 30), CFG['sub']))
    for i, s in enumerate(SHOTS):
        if not s[3]: continue
        t0, t1 = st[i] + 0.15, st[i + 1]
        if not (t0 <= t < t1): continue
        p = ease((t - t0) / 0.35); q = 1 - ease((t - (t1 - 0.3)) / 0.25); a = int(255 * p * q)
        if a <= 0: continue
        y = 330 + int((1 - p) * 26)
        for k, ln in enumerate(s[3]):
            f = fit(d, ln, 140 if k == 0 else 90, 940, 3)
            spaced(d, y, ln, f, WHITE if k == 0 else GOLD, 3, a, 3); y += int(f.size * 1.08)
    if t >= st[-2] + CFG['end_delay']:                               # end card on the last shot
        p = ease((t - st[-2] - CFG['end_delay']) / 0.7); a = int(255 * p)
        spaced(d, 300, 'GOLDEN MOTORS', BF('ExtraBold', 150), WHITE, 6, a, 4)
        spaced(d, 480, 'OCTAVIO PINTO 3181 · CÓRDOBA', BF('SemiBold', 44), GOLD, 8, a, 2)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3].astype(np.float32) * 0.5
    return lay, sa

def fx(img, kind, k):
    if kind == 'flash': return img * (1 - 0.5 * k) + 255 * 0.5 * k
    if kind == 'punch':
        z = 1 + 0.10 * k; h, w = img.shape[:2]; ch, cw = int(h / z), int(w / z); y0, x0 = (h - ch) // 2, (w - cw) // 2
        return cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)
    return img

def render():
    n = FR[-1]
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{OUT}/scut.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', f'{OUT}/sbody.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: print('short at frame', f); break
        t = f / FPS
        if only and f not in only: enc.stdin.write(raw); continue
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        i = max(k for k in range(len(SHOTS)) if FR[k] <= f)
        if SHOTS[i][4] and (f - FR[i]) / FPS < 0.25: img = fx(img, SHOTS[i][4], 1 - (f - FR[i]) / FPS / 0.25)
        if t < 0.5: img *= t / 0.5
        lay, sa = text_layer(t); la = np.array(lay).astype(np.float32); a = la[..., 3:4] / 255
        img = img * (1 - sa[..., None] / 255); img = img * (1 - a) + la[..., :3] * a
        out = np.clip(img, 0, 255).astype(np.uint8)
        if only: Image.fromarray(out).save(f'{OUT}/sc_{f:04d}.jpg', quality=85)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait(); print('total', round(n / FPS, 2))

def dedot(img, boxes, thr=12, k=15):
    """Replace small bright specks inside the boxes with the local median, away from real edges: the dashed lines that a
    flickering tube light leaves in a reflection (rolling shutter). Used on a still (the cover), where it can be checked by eye."""
    med = cv2.medianBlur(img, k)
    L = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32); M = cv2.cvtColor(med, cv2.COLOR_RGB2GRAY).astype(np.float32)
    g = cv2.magnitude(cv2.Sobel(M, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(M, cv2.CV_32F, 0, 1, ksize=3))
    m = np.zeros(L.shape, np.float32)
    for x0, y0, x1, y1 in boxes:
        m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], (((L - M)[y0:y1, x0:x1] > thr) & (g[y0:y1, x0:x1] < 60)).astype(np.float32))
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.0)[..., None]
    return (img * (1 - m) + med * m).astype(np.uint8)

def tint(img, poly, k=0.36):
    """Dark tinted glass inside the polygon (blurred and darkened, feathered edge): hides a driver behind the windshield."""
    a = img.astype(np.float32); m = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(poly, np.int32)], 255)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), 2.0)[..., None]
    return (a * (1 - m) + cv2.GaussianBlur(a, (0, 0), 20) * k * m).clip(0, 255).astype(np.uint8)

def cover():
    c, t, sub, y = CFG['cover']; t = float(os.environ.get('CT', t)); y = int(os.environ.get('CY', y))
    crop = ''
    if CFG.get('cover_crop'): x0, y0, cw = CFG['cover_crop']; crop = f'crop={cw}:{round(cw * 16 / 9)}:{x0}:{y0},'
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', src(c), '-frames:v', '1',
                                   '-vf', f'{crop}scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    a = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    if CFG.get('cover_clean'): a = dedot(a, CFG['cover_clean'])
    if CFG.get('cover_tint'): a = tint(a, CFG['cover_tint'])
    img = Image.fromarray(a).convert('RGBA')
    size = int(os.environ.get('CS', CFG.get('cover_size', 175)))
    lay, bot = hook_title(sub, 'AUDI Q3', None, y=y, big_size=size, top_size=46)   # compact: the car starts right under it
    img.alpha_composite(lay); os.makedirs(OUT, exist_ok=True); img.convert('RGB').save(f'{OUT}/portada-showcase.png'); print('cover text bottom', bot)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{OUT}/portada-showcase.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', f'{OUT}/scover.mp4'], check=True)

def final(out):
    total = FR[-1] / FPS; mf, m0 = CFG['mus']
    fc = (f"[1:a]atrim={m0}:{m0 + total},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.4,afade=t=out:st={total - 2.5:.2f}:d=2.5,"
          f"volume={CFG.get('gain', -1)}dB,alimiter=limit=0.95,aformat=channel_layouts=stereo[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/sbody.mp4', '-i', f'{HERE}/mus/{mf}', '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{OUT}/sbody_a.mp4'], check=True)
    fc2 = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
           '[c][ca][b][ba]concat=n=2:v=1:a=1[v][a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/scover.mp4', '-i', f'{OUT}/sbody_a.mp4', '-filter_complex', fc2, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)

if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'final': final(sys.argv[2])
    else: {'pieces': pieces, 'render': render, 'cover': cover}[a]()
