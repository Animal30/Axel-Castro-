"""Las 3 Amarok (V6 258 CV, 180 CV 4x4, Trendline 140 CV) - Alejandro presentation. python3 pw.py cut|render|cover|final out"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
from kit import W, H, FPS, GOLD, WHITE, glass_card, draw_caption, chunk, icon_car, icon_pin
from title_style import title_layer
RAW = f'{HERE}/raw'; AUD = f'{HERE}/aud'
OUTRO = '/mnt/project-files/golden-motors/outro-logo/golden-motors-outro-girando-con-sonido.mp4'
GRADE = 'eq=contrast=1.07:saturation=1.08:gamma=1.04,colorbalance=rs=0.01:bs=-0.01:rh=0.02:bh=-0.02,vignette=PI/8'
# segment: (clip, a, b, video pieces [(clip, src_start or None=sync, dur, speed)])
T = lambda d: (None, None, d, 1.0)            # talking, in sync with the audio
B = lambda c, s, d, sp=0.6: (c, s, d, sp)     # b-roll (60 fps source -> slow motion)
SEGS = [
    ('18', 0.35, 3.45, [T(3.1)]),                                    # la famosa Triturbo del manicero (hook)
    ('17', 1.50, 4.00, [T(2.5)]),                                    # estas buscando Amarok y te encontraste con este reel (hook)
    ('17', 4.55, 9.50, [T(4.95)]),                                   # aca te podemos mostrar una de 180, una de 258 caballos
    ('17', 9.95, 10.50, [T(0.55)]),                                  # y esta
    ('17', 12.28, 13.76, [B('02', 0.3, 1.48)]),                      # que es de 140 caballos
    ('18', 3.58, 5.15, [T(1.57)]),                                   # aca la tenes mira una V6
    ('18', 5.20, 9.60, [B('01', 9.6, 2.2), T(2.2)]),                 # primera mano, 56 mil km, todos los servicios oficiales
    ('18', 9.90, 12.90, [T(3.0)]),                                   # es la version Comfortline, no vas a encontrar una mejor
    ('18', 13.40, 15.50, [B('14', 0.0, 2.1)]),                       # la verdad esta esta impecable
    ('19', 0.50, 3.35, [T(2.85)]),                                   # si es mucho una V6 y buscas algo mas tranqui
    ('19', 3.35, 6.55, [B('22', 0.4, 3.2)]),                         # aca tenes una de 180, 180 caballos
    ('19', 7.15, 9.70, [T(2.55)]),                                   # es 4x4 y caja manual
    ('19', 9.95, 13.75, [B('14', 4.2, 1.9), T(1.9)]),                # tambien Comfortline y la tenemos en muy buen precio
    ('21', 3.10, 5.55, [T(2.45)]),                                   # estas buscando tu primera Amarok, esta es la ideal
    ('21', 5.70, 6.65, [B('15', 1.2, 0.95)]),                        # es la entrada de gama
    ('21', 10.95, 12.70, [B('13', 3.4, 1.75)]),                      # tiene 198.000 km
    ('21', 16.20, 20.40, [T(4.2)]),                                  # el precio es un regalo, 26 millones y medio
    ('19', 16.50, 18.05, [B('04', 4.6, 1.55)]),                      # podemos tomarte muy bien el usado
    ('19', 18.89, 19.62, [B('04', 5.53, 0.73)]),                     # escribinos
    ('19', 20.15, 21.60, [T(1.45)]),                                 # estamos online 24 horas
]
def check():
    for c, a, b, ps in SEGS: assert abs(sum(p[2] for p in ps) - (b - a)) < 0.02, (c, a, b, sum(p[2] for p in ps))
check()
def nfr(d): return round(d * FPS)
def seg_len(s): return sum(nfr(p[2]) for p in s[3]) / FPS
def starts():
    t, out = 0, []
    for s in SEGS: out.append(t); t += seg_len(s)
    return out, t

def cut():
    os.makedirs('p', exist_ok=True); vl, al = [], []
    for si, (c, a, b, ps) in enumerate(SEGS):
        off = 0.0
        for pi, (pc, s0, d, sp) in enumerate(ps):
            src, st = (c, a + off) if pc is None else (pc, s0)
            out = f'p/v{si:02d}_{pi}.mp4'; vl.append(out)
            vf = f"trim={st}:{st + d * sp + 0.2},setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:flags=lanczos,{GRADE},format=yuv420p"
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/a{src}.mp4', '-an', '-vf', vf, '-frames:v', str(nfr(d)),
                            '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', out], check=True)
            off += d
        dur = seg_len(SEGS[si]); out = f'p/a{si:02d}.wav'; al.append(out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{AUD}/o{c}.wav', '-af',
                        f'atrim={a}:{a + dur},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={dur - 0.04:.3f}:d=0.04,apad,atrim=0:{dur}',
                        '-ar', '48000', '-ac', '2', out], check=True)
    open('p/v.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in vl))
    open('p/a.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in al))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/v.txt', '-c', 'copy', 'cutv.mp4'], check=True)
    for p in al:
        x, sr = sf.read(p); act = np.abs(x).mean(1) > 0.01
        if act.any(): x = x * (0.08 / np.sqrt((x[act] ** 2).mean())); sf.write(p, np.clip(x, -1, 1), sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/a.txt', 'voice_raw.wav'], check=True)
    # level: one static gain to about -16 LUFS-ish, peak safe
    x, sr = sf.read('voice_raw.wav'); act = np.abs(x).mean(1) > 0.01; r = np.sqrt((x[act] ** 2).mean())
    g = min(10 ** (-20 / 20) / r, 0.95 / np.abs(x).max()); sf.write('voice.wav', x * g, sr, subtype='PCM_24'); print('voice gain', g)

FIX = {'Chateá': 'Chateá', 'service': 'services', '"service"': 'services', 'kilómetros': 'km', '140': '140'}
DROP = {'bueno', 'eh', 'eh,', 'creo'}
MULTI = [(['tri', 'turbo'], 'Triturbo'), (['doscientos', 'cincuenta', 'y', 'ocho'], '258'), (['cincuenta', 'y', 'seis', 'mil'], '56 mil'), (['ciento', 'ochenta'], '180'), (['ciento', 'cuarenta'], '140')]
def words():
    st, _ = starts(); out = []
    for (c, a, b, ps), t0 in zip(SEGS, st):
        ws = [w for w in json.load(open(f'{AUD}/el{c}.json'))['words'] if w['type'] == 'word']
        ws = [w for w in ws if w['end'] > a + 0.05 and w['start'] < b - 0.05]
        i = 0
        while i < len(ws):
            w = ws[i]; txt = w['text']; base = txt.strip('¿?¡!.,:;"').lower()
            if base in DROP:
                if out and txt.rstrip('"')[-1:] in '.?!,': out[-1][3] = True
                i += 1; continue
            if base == '198' and i + 1 < len(ws) and ws[i + 1]['text'].strip('.,') == '000':
                out.append([t0 + w['start'] - a, t0 + ws[i + 1]['end'] - a, '198.000', i + 1 == len(ws) - 1]); i += 2; continue
            if base == '26' and i + 1 < len(ws) and ws[i + 1]['text'].startswith('millones'):
                out.append([t0 + w['start'] - a, t0 + ws[i + 1]['end'] - a, '26 millones', i + 1 == len(ws) - 1]); i += 2; continue
            if base == 'tú': i += 1; continue
            hit = None
            for pat, rep in MULTI:
                seq = [x['text'].strip('¿?¡!.,:;"').lower() for x in ws[i:i + len(pat)]]
                if seq == pat: hit = (len(pat), rep); break
            if hit:
                n, rep = hit; e = ws[i + n - 1]
                out.append([t0 + w['start'] - a, t0 + min(e['end'], b) - a, rep, e['text'].rstrip('"')[-1:] in '.?!,' or i + n - 1 == len(ws) - 1]); i += n; continue
            brk = txt.rstrip('"')[-1:] in '.?!,' or i == len(ws) - 1
            core = txt.strip('¿?¡!.,:;"'); txt = txt.replace(core, FIX.get(core, core)).replace('"', '').replace(':', '')
            out.append([t0 + max(w['start'], a) - a, t0 + min(w['end'], b) - a, txt, brk]); i += 1
    for w in out: w[2] = w[2].replace(',', '').replace('.', '').replace('"', '') if w[2] not in ('198.000',) else w[2]
    return out

def schunk(ws, maxw=3):
    phrases, cur = [], []
    for w in ws:
        cur.append(w[:3])
        if w[3]: phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    gs = []
    for p in phrases:
        k = -(-len(p) // maxw); base, extra = divmod(len(p), k); j = 0
        for q in range(k):
            m = base + (1 if q < extra else 0); gs.append(p[j:j + m]); j += m
    return gs

def render():
    ws = words(); groups = schunk(ws); st, total = starts()
    cards = [('VW Amarok 3.0 V6', '258 CV · Diésel · 2022', icon_car, st[6] + 0.1, st[7] - 0.1),
             ('VW Amarok 2.0 TDI', 'Comfortline · Diésel · 2021', icon_car, st[10] + 0.1, st[11] - 0.1),
             ('VW Amarok Trendline', '2.0 TDI · 4x2 · Manual', icon_car, st[14] + 0.1, st[16] - 0.1),
             ('Octavio Pinto 3181', 'Golden Motors · Córdoba', icon_pin, st[17] + 0.1, total - 0.05)]
    print(' '.join(w[2] for w in ws)); n = int(round(total * FPS))
    cuts = []
    for s0, s in zip(st, SEGS):
        t = s0
        for p in s[3]: cuts.append((t, p[0] is not None)); t += nfr(p[2]) / FPS
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cutv.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    for i in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = i / FPS
        if only and i not in only: enc.stdin.write(raw); continue
        arr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        ct = max(c for c in cuts if c[0] <= t + 1e-6)
        if ct[0] > 0 and t - ct[0] < 0.18:                      # soft light flash on every cut
            k = 1 - (t - ct[0]) / 0.18; arr = arr * (1 - 0.22 * k) + 255 * 0.22 * k
        img = Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
        for title, sub, ic, t0, t1 in cards: glass_card(img, W / 2, 330, title, sub, ic, t, t0, t1, accent_title=True)
        draw_caption(img, groups, t); out = img.convert('RGB')
        if only: out.save(f'chk_{i:04d}.jpg', quality=85)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait(); print('total', total)

COVER = (os.environ.get('CC', '21'), float(os.environ.get('CT', '3.0'))); COVER_Y = int(os.environ.get('CY', '300')); COVER_OUT = os.environ.get('CO', 'cover')
def cover():
    c, t = COVER
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', f'{RAW}/a{c}.mp4', '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(f'{HERE}/fonts/BarlowCondensed-SemiBold.ttf', 46); s = os.environ.get('CK', ''); tr = 16
    wl = [d.textlength(ch, font=f) for ch in s]; x = W / 2 - (sum(wl) + tr * (len(s) - 1)) / 2; y = COVER_Y - 70
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); xx = x
    for ch, w in zip(s, wl): sd.text((xx, y), ch, font=f, fill=(0, 0, 0, 170), stroke_width=3, stroke_fill=(0, 0, 0, 170)); xx += w + tr
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    for ch, w in zip(s, wl): d.text((x, y), ch, font=f, fill=(255, 255, 255, 255)); x += w + tr
    tl, bot = title_layer(W, H, os.environ.get('CB', 'VOLKSWAGEN'), os.environ.get('CM', 'AMAROK'), y=COVER_Y, max_w=800, size=190, brand_size=60)
    img.alpha_composite(tl); img.convert('RGB').save(f'{COVER_OUT}.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{COVER_OUT}.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '0.5', '-r', str(FPS),
                    '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', f'{COVER_OUT}.mp4'], check=True)

MUS = os.environ.get('MUS', f'{HERE}/mus/yahyah.wav'); MUS0 = float(os.environ.get('MUS0', '0')); MUSG = float(os.environ.get('MUSG', '0.28'))
def mix():
    v, sr = sf.read('voice.wav'); m, msr = sf.read(MUS); assert msr == sr
    if m.ndim == 1: m = np.stack([m, m], 1)
    n = len(v); mm = m[int(MUS0 * sr):int(MUS0 * sr) + n]
    act = uniform_filter1d(np.abs(v).mean(1), int(0.25 * sr)); vad = uniform_filter1d((act > 0.01).astype(float), int(0.3 * sr))
    vr = np.sqrt((v[np.abs(v).mean(1) > 0.01] ** 2).mean()); mr = np.sqrt((mm ** 2).mean())
    t = np.arange(n) / sr; total = n / sr
    g = MUSG * vr / mr * 10 ** (-3 * vad / 20) * np.clip(t / 1.0, 0, 1) * np.clip((total - t) / 1.5, 0, 1)
    y = v + mm * g[:, None]; y *= min(1, 0.95 / np.abs(y).max()); sf.write('mix.wav', y, sr, subtype='PCM_16')

def final(out):
    mix()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'body.mp4', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'body_a.mp4'], check=True)
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[2:v]setsar=1,fps=30,scale=1080:1920[o];[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          "[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0:enable='lt(t,1.3)'[oa];[c][ca][b][ba][o][oa]concat=n=3:v=1:a=1[v][a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', 'body_a.mp4', '-i', OUTRO, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)

if __name__ == '__main__':
    os.makedirs(f'{HERE}/gen', exist_ok=True); os.chdir(f'{HERE}/gen'); a = sys.argv[1]
    if a == 'final': final(sys.argv[2])
    elif a == 'words': print(' | '.join(f'{w[2]}@{w[0]:.2f}' for w in words()), starts())
    else: {'cut': cut, 'render': render, 'cover': cover}[a]()
