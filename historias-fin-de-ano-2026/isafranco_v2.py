"""Isa Franco year-end story v2 (Nahuel 2026-12-31): same message as fin_de_ano.py, but its own format so it does not
look like the Golden one. Brand red with paper confetti, big "¡FELIZ 2027!" in Russo One italic, and the letter
handwritten (Caveat) on a cream note card stuck with tape. Code-made, no AI image.

  python3 isafranco_v2.py out.jpg"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); FX = os.path.join(HERE, 'fonts')
W, H = 1080, 1920
RED, DEEP, STEEL = (214, 29, 34), (122, 4, 10), (36, 29, 29)
INK, INK_RED, PAPER = (38, 32, 34), (196, 22, 30), (251, 246, 236)


def F(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FX, name), size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


def mask(txt, font, tracking=0, shear=0.0):
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    ws = [d0.textlength(ch, font=font) for ch in txt]
    w = int(sum(ws) + tracking * max(0, len(txt) - 1)) + 2 * font.size; h = int(font.size * 2.2)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); x = font.size
    for ch, cw in zip(txt, ws):
        d.text((x, int(font.size * 0.4)), ch, font=font, fill=255); x += cw + tracking
    if shear: m = m.transform(m.size, Image.AFFINE, (1, shear, -shear * h * 0.5, 0, 1, 0), Image.BICUBIC)
    bb = m.getbbox(); return m.crop(bb) if bb else m


def paste(img, m, x, y, fill, shadow=0.0, blur=8, off=(0, 4), scol=(60, 0, 4)):
    x, y = int(x), int(y)
    if shadow:
        pad = 40; big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
        sh = big.filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, c) for c in scol] + [sh]), (x - pad + off[0], y - pad + off[1]))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', m.size, c) for c in fill] + [m]), (x, y))
    return y + m.height


def background(seed=3):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip(1 - np.sqrt(((x - 540) / 1000) ** 2 + ((y - 560) / 1350) ** 2), 0, 1) ** 1.3
    a = np.array(DEEP, np.float32) + (np.array(RED, np.float32) - np.array(DEEP, np.float32)) * k[..., None]
    a += rng.normal(0, 2.2, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def confetti(img, seed=5, n=170, keep_out=None):
    """Paper confetti: small rotated rectangles and a few curly streamers, three depths (blurred far, sharp near)."""
    rng = np.random.default_rng(seed)
    cols = [(255, 255, 255), (246, 201, 84), (255, 226, 140), STEEL, (255, 150, 150)]
    for depth, count, blur in [(0, int(n * 0.35), 3.5), (1, int(n * 0.45), 0.0), (2, int(n * 0.2), 1.2)]:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for _ in range(count):
            band = rng.random()
            cy = rng.uniform(-20, 300) if band < 0.5 else (rng.uniform(1620, 1940) if band < 0.8 else rng.uniform(300, 1620))
            cx = rng.uniform(-20, 1100)
            if keep_out and keep_out[1] < cy < keep_out[3] and keep_out[0] < cx < keep_out[2]:
                cx = rng.uniform(-20, 70) if rng.random() < .5 else rng.uniform(1010, 1100)
            s = (rng.uniform(9, 17) if depth else rng.uniform(14, 26)) * (1.6 if depth == 2 else 1)
            col = cols[rng.choice(len(cols), p=[.38, .3, .12, .1, .1])]
            shade = rng.uniform(0.75, 1.0)
            c = tuple(int(v * shade) for v in col) + (255 if depth else 150,)
            if rng.random() < 0.85:
                w_, h_ = s, s * rng.uniform(0.35, 0.6) * (abs(np.cos(rng.uniform(0, np.pi))) * .8 + .2)
                ang = rng.uniform(0, np.pi)
                pts = [(-w_ / 2, -h_ / 2), (w_ / 2, -h_ / 2), (w_ / 2, h_ / 2), (-w_ / 2, h_ / 2)]
                pts = [(cx + px * np.cos(ang) - py * np.sin(ang), cy + px * np.sin(ang) + py * np.cos(ang)) for px, py in pts]
                d.polygon(pts, fill=c)
            else:   # curly streamer
                L = rng.uniform(60, 130); amp = rng.uniform(6, 12); ang = rng.uniform(0, np.pi)
                t = np.linspace(0, 1, 40)
                px, py = t * L - L / 2, amp * np.sin(t * np.pi * rng.uniform(2.5, 4))
                pts = [(cx + a * np.cos(ang) - b * np.sin(ang), cy + a * np.sin(ang) + b * np.cos(ang)) for a, b in zip(px, py)]
                d.line(pts, fill=c, width=int(rng.uniform(3, 5)), joint='curve')
        if blur: lay = lay.filter(ImageFilter.GaussianBlur(blur))
        sh = lay.split()[3].filter(ImageFilter.GaussianBlur(3)).point(lambda p: int(p * 0.35))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 40)] * 3 + [sh]), (3, 5))
        img.alpha_composite(lay)


def card(img, x0, y0, cw, ch, rot):
    pad = 60
    c = Image.new('RGBA', (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rectangle((pad, pad, pad + cw, pad + ch), fill=PAPER + (255,))
    # faint paper grain
    g = np.random.default_rng(9).normal(0, 3, (ch, cw)).astype(np.float32)
    arr = np.asarray(c, np.float32).copy(); arr[pad:pad + ch, pad:pad + cw, :3] += g[..., None]
    c = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return c, pad


def build(out):
    img = background()
    CX0, CY0, CW, CH, ROT = 110, 780, 860, 800, -2.2
    confetti(img, keep_out=(60, 700, 1020, 1640))
    # kicker with side lines
    k = mask('GRACIAS POR ESTE 2026', F('BarlowCondensed-SemiBold.ttf', 44), tracking=10)
    ky = 262; paste(img, k, W / 2 - k.width / 2, ky, (255, 255, 255), shadow=0.5, blur=6)
    d = ImageDraw.Draw(img); ly = ky + k.height / 2
    d.line((W / 2 - k.width / 2 - 120, ly, W / 2 - k.width / 2 - 26, ly), fill=(255, 255, 255, 220), width=3)
    d.line((W / 2 + k.width / 2 + 26, ly, W / 2 + k.width / 2 + 120, ly), fill=(255, 255, 255, 220), width=3)
    # big title
    f1 = mask('¡FELIZ', F('RussoOne-Regular.ttf', 150), tracking=4, shear=0.2)
    f2 = mask('2027!', F('RussoOne-Regular.ttf', 290), tracking=6, shear=0.2)
    y = paste(img, f1, W / 2 - f1.width / 2 - 150, 350, (255, 255, 255), shadow=0.55, blur=10, off=(6, 8))
    paste(img, f2, W / 2 - f2.width / 2 + 40, y + 6, (255, 255, 255), shadow=0.6, blur=12, off=(8, 10))
    # note card
    c, pad = card(img, CX0, CY0, CW, CH, ROT)
    hand = lambda s, w=600: F('Caveat[wght].ttf', s, w)
    lines = [('Detrás de cada moto que entregamos', INK), ('hubo una historia:', INK),
             ('la primera moto, el que llega antes', INK), ('al laburo, la escapada a las sierras.', INK), None,
             ('Gracias por dejarnos ser parte', INK_RED), ('de la suya.', INK_RED), None,
             ('Que el 2027 los encuentre con salud,', INK), ('abrazos y muchos kilómetros por delante.', INK)]
    yy = pad + 70; fs = 56
    for ln in lines:
        if ln is None: yy += 30; continue
        m = mask(ln[0], hand(fs, 700 if ln[1] == INK_RED else 560))
        paste(c, m, pad + 64, yy, ln[1]); yy += int(fs * 1.12)
    sig = mask('El equipo de Isa Franco', hand(64, 700))
    sx = pad + CW - 70 - sig.width - 50; sy = yy + 50
    paste(c, sig, sx, sy, INK)
    # small hand-drawn heart after the signature
    dh = ImageDraw.Draw(c); hx, hy, r = sx + sig.width + 34, sy + sig.height * 0.45, 15
    t = np.linspace(0, 2 * np.pi, 80)
    hx_ = hx + r * 16 * np.sin(t) ** 3 / 16; hy_ = hy - r * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16
    dh.polygon(list(zip(hx_, hy_)), fill=INK_RED + (255,))
    print('card text ends', yy, 'sig', sy + sig.height, 'card h', CH)
    c = c.rotate(ROT, resample=Image.BICUBIC, expand=True)
    shadow = c.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda p: int(p * 0.45))
    ox = int(CX0 + CW / 2 - c.width / 2); oy = int(CY0 + CH / 2 - c.height / 2)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', c.size, v) for v in (40, 0, 4)] + [shadow]), (ox + 10, oy + 18))
    img.alpha_composite(c, (ox, oy))
    # tape strip on top
    tp = Image.new('RGBA', (220, 64), (245, 236, 205, 175)); tp = tp.rotate(4, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(tp, (int(W / 2 - tp.width / 2), CY0 - 38))
    img.convert('RGB').save(out, quality=95); print('ok', out)


if __name__ == '__main__':
    build(sys.argv[1])
