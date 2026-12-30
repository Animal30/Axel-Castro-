"""Golden Motors Christmas thank-you story, variant B (Nahuel 2026-12-24): same felt gnomes, and the REAL grey Amarok,
toy-sized, driving out of a big kraft-paper gift box whose front wall has dropped open like a ramp. Deep emerald green
studio so the red gnomes, the grey truck, the gold title and the white text all stand out. Same words as gracias.py.

    python3 sorpresa.py escena/piezas/amarok-recorte.png escena/piezas out.png

No image generator was available (Canva AI credits ran out, Higgsfield at 0), so the scene is built here:
  - the gift box is drawn in perspective with procedural kraft paper / cardboard textures and a satin ribbon,
    lit by a warm light inside the box;
  - the bow (bow.png) and the gnomes (gn_left.png, gn_right.png) are real pixels cut out of the two earlier
    Canva scenes (escena/canva-escena-gracias.png and escena/canva-escena-regalo.png) with cutout.py;
  - the truck is the real photo cut-out (cutout.py) with the Golden plate cover;
  - fairy lights and floating glints are drawn."""
import os, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
from navidad import golden_plate, LOGO, INTER
from regalo import text_mask, place, W, H
from title_style import _f, GOLD_TOP, GOLD_BOT

CAR_W, CAR_BOTTOM = 600, 1392
KICK, BIG, SUB = 'EN ESTA NAVIDAD', 'GRACIAS', 'POR SER PARTE DE LA FAMILIA GOLDEN'
BODY = ['Les deseamos lo mejor a ustedes y a sus familias', 'Que no falten la paz, la salud y los abrazos']
LOGO_Y, LOGO_H = 1574, 92

# box geometry (front opening, back wall, top face, dropped front flap)
FT, FB, BT, BB = 884, 1266, 798, 1176
FL, FR, BL, BR = 168, 912, 252, 828
EDGE = 15                                     # thickness of the cut front edges
FLAP_FAR, FLAP_L, FLAP_R = 1478, 116, 964
GLOW_C = (540, 1085)


def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)


def paper(w, h, seed, base, fiber=0.035, mott=0.06):
    rng = np.random.default_rng(seed)
    low = blur(rng.normal(0, 1, (h, w)).astype(np.float32), 38); low /= low.std() + 1e-6
    mid = blur(rng.normal(0, 1, (h, w)).astype(np.float32), 5); mid /= mid.std() + 1e-6
    fib = cv2.resize(rng.normal(0, 1, (h, max(4, w // 10))).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    fine = rng.normal(0, 1, (h, w)).astype(np.float32)
    k = 1 + mott * low + 0.025 * mid + fiber * fib + 0.018 * fine
    return np.clip(np.array(base, np.float32)[None, None] * k[..., None], 0, 255)


def satin(w, h, seed, vertical=True):
    """Red satin ribbon texture; the shading runs across the ribbon's width."""
    rng = np.random.default_rng(seed)
    n = w if vertical else h
    t = (np.arange(n) + 0.5) / n
    shade = 0.5 + 0.42 * np.sin(np.pi * t) ** 0.7 + 0.38 * np.exp(-((t - 0.34) / 0.07) ** 2)
    shade[(t < 0.035) | (t > 0.965)] *= 0.6
    along = 1 + 0.08 * blur(rng.normal(0, 1, (max(h, w), 1)).astype(np.float32), 25)[:, 0] / 0.2
    if vertical: S = shade[None, :] * along[:h, None]
    else: S = shade[:, None] * along[None, :w]
    base, hi = np.array([168, 14, 22.]), np.array([246, 110, 112.])
    hl = np.clip(S - 1.0, 0, 1)[..., None]
    col = base[None, None] * np.clip(S, 0, 1.0)[..., None] * (1 - hl) + hi[None, None] * hl
    return np.clip(col + rng.normal(0, 1.5, col.shape), 0, 255).astype(np.float32)


def put_quad(canvas, tex, quad, shade=None):
    """Warp texture tex (h,w,3) onto quad [TL,TR,BR,BL] of the float canvas; shade = optional (H,W) multiplier."""
    h, w = tex.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad))
    t = cv2.warpPerspective(tex, M, (W, H), flags=cv2.INTER_LINEAR)
    m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(quad)), 1, lineType=cv2.LINE_AA)
    a = blur(m.astype(np.float32), 0.6)[..., None]
    if shade is not None: t = t * shade[..., None]
    canvas[:] = canvas * (1 - a) + t * a
    return m.astype(bool)


def poly_mask(pts):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(pts))], 1, lineType=cv2.LINE_AA); return m.astype(bool)


def studio():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip(1 - np.sqrt(((x - W / 2) / (W * 0.95)) ** 2 + ((y - H * 0.6) / (H * 0.72)) ** 2), 0, 1) ** 1.25
    centre, edge = np.array([30, 88, 66.]), np.array([6, 33, 25.])
    img = edge + (centre - edge) * k[..., None]
    # warm backlight behind the box
    g = np.exp(-(((x - 540) / 520) ** 2 + ((y - 1000) / 420) ** 2))
    img += g[..., None] * np.array([46, 34, 12.])
    return img + np.random.default_rng(3).normal(0, 1.1, img.shape)


def glow_field(cx, cy, rx, ry):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))


def draw_box(c):
    warm = np.array([255, 196, 120.])
    g_in = glow_field(*GLOW_C, 300, 210)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    # contact shadow of the box on the floor (sides and behind)
    sh = np.zeros((H, W), np.float32)
    cv2.fillPoly(sh, [np.int32([[FL - 18, FB + 4], [FR + 18, FB + 4], [BR + 30, BB - 30], [BL - 30, BB - 30]])], 1)
    sh = blur(sh, 22) * 0.55; c *= (1 - sh[..., None])
    # interior (plain cardboard, warm light inside)
    card = paper(700, 500, 11, (186, 146, 102), fiber=0.02, mott=0.05)
    iL, iR, iT = FL + EDGE, FR - EDGE, FT + EDGE
    put_quad(c, card, [(BL, iT - 40), (BR, iT - 40), (BR, BB), (BL, BB)], 0.3 + 0.62 * g_in)                         # back wall
    put_quad(c, card, [(iL, iT), (BL, iT - 40), (BL, BB), (iL, FB)], (0.26 + 0.5 * g_in) * 0.85)
    put_quad(c, card, [(BR, iT - 40), (iR, iT), (iR, FB), (BR, BB)], (0.24 + 0.5 * g_in) * 0.8)
    put_quad(c, card, [(BL, BB), (BR, BB), (iR, FB), (iL, FB)], 0.36 + 0.62 * g_in)                                  # floor
    # occlusion in the inside corners and under the (closed) top
    ao = np.zeros((H, W), np.float32)
    for p0, p1 in [((BL, iT), (BL, BB)), ((BR, iT), (BR, BB)), ((BL, BB), (BR, BB)), ((iL, iT), (iR, iT))]:
        cv2.line(ao, p0, p1, 1.0, 6, cv2.LINE_AA)
    cv2.line(ao, (iL, FB), (BL, BB), 1.0, 6, cv2.LINE_AA); cv2.line(ao, (iR, FB), (BR, BB), 1.0, 6, cv2.LINE_AA)
    ao = np.clip(blur(ao, 16) * 2.2, 0, 0.6) * poly_mask([(iL, iT), (iR, iT), (iR, FB), (iL, FB)])
    c *= (1 - ao[..., None])
    # glow haze inside the opening
    op = poly_mask([(iL, iT), (iR, iT), (iR, FB), (iL, FB)])
    haze = glow_field(540, 1070, 230, 150) * op
    c += blur(haze.astype(np.float32), 8)[..., None] * np.array([255, 170, 80.]) * 0.42
    # top face (wrapped) + ribbon cross
    kraft = paper(760, 120, 5, (178, 128, 84), fiber=0.05, mott=0.09)
    put_quad(c, kraft, [(BL, BT), (BR, BT), (FR, FT), (FL, FT)], np.full((H, W), 1.12, np.float32))
    # front cut edges of top / left / right walls (wrapped), a bit darker than the top
    kr2 = paper(800, 60, 6, (170, 124, 82))
    put_quad(c, kr2, [(FL, FT), (FR, FT), (FR - EDGE, FT + EDGE), (FL + EDGE, FT + EDGE)], np.full((H, W), 0.98, np.float32))
    put_quad(c, paper(40, 420, 7, (170, 124, 82)), [(FL, FT), (FL + EDGE, FT + EDGE), (FL + EDGE, FB), (FL, FB)], np.full((H, W), 0.9, np.float32))
    put_quad(c, paper(40, 420, 8, (170, 124, 82)), [(FR - EDGE, FT + EDGE), (FR, FT), (FR, FB), (FR - EDGE, FB)], np.full((H, W), 0.86, np.float32))
    # ribbon front-to-back on the top, then across, then down over the front edge
    rw_f, rw_b = 50, 38
    put_quad(c, satin(80, 120, 21), [(540 - rw_b, BT), (540 + rw_b, BT), (540 + rw_f, FT), (540 - rw_f, FT)])
    ym = (BT + FT) / 2; xl = BL + (FL - BL) * 0.5; xr = BR + (FR - BR) * 0.5
    put_quad(c, satin(900, 40, 22, vertical=False), [(xl + (BL - FL) * 0.1, ym - 11), (xr - (BL - FL) * 0.1, ym - 11), (xr + (BL - FL) * 0.06, ym + 12), (xl - (BL - FL) * 0.06, ym + 12)])
    put_quad(c, satin(80, 20, 23), [(540 - rw_f, FT), (540 + rw_f, FT), (540 + rw_f - 1, FT + EDGE), (540 - rw_f + 1, FT + EDGE)], np.full((H, W), 0.85, np.float32))
    # top edge highlight
    cv2.line(c, (FL, FT), (FR, FT), (226, 186, 140), 2, cv2.LINE_AA)
    # dropped front wall = ramp: its plain cardboard inside faces up, the kraft wrap folds over its edges
    flap = [(FL, FB), (FR, FB), (FLAP_R, FLAP_FAR), (FLAP_L, FLAP_FAR)]
    spill = glow_field(540, FB + 30, 330, 150)
    put_quad(c, paper(760, 220, 12, (190, 150, 106), fiber=0.02), flap, 0.7 + 0.45 * spill)
    fold = 36
    inner = [(FL + fold * 0.9, FB), (FR - fold * 0.9, FB), (FLAP_R - fold * 1.1, FLAP_FAR - fold), (FLAP_L + fold * 1.1, FLAP_FAR - fold)]
    band = poly_mask(flap) & ~poly_mask(inner)
    kr = paper(W, H, 9, (160, 112, 72))
    a = blur(band.astype(np.float32), 0.7)[..., None]
    c[:] = c * (1 - a) + kr * (0.92 + 0.3 * spill[..., None]) * a
    cv2.polylines(c, [np.int32(inner)], True, (112, 78, 48), 2, cv2.LINE_AA)
    # ribbon under the flap pokes out at the front edge and curls on the floor
    # flap thickness at its far edge + hinge crease
    cv2.line(c, (FLAP_L, FLAP_FAR + 2), (FLAP_R, FLAP_FAR + 2), (120, 86, 56), 5, cv2.LINE_AA)
    cv2.line(c, (FL, FB), (FR, FB), (96, 66, 40), 3, cv2.LINE_AA)
    # warm light spilling on the floor in front of the ramp
    fl = glow_field(540, FLAP_FAR + 20, 420, 90) * (y > FLAP_FAR)
    c += fl[..., None] * np.array([40, 30, 12.])


def paste_rgba(c, im, x, y):
    a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255
    h, w = a.shape[:2]; x0, y0 = int(x), int(y)
    c[y0:y0 + h, x0:x0 + w] = c[y0:y0 + h, x0:x0 + w] * (1 - al) + a[..., :3] * al


def ground_shadow(c, im, x, y, squash=0.16, strength=0.6, spread=10):
    """Soft shadow under an object standing on the floor, from its alpha."""
    al = np.asarray(im.getchannel('A')).astype(np.float32) / 255
    h, w = al.shape
    rows = np.nonzero(al.max(1) > 0.5)[0]; bottom = rows.max()
    foot = al[max(0, bottom - int(h * 0.35)):bottom + 1]
    sh = cv2.resize(foot, (int(w * 1.1), max(4, int(foot.shape[0] * squash * 2))))
    m = np.zeros((H, W), np.float32)
    sx, sy = int(x - w * 0.05), int(y + bottom - sh.shape[0] * 0.55)
    m[sy:sy + sh.shape[0], sx:sx + sh.shape[1]] = sh
    m = blur(m, spread) * strength
    c *= (1 - np.clip(m, 0, 0.85)[..., None])


def place_car(c, car_png):
    car = golden_plate(Image.open(car_png).convert('RGBA'))
    car = car.crop(car.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    s = CAR_W / car.width; car = car.resize((CAR_W, round(car.height * s)), Image.LANCZOS)
    x, y = round(W / 2 - CAR_W / 2), CAR_BOTTOM - car.height
    # contact shadow along the underside of the truck (per column, from its lowest pixel), not a halo round the body
    al = np.asarray(car.getchannel('A')).astype(np.float32) / 255
    band = np.zeros((H, W), np.float32)
    for j in range(CAR_W):
        col = np.nonzero(al[:, j] > 0.5)[0]
        if len(col) == 0: continue
        b = y + col.max(); band[b - 30:b + 6, x + j] = 1.0
    sh = blur(band, 6) * 0.75 + blur(band, 22) * 0.45
    c *= (1 - np.clip(sh, 0, 0.85)[..., None])
    # warm rim light from the box on the truck's upper/back edges
    arr = np.asarray(car).astype(np.float32)
    er = cv2.erode(al, np.ones((7, 7), np.uint8))
    rim = np.clip(al - er, 0, 1); rim = blur(rim, 2.5)
    gy, gx = np.mgrid[0:car.height, 0:CAR_W].astype(np.float32)
    near = np.exp(-(((gx + x - GLOW_C[0]) / 330) ** 2 + ((gy + y - GLOW_C[1]) / 240) ** 2))
    arr[..., :3] += (rim * near * 0.9)[..., None] * np.array([120, 80, 30.])
    arr[..., :3] = np.clip(arr[..., :3], 0, 255)
    paste_rgba(c, Image.fromarray(arr.astype(np.uint8), 'RGBA'), x, y)
    return x, y, car


def gnome(c, path, feet_x, feet_y, scale=1.0, trim_right=None, kill=None):
    g = Image.open(path).convert('RGBA')
    a = np.asarray(g).copy()
    if trim_right:
        a[:, trim_right:, 3] = 0
        # bits of the truck's chrome bumper next to the trim line (light, colourless)
        hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV)
        zone = a[:, trim_right - 12:trim_right]
        chrome = (hsv[:, trim_right - 12:trim_right, 1] < 45) & (hsv[:, trim_right - 12:trim_right, 2] > 135)
        zone[..., 3][chrome] = 0
    for (x0, y0, x1, y1) in (kill or []): a[y0:y1, x0:x1, 3] = 0
    g = Image.fromarray(a); g = g.crop(g.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox())
    if scale != 1: g = g.resize((round(g.width * scale), round(g.height * scale)), Image.LANCZOS)
    x, y = feet_x - g.width / 2, feet_y - g.height
    ground_shadow(c, g, x, y)
    paste_rgba(c, g, x, y)
    return (int(x), int(y), int(x + g.width), int(y + g.height))


def fairy_lights(c, seed=4):
    rng = np.random.default_rng(seed)
    xs = np.linspace(30, 1050, 400)
    ys = 1508 + 16 * np.sin(xs / 95 + 0.6) + 9 * np.sin(xs / 37)
    ys -= 34 * np.exp(-((xs - 540) / 170) ** 2)          # dips round the ribbon end
    wire = np.zeros((H, W, 3), np.float32)
    pts = np.int32(np.stack([xs, ys], 1))
    cv2.polylines(wire, [pts], False, (1, 1, 1), 2, cv2.LINE_AA)
    c[:] = c * (1 - wire * 0.55) + wire * np.array([92, 74, 36.]) * 0.55
    glow = np.zeros((H, W), np.float32); core = np.zeros((H, W), np.float32)
    for i in range(6, 400, 15):
        bx, by = int(xs[i]), int(ys[i] + rng.integers(-3, 4))
        cv2.circle(core, (bx, by), 4, 1.0, -1, cv2.LINE_AA); cv2.circle(glow, (bx, by), 9, 1.0, -1, cv2.LINE_AA)
    g = blur(glow, 10) * 1.8; k = blur(core, 1.2)
    c += g[..., None] * np.array([255, 160, 50.]) * 0.55 + k[..., None] * np.array([255, 240, 200.])


def garland(c, seed=5):
    """Two swags of fairy lights hanging from the box's top front edge."""
    rng = np.random.default_rng(seed)
    wire = np.zeros((H, W), np.float32); glow = np.zeros((H, W), np.float32); core = np.zeros((H, W), np.float32)
    for xa, xb in [(FL + 8, 540), (540, FR - 8)]:
        xs = np.linspace(xa, xb, 120); t = (xs - xa) / (xb - xa)
        ys = FT + 10 + 46 * np.sin(np.pi * t)
        cv2.polylines(wire, [np.int32(np.stack([xs, ys], 1))], False, 1.0, 2, cv2.LINE_AA)
        for i in range(5, 120, 13):
            bx, by = int(xs[i]), int(ys[i] + 5)
            cv2.circle(core, (bx, by), 4, 1.0, -1, cv2.LINE_AA); cv2.circle(glow, (bx, by), 9, 1.0, -1, cv2.LINE_AA)
    c[:] = c * (1 - wire[..., None] * 0.6) + wire[..., None] * np.array([70, 56, 28.]) * 0.6
    c += (blur(glow, 10) * 1.6)[..., None] * np.array([255, 160, 50.]) * 0.5 + blur(core, 1.2)[..., None] * np.array([255, 240, 200.])


def glints(c, seed=9):
    """A few warm specks of light floating out of the box, above the truck."""
    rng = np.random.default_rng(seed)
    m = np.zeros((H, W), np.float32)
    for _ in range(18):
        x = rng.normal(540, 190); y = rng.uniform(905, 1060)
        if not (FL + 30 < x < FR - 30): continue
        r = rng.uniform(1.2, 3.2); cv2.circle(m, (int(x), int(y)), int(round(r)), rng.uniform(0.5, 1), -1, cv2.LINE_AA)
    c += (blur(m, 1.0) * 0.8 + blur(m, 6) * 1.6)[..., None] * np.array([255, 214, 140.])


def lockup_light(img, y, hgt):
    """GM shield + GOLDEN (gold) MOTORS (warm white) + CÓRDOBA, for a dark background."""
    a = Image.open(LOGO).convert('L'); a = a.resize((round(a.width * hgt / a.height), hgt), Image.LANCZOS)
    f = ImageFont.truetype(INTER.format('SemiBold'), int(hgt * 0.40)); fs = ImageFont.truetype(INTER.format('Medium'), int(hgt * 0.17))
    d = ImageDraw.Draw(img); tr = int(hgt * 0.05)
    tw = lambda t, font, t_: sum(d.textlength(ch, font=font) for ch in t) + t_ * (len(t) - 1)
    wname = tw('GOLDEN MOTORS', f, tr); gap = int(hgt * 0.22); x0 = W / 2 - (a.width + gap + wname) / 2
    gold = Image.new('RGBA', a.size); gd = ImageDraw.Draw(gold)
    for yy in range(a.height):
        k = yy / a.height; gd.line((0, yy, a.width, yy), fill=tuple(int(GOLD_TOP[i] + (GOLD_BOT[i] - GOLD_TOP[i]) * k) for i in range(3)) + (255,))
    gold.putalpha(a); img.alpha_composite(gold, (int(x0), int(y)))
    tx = x0 + a.width + gap; ty = y + hgt * 0.16; xx = tx
    for i, ch in enumerate('GOLDEN MOTORS'):
        d.text((xx, ty), ch, font=f, fill=(240, 182, 40, 255) if i < 6 else (246, 240, 230, 255)); xx += d.textlength(ch, font=f) + tr
    sub = 'CÓRDOBA'; trs = int(hgt * 0.09); sw = tw(sub, fs, trs); sx = tx + wname / 2 - sw / 2; sy = ty + hgt * 0.52
    for ch in sub: d.text((sx, sy), ch, font=fs, fill=(246, 240, 230, 220)); sx += d.textlength(ch, font=fs) + trs


def titles(img):
    SH = 0.18
    y = place(img, text_mask(KICK, _f('Bold', 72), tr=10, shear=SH), W / 2, 250, (255, 255, 255), shadow=0.6, blur=10, off=(0, 4))
    y = place(img, text_mask(BIG, _f('Black', 236), tr=4, shear=SH), W / 2, y + 18, 'gold', outline=0, shadow=0.75, blur=18, off=(0, 8))
    size = 64
    while text_mask(SUB, _f('Bold', size), tr=4, shear=SH).width > 930: size -= 2
    y = place(img, text_mask(SUB, _f('Bold', size), tr=4, shear=SH), W / 2, y + 22, (255, 255, 255), shadow=0.6, blur=9, off=(0, 3))
    d = ImageDraw.Draw(img); fb = _f('Medium', 42); y += 26
    for line in BODY:
        w = d.textlength(line, font=fb)
        d.text((W / 2 - w / 2 + 2, y + 3), line, font=fb, fill=(0, 20, 12, 150))
        d.text((W / 2 - w / 2, y), line, font=fb, fill=(246, 238, 226, 255)); y += 54
    print('text ends', y)
    lockup_light(img, LOGO_Y, LOGO_H)
    return img


def build(car_png, gdir, out):
    c = studio().astype(np.float32)
    draw_box(c)
    glints(c)
    garland(c)
    # bow on the top, where the ribbons cross
    bow = Image.open(os.path.join(gdir, 'bow.png')).convert('RGBA')
    bow = bow.resize((round(bow.width * 1.06), round(bow.height * 1.06)), Image.LANCZOS)
    bx, by = 540 - bow.width / 2 + 2, (BT + FT) / 2 + 12 - bow.height
    sh = np.zeros((H, W), np.float32); al = np.asarray(bow.getchannel('A')).astype(np.float32) / 255
    sh[int(by) + 8:int(by) + 8 + bow.height, int(bx):int(bx) + bow.width] = al
    c *= (1 - blur(sh, 8)[..., None] * 0.45)
    paste_rgba(c, bow, bx, by)
    print('bow top', int(by))
    place_car(c, car_png)
    gl = gnome(c, os.path.join(gdir, 'gn_left.png'), 98, 1470, 1.0, trim_right=147, kill=[(140, 175, 147, 226), (140, 274, 147, 292)])
    gr = gnome(c, os.path.join(gdir, 'gn_right.png'), 976, 1462, 1.0)
    print('gnomes', gl, gr)
    fairy_lights(c)
    img = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).convert('RGBA')
    img.convert('RGB').save(os.path.splitext(out)[0] + '-escena.png')
    titles(img).convert('RGB').save(out); print('ok', out)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3])
