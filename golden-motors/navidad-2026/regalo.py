"""Golden Motors Christmas story in Isa Franco's "llevate tu moto" format (Nahuel 2026-12-24):
light grey studio, the REAL grey Amarok standing on torn kraft gift paper, red ribbon + bow, felt Santa gnomes,
"EN ESTA NAVIDAD / LLEVATE TU AUTO" on top, only the Golden logo at the bottom.

Steps (python3 regalo.py <step> ...):
  comp  car_rgba.png comp.png          real cut-out truck (cutout.py) on a grey studio, input for the image model
  final scene.png car_rgba.png out.png  (also writes out-feed.png and out-escena.png) scene = the model's edit of comp.png (gift paper, bow, gnomes around the truck);
                                        the real truck is aligned to the drawn one (ECC) and pasted back on top,
                                        then the title and the Golden lockup are added.
The scene was made with Canva's image generator (Higgsfield had 0 credits), prompt in PROMPT below."""
import os, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
from navidad import golden_plate, LOGO, INTER
from title_style import _f, GOLD_TOP, GOLD_BOT
W, H = 1080, 1920
CAR_W, CAR_TOP = 800, 780
PROMPT = ("Photorealistic studio product photo, vertical 9:16. Keep the grey Volkswagen Amarok pickup truck from the reference "
          "exactly as it is: same position, size, angle, shape, colours, wheels and details; do not redraw or move it. "
          "Light grey seamless studio background with soft diffused light. Add torn-open brown kraft wrapping paper spread on the "
          "floor under and around the truck's wheels, as if the truck had just been unwrapped like a Christmas gift, with crumpled "
          "torn pieces. A shiny red satin ribbon lies on the floor in front of the truck with a big red bow, the ribbon ends curling "
          "across the floor. Five small felt Christmas gnomes with tall red pointy hats with little white snowflakes, long white "
          "beards and red suits stand on the floor around the truck: two on the left, two on the right and one in front, one of "
          "them waving. The top third of the image stays empty light grey. No text, no letters, no logos, no people.")


def studio():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip(1 - np.sqrt(((x - W / 2) / (W * 1.1)) ** 2 + ((y - H * 0.45) / (H * 0.9)) ** 2), 0, 1)
    top, edge = np.array([236, 236, 238.]), np.array([206, 206, 210.])
    img = edge + (top - edge) * k[..., None]
    return img


def place_car(car):
    car = golden_plate(car)
    bb = car.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); car = car.crop(bb)
    s = CAR_W / car.width; car = car.resize((CAR_W, round(car.height * s)), Image.LANCZOS)
    full = Image.new('RGBA', (W, H)); full.alpha_composite(car, (round(W / 2 - CAR_W / 2), CAR_TOP))
    return full


def comp(car_png, out):
    full = place_car(Image.open(car_png).convert('RGBA'))
    a = np.asarray(full.getchannel('A')).astype(np.float32) / 255
    sh = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))
    sh = np.asarray(sh).astype(np.float32) / 255 * 0.35
    bg = studio() * (1 - sh[..., None])
    img = Image.fromarray(bg.astype(np.uint8)).convert('RGBA'); img.alpha_composite(full)
    img.convert('RGB').save(out); print('comp', out)


def align(scene, full):
    """ECC homography from the real truck (template) to the truck the model drew, inside the truck's box."""
    a = np.asarray(full.getchannel('A')) > 128
    ys, xs = np.nonzero(a); x0, y0, x1, y1 = xs.min() - 40, ys.min() - 40, xs.max() + 40, ys.max() + 40
    g1 = cv2.cvtColor(np.asarray(full.convert('RGB')), cv2.COLOR_RGB2GRAY).astype(np.float32)
    g2 = cv2.cvtColor(np.asarray(scene), cv2.COLOR_RGB2GRAY).astype(np.float32)
    m = np.zeros((H, W), np.uint8); m[a] = 255
    best = None
    for sc in (0.25, 0.5, 1.0):
        warp = np.eye(3, dtype=np.float32) if best is None else best
        if sc < 1:
            S = np.diag([sc, sc, 1]).astype(np.float32); Si = np.diag([1 / sc, 1 / sc, 1]).astype(np.float32)
            wi = S @ warp @ Si
            r1 = cv2.resize(g1, None, fx=sc, fy=sc); r2 = cv2.resize(g2, None, fx=sc, fy=sc); rm = cv2.resize(m, None, fx=sc, fy=sc)
        else:
            wi = warp; r1, r2, rm = g1, g2, m
        _, wi = cv2.findTransformECC(r1, r2, wi, cv2.MOTION_HOMOGRAPHY,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), rm, 5)
        best = wi if sc == 1 else (np.diag([1 / sc, 1 / sc, 1]).astype(np.float32) @ wi @ np.diag([sc, sc, 1]).astype(np.float32))
    return best


def text_mask(t, f, tr=0, shear=0.0):
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    w = int(sum(d0.textlength(c, font=f) for c in t) + tr * (len(t) - 1)) + 40; h = int(f.size * 1.4)
    m = Image.new('L', (w + int(h * shear) + 20, h), 0); d = ImageDraw.Draw(m); x = 20 + int(h * shear)
    for c in t: d.text((x, 0), c, font=f, fill=255); x += d.textlength(c, font=f) + tr
    if shear: m = m.transform(m.size, Image.AFFINE, (1, shear, 0, 0, 1, 0), Image.BICUBIC)
    return m.crop(m.getbbox())


def place(img, m, cx, y, fill, outline=0, shadow=0.5, blur=14, off=(0, 6)):
    """Mask centred on cx: soft dark shadow, thin white outline, then a flat colour or the Golden gold gradient."""
    x = int(cx - m.width / 2); pad = 40
    big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    if shadow:
        sh = big.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 24)] * 3 + [sh]), (x - pad + off[0], y - pad + off[1]))
    if outline:
        ol = big.filter(ImageFilter.MaxFilter(outline * 2 + 1))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 255)] * 3 + [ol]), (x - pad, y - pad))
    if fill == 'gold':
        g = np.clip((np.arange(big.height)[:, None] - pad) / m.height, 0, 1)[..., None]
        col = np.array(GOLD_TOP, np.float32) * (1 - g) + np.array(GOLD_BOT, np.float32) * g
        col = np.broadcast_to(col, (big.height, big.width, 3))
        layer = Image.fromarray(np.dstack([col, np.asarray(big)[..., None].astype(np.float32)]).astype(np.uint8), 'RGBA')
    else:
        layer = Image.merge('RGBA', [Image.new('L', big.size, c) for c in fill] + [big])
    img.alpha_composite(layer, (x - pad, y - pad))
    return y + m.height


def lockup(img, y, hgt=104):
    """GM shield in gold + GOLDEN (gold) MOTORS (near black) + CÓRDOBA, for a light background."""
    a = Image.open(LOGO).convert('L'); a = a.resize((round(a.width * hgt / a.height), hgt), Image.LANCZOS)
    f = ImageFont.truetype(INTER.format('SemiBold'), int(hgt * 0.40)); fs = ImageFont.truetype(INTER.format('Medium'), int(hgt * 0.17))
    d = ImageDraw.Draw(img); tr = int(hgt * 0.05)
    tw = lambda t, font, t_: sum(d.textlength(c, font=font) for c in t) + t_ * (len(t) - 1)
    wname = tw('GOLDEN MOTORS', f, tr); gap = int(hgt * 0.22); total = a.width + gap + wname; x0 = W / 2 - total / 2
    gold = Image.new('RGBA', a.size); gd = ImageDraw.Draw(gold)
    for yy in range(a.height):
        k = yy / a.height; gd.line((0, yy, a.width, yy), fill=tuple(int(GOLD_TOP[i] + (GOLD_BOT[i] - GOLD_TOP[i]) * k) for i in range(3)) + (255,))
    gold.putalpha(a)
    edge = Image.new('RGBA', a.size, (70, 46, 6, 255)); edge.putalpha(a.filter(ImageFilter.MaxFilter(3)))
    sh = Image.new('RGBA', a.size, (20, 16, 10, 255)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.35)))
    img.alpha_composite(sh, (int(x0), int(y + 5))); img.alpha_composite(edge, (int(x0), int(y))); img.alpha_composite(gold, (int(x0), int(y)))
    tx = x0 + a.width + gap; ty = y + hgt * 0.16; xx = tx
    for i, c in enumerate('GOLDEN MOTORS'):
        d.text((xx, ty), c, font=f, fill=(212, 150, 18, 255) if i < 6 else (36, 29, 29, 255)); xx += d.textlength(c, font=f) + tr
    sub = 'CÓRDOBA'; trs = int(hgt * 0.09); sw = tw(sub, fs, trs); sx = tx + wname / 2 - sw / 2; sy = ty + hgt * 0.52
    for c in sub: d.text((sx, sy), c, font=fs, fill=(36, 29, 29, 230)); sx += d.textlength(c, font=fs) + trs
    return y + hgt


def final(scene_png, car_png, out):
    scene = Image.open(scene_png).convert('RGB')
    sw, sh_ = scene.size
    if abs(sw / sh_ - W / H) > 0.01:   # crop to 9:16 around the centre
        if sw / sh_ > W / H: nw = round(sh_ * W / H); scene = scene.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh_))
        else: nh = round(sw * H / W); scene = scene.crop((0, (sh_ - nh) // 2, sw, (sh_ - nh) // 2 + nh))
    scene = scene.resize((W, H), Image.LANCZOS)
    full = place_car(Image.open(car_png).convert('RGBA'))
    M = align(scene, full)
    print('homography', np.round(M, 4).tolist())
    rgba = np.asarray(full)
    warped = cv2.warpPerspective(rgba, M, (W, H), flags=cv2.INTER_LANCZOS4)   # M maps comp coords to scene coords
    wa = Image.fromarray(warped, 'RGBA')
    al = wa.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2)); wa.putalpha(al)
    base = scene.convert('RGBA'); base.alpha_composite(wa)
    base.convert('RGB').save(os.path.splitext(out)[0] + '-escena.png')
    titles(base.copy(), 270, 76, 200, 1560, 104).convert('RGB').save(out)
    # feed 4:5: the same picture cropped to rows 320..1670 (wall on top, floor below), smaller title, logo on the floor
    feed = base.crop((0, 320, W, 320 + 1350))
    titles(feed, 46, 64, 166, 1196, 92).convert('RGB').save(os.path.splitext(out)[0] + '-feed.png')
    print('ok', out)


def titles(img, y0, s1, s2, logo_y, logo_h):
    SH = 0.18
    y = place(img, text_mask('EN ESTA NAVIDAD', _f('Bold', s1), tr=10, shear=SH), W / 2, y0, (255, 255, 255), shadow=0.55, blur=10, off=(0, 4))
    y = place(img, text_mask('LLEVATE', _f('Black', s2), tr=3, shear=SH), W / 2, y + int(s2 * 0.13), 'gold', outline=4, shadow=0.35, blur=16)
    y = place(img, text_mask('TU AUTO', _f('Black', s2), tr=3, shear=SH), W / 2, y + int(s2 * 0.07), 'gold', outline=4, shadow=0.35, blur=16)
    print('title ends', y)
    lockup(img, logo_y, logo_h)
    return img

if __name__ == '__main__':
    st = sys.argv[1]
    if st == 'comp': comp(sys.argv[2], sys.argv[3])
    elif st == 'final': final(sys.argv[2], sys.argv[3], sys.argv[4])
