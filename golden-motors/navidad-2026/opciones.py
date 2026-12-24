"""Golden Motors Christmas thank-you story, three cleaner options (Nahuel 2026-12-24: the gift-box one looked too AI;
wants something more pro, a different typography, focused on saying thanks, no car in a box).

  python3 opciones.py out_dir facade.png
    out_dir/opcion-1-tarjeta.png   deep green card, gold script "Gracias", serif message, nothing generated
    out_dir/opcion-2-carta.png     black and gold letter to the clients, signed by Golden Motors
    out_dir/opcion-3-frente.png    the real Golden storefront photo (IMG_4476) on top, the message below

Fonts: Great Vibes (script), Cormorant Garamond (serif) from google/fonts, in ../fonts/extra/."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
from navidad import LOGO, INTER
from title_style import GOLD_TOP, GOLD_BOT
FX = os.path.join(HERE, '..', 'fonts', 'extra')
W, H = 1080, 1920
CREAM = (246, 238, 222)
GOLD_TXT = (226, 184, 92)


def script(size): return ImageFont.truetype(os.path.join(FX, 'GreatVibes-Regular.ttf'), size)


def serif(size, wght=500, italic=False):
    f = ImageFont.truetype(os.path.join(FX, 'CormorantGaramond-Italic[wght].ttf' if italic else 'CormorantGaramond[wght].ttf'), size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f


def foil(mask, seed=1):
    """Gold foil fill for a text mask: vertical gold gradient with a soft light band and a fine metallic grain."""
    h, w = mask.shape
    t = np.linspace(0, 1, h)[:, None]
    top, bot, hi = np.array(GOLD_TOP, np.float32), np.array(GOLD_BOT, np.float32), np.array([255, 240, 190.])
    col = top * (1 - t)[..., None] + bot * t[..., None]
    band = np.exp(-((t - 0.38) / 0.12) ** 2)[..., None]
    col = col * (1 - 0.45 * band) + hi * 0.45 * band
    g = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.8)[..., None] * 6
    col = np.broadcast_to(col, (h, w, 3)) + g
    return np.clip(col, 0, 255)


def text_layer(txt, font, tracking=0):
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    widths = [d0.textlength(ch, font=font) for ch in txt]
    w = int(sum(widths) + tracking * (len(txt) - 1)) + 2 * font.size; h = int(font.size * 2.0)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); x = font.size
    for ch, cw in zip(txt, widths):
        d.text((x, int(font.size * 0.35)), ch, font=font, fill=255); x += cw + tracking
    bb = m.getbbox(); return m.crop(bb) if bb else m


def put(img, m, x, y, fill, shadow=0.0, blur=6, off=(0, 3), anchor='center'):
    """Paste a text mask at (x = centre or left edge, y = top) in a flat colour or 'foil'."""
    if anchor == 'center': x = int(x - m.width / 2)
    x, y = int(x), int(y)
    if shadow:
        pad = 30; big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
        sh = big.filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 0)] * 3 + [sh]), (x - pad + off[0], y - pad + off[1]))
    if fill == 'foil':
        col = foil(np.zeros((m.height, m.width)))
        layer = Image.fromarray(np.dstack([col, np.asarray(m, np.float32)]).astype(np.uint8), 'RGBA')
    else:
        layer = Image.merge('RGBA', [Image.new('L', m.size, c) for c in fill] + [m])
    img.alpha_composite(layer, (x, y))
    return y + m.height


def lines_centered(img, lines, font, y, fill, gap=1.32, shadow=0.0):
    for ln in lines:
        m = text_layer(ln, font)
        put(img, m, W / 2, y + (font.size - m.height) * 0.0, fill, shadow=shadow)
        y += int(font.size * gap)
    return y


def ornament(img, y, w=260, col=GOLD_TXT):
    d = ImageDraw.Draw(img); cx = W / 2
    d.line((cx - w, y, cx - 18, y), fill=col + (255,), width=2); d.line((cx + 18, y, cx + w, y), fill=col + (255,), width=2)
    d.polygon([(cx, y - 9), (cx + 9, y), (cx, y + 9), (cx - 9, y)], fill=col + (255,))


def shield(img, cx, y, hgt):
    a = Image.open(LOGO).convert('L'); a = a.resize((round(a.width * hgt / a.height), hgt), Image.LANCZOS)
    col = foil(np.zeros((a.height, a.width)), seed=3)
    img.alpha_composite(Image.fromarray(np.dstack([col, np.asarray(a, np.float32)]).astype(np.uint8), 'RGBA'), (int(cx - a.width / 2), int(y)))
    return y + hgt


def lockup_light(img, y, hgt, motors=(246, 240, 230)):
    a = Image.open(LOGO).convert('L'); a = a.resize((round(a.width * hgt / a.height), hgt), Image.LANCZOS)
    f = ImageFont.truetype(INTER.format('SemiBold'), int(hgt * 0.40)); fs = ImageFont.truetype(INTER.format('Medium'), int(hgt * 0.17))
    d = ImageDraw.Draw(img); tr = int(hgt * 0.05)
    tw = lambda t, font, t_: sum(d.textlength(ch, font=font) for ch in t) + t_ * (len(t) - 1)
    wname = tw('GOLDEN MOTORS', f, tr); gap = int(hgt * 0.22); x0 = W / 2 - (a.width + gap + wname) / 2
    col = foil(np.zeros((a.height, a.width)), seed=4)
    img.alpha_composite(Image.fromarray(np.dstack([col, np.asarray(a, np.float32)]).astype(np.uint8), 'RGBA'), (int(x0), int(y)))
    tx = x0 + a.width + gap; ty = y + hgt * 0.16; xx = tx
    for i, ch in enumerate('GOLDEN MOTORS'):
        d.text((xx, ty), ch, font=f, fill=(236, 180, 44, 255) if i < 6 else motors + (255,)); xx += d.textlength(ch, font=f) + tr
    sub = 'CÓRDOBA'; trs = int(hgt * 0.09); sw = tw(sub, fs, trs); sx = tx + wname / 2 - sw / 2; sy = ty + hgt * 0.52
    for ch in sub: d.text((sx, sy), ch, font=fs, fill=motors + (220,)); sx += d.textlength(ch, font=fs) + trs


def ground(c0, c1, seed=2, centre=(540, 900), grain=1.4):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip(1 - np.sqrt(((x - centre[0]) / 1100) ** 2 + ((y - centre[1]) / 1300) ** 2), 0, 1) ** 1.2
    img = np.array(c1, np.float32) + (np.array(c0, np.float32) - np.array(c1, np.float32)) * k[..., None]
    img += np.random.default_rng(seed).normal(0, grain, img.shape)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def opcion1(out):
    """Deep green card: gold shield, FELICES FIESTAS, big gold script Gracias, serif message, ornament, lockup."""
    img = ground((22, 78, 58), (6, 34, 26))
    d = ImageDraw.Draw(img)
    for inset, wdt in [(52, 2), (64, 1)]:
        d.rectangle((inset, 180 + inset - 52, W - inset, H - 180 - inset + 52), outline=GOLD_TXT + (150,), width=wdt)
    y = shield(img, W / 2, 400, 96) + 40
    y = put(img, text_layer('FELICES FIESTAS', serif(40, 600), tracking=14), W / 2, y, GOLD_TXT) + 30
    y = put(img, text_layer('Gracias', script(260)), W / 2, y, 'foil', shadow=0.55, blur=12, off=(0, 8)) + 46
    ornament(img, y); y += 56
    y = lines_centered(img, ['por elegirnos, por confiar en nosotros', 'y por ser parte de la familia Golden'], serif(56, 500), y, CREAM, shadow=0.35)
    y += 34
    y = lines_centered(img, ['Les deseamos una Navidad llena de paz,', 'salud y abrazos con los que más quieren'], serif(44, 500, italic=True), y, (228, 216, 196), shadow=0.3)
    print('opcion 1 text ends', y)
    lockup_light(img, 1540, 92)
    img.convert('RGB').save(out)


def opcion2(out):
    """A letter to the clients on black with gold: script greeting, serif body left-aligned, script signature."""
    img = ground((30, 27, 24), (10, 9, 8), centre=(540, 700))
    d = ImageDraw.Draw(img); L = 112
    d.line((L, 300, L + 120, 300), fill=GOLD_TXT + (255,), width=3)
    y = put(img, text_layer('Querida familia Golden,', script(104)), L, 340, 'foil', anchor='left', shadow=0.5, blur=8) + 54
    body = serif(46, 500); lh = int(46 * 1.4)
    paras = [['Este año muchos de ustedes nos eligieron', 'para algo muy importante, su próximo auto.', 'Gracias por la confianza, por cada visita', 'y por cada recomendación.'],
             ['Les deseamos una Navidad en paz, con', 'salud y rodeados de los que más quieren.']]
    for p in paras:
        for ln in p:
            put(img, text_layer(ln, body), L, y, CREAM, anchor='left'); y += lh
        y += 30
    y += 10
    y = put(img, text_layer('Con cariño,', serif(46, 500, italic=True)), L, y, (214, 200, 178), anchor='left') + 14
    y = put(img, text_layer('Golden Motors', script(130)), L - 6, y, 'foil', anchor='left', shadow=0.5, blur=8) + 10
    print('opcion 2 text ends', y)
    shield(img, W - L - 40, 1420, 120)
    d.line((L, 1610, W - L, 1610), fill=GOLD_TXT + (110,), width=1)
    put(img, text_layer('FELICES FIESTAS', serif(34, 600), tracking=14), W / 2, 1628, GOLD_TXT)
    img.convert('RGB').save(out)


def opcion3(out, facade):
    """The real storefront on top (whole 3:4 photo, nothing cut), a deep green panel with the message below."""
    ph = ImageOps.exif_transpose(Image.open(facade)).convert('RGB')
    ph = ph.resize((W, round(ph.height * W / ph.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.0, 40, 2))
    a = np.asarray(ph).astype(np.float32)
    a = a * np.array([1.03, 1.0, 0.95]); a = (a - 128) * 1.04 + 128                         # a touch warmer
    ph = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    img = ground((22, 78, 58), (8, 38, 29), centre=(540, 1700))
    PH = 1336                                                                           # drop 104 rows of street under the BMW
    img.paste(ph.crop((0, 0, W, PH)), (0, 0))
    d = ImageDraw.Draw(img)
    d.line((0, PH, W, PH), fill=GOLD_TXT + (255,), width=4)
    y = PH + 22
    y = put(img, text_layer('Gracias', script(150)), W / 2, y, 'foil', shadow=0.5, blur=10, off=(0, 5)) + 8
    y = lines_centered(img, ['por elegirnos y confiar en nosotros este año'], serif(46, 600), y, CREAM, shadow=0.3)
    y += 4
    y = put(img, text_layer('FELICES FIESTAS · FAMILIA GOLDEN MOTORS', serif(28, 600), tracking=7), W / 2, y, GOLD_TXT)
    print('opcion 3 text ends', y, 'photo rows 0 -', PH)
    img.convert('RGB').save(out)


if __name__ == '__main__':
    od = sys.argv[1]; os.makedirs(od, exist_ok=True)
    opcion1(os.path.join(od, 'opcion-1-tarjeta.png'))
    opcion2(os.path.join(od, 'opcion-2-carta.png'))
    if len(sys.argv) > 2: opcion3(os.path.join(od, 'opcion-3-frente.png'), sys.argv[2])
