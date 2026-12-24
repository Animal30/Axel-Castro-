"""Golden Motors Christmas 2026 image (story 1080x1920 + feed 1080x1350).
Real stock photo of the grey Amarok cut out (cutout.py, BiRefNet) on a red studio backdrop, Golden type (Barlow Condensed,
gold gradient title), hanging ornaments drawn in code, a white greeting card and the GM shield lockup.
usage: python3 navidad.py out_dir [car_rgba.png]
car_rgba.png = python3 cutout.py <Amarok photo 79eb02a9-image.jpg> car.png 0 500 1200 1300"""
import os, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from title_style import _f, GOLD_TOP, GOLD_BOT
LOGO = os.path.join(HERE, '..', 'outro-logo', 'logo_alpha.png')
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
RED_HI, RED_LO = np.array([176, 20, 30.]), np.array([88, 6, 12.])
rng = np.random.default_rng(24)


def backdrop(W, H, cy):
    """Seamless red studio: soft light pool behind the car, darker toward the edges. No bands, no hard vignette."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W * 0.95)) ** 2 + ((y - cy) / (H * 0.62)) ** 2)
    k = np.clip(1 - d, 0, 1) ** 1.25
    img = RED_LO + (RED_HI - RED_LO) * k[..., None]
    return img


def grain(arr, s=2.2):
    n = rng.normal(0, s, arr.shape[:2])[..., None]
    return np.clip(arr + n, 0, 255)


PLATE_QUAD = [(83, 432), (171, 447), (173, 503), (83, 489)]   # Amarok plate in the cutout (crop 0 500 1200 1300)


def golden_plate(car, quad=PLATE_QUAD):
    """Black Golden plate cover with the gold GM shield, like the covers Golden puts on its cars, warped onto the plate."""
    import cv2
    pw, ph = 480, 300
    pl = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), 22, fill=(14, 13, 12, 255), outline=(150, 150, 150, 255), width=8)
    a = Image.open(LOGO).convert('L'); sh = 190; a = a.resize((int(a.width * sh / a.height), sh), Image.LANCZOS)
    g = Image.new('RGBA', a.size); gd = ImageDraw.Draw(g)
    for yy in range(a.height):
        k = yy / a.height; gd.line((0, yy, a.width, yy), fill=tuple(int(GOLD_TOP[i] + (GOLD_BOT[i] - GOLD_TOP[i]) * k) for i in range(3)) + (255,))
    g.putalpha(a); pl.alpha_composite(g, (int(pw / 2 - a.width / 2), 30))
    f = ImageFont.truetype(INTER.format('SemiBold'), 40)
    d.text((pw / 2, 236), 'GOLDEN MOTORS', font=f, fill=(236, 182, 52, 255), anchor='mm')
    src = np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]); dst = np.float32(quad)
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(np.asarray(pl), M, car.size, flags=cv2.INTER_AREA)
    wim = Image.fromarray(warped, 'RGBA').filter(ImageFilter.GaussianBlur(0.6))
    out = car.copy(); out.alpha_composite(wim); return out


def car_layer(car, W, H, cx, top, width):
    """Scale the cut-out car, grade it toward the red set and build its floor shadow."""
    bb = car.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    car = car.crop(bb)
    s = width / car.width
    car = car.resize((int(car.width * s), int(car.height * s)), Image.LANCZOS)
    a = np.asarray(car).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:] / 255
    h = rgb.shape[0]
    # red bounce light on the lower half of the body, a touch warmer overall
    g = np.clip((np.arange(h) / h - 0.45) / 0.55, 0, 1)[:, None, None]
    rgb = rgb * (1 - 0.10 * g) + np.array([150, 18, 26.]) * 0.10 * g
    rgb = rgb * np.array([1.03, 1.0, 0.97])
    car = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA')
    x0 = int(cx - car.width / 2); y0 = int(top)
    # shadow: footprint polygon under the truck (front corner, front wheel, rear wheel, hidden rear corner)
    A = np.asarray(car.getchannel('A')) > 128
    def low(xa, xb):
        cols = A[:, int(xa * car.width):int(xb * car.width)]
        ys, xs = np.nonzero(cols)
        i = np.argmax(ys); return xs[i] + int(xa * car.width), ys[i]
    fw = low(0.48, 0.68); rw = low(0.88, 1.0); fc = low(0.0, 0.12)
    sh = Image.new('L', (W, H), 0); d = ImageDraw.Draw(sh)
    P = lambda p, dy=0: (x0 + p[0], y0 + p[1] + dy)
    rear_corner = (rw[0] - int(car.width * 0.42), rw[1] - int(car.height * 0.07))
    d.polygon([P(fc, -6), P(fw, 4), P(rw, 4), P(rear_corner, 0)], fill=255)
    amb = sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.85))
    wide = Image.new('L', (W, H), 0); dw = ImageDraw.Draw(wide)
    dw.polygon([P(fc, 10), P(fw, 30), P((rw[0] + 60, rw[1]), 24), P((rear_corner[0], rear_corner[1]), -10)], fill=255)
    wide = wide.filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(v * 0.55))
    amb = Image.fromarray(np.maximum(np.asarray(amb), np.asarray(wide)))
    tight = Image.new('L', (W, H), 0); dt = ImageDraw.Draw(tight)
    for p, r in ((fw, car.width * 0.09), (rw, car.width * 0.06), (fc, car.width * 0.05)):
        q = P(p); dt.ellipse((q[0] - r, q[1] - r * 0.20, q[0] + r * 1.2, q[1] + r * 0.16), fill=255)
    tight = tight.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.95))
    for p, r in ((fw, car.width * 0.06), (rw, car.width * 0.04)):   # contact line right under the tread
        q = P(p, -2); dt2 = Image.new('L', (W, H), 0); ImageDraw.Draw(dt2).ellipse((q[0] - r, q[1] - 5, q[0] + r, q[1] + 7), fill=255)
        tight = Image.fromarray(np.maximum(np.asarray(tight), np.asarray(dt2.filter(ImageFilter.GaussianBlur(3)))))
    shadow = np.maximum(np.asarray(amb), np.asarray(tight)).astype(np.float32) / 255
    return car, (x0, y0), shadow


def ornament(lay, x, length, r, col, hi):
    """Hanging Christmas ball: thin gold thread, gold cap, shaded sphere with a soft highlight."""
    d = ImageDraw.Draw(lay)
    cy = length + r
    d.line((x, 0, x, length - 6), fill=(232, 186, 80, 235), width=3)
    S = int(r * 2 + 40); sp = np.zeros((S, S, 4), np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); c = S / 2
    dx, dy = (xx - c) / r, (yy - c) / r; rr = dx ** 2 + dy ** 2
    inside = np.clip((1 - np.sqrt(rr)) * r * 0.9, 0, 1)
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    lit = np.clip(-0.45 * dx - 0.55 * dy + 0.7 * nz, 0, 1)
    base = np.array(col, np.float32)
    shade = base * (0.30 + 0.85 * lit[..., None])
    spec = np.clip(1 - np.sqrt((dx + 0.38) ** 2 + (dy + 0.42) ** 2) / 0.26, 0, 1) ** 2
    shade = shade + (np.array(hi, np.float32) - shade) * spec[..., None] * 0.85
    rim = np.clip((np.sqrt(rr) - 0.80) / 0.2, 0, 1) * (dy > 0)   # red bounce on the lower rim
    shade = shade * (1 - 0.25 * rim[..., None]) + np.array([170, 30, 36.]) * 0.25 * rim[..., None]
    sp[..., :3] = shade; sp[..., 3] = inside * 255
    ball = Image.fromarray(np.clip(sp, 0, 255).astype(np.uint8), 'RGBA')
    # soft drop shadow on the backdrop
    shd = Image.new('RGBA', (S, S), (30, 0, 4, 0)); shd.putalpha(ball.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.45)))
    lay.alpha_composite(shd, (int(x - c + 10), int(cy - c + 14)))
    lay.alpha_composite(ball, (int(x - c), int(cy - c)))
    cw, ch = r * 0.42, r * 0.30   # cap
    capg = Image.new('RGBA', (int(cw * 2) + 2, int(ch) + 2)); cd = ImageDraw.Draw(capg)
    for i in range(capg.width):
        t = i / capg.width; v = 0.55 + 0.6 * math.sin(math.pi * t) ** 0.7
        cd.line((i, 0, i, capg.height), fill=(int(min(255, 214 * v)), int(min(255, 160 * v)), int(min(255, 48 * v)), 255))
    lay.alpha_composite(capg, (int(x - cw), int(cy - r - ch + 4)))
    d.ellipse((x - 7, cy - r - ch - 8, x + 7, cy - r - ch + 6), outline=(232, 186, 80, 255), width=3)


def bokeh(W, H, ymax, n=26, seed=7):
    """Out-of-focus warm string lights far behind the set (upper part only), soft disc with a slightly brighter rim."""
    r_ = np.random.default_rng(seed); lay = Image.new('RGBA', (W, H))
    for _ in range(n):
        r = float(r_.uniform(9, 30)); x = float(r_.uniform(-10, W + 10)); y = float(r_.uniform(-10, ymax)) * (0.35 + 0.65 * r_.uniform() ** 1.6)
        a = float(r_.uniform(0.10, 0.30)) * (1 - y / ymax * 0.6)
        S = int(r * 2 + 12); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); dd = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / r
        disc = np.clip((1 - dd) * r * 0.5, 0, 1) * (0.75 + 0.25 * np.clip((dd - 0.7) / 0.3, 0, 1))
        col = (255, int(r_.uniform(170, 215)), int(r_.uniform(90, 140)))
        im = np.zeros((S, S, 4), np.uint8); im[..., :3] = col; im[..., 3] = (disc * a * 255).astype(np.uint8)
        lay.alpha_composite(Image.fromarray(im, 'RGBA').filter(ImageFilter.GaussianBlur(1.2)), (int(x - S / 2), int(y - S / 2)))
    return lay


def gold_text(lay, text, font, y, W):
    d = ImageDraw.Draw(lay); tw = d.textlength(text, font=font); x = W / 2 - tw / 2
    m = Image.new('L', lay.size, 0); ImageDraw.Draw(m).text((x, y), text, font=font, fill=255)
    sh = Image.new('RGBA', lay.size, (40, 0, 6, 255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.65)))
    lay.alpha_composite(sh, (0, 9))
    ImageDraw.Draw(lay).text((x, y), text, font=font, fill=(60, 30, 0, 200), stroke_width=3, stroke_fill=(60, 30, 0, 200))
    bb = m.getbbox(); g = Image.new('RGBA', lay.size); gd = ImageDraw.Draw(g)
    for yy in range(bb[1], bb[3] + 1):
        k = (yy - bb[1]) / max(1, bb[3] - bb[1])
        gd.line((0, yy, lay.width, yy), fill=tuple(int(GOLD_TOP[i] + (GOLD_BOT[i] - GOLD_TOP[i]) * k) for i in range(3)) + (255,))
    g.putalpha(m); lay.alpha_composite(g)
    return bb[3]


def white_text(lay, text, font, y, W, op=0.7):
    d = ImageDraw.Draw(lay); tw = d.textlength(text, font=font); x = W / 2 - tw / 2
    m = Image.new('L', lay.size, 0); ImageDraw.Draw(m).text((x, y), text, font=font, fill=255)
    sh = Image.new('RGBA', lay.size, (40, 0, 6, 255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * op)))
    lay.alpha_composite(sh, (0, 4))
    ImageDraw.Draw(lay).text((x, y), text, font=font, fill=(255, 255, 255, 255))
    return m.getbbox()


def swoosh(lay, cx, y, w, thick=7):
    """Hand-drawn looking underline: a shallow arc that tapers at both ends."""
    pts_t, pts_b = [], []
    for i in range(101):
        t = i / 100; x = cx - w / 2 + w * t
        yc = y - math.sin(math.pi * t) * 16 + (t - 0.5) * 10
        th = thick * math.sin(math.pi * min(1, t * 1.15)) ** 0.6 if t < 0.87 else thick * max(0, (1 - t) / 0.13) * 0.9
        pts_t.append((x, yc - th / 2)); pts_b.append((x, yc + th / 2))
    m = Image.new('L', (lay.width * 2, lay.height * 2), 0)
    ImageDraw.Draw(m).polygon([(a * 2, b * 2) for a, b in pts_t + pts_b[::-1]], fill=255)
    m = m.resize(lay.size, Image.LANCZOS)
    sh = Image.new('RGBA', lay.size, (40, 0, 6, 255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.5)))
    lay.alpha_composite(sh, (0, 3))
    wl = Image.new('RGBA', lay.size, (255, 255, 255, 255)); wl.putalpha(m); lay.alpha_composite(wl)


def card(lay, W, y, w, head, body, size=50):
    """White greeting card like a printed tag: burgundy tracked header with thin lines, dark text."""
    h = int(size * 2.9); x0 = int(W / 2 - w / 2)
    m = Image.new('L', lay.size, 0); ImageDraw.Draw(m).rounded_rectangle((x0, y, x0 + w, y + h), 26, fill=255)
    sh = Image.new('RGBA', lay.size, (40, 0, 6, 255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.45)))
    lay.alpha_composite(sh, (0, 10))
    c = Image.new('RGBA', lay.size, (252, 248, 244, 238)); c.putalpha(m.point(lambda v: int(v * 0.94))); lay.alpha_composite(c)
    d = ImageDraw.Draw(lay)
    fh = _f('Bold', int(size * 0.78)); tr = 9
    ws = [d.textlength(ch, font=fh) for ch in head]; tw = sum(ws) + tr * (len(head) - 1); x = W / 2 - tw / 2; hy = y + int(size * 0.42)
    col = (150, 18, 28, 255)
    for ch, cw in zip(head, ws): d.text((x, hy), ch, font=fh, fill=col); x += cw + tr
    ly = hy + int(size * 0.78 * 0.62)
    d.line((W / 2 - tw / 2 - 110, ly, W / 2 - tw / 2 - 24, ly), fill=col, width=3)
    d.line((W / 2 + tw / 2 + 24, ly, W / 2 + tw / 2 + 110, ly), fill=col, width=3)
    fb = _f('SemiBold', size)
    d.text((W / 2, hy + int(size * 1.0)), body, font=fb, fill=(38, 28, 26, 255), anchor='ma')
    return y + h


def lockup(lay, W, y, hgt=96):
    """GM shield in gold + GOLDEN MOTORS wordmark (GOLDEN gold, MOTORS white) like the shop sign and the outro."""
    a = Image.open(LOGO).convert('L'); s = hgt / a.height
    a = a.resize((int(a.width * s), hgt), Image.LANCZOS)
    f = ImageFont.truetype(INTER.format('SemiBold'), int(hgt * 0.40)); fs = ImageFont.truetype(INTER.format('Medium'), int(hgt * 0.17))
    d = ImageDraw.Draw(lay)
    def tracked_w(t, font, tr): return sum(d.textlength(c, font=font) for c in t) + tr * (len(t) - 1)
    tr = int(hgt * 0.05); w1 = tracked_w('GOLDEN ', f, tr); w2 = tracked_w('MOTORS', f, tr)
    gap = int(hgt * 0.22); total = a.width + gap + w1 + w2; x0 = W / 2 - total / 2
    gold = Image.new('RGBA', a.size); gd = ImageDraw.Draw(gold)
    for yy in range(a.height):
        k = yy / a.height; gd.line((0, yy, a.width, yy), fill=tuple(int(GOLD_TOP[i] + (GOLD_BOT[i] - GOLD_TOP[i]) * k) for i in range(3)) + (255,))
    gold.putalpha(a)
    sh = Image.new('RGBA', a.size, (40, 0, 6, 255)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.6)))
    lay.alpha_composite(sh, (int(x0), int(y + 4))); lay.alpha_composite(gold, (int(x0), int(y)))
    tx = x0 + a.width + gap; ty = y + hgt * 0.16
    m = Image.new('L', lay.size, 0); md = ImageDraw.Draw(m); xx = tx
    for c in 'GOLDEN MOTORS': md.text((xx, ty), c, font=f, fill=255); xx += d.textlength(c, font=f) + tr
    shl = Image.new('RGBA', lay.size, (40, 0, 6, 255)); shl.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.6))); lay.alpha_composite(shl, (0, 3))
    xx = tx
    for i, c in enumerate('GOLDEN MOTORS'):
        d.text((xx, ty), c, font=f, fill=(244, 190, 52, 255) if i < 6 else (255, 255, 255, 255)); xx += d.textlength(c, font=f) + tr
    sub = 'CÓRDOBA'; trs = int(hgt * 0.09); sw = tracked_w(sub, fs, trs); sx = tx + (w1 + w2) / 2 - sw / 2; sy = ty + hgt * 0.52
    for c in sub: d.text((sx, sy), c, font=fs, fill=(255, 255, 255, 220)); sx += d.textlength(c, font=fs) + trs
    return y + hgt


def build(W, H, car_png, L):
    car = golden_plate(Image.open(car_png).convert('RGBA'))
    car_l, (cx0, cy0), shadow = car_layer(car, W, H, W / 2, L['car_top'], L['car_w'])
    bg = backdrop(W, H, cy0 + car_l.height * 0.35)
    bg = bg * (1 - 0.8 * shadow[..., None]) + np.array([26, 2, 4.]) * 0.8 * shadow[..., None]
    img = Image.fromarray(grain(bg).astype(np.uint8)).convert('RGBA')
    orn = Image.new('RGBA', (W, H))
    for x, ln, r, col, hi in L['orn']:
        ornament(orn, x, ln, r, col, hi)
    img.alpha_composite(orn)
    img.alpha_composite(car_l, (cx0, cy0))
    lay = Image.new('RGBA', (W, H))
    yb = gold_text(lay, '¡FELIZ NAVIDAD!', _f('Black', L['title']), L['title_y'], W)
    bb = white_text(lay, 'Este año, el regalo tiene ruedas', _f('Bold', L['sub']), yb + L['sub_gap'], W)
    swoosh(lay, W / 2 + 20, bb[3] + L['sw_gap'], L['sw_w'], L.get('sw_t', 10))
    card(lay, W, L['card_y'], L['card_w'], 'FELICES FIESTAS', 'Les desea toda la familia de Golden', L['card_size'])
    lockup(lay, W, L['logo_y'], L['logo_h'])
    img.alpha_composite(lay)
    return img.convert('RGB')


GOLD_BALL = ((214, 150, 40), (255, 244, 200))
WHITE_BALL = ((236, 232, 228), (255, 255, 255))
DARK_BALL = ((120, 10, 18), (255, 210, 200))
STORY = dict(bokeh_y=760, car_top=752, car_w=960, title=150, title_y=372, sub=64, sub_gap=24, sw_gap=24, sw_w=540,
             card_y=1370, card_w=780, card_size=50, logo_y=1572, logo_h=96,
             orn=[(84, 170, 50) + GOLD_BALL, (196, 60, 34) + WHITE_BALL, (900, 40, 38) + GOLD_BALL, (1006, 190, 46) + WHITE_BALL])
FEED = dict(bokeh_y=470, car_top=412, car_w=940, title=132, title_y=92, sub=56, sub_gap=18, sw_gap=20, sw_w=460,
            card_y=1036, card_w=720, card_size=44, logo_y=1196, logo_h=80,
            orn=[(66, 14, 36) + GOLD_BALL, (1014, 44, 32) + WHITE_BALL])

if __name__ == '__main__':
    out = sys.argv[1]; car_png = sys.argv[2] if len(sys.argv) > 2 else os.path.join(out, 'car.png')
    os.makedirs(out, exist_ok=True)
    build(1080, 1920, car_png, STORY).save(os.path.join(out, 'golden-navidad-historia.png'))
    build(1080, 1350, car_png, FEED).save(os.path.join(out, 'golden-navidad-feed.png'))
    print('ok')
