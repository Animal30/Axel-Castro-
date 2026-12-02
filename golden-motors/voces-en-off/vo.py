"""Golden Motors - voice-over reels (Renzo / Alejandro audio over the fleet). python3 vo.py <v1|v2|v3> [cut|render|final]"""
import json, os, subprocess, sys, math
import numpy as np, cv2, soundfile as sf
from scipy.ndimage import uniform_filter1d
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/root/reel-work/golden/c6')
import kit
from kit import W, H, FPS, GOLD, WHITE, glass_card, draw_caption, chunk, icon_pin, icon_clock, icon_globe
from title_style import title_layer

HERE = os.path.dirname(os.path.abspath(__file__)); G = '/root/reel-work/golden'
OUTRO = '/mnt/project-files/golden-motors/outro-logo/golden-motors-outro-girando-con-sonido.mp4'
GRADE = 'eq=contrast=1.07:saturation=1.10:gamma=1.06,colorbalance=rs=0.02:bs=-0.02:rh=0.02:bh=-0.03,vignette=PI/8'
TX = json.load(open(f'{HERE}/tx.json'))
BF = lambda w, z: ImageFont.truetype('/home/user/Axel-Castro-/golden-motors/fonts/BarlowCondensed-' + w + '.ttf', z)

def P(car, clip):
    return {'ka': f'{G}/ka/raw/c{clip}.mov', 'yaris': f'{G}/yaris/raw/IMG_{clip}.MOV', 'sandero': f'{G}/c5/raw/c{clip}.mov',
            'mini': f'{G}/mini/raw/IMG_{clip}.MOV', 'mini2': f'{G}/c6/raw/c{clip}.mov', 'amarok': f'{G}/amarok/raw/c{clip}.mov',
            'alfa': f'{G}/alfa/raw/IMG_{clip}.MOV', 'civic': f'{G}/civic/raw/c{clip}.mov', 'maverick': f'{G}/maverick/raw/c{clip}.mov'}[car]

# per-clip display fixes (spelling / grammar / what is really meant); None drops the word
def fix_words(name, ws):
    out = []
    for s, e, t in ws:
        base = t.strip('¡!¿?.,;:')
        if base.lower() in ('bueno', '.com'): continue
        out.append([s, e, t])
    res = []; i = 0
    while i < len(out):
        s, e, t = out[i]; b = t.strip('¡!¿?.,;:'); low = b.lower()
        if low == 'pintos': t = 'Pinto' + t[len(b):]
        if b == '31' and i + 1 < len(out) and out[i + 1][2].strip('.,') == '81':
            res.append([s, out[i + 1][1], '3181' + out[i + 1][2][len('81'):].strip('.')]); i += 2; continue
        if low == 'y' and name == 'f' and res and res[-1][2].strip(',') == '9': t = 'a'
        if low.startswith('encárgamos'): t = 'encargamos' + t[len(b):]
        if low == 'nuestra' and i + 1 < len(out) and out[i + 1][2].strip(',.') == 'stock': t = 'nuestro'
        if low.startswith('goldenmotorcba'): t = 'goldenmotorscba.com' + ('.' if t.endswith('.') else '')
        if low == 'cero' : pass
        res.append([s, max(e, s + 0.14), t.strip('¡¿')]); i += 1
    return res

VIDEOS = {
 'v1': dict(name='bienvenida', segs=['f', 'e'], title=('GOLDEN MOTORS', 'BIENVENIDOS'), music=('new/mus/m2.wav', 0.0), cover=('sandero', 'e', 0.4),
            durs=[4.9, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0, None],
            shots=[('sandero', 'e', 0.0), ('mini', '4573', 0.5), ('amarok', '4462', 0.0), ('alfa', '4605', 0.0), ('maverick', '4493', 0.2),
                   ('civic', '4518', 0.0), ('yaris', '4575', 0.0), ('ka', '0043', 0.0)]),
 'v2': dict(name='consignaciones', segs=['c', 'a'], title=('VENDÉ TU AUTO', 'CONSIGNÁ'), music=('new/mus/m4.wav', 80.0), cover=('ka', '0042', 0.5),
            shots=[('amarok', '4477', 1.6), ('civic', '4520', 0.6), ('amarok', '4464', 0.1), ('alfa', '4607', 0.3), ('civic', '4526', 0.2), ('maverick', '4499', 0.2),
                   ('ka', '0042', 0.2), ('yaris', '4577', 0.3), ('amarok', '4466', 0.2), ('civic', '4522', 0.3), ('maverick', '4501', 1.2), ('ka', '0038', 0.5),
                   ('yaris', '4579', 0.2), ('amarok', '4470', 0.4), ('alfa', '4598', 0.3)]),
 'v3': dict(name='cotiza-tu-usado', segs=['b', 'd'], title=('CAMBIÁ TU USADO', 'COTIZÁ'), music=('ka/bed.wav', 0.0), cover=('ka', '0043', 1.5),
            shots=[('ka', '0040', 0.8), ('ka', '0050', 0.3), ('yaris', '4589', 0.3), ('civic', '4524', 0.3), ('amarok', '4467', 0.3), ('alfa', '4606', 0.3),
                   ('maverick', '4505', 0.5), ('ka', '0053', 0.3), ('yaris', '4578', 2.4), ('civic', '4530', 0.3), ('amarok', '4468', 0.4), ('alfa', '4600', 0.3),
                   ('maverick', '4513', 1.5), ('amarok', '4475', 0.3), ('yaris', '4580', 0.2)]),
}
V = VIDEOS[sys.argv[1]] if len(sys.argv) > 1 else None
GAP = 0.45; TAIL = 2.4; SHOT = 2.05; SPEED = 0.75

def vf_for(car, clip, s0, d, speed):
    if car == 'facade':
        return (f"[0:v]trim={s0}:{s0 + d * speed + 0.4},setpts=(PTS-STARTPTS)/{speed},fps={FPS},split[a][b];"
                f"[a]scale=-2:{H}:flags=lanczos,crop={W}:{H},boxblur=40:6,eq=brightness=-0.12[bg];"
                f"[b]scale={W}:-2:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,{GRADE},format=yuv420p")
    fp = f'minterpolate=fps={FPS}:mi_mode=mci' if speed < 0.72 and (car, clip) == ('sandero', 'e') else f'fps={FPS}'
    return f'trim={s0}:{s0 + d * speed + 0.4},setpts=(PTS-STARTPTS)/{speed},{fp},scale={W}:{H}:flags=lanczos,{GRADE},format=yuv420p'

def FP(car, clip):
    return f'{G}/hero/{clip}.mov' if car == 'facade' else P(car, clip)

def durs(total):
    if 'durs' not in V: return None
    d = list(V['durs']); d[-1] = total - sum(x for x in d[:-1]); return d

def seg_range(name):
    ws = fix_words(name, [list(w) for w in TX[name]])
    return ws, max(0.0, ws[0][0] - 0.15), ws[-1][1] + 0.45

def timeline():
    t = 0.2; words = []; segs = []
    for name in V['segs']:
        ws, a, b = seg_range(name)
        segs.append((name, a, b, t))
        for s, e, txt in ws: words.append([t + s - a, t + e - a, txt])
        t += (b - a) + GAP
    voice_end = t - GAP
    return segs, words, voice_end, voice_end + TAIL

def cut():
    segs, words, ve, total = timeline(); os.makedirs(f'{HERE}/{sys.argv[1]}/p', exist_ok=True)
    D = durs(total); n = len(D) if D else int(math.ceil(total / SHOT)); files = []
    for i in range(n):
        car, clip, s0 = V['shots'][i % len(V['shots'])]
        d = D[i] if D else (SHOT if i < n - 1 else total - SHOT * (n - 1))
        out = f'{HERE}/{sys.argv[1]}/p/{i:02d}.mp4'; files.append(out)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', FP(car, clip), '-an']
        cmd += (['-filter_complex', vf_for(car, clip, s0, d, 0.9 if car == 'facade' else SPEED)] if car == 'facade' else ['-vf', vf_for(car, clip, s0, d, 0.7 if (car, clip) == ('sandero', 'e') else SPEED)])
        subprocess.run(cmd + ['-frames:v', str(int(round(d * FPS))), '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', out], check=True)
    open(f'{HERE}/{sys.argv[1]}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{HERE}/{sys.argv[1]}/list.txt', '-c', 'copy', f'{HERE}/{sys.argv[1]}/cut.mp4'], check=True)

def cards_for(words, total, ve):
    def find(txt, after=0):
        return next((w for w in words if w[2].strip('.,').lower().startswith(txt) and w[0] >= after), None)
    k = sys.argv[1]; cards = []
    if k == 'v1':
        w = find('9'); h = find('horas', w[0]); cards.append(('Horario de atención', '9 a 18 hs', icon_clock, w[0] - 0.2, min(h[1] + 0.9, 4.8), 720))
    if k == 'v2':
        w = find('sitio'); w2 = find('goldenmotorscba'); cards.append(('goldenmotorscba.com', 'Stock completo online', icon_globe, w[0] - 0.1, ve - 0.1))
    cards.append(('Octavio Pinto 3181', 'Golden Motors · Córdoba', icon_pin, ve + 0.1, total - 0.05))
    return cards

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def render():
    segs, words, ve, total = timeline(); groups = chunk(words); cards = cards_for(words, total, ve)
    print([(c[0], round(c[3], 2), round(c[4], 2)) for c in cards], round(total, 2)); print(' '.join(f'{w[2]}@{w[0]:.1f}' for w in words))
    n = int(round(total * FPS)); D = durs(total); nshots = len(D) if D else int(math.ceil(total / SHOT))
    bounds = [0.0]
    for k in range(nshots): bounds.append(bounds[-1] + (D[k] if D else SHOT))
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{HERE}/{sys.argv[1]}/cut.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', f'{HERE}/{sys.argv[1]}/body.mp4'], stdin=subprocess.PIPE)
    for f in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = f / FPS; i = max(k for k in range(nshots) if bounds[k] <= t + 1e-6); lt = t - bounds[i]; SH = bounds[i + 1] - bounds[i]
        img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        z = 1.0 + 0.04 * (lt / SH) if not (D and i < 2) else 1.0
        k = max(0.0, 1 - lt / 0.22) if i > 0 else 0.0
        if k > 0 and i % 2 == 0: z += 0.07 * k
        if z > 1.0:
            cw, ch = int(W / z), int(H / z); x0, y0 = (W - cw) // 2, (H - ch) // 2
            img = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
        if k > 0 and i % 2 == 1: img = img * (1 - 0.35 * k) + 255 * 0.35 * k
        if t < 0.3: img *= t / 0.3
        pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
        for c in cards: glass_card(pil, W / 2, c[5] if len(c) > 5 else 330, c[0], c[1], c[2], t, c[3], c[4], accent_title=True)
        draw_caption(pil, groups, t)
        enc.stdin.write(pil.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()

def mix():
    segs, words, ve, total = timeline(); sr = 48000
    n = int(total * sr); voice = np.zeros((n, 2)); tgt = 0.075
    for name, a, b, t0 in segs:
        y, r = sf.read(f'{HERE}/aud/{name}.wav'); seg = y[int(a * r):int(b * r)].copy()
        rms = np.sqrt((seg ** 2).mean()); g = min(max(tgt / max(rms, 1e-4), 0.5), 4.0); seg *= g
        f = int(0.03 * r); seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
        i0 = int(t0 * sr); voice[i0:i0 + len(seg)] += seg[:n - i0]
    mp, ms = V['music']; info = sf.info(f'{G}/{mp}')
    m, mr = sf.read(f'{G}/{mp}', start=int(ms * info.samplerate), frames=int(total * info.samplerate) + 10, dtype='float32')
    if m.ndim == 1: m = np.stack([m, m], 1)
    m = np.resize(m, (n, 2)) if len(m) < n else m[:n]
    vr = np.sqrt((voice[voice.any(1)] ** 2).mean()); m = m * (0.30 * vr / max(np.sqrt((m ** 2).mean()), 1e-4))
    act = uniform_filter1d(np.abs(voice).mean(1), int(0.25 * sr)); duck = uniform_filter1d(np.where(act > 0.01, 10 ** (-3 / 20), 1.0), int(0.2 * sr))
    env = np.ones(n); fi = int(1.0 * sr); fo = int(2.0 * sr); env[:fi] = np.linspace(0, 1, fi); env[-fo:] = np.linspace(1, 0, fo)
    out = voice + m * env[:, None] * duck[:, None]
    out /= max(1.0, np.abs(out).max() / 0.95); sf.write(f'{HERE}/{sys.argv[1]}/mix.wav', out, sr)
    out2 = voice / max(1.0, np.abs(voice).max() / 0.95); sf.write(f'{HERE}/{sys.argv[1]}/voice.wav', out2, sr)

def cover():
    car, clip, ts = V['cover']
    if car == 'facade':
        raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(ts), '-i', FP(car, clip), '-filter_complex', vf_for(car, clip, 0, 1, 1.0).replace('format=yuv420p', 'format=rgb24'), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    else:
        raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(ts), '-i', P(car, clip), '-frames:v', '1', '-vf', f'scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)).convert('RGBA')
    tl, bot = title_layer(W, H, V['title'][0], V['title'][1], y=(640 if (car, clip) == ('sandero', 'e') else 480), size=190)
    img.alpha_composite(tl); img.convert('RGB').save(f'{HERE}/{sys.argv[1]}/cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{HERE}/{sys.argv[1]}/cover.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', f'{HERE}/{sys.argv[1]}/cover.mp4'], check=True)

def final():
    d = f'{HERE}/{sys.argv[1]}'
    for variant, aud in (('con-musica', 'mix.wav'), ('sin-musica', 'voice.wav')):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/body.mp4', '-i', f'{d}/{aud}', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{d}/body_a.mp4'], check=True)
        fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[2:v]setsar=1,fps=30[o];[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
              "[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0:enable='lt(t,1.3)'[oa];[c][ca][b][ba][o][oa]concat=n=3:v=1:a=1[v][a]")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/cover.mp4', '-i', f'{d}/body_a.mp4', '-i', OUTRO, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{d}/golden-motors-{V["name"]}-{variant}.mp4'], check=True)

if __name__ == '__main__':
    os.chdir(HERE)
    for st in (sys.argv[2:] or ['cut', 'render', 'mix', 'cover', 'final']): {'cut': cut, 'render': render, 'mix': mix, 'cover': cover, 'final': final}[st]()
    print('DONE', sys.argv[1])
