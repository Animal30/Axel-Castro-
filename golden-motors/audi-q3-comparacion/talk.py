"""Audi Q3 blanco crema (manual) vs blanco tiza (automatica) - talking reels with Renzo and Alejandro (Golden Motors, 2026-12-14).
V=feed  Renzo full comparison (hook: Fiat Cronos), for the feed
V=reto  Renzo's challenge (km bajados -> te la llevas gratis) + km of each car, trial reel
V=ale   Alejandro "Sos amante de Audi? A falta de una, tenemos dos Audi Q3", trial reel
V=feed python3 talk.py cut|render|cover|final out.mp4      (footage and transcripts: see q3kit.py)"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'amarok-3'))
from q3kit import W, H, FPS, GRADE, src, src_fps, hook_title
import kit
from kit import glass_card, icon_car, icon_pin, back, F_CAP, GOLD, WHITE
from PIL import ImageDraw, ImageFilter
AUD = f'{HERE}/aud'
OUTRO = '/mnt/project-files/golden-motors/outro-logo/golden-motors-outro-girando-con-sonido.mp4'
T = lambda d: (None, None, d, 1.0)              # talking, in sync with its own audio
B = lambda c, s, d, sp=0.6: (c, s, d, sp)       # b-roll (60 fps source -> slow motion)

V = os.environ.get('V', 'feed')
CREMA = ('Q3 Blanco Crema', '2.0 TFSI · Quattro · 2013')
ADDR = ('Octavio Pinto 3181', 'Golden Motors · Córdoba')
VIDEOS = {
    'feed': dict(
        segs=[
            ('154922', 0.86, 4.42, [T(3.56)]),                                   # estas buscando un Fiat Cronos, mira lo que te podes subir con la misma plata
            ('154922', 5.10, 7.18, [T(2.08)]),                                   # tengo para presentarte dos Audi Q3
            ('154922', 7.74, 11.90, [T(1.38), B('153914', 0.25, 2.78)]),         # ano 2013, ambas motor | 2.0 turbo nafta, traccion integral (2.0T quattro badge)
            ('154922', 13.66, 16.60, [T(2.94)]),                                 # de mano izquierda tenemos la automatica y a la derecha
            ('154922', 17.12, 17.94, [T(0.82)]),                                 # la caja manual
            ('154922', 18.26, 19.82, [T(1.56)]),                                 # las dos en impecable estado
            ('155108', 1.18, 2.70, [T(1.52)]),                                   # mira, en el caso de la manual
            ('155108', 3.30, 4.46, [T(1.16)]),                                   # tiene tapizado de cuero
            ('155108', 4.98, 5.64, [T(0.66)]),                                   # con Alcantara
            ('155108', 6.22, 7.60, [T(1.38)]),                                   # freno de mano electrico
            ('155108', 8.58, 9.58, [B('153600', 4.3, 1.0, 0.8)]),                # tiene audio premium (radio + screen)
            ('155108', 9.78, 11.28, [T(1.50)]),                                  # tiene todos los comandos al volante
            ('155108', 11.72, 13.00, [T(1.28)]),                                 # tiene pantalla multimedia
            ('155108', 13.48, 14.60, [B('153702', 2.35, 1.12, 1.0)]),            # doble techo solar
            ('155108', 15.28, 16.68, [T(1.40)]),                                 # la verdad, un equipamiento
            ('155108', 17.04, 17.82, [T(0.78)]),                                 # excelente
            ('155210', 0.46, 1.46, [T(1.00)]),                                   # un detalle no menor
            ('155210', 1.88, 6.00, [T(4.12)]),                                   # esta Audi Q3 manual tiene 88.000 km, services oficiales
            ('155210', 6.00, 8.10, [B('153514', 3.6, 0.98), B('153944', 6.7, 1.12)]),   # pintura de fabrica | y cuatro cubiertas nuevas
            ('155210', 8.70, 11.26, [T(2.56)]),                                  # la verdad que es para aprovechar, no hay que hacerle nada
            ('155210', 11.50, 12.30, [T(0.80)]),                                 # nada de nada
            ('155300', 0.50, 1.86, [T(1.36)]),                                   # en el caso de esta Q3
            ('155300', 2.38, 3.42, [T(1.04)]),                                   # tiene tapizado de tela
            ('155300', 4.06, 6.44, [T(2.38)]),                                   # tiene un poco menos de equipamiento, como veran, no tiene techo
            ('155300', 7.10, 10.22, [T(3.12)]),                                  # pero tambien tiene pantalla multimedia, tiene audio premium
            ('155300', 10.64, 11.00, [T(0.36)]),                                 # pero
            ('155300', 11.72, 15.52, [B('155312', 0.3, 1.40), T(2.40)]),         # tiene la caja automatica | que hoy en dia es lo que la mayoria de la gente busca
            ('155446', 1.78, 6.46, [T(4.68)]),                                   # esta Q3 tiene 95.000 km, todos los servicios oficiales y unico dueno
            ('155446', 7.06, 10.52, [B('155632', 0.2, 3.46, 1.0)]),               # algo raro encontrar en un vehiculo con esta cantidad de anos, no? (blanca backing into the shop, Nahuel's pick 12-14; the showroom clip w155326 flickers)
            ('155446', 10.66, 11.96, [T(1.30)]),                                 # es ano 2013
            ('155514', 0.32, 4.96, [T(4.64)]),                                   # ya se que me van a decir que tienen los km bajados...
            ('155514', 5.24, 10.44, [T(5.20)]),                                  # hagamos una cosa, veni con tu mecanico... te la llevas gratis. Dale.
        ],
        # car cards only on the shots where Renzo stands next to the car (inside the cars his head is where the card goes)
        cards=lambda st, tot: [('Blanco Crema', '2.0 TFSI · Quattro · 2013', icon_car, st[16] + 0.1, st[18] - 0.15),
                               ('Blanco Tiza', 'S tronic · 2.0 TFSI · Quattro', icon_car, st[27] + 0.1, st[28] - 0.15),
                               (*ADDR, icon_pin, st[31] + 0.1, tot - 0.05)],
        cover=('154922', 9.0, 'CON LA PLATA DE UN CRONOS', 'AUDI Q3', None, 330), cover_zoom=(1.07, 1.0),
        music=('unhinged.wav', 0.0, 0.26)),
    'reto': dict(
        segs=[
            ('155514', 0.32, 4.96, [T(4.64)]),                                   # ya se que me van a decir que tienen los km bajados, que tienen pocos km
            ('155514', 5.24, 10.44, [T(5.20)]),                                  # hagamos una cosa... te la llevas gratis. Dale.
            ('155210', 0.46, 1.46, [T(1.00)]),                                   # un detalle no menor
            ('155210', 1.88, 6.00, [T(4.12)]),                                   # esta Audi Q3 manual tiene 88.000 km, services oficiales
            ('155210', 6.00, 8.10, [B('153514', 3.6, 0.98), B('153944', 6.7, 1.12)]),   # pintura de fabrica | y cuatro cubiertas nuevas
            ('155210', 8.70, 11.26, [T(2.56)]),                                  # la verdad que es para aprovechar, no hay que hacerle nada
            ('155210', 11.50, 12.30, [T(0.80)]),                                 # nada de nada
            ('155446', 1.10, 6.46, [T(5.36)]),                                   # en el caso de esta Q3, tiene 95.000 km, todos los servicios oficiales y unico dueno
            ('155446', 7.06, 10.52, [B('155632', 0.2, 3.46, 1.0)]),               # algo raro encontrar... (blanca backing into the shop, as in the feed)
            ('155446', 10.66, 11.96, [T(1.30)]),                                 # es ano 2013
        ],
        cards=lambda st, tot: [('Blanco Crema', 'Cuero y Alcántara · Techo de vidrio', icon_car, st[2] + 0.1, st[7] - 0.15),
                               ('Blanco Tiza', 'Caja automática S tronic', icon_car, st[7] + 1.45, st[9] - 0.1),
                               (*ADDR, icon_pin, st[9] + 0.05, tot - 0.05)],
        cover=('155514', 1.8, 'SI TIENE LOS KM BAJADOS', 'TE LA LLEVÁS GRATIS', None, 330),
        music=('m505.wav', 38.0, 0.26)),
    'ale': dict(
        segs=[
            ('154504', 0.86, 1.96, [T(1.10)]),                                   # sos amante de Audi?
            ('154602', 0.24, 2.82, [T(2.58)]),                                   # a falta de una, tenemos dos Audi Q3
            ('154602', 3.14, 6.44, [T(3.30)]),                                   # si te gusto la marca siempre, toda tu vida, y quisiste tener una SUV
            ('154602', 7.06, 7.60, [T(0.54)]),                                   # alemana
            ('154602', 8.42, 9.48, [T(1.06)]),                                   # aca tenemos hoy dos
            ('154602', 9.76, 10.62, [T(0.86)]),                                  # para presentarte (Nahuel 12-22: no pause after "dos", 0.28 s cut)
            ('154602', 11.94, 15.30, [T(1.24), B('153600', 0.3, 1.0), T(1.12)]),  # blanco cremita, es | caja manual con | un monton de opcionales
            ('154602', 16.06, 19.86, [B('153620', 1.2, 0.74), B('153702', 2.1, 1.10), B('153424', 0.3, 1.96)]),  # Alcantara | doble techo de vidrio | full LED, bixenon
            ('154602', 20.26, 22.40, [T(1.00), B('155312', 0.3, 1.14)]),         # y esta que tiene | caja automatica
            ('154602', 22.80, 25.24, [B('155632', 2.45, 1.20, 1.0), T(1.24)]),     # es la blanca tiza y | tiene el equipamiento estandar (blanca backing in, Nahuel's pick 12-14)
            ('154602', 25.50, 28.80, [T(3.30)]),                                 # super equipadas las dos de fabrica, o sea, son autos que no vienen base
        ],
        cards=lambda st, tot: [(*ADDR, icon_pin, st[10] + 0.1, tot - 0.05)],
        cover=('154602', 10.0, 'A FALTA DE UNA', 'DOS AUDI Q3', None, 330),
        music=('dreamin.wav', 0.0, 0.24)),
}
CFG = VIDEOS[V]; SEGS = CFG['segs']
def check():
    for c, a, b, ps in SEGS: assert abs(sum(p[2] for p in ps) - (b - a)) < 0.02, (c, a, b, sum(p[2] for p in ps))
check()
def nfr(d): return round(d * FPS)
def seg_len(s): return sum(nfr(p[2]) for p in s[3]) / FPS
def starts():
    t, out = 0, []
    for s in SEGS: out.append(t); t += seg_len(s)
    return out, t

def plan():
    """every video piece with its source, start, speed and zoom; same-clip jump cuts alternate a slight punch-in."""
    out, prev = [], None
    for si, (c, a, b, ps) in enumerate(SEGS):
        off = 0.0
        for pi, (pc, s0, d, sp) in enumerate(ps):
            clip, st = (c, a + off) if pc is None else (pc, s0)
            z = 1.0
            if pc is None and prev and prev['talk'] and prev['clip'] == clip and pi == 0: z = 1.0 if prev['z'] != 1.0 else 1.08
            cut_fx = prev is None or prev['clip'] != clip or not (pc is None and prev['talk'])
            out.append(dict(si=si, pi=pi, clip=clip, st=st, d=d, sp=sp, z=z, talk=pc is None, flash=cut_fx and prev is not None))
            prev = out[-1]; off += d
    return out

def cut():
    os.makedirs('p', exist_ok=True); vl, al = [], []
    redo = os.environ.get('REDO'); redo = set(int(x) for x in redo.split(',')) if redo else None
    for k, p in enumerate(plan()):
        out = f'p/v{k:03d}.mp4'; vl.append(out)
        if redo is not None and k not in redo: continue
        slow = f',minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1' if src_fps(p['clip']) == 30 and p['sp'] < 0.95 else f',fps={FPS}'
        zoom = '' if p['z'] == 1.0 else f",crop=iw/{p['z']}:ih/{p['z']}:(iw-iw/{p['z']})/2:(ih-ih/{p['z']})*0.42,scale={W}:{H}:flags=lanczos"
        vf = f"setpts=(PTS-STARTPTS)/{p['sp']}{slow},scale={W}:{H}:flags=lanczos{zoom},{GRADE},format=yuv420p"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f"{p['st']:.3f}", '-t', f"{p['d'] * p['sp'] + 0.3:.3f}", '-i', src(p['clip']), '-an', '-vf', vf, '-frames:v', str(nfr(p['d'])),
                        '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', out], check=True)
    for si, (c, a, b, ps) in enumerate(SEGS):
        dur = seg_len(SEGS[si]); out = f'p/a{si:02d}.wav'; al.append(out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{AUD}/o{c}.wav', '-af',
                        f'atrim={a}:{a + dur},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={dur - 0.04:.3f}:d=0.04,apad,atrim=0:{dur}',
                        '-ar', '48000', '-ac', '2', out], check=True)
    open('p/v.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in vl))
    open('p/a.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in al))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/v.txt', '-c', 'copy', 'cutv.mp4'], check=True)
    for p in al:                                   # even out the two speakers / takes
        x, sr = sf.read(p); act = np.abs(x).mean(1) > 0.01
        if act.any(): x = x * (0.08 / np.sqrt((x[act] ** 2).mean())); sf.write(p, np.clip(x, -1, 1), sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/a.txt', 'voice_raw.wav'], check=True)
    x, sr = sf.read('voice_raw.wav'); act = np.abs(x).mean(1) > 0.01; r = np.sqrt((x[act] ** 2).mean())
    g = min(10 ** (-20 / 20) / r, 0.95 / np.abs(x).max()); sf.write('voice.wav', x * g, sr, subtype='PCM_24'); print('voice gain', round(g, 3))

FIX = {'"service"': 'services', 'service': 'services', 'prémium': 'premium', 'escanea': 'escaneá', 'bi-xenón': 'bixenón', 'Super': 'Súper',
       'kilómetros': 'km', 'led': 'LED'}
MULTI = [(['88', '000', 'km'], '88.000 km'), (['95', '000', 'kilómetros'], '95.000 km'), (['o', 'sea'], None)]
DROP = {'bueno', 'eh', 'digamos'}
PUNCT = '¿?¡!.,:;"'
def clean(t):
    t = t.replace(',', '').replace(';', '').replace(':', '').replace('"', '')
    return re.sub(r'(?<!\d)\.|\.(?!\d)', '', t)
def words():
    st, _ = starts(); out = []
    for (c, a, b, ps), t0 in zip(SEGS, st):
        ws = [w for w in json.load(open(f'{AUD}/el{c}.json'))['words'] if w['type'] == 'word']
        ws = [w for w in ws if w['end'] > a + 0.05 and w['start'] < b - 0.05]
        i = 0
        while i < len(ws):
            w = ws[i]; txt = w['text']; base = txt.strip(PUNCT).lower()
            hit = None
            for pat, rep in MULTI:
                seq = [x['text'].strip(PUNCT).lower() for x in ws[i:i + len(pat)]]
                if seq == pat: hit = (len(pat), rep); break
            if hit:
                n, rep = hit; e = ws[i + n - 1]; brk = e['text'].rstrip('"')[-1:] in '.?!,:' or i + n - 1 == len(ws) - 1
                if rep is None:
                    if brk and out: out[-1][3] = True
                else: out.append([t0 + max(w['start'], a) - a, t0 + min(e['end'], b) - a, rep, brk])
                i += n; continue
            if base in DROP:
                if out and txt.rstrip('"')[-1:] in '.?!,': out[-1][3] = True
                i += 1; continue
            brk = txt.rstrip('"')[-1:] in '.?!,:' or i == len(ws) - 1
            core = txt.strip(PUNCT); txt = txt.replace(core, FIX.get(core, core))
            out.append([t0 + max(w['start'], a) - a, t0 + min(w['end'], b) - a, clean(txt), brk]); i += 1
    return out

FUNC = {'un', 'una', 'la', 'las', 'el', 'los', 'de', 'del', 'y', 'a', 'con', 'en', 'que', 'te', 'tu', 'esta', 'este', 'por',
        'para', 'no', 'me', 'se', 'lo', 'al', 'su', 'sus', 'o'}
SOFT = {'tiene', 'tenemos', 'hay', 'es', 'son'}
COH = {('blanca', 'tiza'), ('pantalla', 'multimedia'), ('caja', 'automática'), ('caja', 'manual'), ('equipamiento', 'estándar'),
       ('techo', 'solar'), ('no', 'hay'), ('km', 'bajados'), ('audio', 'premium'), ('fiat', 'cronos'), ('audi', 'q3')}
def _gcost(g, last, nxt=None):
    n = len(g); chars = sum(len(w[2]) for w in g) + n - 1
    c = 0.0
    if n > 5 or chars > 21: c += 100
    if nxt is not None and (g[-1][2].strip('¿?¡!').lower(), nxt[2].strip('¿?¡!').lower()) in COH: c += 8
    end = g[-1][2].strip('¿?¡!').lower()
    if not last and end in FUNC: c += 10
    if not last and end in SOFT: c += 3
    if n == 1 and len(g[0][2]) < 6 and not last: c += 4
    if n == 1: c += 2
    return c + 0.3 * (chars - 14) ** 2 / 12
def schunk(ws):
    """split each spoken phrase into caption groups of 1-4 words; avoids ending a group on an article/preposition."""
    phrases, cur = [], []
    for w in ws:
        cur.append(w[:3])
        if w[3]: phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    gs = []
    for p in phrases:
        n = len(p); best = [0.0] + [1e9] * n; back = [0] * (n + 1)
        for j in range(1, n + 1):
            for i in range(max(0, j - 4), j):
                c = best[i] + _gcost(p[i:j], j == n, p[j] if j < n else None)
                if c < best[j]: best[j], back[j] = c, i
        cuts, j = [], n
        while j > 0: cuts.append((back[j], j)); j = back[j]
        gs += [p[i:j] for i, j in reversed(cuts)]
    return gs

CAP_Y = int(os.environ.get('CAPY', 1290))
def draw_caption(img, groups, t):
    """kit.draw_caption with a wider line (up to ~960 px) so 3-4 word groups stay on one line."""
    g = next((g for g in groups if g[0][0] - 0.05 <= t <= g[-1][1] + 0.12), None)
    if g is None: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    words = [w[2].upper().strip('.,;:') for w in g]
    sp = 22; widths = [d.textlength(w, font=F_CAP) for w in words]
    lines, cur_ln, cur_w = [], [], 0
    for i, wd in enumerate(widths):
        add = wd + (sp if cur_ln else 0)
        if cur_ln and cur_w + add > 960: lines.append(cur_ln); cur_ln, cur_w = [i], wd
        else: cur_ln.append(i); cur_w += add
    if cur_ln: lines.append(cur_ln)
    pop = back((t - g[0][0] + 0.05) / 0.18)
    cur = max([i for i in range(len(g)) if g[i][0] - 0.03 <= t] or [-1])
    y = CAP_Y - (len(lines) - 1) * 45
    for ln in lines:
        lw = sum(widths[i] for i in ln) + sp * (len(ln) - 1); x = W / 2 - lw / 2
        for i in ln:
            d.text((x, y), words[i], font=F_CAP, fill=(GOLD if i == cur else WHITE) + (255,), stroke_width=7, stroke_fill=(0, 0, 0, 255))
            x += widths[i] + sp
        y += 90
    sh = lay.filter(ImageFilter.GaussianBlur(10)); sa = np.array(sh)[..., 3] * 0.55
    s = 0.85 + 0.15 * pop
    if s != 1:
        lay = lay.resize((int(W * s), int(H * s)), Image.BICUBIC)
        nl = Image.new('RGBA', (W, H)); nl.paste(lay, (int(W / 2 - W * s / 2), int(CAP_Y + 40 - (CAP_Y + 40) * s))); lay = nl
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(Image.fromarray(sa.astype(np.uint8)))
    img.alpha_composite(shadow); img.alpha_composite(lay)

def render():
    ws = words(); groups = schunk(ws); st, total = starts(); cards = CFG['cards'](st, total)
    print(' | '.join(' '.join(w[2] for w in g) for g in groups)); n = int(round(total * FPS))
    flashes, t = [], 0.0
    for p in plan():
        if p['flash']: flashes.append(t)
        t += nfr(p['d']) / FPS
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
        fl = [f for f in flashes if f <= t + 1e-6 and t - f < 0.18]
        if fl:                                           # soft light flash when the shot changes
            k = 1 - (t - fl[-1]) / 0.18; arr = arr * (1 - 0.22 * k) + 255 * 0.22 * k
        img = Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
        for title, sub, ic, t0, t1 in cards: glass_card(img, W / 2, 330, title, sub, ic, t, t0, t1, accent_title=True)
        draw_caption(img, groups, t); out = img.convert('RGB')
        if only: out.save(f'chk_{i:04d}.jpg', quality=85)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait(); print('total', round(total, 2))

def cover():
    c, t, top, big, sub, y = CFG['cover']; y = int(os.environ.get('CY', y)); t = float(os.environ.get('CT', t))
    z = float(os.environ.get('CZ', CFG.get('cover_zoom', (1.0, 0.5))[0])); ax = float(os.environ.get('CXF', CFG.get('cover_zoom', (1.0, 0.5))[1]))
    crop = '' if z == 1.0 else f'crop=iw/{z}:ih/{z}:(iw-iw/{z})*{ax}:(ih-ih/{z})*0.5,'     # slight zoom keeps a half-cut badge out of the frame
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', src(c), '-frames:v', '1',
                                   '-vf', f'{crop}scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    lay, bot = hook_title(top, big, sub, y=y, big_size=int(os.environ.get('CS', 200)))
    img.alpha_composite(lay); img.convert('RGB').save('portada.png'); print('title bottom', bot)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'portada.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '0.5', '-r', str(FPS),
                    '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'], check=True)

def mix():
    mf, m0, mg = CFG['music']; mf = os.environ.get('MUS', f'{HERE}/mus/{mf}'); m0 = float(os.environ.get('MUS0', m0)); mg = float(os.environ.get('MUSG', mg))
    v, sr = sf.read('voice.wav'); m, msr = sf.read(mf); assert msr == sr, (msr, sr)
    if m.ndim == 1: m = np.stack([m, m], 1)
    n = len(v); mm = m[int(m0 * sr):int(m0 * sr) + n]
    if len(mm) < n: mm = np.concatenate([mm, np.zeros((n - len(mm), 2))])
    act = uniform_filter1d(np.abs(v).mean(1), int(0.25 * sr)); vad = uniform_filter1d((act > 0.01).astype(float), int(0.3 * sr))
    vr = np.sqrt((v[np.abs(v).mean(1) > 0.01] ** 2).mean())
    mr = np.sqrt(uniform_filter1d((mm ** 2).mean(1), int(3 * sr)) + 1e-9)       # follow the song's own loudness, so quiet intros are not lost
    t = np.arange(n) / sr; total = n / sr
    g = mg * vr / np.maximum(mr, 0.35 * mr.max()) * 10 ** (-3 * vad / 20) * np.clip(t / 0.6, 0, 1) * np.clip((total - t) / 1.2, 0, 1)
    y = v + mm * g[:, None]; y *= min(1, 0.95 / np.abs(y).max()); sf.write('mix.wav', y, sr, subtype='PCM_16')

def final(out):
    mix()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'body.mp4', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', 'body_a.mp4'], check=True)
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[2:v]setsar=1,fps=30,scale=1080:1920[o];[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          "[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0:enable='lt(t,1.3)'[oa];[c][ca][b][ba][o][oa]concat=n=3:v=1:a=1[v][a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', 'body_a.mp4', '-i', OUTRO, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)

if __name__ == '__main__':
    os.makedirs(f'{HERE}/gen_{V}', exist_ok=True); os.chdir(f'{HERE}/gen_{V}'); a = sys.argv[1]
    if a == 'final': final(sys.argv[2])
    elif a == 'words': print(' | '.join(' '.join(w[2] for w in g) for g in schunk(words()))); print(starts()[1])
    else: {'cut': cut, 'render': render, 'cover': cover}[a]()
