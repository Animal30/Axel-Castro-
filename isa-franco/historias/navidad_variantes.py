# Variantes de la historia de cierre de Navidad (agradecimiento, sin logo abajo), pedidas por Nahuel el 24/12.
# Fondos, guirnaldas de luces y esferas hechos en codigo (sin IA): A terciopelo verde, B pared crema, C noche con nieve, D rojo de marca.
# Uso: python3 navidad_variantes.py OUT_DIR [A B C D]
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = os.path.expanduser('~/.fonts/')
W, H = 1080, 1920
OUT = sys.argv[1]; ONLY = sys.argv[2:] or ['A', 'B', 'C', 'D']
rng = np.random.default_rng(24)
GOLD1, GOLD2 = (250, 226, 160), (196, 146, 58)

def font(name, s, wght=None):
    f = ImageFont.truetype(FD + name, s)
    if wght: f.set_variation_by_axes([wght])
    return f

# ---------------- fondos ----------------
def noise(sig, amp):
    n = rng.standard_normal((H // 4, W // 4)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((W, H), Image.BICUBIC))
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(n, sig) * amp

def vgrad(c_top, c_mid, c_bot):
    y = np.linspace(0, 1, H)[:, None, None]
    a, b, c = (np.array(v, np.float32) for v in (c_top, c_mid, c_bot))
    g = np.where(y < 0.5, a + (b - a) * (y / 0.5), b + (c - b) * ((y - 0.5) / 0.5))
    return np.broadcast_to(g, (H, W, 3)).copy()

def vignette(a, k=0.45):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2)
    return a * (1 - k * np.clip(r - 0.35, 0, 1)[..., None] ** 1.5)

def grain(a, amp=3.0):
    return a + rng.standard_normal((H, W, 1)).astype(np.float32) * amp

def velvet(c_top, c_mid, c_bot):
    a = vgrad(c_top, c_mid, c_bot)
    x = np.arange(W, dtype=np.float32)
    ph = np.cumsum(rng.normal(0, 0.02, W)).astype(np.float32)
    folds = 0.5 + 0.5 * np.sin(x / 70.0 + ph) * 0.6 + 0.4 * np.sin(x / 31.0 + 2 * ph) * 0.4
    sh = (0.82 + 0.30 * folds)[None, :, None]
    a = a * sh + noise(3, 6)[..., None]
    return grain(vignette(a, 0.55), 2.5)

def bokeh(a, n, color, rmin, rmax, ymin, ymax, alpha=0.35, blur=3):
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    for _ in range(n):
        r = rng.uniform(rmin, rmax); x = rng.uniform(0, W); y = rng.uniform(ymin, ymax)
        d.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * rng.uniform(0.35, 1.0)))
    m = np.asarray(lay.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)[..., None] / 255 * alpha
    return a + m * np.array(color, np.float32)

# ---------------- guirnaldas de luces ----------------
def catenary(p0, p1, sag, n=400):
    t = np.linspace(0, 1, n)
    x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t + sag * np.sin(np.pi * t)
    return x, y

def string_lights(a, strands, spacing=58, bulb=(9, 15), color=(255, 205, 120), wire=(25, 30, 22), glow=1.0, light_bg=False):
    """Hilos de foquitos calidos: cable fino + foquito con nucleo claro + halo en dos escalas."""
    S = 2
    wl = Image.new('L', (W * S, H * S), 0); dw = ImageDraw.Draw(wl)
    bl = Image.new('L', (W * S, H * S), 0); db = ImageDraw.Draw(bl)
    cl = Image.new('L', (W * S, H * S), 0); dc = ImageDraw.Draw(cl)
    caps = Image.new('L', (W * S, H * S), 0); dk = ImageDraw.Draw(caps)
    for (p0, p1, sag) in strands:
        x, y = catenary(p0, p1, sag)
        dw.line(list(zip(x * S, y * S)), fill=255, width=3 * S // 2 + 1)
        seg = np.hypot(np.diff(x), np.diff(y)); s = np.concatenate([[0], np.cumsum(seg)])
        for k, sd in enumerate(np.arange(spacing / 2, s[-1], spacing)):
            i = np.searchsorted(s, sd); i = min(i, len(x) - 1)
            bx, by = x[i] * S, y[i] * S
            hang = 18 * S if k % 2 == 0 else 12 * S
            dw.line((bx, by, bx, by + hang * 0.45), fill=255, width=S * 2)
            cy = by + hang
            rw, rh = bulb[0] * S, bulb[1] * S
            dk.rectangle((bx - rw * 0.45, cy - rh * 0.95, bx + rw * 0.45, cy - rh * 0.55), fill=255)
            db.ellipse((bx - rw, cy - rh * 0.6, bx + rw, cy + rh), fill=255)
            dc.ellipse((bx - rw * 0.45, cy - rh * 0.1, bx + rw * 0.45, cy + rh * 0.6), fill=255)
    f = lambda im: np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    wm, bm, cm, km = f(wl), f(bl), f(cl), f(caps)
    col = np.array(color, np.float32)
    a = a * (1 - wm * 0.85) + np.array(wire, np.float32) * wm * 0.85
    a = a * (1 - km) + np.array((60, 55, 40), np.float32) * km
    bimg = Image.fromarray((bm[..., 0] * 255).astype(np.uint8))
    g1 = np.asarray(bimg.filter(ImageFilter.GaussianBlur(7))).astype(np.float32)[..., None] / 255
    g2 = np.asarray(bimg.filter(ImageFilter.GaussianBlur(26))).astype(np.float32)[..., None] / 255
    if light_bg:
        a = a * (1 - bm) + col * bm
        a = a + (cm * 0.9) * (255 - a)
        a = a + (g1 * 0.5 + g2 * 0.5) * glow * (col - a * 0.6) * 0.5
    else:
        a = a + (g1 * 1.6 + g2 * 2.2) * glow * col
        a = a * (1 - bm) + col * bm
        a = a + cm * (255 - a) * 0.9
    return a

# ---------------- esferas colgando ----------------
def ornament(img, cx, top, length, r, color, shadow_on=None):
    """Esfera brillante colgada de una cinta desde arriba, con tapita dorada, brillo y sombra en la pared."""
    S = 3; size = int(2 * r + 20)
    cy = top + length + r
    d = ImageDraw.Draw(img)
    d.line((cx, top, cx, cy - r - 8), fill=(170, 135, 70, 255), width=3)
    if shadow_on is not None:
        sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse((cx - r + 14, cy - r + 24, cx + r + 14, cy + r + 24), fill=110)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 60)] * 3 + [sh]))
    n = size * S
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / S - size / 2
    rr = np.sqrt(xx ** 2 + yy ** 2) / r
    inside = np.clip((1 - rr) * r * S / 2, 0, 1)
    c = np.array(color, np.float32)
    shade = np.clip(1.15 - 0.75 * rr ** 2, 0.25, 1.2)[..., None]
    lx, ly = xx / r + 0.35, yy / r + 0.4
    spec = np.exp(-((lx) ** 2 + (ly) ** 2) / 0.02)[..., None]
    rim = np.clip((rr - 0.78) / 0.22, 0, 1)[..., None] * 0.35
    rgb = c * shade + (255 - c * shade) * (spec * 0.95) + rim * 255 * 0.25
    ball = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), inside[..., None] * 255]).astype(np.uint8), 'RGBA').resize((size, size), Image.LANCZOS)
    img.alpha_composite(ball, (int(cx - size / 2), int(cy - size / 2)))
    cw, ch = r * 0.42, r * 0.28
    d.rounded_rectangle((cx - cw / 2, cy - r - ch + 3, cx + cw / 2, cy - r + 5), 3, fill=(214, 178, 96, 255), outline=(150, 115, 50, 255))
    d.ellipse((cx - 5, cy - r - ch - 7, cx + 5, cy - r - ch + 3), outline=(170, 135, 70, 255), width=2)

def sparkle(img, x, y, s, col=(255, 232, 170), a=230):
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    d.polygon([(x, y - s), (x + s * 0.18, y - s * 0.18), (x + s, y), (x + s * 0.18, y + s * 0.18), (x, y + s), (x - s * 0.18, y + s * 0.18), (x - s, y), (x - s * 0.18, y - s * 0.18)], fill=a)
    g = lay.filter(ImageFilter.GaussianBlur(s * 0.5)).point(lambda p: int(p * 0.7))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), c) for c in col] + [g]))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), c) for c in col] + [lay]))

# ---------------- texto ----------------
def text_mask(t, f, tr=0):
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    w = int(sum(d0.textlength(c, font=f) for c in t) + tr * (len(t) - 1)) if tr else int(d0.textlength(t, font=f))
    h = int(f.size * 1.7)
    m = Image.new('L', (w + 120, h), 0); d = ImageDraw.Draw(m); x = 60
    if tr:
        for c in t: d.text((x, f.size * 0.25), c, font=f, fill=255); x += d.textlength(c, font=f) + tr
    else:
        d.text((x, f.size * 0.25), t, font=f, fill=255)
    return m.crop(m.getbbox())

def put(img, m, cx, y, fill, shadow=0.5, blur=10, off=(0, 4), glow=0, shcol=8):
    x = int(cx - m.width / 2); pad = 60
    big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    if glow:
        gl = big.filter(ImageFilter.GaussianBlur(24)).point(lambda p: int(p * glow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, c) for c in (255, 200, 110)] + [gl]), (x - pad, y - pad))
    if shadow:
        sh = big.filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, shcol)] * 3 + [sh]), (x - pad + off[0], y - pad + off[1]))
    if isinstance(fill[0], tuple):   # degrade vertical
        c1, c2 = np.array(fill[0], np.float32), np.array(fill[1], np.float32)
        g = np.clip((np.arange(big.height)[:, None] - pad) / m.height, 0, 1)[..., None]
        col = np.broadcast_to(c1 * (1 - g) + c2 * g, (big.height, big.width, 3))
        lay = Image.fromarray(np.dstack([col, np.asarray(big)[..., None].astype(np.float32)]).astype(np.uint8), 'RGBA')
    else:
        lay = Image.merge('RGBA', [Image.new('L', big.size, c) for c in fill] + [big])
    img.alpha_composite(lay, (x - pad, y - pad))
    return y + m.height

def lines(img, txts, f, cx, y, fill, gap, **kw):
    for t in txts:
        y = put(img, text_mask(t, f), cx, y, fill, **kw) + gap
    return y - gap

def divider(img, y, col=(225, 190, 115, 255), half=130):
    d = ImageDraw.Draw(img)
    d.line((W / 2 - half, y, W / 2 - 22, y), fill=col, width=2); d.line((W / 2 + 22, y, W / 2 + half, y), fill=col, width=2)
    d.polygon([(W / 2, y - 9), (W / 2 + 9, y), (W / 2, y + 9), (W / 2 - 9, y)], fill=col)

def to_img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

# ================= variantes =================
def A():
    """Terciopelo verde, tres hilos de luces calidas cruzando arriba, letra cursiva dorada + serif blanca."""
    a = velvet((10, 38, 26), (16, 58, 38), (8, 30, 20))
    a = bokeh(a, 40, (255, 200, 120), 6, 22, 0, 900, alpha=0.22, blur=6)
    a = bokeh(a, 22, (255, 196, 110), 16, 40, 1450, H, alpha=0.16, blur=12)
    a = string_lights(a, [((-40, 150), (1120, 120), 150), ((-40, 330), (1120, 300), 120), ((-60, 30), (1140, 20), 110)], spacing=56, glow=0.9)
    img = to_img(a)
    for (x, y, s) in [(170, 640, 16), (905, 700, 12), (120, 1260, 10), (960, 1180, 18), (540, 1500, 9)]:
        sparkle(img, x, y, s)
    y = put(img, text_mask('Feliz', font('GreatVibes-Regular.ttf', 250)), W / 2 - 120, 610, (GOLD1, GOLD2), shadow=0.7, glow=0.25)
    y = put(img, text_mask('Navidad', font('GreatVibes-Regular.ttf', 250)), W / 2 + 40, y - 70, (GOLD1, GOLD2), shadow=0.7, glow=0.25)
    divider(img, y + 60)
    f = font('CormorantGaramond[wght].ttf', 62, 600)
    lines(img, ['Gracias por ser parte', 'de la familia Isa Franco'], f, W / 2, y + 110, (255, 250, 240), 18, shadow=0.8, blur=8, off=(0, 3))
    return img

def B():
    """Pared crema, guirnalda de luces arriba y esferas rojas y doradas colgando a distintas alturas; Playfair roja."""
    a = vgrad((246, 240, 230), (241, 234, 222), (230, 221, 206)) + noise(2, 2.5)[..., None]
    a = grain(vignette(a, 0.25), 2)
    a = string_lights(a, [((-40, 190), (1120, 190), 90)], spacing=60, color=(255, 196, 110), wire=(60, 70, 50), light_bg=True, glow=0.8)
    img = to_img(a)
    for (cx, ln, r, col) in [(140, 120, 46, (196, 22, 30)), (300, 250, 34, (214, 172, 80)), (470, 70, 40, (150, 14, 22)),
                             (640, 190, 30, (196, 22, 30)), (790, 90, 44, (214, 172, 80)), (950, 220, 36, (196, 22, 30))]:
        ornament(img, cx, 200 + 90 * math.sin(math.pi * cx / W), ln, r, col, shadow_on=True)
    y = 760
    y = put(img, text_mask('Felices', font('PlayfairDisplay-Italic[wght].ttf', 190, 800)), W / 2, y, ((214, 36, 40), (150, 10, 20)), shadow=0.18, blur=12, off=(0, 6), shcol=60)
    y = put(img, text_mask('Fiestas', font('PlayfairDisplay-Italic[wght].ttf', 190, 800)), W / 2, y + 10, ((214, 36, 40), (150, 10, 20)), shadow=0.18, blur=12, off=(0, 6), shcol=60)
    divider(img, y + 70, col=(180, 140, 70, 255))
    f = font('PlayfairDisplay[wght].ttf', 50, 500)
    y = lines(img, ['Que esta Navidad los encuentre', 'en familia y con salud'], f, W / 2, y + 125, (60, 45, 40), 20, shadow=0)
    lines(img, ['Gracias por acompañarnos', 'todo el año'], font('PlayfairDisplay-Italic[wght].ttf', 50, 600), W / 2, y + 48, (160, 20, 28), 20, shadow=0)
    return img

def C():
    """Noche azul con nieve; la guirnalda de luces cae en diagonal desde la esquina; FELIZ NAVIDAD en Cinzel."""
    a = vgrad((6, 12, 32), (14, 28, 66), (22, 40, 84))
    a = grain(vignette(a + noise(6, 4)[..., None], 0.5), 2)
    a = bokeh(a, 55, (180, 200, 255), 2, 6, 0, H, alpha=0.6, blur=1.2)       # nieve cerca
    a = bokeh(a, 80, (190, 210, 255), 1, 3, 0, H, alpha=0.5, blur=0.6)       # nieve lejos
    a = bokeh(a, 18, (255, 210, 140), 14, 36, 1300, H, alpha=0.18, blur=10)  # luces desenfocadas abajo
    a = string_lights(a, [((-30, 170), (1110, 600), 150), ((-30, -10), (1110, 380), 120)], spacing=54, color=(255, 210, 130), glow=1.0)
    img = to_img(a)
    f = font('Cinzel[wght].ttf', 128, 700)
    y = put(img, text_mask('FELIZ', f, tr=14), W / 2, 780, (255, 255, 255), shadow=0.6, glow=0.12)
    y = put(img, text_mask('NAVIDAD', f, tr=14), W / 2, y + 28, (255, 255, 255), shadow=0.6, glow=0.12)
    divider(img, y + 60, col=(225, 195, 130, 255))
    y = put(img, text_mask('gracias por un año más', font('Allura-Regular.ttf', 104)), W / 2, y + 100, (GOLD1, GOLD2), shadow=0.6, glow=0.15)
    put(img, text_mask('rodando juntos', font('Allura-Regular.ttf', 104)), W / 2, y + 6, (GOLD1, GOLD2), shadow=0.6, glow=0.15)
    return img

def D():
    """Rojo de la marca, luces enmarcando los dos costados (cuelgan en vertical) y GRACIAS grande en Montserrat."""
    a = vgrad((120, 8, 16), (178, 18, 28), (110, 6, 14))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = a * (1 + 0.25 * np.exp(-(((xx - W / 2) / 420) ** 2 + ((yy - H * 0.48) / 560) ** 2)))[..., None]
    a = grain(vignette(a + noise(5, 4)[..., None], 0.5), 2.5)
    a = bokeh(a, 30, (255, 190, 120), 8, 24, 0, H, alpha=0.16, blur=8)
    strands = [((-20, 40), (1100, 40), 130)]
    for xs in (70, 1010):   # caidas verticales a los costados, con leve curva
        strands += [((xs, 60), (xs + (25 if xs < 500 else -25), 1820), 0)]
    a = string_lights(a, strands, spacing=62, color=(255, 214, 140), glow=0.85)
    img = to_img(a)
    for (x, y, s) in [(260, 520, 14), (830, 600, 18), (300, 1420, 12), (790, 1380, 10)]:
        sparkle(img, x, y, s)
    y = put(img, text_mask('A toda la', font('Parisienne-Regular.ttf', 96)), W / 2, 640, (GOLD1, GOLD2), shadow=0.6)
    y = put(img, text_mask('familia Isa Franco', font('Parisienne-Regular.ttf', 96)), W / 2, y - 6, (GOLD1, GOLD2), shadow=0.6)
    y = put(img, text_mask('GRACIAS', font('Montserrat[wght].ttf', 170, 900), tr=6), W / 2, y + 40, (255, 255, 255), shadow=0.55, blur=14, off=(0, 6))
    f = font('Montserrat[wght].ttf', 44, 500)
    lines(img, ['y que pasen una muy', 'feliz Navidad'], f, W / 2, y + 50, (255, 240, 230), 16, shadow=0.6, blur=8, off=(0, 3))
    return img

os.makedirs(OUT, exist_ok=True)
names = {'A': 'a-verde-luces', 'B': 'b-crema-esferas', 'C': 'c-noche-nieve', 'D': 'd-rojo-luces'}
for k in ONLY:
    im = globals()[k]().convert('RGB')
    p = os.path.join(OUT, f'isafranco-historia-navidad-gracias-variante-{names[k]}.jpg')
    im.save(p, quality=95, subsampling=0); print('ok', p)
