"""CarMax consignacion en el estilo del video de referencia (dentista): orador a pantalla completa con captions chicas
al pecho (palabra clave naranja con brillo y barrido de luz), imagenes IA a pantalla completa con paneles de texto
cinetico inclinados, collage y transiciones con desenfoque. Usa cut.mov de cons_talk (voz) sin captions.
WORK=<dir con cut.mov> AI=<dir con key/showroom/photos/chat/hand .png> python3 cons_ref.py [t0 t1]  -> body.mp4 (o frames de prueba)"""
import os, sys, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FD = f'{HERE}/../../golden-motors/fonts'
ORANGE = (238, 120, 14); WHITE = (255, 255, 255)
def font(sz, w='ExtraBold'): return ImageFont.truetype(f'{FD}/BarlowCondensed-{w}.ttf', sz)
SCR = '/tmp/claude-0/-home-user/74e478c3-632a-51d9-acc1-5b85b595e003/scratchpad'
AI = os.environ.get('AI', f'{SCR}/cons/ai')

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

# ---------- guion de edicion (segundos del cuerpo) ----------
# kind: sp = orador; im = imagen IA; col = collage
SEGS = [
 dict(a=0.00, b=1.55, k='sp', kw={'vender', 'auto'}),
 dict(a=1.55, b=2.80, k='im', img='key', zoom=(1.12, 1.0), pan=(0.0, 0.0), panels=[
     dict(t=['FORMA', 'SEGURA'], cy=1180, rot=-4, c=[WHITE, ORANGE], at=0.00),
     dict(t=['Y CONFIABLE'], cy=1420, rot=3, c=[WHITE], at=0.45)]),
 dict(a=2.80, b=4.60, k='im', img='showroom', zoom=(1.0, 1.10), pan=(0.0, 0.0), panels=[
     dict(t=['DEJANOS TU AUTO'], cy=420, rot=-3, c=[WHITE], at=0.0),
     dict(t=['EN', 'CARMAX'], cy=1380, rot=4, c=[WHITE, ORANGE], at=0.5)]),
 dict(a=4.60, b=8.00, k='sp', kw={'físicas', 'virtuales', 'simple'}),
 dict(a=8.00, b=9.60, k='sp', kw={'física'}),
 dict(a=9.60, b=11.90, k='im', img='hand', zoom=(1.10, 1.0), pan=(-0.03, 0.0), panels=[
     dict(t=['NOS TRAÉS', 'TU AUTO'], cy=420, rot=-4, c=[WHITE, ORANGE], at=0.0),
     dict(t=['Y NOSOTROS', 'NOS ENCARGAMOS'], cy=1400, rot=3, c=[WHITE, ORANGE], at=1.0)]),
 dict(a=11.90, b=13.97, k='col', panels=[
     dict(t=['MARKETING', 'Y VENTA'], cy=960, rot=-3, c=[WHITE, ORANGE], at=0.25, card=True)]),
 dict(a=13.97, b=15.90, k='sp', kw={'virtual'}),
 dict(a=15.90, b=19.00, k='im', img='photos', zoom=(1.0, 1.10), pan=(0.0, 0.0), panels=[
     dict(t=['SOLO ENVIÁS'], cy=330, rot=-3, c=[WHITE], at=0.2),
     dict(t=['TUS', 'FOTOS'], cy=1420, rot=4, c=[ORANGE, WHITE], at=1.5)]),
 dict(a=19.00, b=20.00, k='sp', kw={'todo'}),
 dict(a=20.00, b=21.95, k='im', img='chat', zoom=(1.10, 1.0), pan=(0.0, 0.0), panels=[
     dict(t=['MANDANOS', 'UN MENSAJE'], cy=330, rot=-3, c=[WHITE, ORANGE], at=0.0)]),
 dict(a=21.95, b=23.44, k='sp', kw={'asesoramos'}),
]
TRANS = 0.11

def words():
    out = []
    for w in json.load(open(os.environ.get('WORDS', f'{SCR}/cons/words.json'))): out.append(w)
    return out

# ---------- imagenes ----------
_img = {}
def load(name):
    if name not in _img:
        im = Image.open(f'{AI}/{name}.png').convert('RGB'); s = max(W * 1.2 / im.width, H * 1.2 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        _img[name] = im
    return _img[name]
def kenburns(name, u, zoom, pan):
    im = load(name)
    z = zoom[0] + (zoom[1] - zoom[0]) * ease(u)
    fit = min(im.width / W, im.height / H)          # frame px -> source px at zoom 1 (covers frame)
    cw, ch = W * fit / z, H * fit / z
    cx = im.width / 2 + pan[0] * im.width * (u - 0.5) * 2; cy = im.height / 2 + pan[1] * im.height * (u - 0.5) * 2
    cx = min(max(cx, cw / 2), im.width - cw / 2); cy = min(max(cy, ch / 2), im.height - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.resize((W, H), Image.BICUBIC, box=box)

# ---------- collage ----------
def tile(name, w, h, rot):
    im = load(name); fit = max(w / im.width, h / im.height); im2 = im.resize((round(im.width * fit), round(im.height * fit)), Image.LANCZOS)
    l = (im2.width - w) // 2; t = (im2.height - h) // 2; im2 = im2.crop((l, t, l + w, t + h))
    b = 10; card = Image.new('RGBA', (w + 2 * b, h + 2 * b), (255, 255, 255, 255)); card.paste(im2, (b, b))
    return card.rotate(rot, expand=True, resample=Image.BICUBIC)
_col = {}
def collage(u):
    spec = [('showroom', 520, 700, -5, 120, 360), ('key', 460, 600, 4, 870, 330), ('hand', 470, 620, 3, 150, 1080),
            ('photos', 500, 660, -3, 900, 1020), ('chat', 470, 600, -4, 190, 1600), ('showroom', 480, 600, 5, 880, 1640)]
    bg = Image.new('RGB', (W, H), (14, 12, 12)); bg = bg.convert('RGBA')
    for i, (n, w, h, r, x, y) in enumerate(spec):
        k = (n, w, h, r)
        if k not in _col: _col[k] = tile(n, w, h, r)
        c = _col[k]; e = ease((u * 2.2 - i * 0.12))
        dx = (1 - e) * (-1 if i % 2 else 1) * 500; sc = 1 + 0.05 * u
        cc = c if sc == 1 else c.resize((round(c.width * sc), round(c.height * sc)), Image.BICUBIC)
        bg.alpha_composite(cc, (round(x - cc.width / 2 + dx), round(y - cc.height / 2)))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 90)); bg.alpha_composite(dark)
    return bg.convert('RGB')

# ---------- paneles de texto cinetico ----------
_pan = {}
def panel_img(p):
    key = json.dumps([p['t'], p['cy'], p['rot'], [list(c) for c in p['c']], p.get('card')])
    if key in _pan: return _pan[key]
    lines = p['t']; sizes = [min(210, int(1000 / max(1, max(font(100).getlength(l) for l in lines) / 100))) for _ in lines]
    sz = min(sizes + [210]); f = font(sz); lh = int(sz * 0.92)
    wmax = max(f.getlength(l) for l in lines); Wd = int(wmax + 160); Hd = lh * len(lines) + 120
    lay = Image.new('RGBA', (Wd + 200, Hd + 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 100, 100
    if p.get('card'):
        d.rounded_rectangle((ox, oy, ox + Wd, oy + Hd), 28, fill=(10, 8, 8, 215), outline=(255, 255, 255, 230), width=5)
    else:
        sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle((ox, oy, ox + Wd, oy + Hd), 28, fill=(0, 0, 0, 120)); lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    for i, ln in enumerate(lines):
        col = p['c'][i % len(p['c'])]; x = ox + Wd / 2 - f.getlength(ln) / 2; y = oy + 50 + i * lh
        glow = Image.new('RGBA', lay.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.text((x, y), ln, font=f, fill=(0, 0, 0, 255), stroke_width=12, stroke_fill=(0, 0, 0, 255))
        lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
        d.text((x, y), ln, font=f, fill=col + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        if col == ORANGE:
            g2 = Image.new('RGBA', lay.size, (0, 0, 0, 0)); ImageDraw.Draw(g2).text((x, y), ln, font=f, fill=ORANGE + (255,))
            a = np.array(g2.filter(ImageFilter.GaussianBlur(22))); a[..., 3] = (a[..., 3] * 0.8).astype(np.uint8)
            lay.alpha_composite(Image.fromarray(a))
            d = ImageDraw.Draw(lay)
            d.text((x, y), ln, font=f, fill=col + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 255))
    lay = lay.rotate(p['rot'], expand=True, resample=Image.BICUBIC)
    _pan[key] = lay; return lay
def draw_panel(img, p, t):
    u = (t - p['at']) / 0.34
    if u <= 0: return
    lay = panel_img(p); e = ease(u)
    if e < 1:   # barrido de izquierda a derecha + leve escala
        a = np.array(lay); xs = np.linspace(0, 1, lay.width)[None, :]
        m = np.clip((e * 1.35 - xs) / 0.35, 0, 1); a[..., 3] = (a[..., 3] * m).astype(np.uint8); lay = Image.fromarray(a)
        s = 1.12 - 0.12 * e; lay = lay.resize((round(lay.width * s), round(lay.height * s)), Image.BICUBIC)
    img.alpha_composite(lay, (round(W / 2 - lay.width / 2), round(p['cy'] - lay.height / 2)))

# ---------- captions del orador ----------
F_N = font(84, 'ExtraBold'); F_K = font(112, 'ExtraBold')
def clean(w): return w.strip('¿?¡!.,;:').strip()
def phrases(ws, a, b):
    sel = [w for w in ws if a - 0.02 <= w[0] < b]; out, cur = [], []
    for w in sel:
        cur.append(w)
        if w[2][-1] in '.?,' or len(cur) >= 5: out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def draw_caps(img, ws, seg, t):
    ph = next((p for p in phrases(ws, seg['a'], seg['b']) if p[0][0] - 0.02 <= t <= max(p[-1][1] + 0.18, p[-1][0] + 0.45)), None)
    if ph is None: return
    vis = [w for w in ph if w[0] <= t + 0.01]
    if not vis: return
    sp = 20; items = []
    for w in vis:
        txt = clean(w[2]); kw = txt.lower() in seg['kw']; f = F_K if kw else F_N
        items.append((txt, kw, f, f.getlength(txt), w[0]))
    lines, cur, cw = [], [], 0
    for it in items:
        add = it[3] + (sp if cur else 0)
        if cur and cw + add > 800: lines.append(cur); cur, cw = [it], it[3]
        else: cur.append(it); cw += add
    if cur: lines.append(cur)
    LH = 112; y0 = 1330 - (len(lines) * LH) // 2
    reg = (0, 1100, W, 1600); lay = Image.new('RGBA', (W, reg[3] - reg[1]), (0, 0, 0, 0)); glow = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay); gd = ImageDraw.Draw(glow); sweep = []
    for li, ln in enumerate(lines):
        lw = sum(i[3] for i in ln) + sp * (len(ln) - 1); x = W / 2 - lw / 2
        for txt, kw, f, wd, ts in ln:
            u = ease((t - ts) / 0.14); y = y0 + li * LH - reg[1] + (1 - u) * 18 + (0 if not kw else -8)
            al = int(255 * u)
            if kw:
                gd.text((x, y), txt, font=f, fill=ORANGE + (255,))
                d.text((x, y), txt, font=f, fill=ORANGE + (al,), stroke_width=4, stroke_fill=(0, 0, 0, al))
                sweep.append((txt, f, x, y, ts))
            else:
                d.text((x, y), txt, font=f, fill=WHITE + (al,), stroke_width=6, stroke_fill=(0, 0, 0, int(al * 0.95)))
            x += wd + sp
    gl = glow.filter(ImageFilter.GaussianBlur(20)); ga = np.array(gl); ga[..., 3] = (ga[..., 3] * 0.95).clip(0, 255).astype(np.uint8)
    # sombra suave detras para que se lea sobre la camisa
    sh = lay.filter(ImageFilter.GaussianBlur(14)); sa = np.array(sh); sa[..., :3] = 0; sa[..., 3] = (sa[..., 3] * 0.7).astype(np.uint8)
    out = Image.new('RGBA', lay.size, (0, 0, 0, 0)); out.alpha_composite(Image.fromarray(sa)); out.alpha_composite(Image.fromarray(ga)); out.alpha_composite(lay)
    for txt, f, x, y, ts in sweep:   # barrido de luz blanca sobre la palabra clave
        u = (t - ts - 0.05) / 0.32
        if 0 < u < 1:
            m = Image.new('L', lay.size, 0); ImageDraw.Draw(m).text((x, y), txt, font=f, fill=255)
            xs = np.arange(lay.width)[None, :]; c = x - 60 + (f.getlength(txt) + 120) * u
            band = np.clip(1 - np.abs(xs - c) / 55, 0, 1) * 255; band = np.repeat(band, lay.height, 0)
            mm = (np.array(m).astype(float) * band / 255).astype(np.uint8)
            wl = Image.new('RGBA', lay.size, (255, 245, 225, 0)); wl.putalpha(Image.fromarray(mm)); out.alpha_composite(wl)
    img.alpha_composite(out, (0, reg[1]))

# ---------- transiciones ----------
def whip(img, s):
    """s 0..1: zoom + desenfoque de barrido"""
    if s <= 0: return img
    z = 1 + 0.10 * s; im = img.resize((round(W * z), round(H * z)), Image.BILINEAR)
    l = (im.width - W) // 2; t = (im.height - H) // 2; im = im.crop((l, t, l + W, t + H))
    return im.filter(ImageFilter.GaussianBlur(26 * s))

def seg_at(t):
    for i, s in enumerate(SEGS):
        if s['a'] <= t < s['b']: return i, s
    return len(SEGS) - 1, SEGS[-1]
def base(sp_frame, s, t):
    if s['k'] == 'sp':
        u = (t - s['a']) / (s['b'] - s['a']); z = 1.0 + 0.035 * u
        im = sp_frame.convert('RGB')
        if z > 1.0:
            cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, max(0, (H - ch) / 2 - 20), (W + cw) / 2, max(0, (H - ch) / 2 - 20) + ch))
        from PIL import ImageEnhance
        return ImageEnhance.Brightness(im).enhance(0.86).convert('RGBA')
    u = (t - s['a']) / (s['b'] - s['a'])
    if s['k'] == 'im': return kenburns(s['img'], u, s['zoom'], s['pan']).convert('RGBA')
    return collage(u).convert('RGBA')

def frame(sp_frame, t, ws):
    i, s = seg_at(t)
    img = base(sp_frame, s, t)
    d0 = t - s['a']; d1 = s['b'] - t
    st = 0.0
    if i > 0 and d0 < TRANS: st = 1 - d0 / TRANS
    if i < len(SEGS) - 1 and d1 < TRANS: st = max(st, 1 - d1 / TRANS)
    img = whip(img, ease(st)) if st > 0 else img
    if s['k'] == 'sp': draw_caps(img, ws, s, t)
    else:
        for p in s['panels']: draw_panel(img, p, d0)
    return img

def main():
    ws = json.load(open(os.environ.get('WORDS', f'{SCR}/cons/words.json')))
    only = [float(a) for a in sys.argv[1:3]] if len(sys.argv) >= 3 else None
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mov', '-map', '0:v:0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    total = 23.4333; n = round(total * FPS)
    enc = None
    if not only:
        enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body.mp4'], stdin=subprocess.PIPE)
    os.makedirs('dbg', exist_ok=True)
    for k in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = k / FPS
        if only and not (only[0] <= t <= only[1]): continue
        im = frame(Image.frombytes('RGB', (W, H), raw), t, ws)
        if only: im.convert('RGB').save(f'dbg/{k:04d}.png')
        else: enc.stdin.write(im.convert('RGB').tobytes())
    if enc: enc.stdin.close(); enc.wait()
    dec.stdout.close(); dec.kill(); dec.wait()

if __name__ == '__main__': main()
