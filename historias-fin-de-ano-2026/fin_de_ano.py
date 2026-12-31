"""Year-end 2026 thank-you story (1080x1920) for the three Córdoba dealerships: Golden Motors, CarMax, Isa Franco.
Nahuel 2026-12-31: not a sales story; festive, warm, human ("estos chicos tienen corazón"), and on purpose with no car
or moto photo, because their stories are always vehicles. Night background with warm bokeh, "¡Feliz 2027!" written
like a sparkler trail, a short letter, a signature from the team. Everything is drawn in code (no AI image).

  python3 fin_de_ano.py golden|carmax|isafranco out.jpg"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); FX = os.path.join(HERE, 'fonts')
W, H = 1080, 1920
CREAM = (248, 240, 226)

BRANDS = {
    'golden': dict(name='GOLDEN MOTORS', bg0=(30, 26, 18), bg1=(6, 6, 5), accent=(236, 180, 60),
                   tints=[(255, 196, 92), (255, 214, 140), (230, 160, 60)],
                   story=['Detrás de cada llave que entregamos', 'hubo una historia.',
                          'El primer auto, la familia que crece,', 'el viaje que por fin se hizo.']),
    'carmax': dict(name='CARMAX', bg0=(34, 24, 18), bg1=(8, 7, 7), accent=(240, 120, 60),
                   tints=[(255, 150, 80), (255, 200, 130), (246, 120, 60)],
                   story=['Detrás de cada llave que entregamos', 'hubo una historia.',
                          'El primer auto, el cambio tan esperado,', 'las vacaciones en familia.']),
    'isafranco': dict(name='ISA FRANCO', bg0=(40, 14, 16), bg1=(9, 5, 6), accent=(232, 52, 52),
                      tints=[(255, 90, 80), (255, 196, 120), (240, 60, 60)],
                      story=['Detrás de cada moto que entregamos', 'hubo una historia.',
                             'La primera moto, el que llega antes al laburo,', 'la escapada a las sierras.']),
}


def script(size): return ImageFont.truetype(os.path.join(FX, 'GreatVibes-Regular.ttf'), size)


def serif(size, wght=500, italic=False):
    f = ImageFont.truetype(os.path.join(FX, 'CormorantGaramond-Italic[wght].ttf' if italic else 'CormorantGaramond[wght].ttf'), size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f


def mask_text(txt, font, tracking=0):
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    ws = [d0.textlength(ch, font=font) for ch in txt]
    w = int(sum(ws) + tracking * (len(txt) - 1)) + 2 * font.size; h = int(font.size * 2.2)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); x = font.size
    for ch, cw in zip(txt, ws):
        d.text((x, int(font.size * 0.4)), ch, font=font, fill=255); x += cw + tracking
    bb = m.getbbox(); return m.crop(bb) if bb else m


def put(img, m, y, fill, shadow=0.75, blur=7, x=None):
    x = int(W / 2 - m.width / 2) if x is None else int(x); y = int(y)
    if shadow:
        pad = 30; big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
        sh = big.filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 0)] * 3 + [sh]), (x - pad, y - pad + 3))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', m.size, c) for c in fill] + [m]), (x, y))
    return y + m.height


def lines(img, rows, font, y, fill, gap=1.30):
    for r in rows:
        m = mask_text(r, font); put(img, m, y, fill); y += int(font.size * gap)
    return y


def ornament(img, y, col, w=230):
    d = ImageDraw.Draw(img); cx = W / 2
    d.line((cx - w, y, cx - 20, y), fill=col + (200,), width=2); d.line((cx + 20, y, cx + w, y), fill=col + (200,), width=2)
    d.polygon([(cx, y - 8), (cx + 8, y), (cx, y + 8), (cx - 8, y)], fill=col + (255,))


def background(b, seed):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip(1 - np.sqrt(((x - 540) / 1150) ** 2 + ((y - 980) / 1250) ** 2), 0, 1) ** 1.1
    a = np.array(b['bg1'], np.float32) + (np.array(b['bg0'], np.float32) - np.array(b['bg1'], np.float32)) * k[..., None]
    # bokeh: soft discs, denser at the top and bottom edges, a few big ones very out of focus
    lay = np.zeros((H, W, 3), np.float32)
    for i in range(150):
        band = rng.random()
        cy = rng.uniform(-60, 330) if band < 0.45 else (rng.uniform(1560, 1980) if band < 0.9 else rng.uniform(300, 1560))
        edge = band >= 0.9
        cx = rng.uniform(-40, 1120) if not edge else (rng.uniform(-60, 120) if rng.random() < .5 else rng.uniform(960, 1140))
        r = rng.uniform(10, 34) if rng.random() < 0.75 else rng.uniform(40, 90)
        col = np.array(b['tints'][rng.integers(len(b['tints']))], np.float32)
        inten = rng.uniform(0.10, 0.42) * (0.55 if r > 40 else 1.0)
        disc = np.zeros((H, W), np.float32)
        cv2.circle(disc, (int(cx), int(cy)), int(r), 1.0, -1, lineType=cv2.LINE_AA)
        ring = np.zeros((H, W), np.float32)
        cv2.circle(ring, (int(cx), int(cy)), int(r), 1.0, max(1, int(r * 0.12)), lineType=cv2.LINE_AA)
        disc = cv2.GaussianBlur(disc * 0.8 + ring * 0.35, (0, 0), max(1.2, r * 0.10))
        lay += disc[..., None] * col * inten
    lay = cv2.GaussianBlur(lay, (0, 0), 1.6)
    a = 255 - (255 - a) * (1 - np.clip(lay / 255, 0, 1))          # screen
    a += rng.normal(0, 1.6, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def sparkler_text(img, txt, size, y, accent, seed):
    """Script text drawn like a sparkler light trail: hot white core, warm glow, small sparks along the strokes."""
    rng = np.random.default_rng(seed)
    m = np.asarray(mask_text(txt, script(size)), np.float32) / 255
    pad = 120; m = np.pad(m, pad); h, w = m.shape
    warm = np.array([255, 196, 110], np.float32); acc = np.array(accent, np.float32)
    glow = np.zeros((h, w, 3), np.float32)
    for s, wgt, col in [(40, 0.55, acc), (16, 0.75, warm), (6, 0.9, warm)]:
        g = cv2.GaussianBlur(m, (0, 0), s); g /= max(g.max(), 1e-6)
        glow += g[..., None] * col * wgt
    core = cv2.GaussianBlur(m, (0, 0), 0.8)
    rgb = glow + core[..., None] * (np.array([255, 248, 230], np.float32) - glow * 0.4)
    # sparks: short bright streaks leaving the stroke edges
    edge = cv2.Canny((m * 255).astype(np.uint8), 50, 150)
    ys, xs = np.nonzero(edge)
    sp = np.zeros((h, w), np.float32)
    for i in rng.choice(len(ys), size=min(260, len(ys)), replace=False):
        ang = rng.uniform(0, 2 * np.pi); L = rng.uniform(6, 26) if rng.random() < .85 else rng.uniform(30, 60)
        x0, y0 = xs[i], ys[i]; x1, y1 = x0 + np.cos(ang) * L, y0 + np.sin(ang) * L
        cv2.line(sp, (int(x0), int(y0)), (int(x1), int(y1)), rng.uniform(0.35, 1.0), 1, lineType=cv2.LINE_AA)
        if rng.random() < 0.25: cv2.circle(sp, (int(x1), int(y1)), 1, 1.0, -1, lineType=cv2.LINE_AA)
    sp = sp + cv2.GaussianBlur(sp, (0, 0), 2.5) * 1.5
    rgb += sp[..., None] * warm * 0.9
    alpha = np.clip(np.max(rgb, axis=2) / 255, 0, 1)
    base = np.asarray(img.convert('RGB'), np.float32)
    x = int(W / 2 - w / 2); y = int(y - pad)
    y0, y1 = max(0, y), min(H, y + h); x0, x1 = max(0, x), min(W, x + w)
    sub = base[y0:y1, x0:x1]; L = np.clip(rgb[y0 - y:y1 - y, x0 - x:x1 - x] / 255, 0, 1)
    base[y0:y1, x0:x1] = 255 - (255 - sub) * (1 - L)               # screen blend, like light
    out = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    img.paste(out); return y + pad + m[pad:-pad].shape[0]


def build(key, out):
    b = BRANDS[key]; acc = b['accent']
    img = background(b, seed=7)
    y = sparkler_text(img, '¡Feliz 2027!', 200, 335, acc, seed=11)
    print('hero ends', y)
    ornament(img, y + 95, acc)
    y = lines(img, b['story'], serif(54, 600), y + 150, CREAM)
    y = put(img, mask_text('Gracias por dejarnos ser parte de la suya.', serif(58, 600, italic=True)), y + 30, acc)
    y = lines(img, ['Que el año nuevo los encuentre con salud,', 'abrazos y muchos kilómetros por delante.'],
              serif(48, 500, italic=True), y + 100, CREAM)
    y = put(img, mask_text('Con cariño,', script(90)), y + 80, CREAM)
    y = put(img, mask_text('TODO EL EQUIPO DE ' + b['name'], serif(34, 700), tracking=9), y + 22, acc)
    print('text ends', y)
    img.convert('RGB').save(out, quality=95); print('ok', out)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
