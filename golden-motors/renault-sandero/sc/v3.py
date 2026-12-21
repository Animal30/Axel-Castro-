"""Renault Sandero showcase v3 (2026-12-21). Nahuel on v2: the cover was the same as the presentation cover, the shots went
too fast (1 s each), the rear SANDERO badge shot was cut before its move ended, and several interior shots looked alike.

v3: new cover (clip d at 0.0 s, the car straight on at the entrance, the man in the doorway painted out with LaMa),
six shots of 2.5-5 s on the beat, the badge clip plays whole, two interior shots only, no person in any shot, no vignette,
end card says ESCRIBINOS. Same song as v2, lengthened by one loop splice (the track repeats every 16 beats).

usage: RAW=<folder with ca..cg.mov> OUT=<work folder> python3 v3.py cover|pieces|music|render|final|all
"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [GM, os.path.join(GM, 'historias')]
from title_style import title_layer

RAW = os.environ.get('RAW', os.path.join(HERE, 'raw'))
OUT = os.environ.get('OUT', os.path.join(HERE, 'v3'))
# the Dec 1 showcase (only copy of the song) was deleted 2026-12-21 with Nahuel's OK; the song now lives only in
# sandero-showcase-v2.mp4 (from 0.5 s, already lengthened to 19.5 s): to rebuild, take that audio as music.wav and skip 'music'
OLD = os.environ.get('OLD', '/mnt/project-files/golden-motors/renault-sandero/sandero-showcase.mp4')
W, H, FPS = 1080, 1920, 30
BEAT = 0.5                      # the song is 120 BPM; in the old file its beats fall at 0.514 + 0.5 n
MUS0 = 0.51                     # body music starts here in the old file (0.5 s silent cover before it)
COVER_S = 0.5
GOLD = (242, 184, 36); WHITE = (255, 255, 255)
GRADE = 'eq=contrast=1.06:saturation=1.08:gamma=1.04,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03'   # no vignette
# clip, source start, beats, speed, label
SHOTS = [
    ('c', 0.0, 10, 1.0, None),                                 # low orbit, front 3/4 to front to the other side
    ('a', 15.4, 6, 1.0, ['VERSIÓN', 'TOPE DE GAMA']),         # out of the rear door to the whole side
    ('a', 5.5, 6, 1.0, ['CONTROL', 'CRUCERO']),               # steering wheel and dash (5.0 is still dark)
    ('d', 31.5, 6, 1.0, ['BUTACAS', 'DE CUERINA']),           # front seats
    ('b', 0.0, 5, 0.885, None),                               # rear SANDERO badge, the whole 2.27 s clip (2.5 s)
    ('f', 0.0, 6, 1.0, 'END'),                                # facade with the sign, push in to the car
]
FLASH_AT = {1, 4}

BF = lambda w, z: ImageFont.truetype(os.path.join(GM, 'fonts', f'BarlowCondensed-{w}.ttf'), z)


def starts():
    t, out = 0.0, []
    for s in SHOTS:
        out.append(t); t += s[2] * BEAT
    return out, t


def ff(*a): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *a], check=True)


# ---------------------------------------------------------------- cover
def cover():
    os.makedirs(OUT, exist_ok=True)
    from foto import lama
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', '0.0', '-i', f'{RAW}/cd.mov', '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    a = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
    # the man standing in the showroom doorway, right of the car
    hole = np.zeros((H, W), bool); hole[722:1006, 946:1038] = True
    x0, y0 = W - 512, 600
    t = a[y0:y0 + 512, x0:x0 + 512].copy(); h = hole[y0:y0 + 512, x0:x0 + 512]
    t[h] = lama(t, h)[h]; a[y0:y0 + 512, x0:x0 + 512] = t
    img = Image.fromarray(a).convert('RGBA')
    from gen import white
    lay, bot = title_layer(W, H, 'RENAULT', 'SANDERO', y=372, size=196, brand_size=62, brand_shadow=0.85)
    img.alpha_composite(lay)
    white(img, '1.6 16V · 2023', bot + 30, size=60, weight='SemiBold')
    img.convert('RGB').save(f'{OUT}/cover.png')
    print('title bottom', bot)


# ---------------------------------------------------------------- shots
def nframes(f):
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                                        'stream=nb_read_frames', '-of', 'csv=p=0', f]))


def pieces():
    os.makedirs(f'{OUT}/p', exist_ok=True)
    for i, (c, s, beats, sp, _) in enumerate(SHOTS):
        d = beats * BEAT; n = round(d * FPS); dst = f'{OUT}/p/{i:02d}.mp4'
        if os.path.exists(dst) and nframes(dst) == n: continue
        if sp < 1:   # motion-interpolated slow down, so the badge move stays smooth
            vf = (f"trim={s}:{s + d * sp + 0.2},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,"
                  f"setpts=PTS/{sp},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{GRADE},format=yuv420p")
        else:
            vf = f"trim={s}:{s + d + 0.2},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:flags=lanczos,{GRADE},format=yuv420p"
        ff('-i', f'{RAW}/c{c}.mov', '-an', '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '10', '-preset', 'fast',
           f'{OUT}/p/{i:02d}.mp4')
        assert nframes(dst) == n, (i, nframes(dst), n)
    open(f'{OUT}/p/list.txt', 'w').write(''.join(f"file '{OUT}/p/{i:02d}.mp4'\n" for i in range(len(SHOTS))))
    ff('-f', 'concat', '-safe', '0', '-i', f'{OUT}/p/list.txt', '-c', 'copy', f'{OUT}/cut.mp4')


# ---------------------------------------------------------------- music
def music():
    import soundfile as sf
    ff('-i', OLD, '-vn', '-ac', '2', '-ar', '48000', '-c:a', 'pcm_f32le', f'{OUT}/old.wav')
    x, sr = sf.read(f'{OUT}/old.wav')
    _, total = starts()
    beat = lambda n: 0.514 + 0.5 * n
    cut = beat(24) - 0.02                        # source time of the splice, just before a kick
    # the loop is 16 beats; find the exact lag (to the sample) around 8 s on a 1 s window
    m = x.mean(1); w = int(sr * 1.0); c0 = int(cut * sr)
    ref = m[c0 - w // 2:c0 + w // 2]
    best = max(range(int(7.97 * sr), int(8.03 * sr)), key=lambda L: float(np.dot(ref, m[c0 - L - w // 2:c0 - L + w // 2])))
    lag = best / sr
    a = x[int(MUS0 * sr):c0]
    b = x[c0 - best:]
    xf = int(0.03 * sr); r = np.linspace(0, 1, xf)[:, None]
    tail = a[-xf:] * np.cos(r * np.pi / 2) + b[:xf] * np.sin(r * np.pi / 2)
    y = np.concatenate([a[:-xf], tail, b[xf:]])
    n = int(round(total * sr)); y = y[:n]
    assert len(y) == n, (len(y), n)
    fo = int(1.0 * sr); y[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    sf.write(f'{OUT}/music.wav', y.astype(np.float32), sr, subtype='FLOAT')
    print(f'lag {lag:.5f} s, splice at body {cut - MUS0:.3f} s, peak {np.abs(y).max():.3f}, length {len(y) / sr:.3f} s')


# ---------------------------------------------------------------- overlays
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def spaced(d, y, text, font, fill, tracking, alpha=255, stroke=0):
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1); x = W / 2 - total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8)))
        x += w + tracking
    return total


def text_layer(t, st):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, s in enumerate(SHOTS):
        lab = s[4]
        t0, t1 = st[i], st[i] + s[2] * BEAT
        if not lab or not (t0 <= t < t1): continue
        if lab == 'END':   # stays to the last frame (no fade to black)
            p = ease((t - t0 - 0.3) / 0.6); a = int(255 * p)
            if a <= 0: continue
            spaced(d, 600 + int((1 - p) * 24), 'ESCRIBINOS', BF('ExtraBold', 150), WHITE, 6, a, 4)
            spaced(d, 790, 'OCTAVIO PINTO 3181 · CÓRDOBA', BF('SemiBold', 50), GOLD, 8, a, 2)
            continue
        p = ease((t - t0 - 0.15) / 0.35); q = 1 - ease((t - (t1 - 0.25)) / 0.2)
        a = int(255 * p * q)
        if a <= 0: continue
        y = 1250 + int((1 - p) * 30)
        for k, ln in enumerate(lab):
            sz = 165; f = BF('ExtraBold', sz)
            while sum(d.textlength(ch, font=f) for ch in ln) + 2 * (len(ln) - 1) > 940: sz -= 4; f = BF('ExtraBold', sz)
            spaced(d, y, ln, f, WHITE if k == 0 else GOLD, 2, a, 3); y += int(sz * 1.12)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3].astype(np.float32) * 0.5
    return lay, sa


def render():
    st, total = starts(); n = int(round(total * FPS))
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{OUT}/cut.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'medium', '-pix_fmt', 'yuv420p', f'{OUT}/body.mp4'],
                           stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    done = 0
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        done += 1; t = f / FPS
        if only and f not in only: enc.stdin.write(raw); continue
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        i = max(k for k in range(len(SHOTS)) if st[k] <= t + 1e-6)
        p = (t - st[i]) / (SHOTS[i][2] * BEAT)
        z = 1.0 + 0.04 * p
        if i in FLASH_AT and t - st[i] < 0.12: z += 0.04 * (1 - (t - st[i]) / 0.12)
        cw, ch = int(W / z), int(H / z); x0, y0 = (W - cw) // 2, (H - ch) // 2
        img = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
        if i in FLASH_AT and t - st[i] < 0.1:
            k = 1 - (t - st[i]) / 0.1; img = img * (1 - 0.35 * k) + 255 * 0.35 * k
        lay, sa = text_layer(t, st)
        la = np.array(lay).astype(np.float32); al = la[..., 3:4] / 255
        img = img * (1 - sa[..., None] / 255); img = img * (1 - al) + la[..., :3] * al
        out = np.clip(img, 0, 255).astype(np.uint8)
        if only: Image.fromarray(out).save(f'{OUT}/chk_{f:04d}.jpg', quality=88)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
    assert done == n, (done, n)
    print('frames', n, 'total', total)


# ---------------------------------------------------------------- final: 0.5 s cover, then the body with the song
def final(out):
    _, total = starts(); T = COVER_S + total
    fc = (f"[0:v]scale={W}:{H},setsar=1,fps={FPS},trim=0:{COVER_S},setpts=PTS-STARTPTS,format=yuv420p[c];"
          f"[1:v]setsar=1,format=yuv420p[b];[c][b]concat=n=2:v=1:a=0[v];"
          f"[2:a]adelay={int(COVER_S * 1000)}|{int(COVER_S * 1000)},apad,atrim=0:{T},aformat=sample_rates=48000:channel_layouts=stereo[a]")
    ff('-loop', '1', '-framerate', str(FPS), '-i', f'{OUT}/cover.png', '-i', f'{OUT}/body.mp4', '-i', f'{OUT}/music.wav',
       '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', f'{T:.3f}',
       '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p',
       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out)
    ff('-i', f'{OUT}/cover.png', '-vf', 'scale=out_color_matrix=bt709', f'{OUT}/portada.png')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == 'all':
        cover(); pieces(); music(); render(); final(f'{OUT}/sandero-showcase.mp4')
    elif cmd == 'final':
        final(sys.argv[2] if len(sys.argv) > 2 else f'{OUT}/sandero-showcase.mp4')
    else:
        {'cover': cover, 'pieces': pieces, 'music': music, 'render': render}[cmd]()
