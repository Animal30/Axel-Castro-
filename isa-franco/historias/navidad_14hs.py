# Historia "ESTA NAVIDAD / LLEVATE TU MOTO" + tarjeta "HOY 24 DE DICIEMBRE / te esperamos hasta las 14 hs" (1080x1920).
# Estilo pedido por Nahuel (video de referencia: moto envuelta en papel madera, moños rojos y duendes, texto blanco italico).
# Uso: python3 navidad_14hs.py SCENE.png LOGO.png OUT.jpg [--solo-logo]
#   --solo-logo: version que pidio Nahuel el 24/12 a la tarde: arriba "EN ESTAS FIESTAS / LLEVATE TU MOTO" y abajo solo el logo, sin horario.
#   SCENE.png = escena 1080x1920: Keller Crono 110 REAL (ultimo cuadro del clip DJI 0551 del Drive de Navidad, recortada)
#   pegada encima de la escena de regalo generada en Higgsfield (seedream, edicion de la composicion con la moto real),
#   alineada con ECC para que la moto real tape exactamente a la que dibujo la IA.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = os.path.expanduser('~/.fonts/')
W, H = 1080, 1920
RED1, RED2 = np.array([255, 74, 61], np.float32), np.array([184, 16, 26], np.float32)
DARK = (36, 29, 29)
SCENE, LOGO, OUT = sys.argv[1:4]
SOLO_LOGO = '--solo-logo' in sys.argv

def russo(s): return ImageFont.truetype(FD + 'RussoOne-Regular.ttf', s)
def barlow(w, s): return ImageFont.truetype(FD + f'barlow-condensed-{w}.ttf', s)

def text_mask(t, f, tr=0, shear=0.0):
    """Mascara de una linea, con tracking y cursiva (shear), recortada al contenido."""
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    w = int(sum(d0.textlength(c, font=f) for c in t) + tr * (len(t) - 1)) + 40
    h = int(f.size * 1.4)
    m = Image.new('L', (w + int(h * shear) + 20, h), 0); d = ImageDraw.Draw(m); x = 20 + int(h * shear)
    for c in t: d.text((x, 0), c, font=f, fill=255); x += d.textlength(c, font=f) + tr
    if shear:
        m = m.transform(m.size, Image.AFFINE, (1, shear, 0, 0, 1, 0), Image.BICUBIC)
    return m.crop(m.getbbox())

def place(img, m, cx, y, fill, outline=0, shadow=0.55, blur=14, off=(0, 6)):
    """Pega la mascara centrada en cx con sombra suave, contorno blanco fino y relleno (color o 'red' degradado)."""
    x = int(cx - m.width / 2)
    pad = 40
    big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    if shadow:
        sh = big.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 20)] * 3 + [sh]), (x - pad + off[0], y - pad + off[1]))
    if outline:
        ol = big.filter(ImageFilter.MaxFilter(outline * 2 + 1))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 255)] * 3 + [ol]), (x - pad, y - pad))
    if fill == 'red':
        g = np.clip(np.arange(big.height)[:, None] / big.height, 0, 1)
        g = np.clip((g - pad / big.height) / (m.height / big.height), 0, 1)[..., None]
        col = RED1 * (1 - g) + RED2 * g
        col = np.broadcast_to(col, (big.height, big.width, 3))
        layer = Image.fromarray(np.dstack([col, np.asarray(big)[..., None].astype(np.float32)]).astype(np.uint8), 'RGBA')
    else:
        layer = Image.merge('RGBA', [Image.new('L', big.size, c) for c in fill] + [big])
    img.alpha_composite(layer, (x - pad, y - pad))
    return y + m.height

def clock(size, col):
    s = size * 4; m = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    w = s // 9
    d.ellipse((w // 2, w // 2, s - w // 2, s - w // 2), outline=col, width=w)
    c = s // 2
    d.line((c, c, c, int(s * 0.26)), fill=col, width=w); d.line((c, c, int(s * 0.70), int(s * 0.60)), fill=col, width=w)
    d.ellipse((c - w * 0.6, c - w * 0.6, c + w * 0.6, c + w * 0.6), fill=col)
    return m.resize((size, size), Image.LANCZOS)

img = Image.open(SCENE).convert('RGBA')

# ---- titulo arriba (zona vacia del estudio) ----
SH = 0.18   # cursiva como el video de referencia
y = place(img, text_mask('EN ESTAS FIESTAS' if SOLO_LOGO else 'ESTA NAVIDAD', russo(62), tr=6, shear=SH), W / 2, 250, (255, 255, 255), shadow=0.6, blur=10, off=(0, 4))
y = place(img, text_mask('LLEVATE', russo(150), tr=2, shear=SH), W / 2, y + 30, 'red', outline=3, shadow=0.35, blur=16)
y = place(img, text_mask('TU MOTO', russo(150), tr=2, shear=SH), W / 2, y + 22, 'red', outline=3, shadow=0.35, blur=16)
print('fin del titulo', y)

if SOLO_LOGO:
    # ---- solo el logo abajo, centrado, con sombra suave ----
    logo = Image.open(LOGO).convert('RGBA'); logo = logo.crop(logo.getbbox())
    lw = 400; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    lx, ly = (W - lw) // 2, 1795 - logo.height
    a = logo.split()[-1]; pad = 40
    big = Image.new('L', (logo.width + 2 * pad, logo.height + 2 * pad), 0); big.paste(a, (pad, pad))
    sh = big.filter(ImageFilter.GaussianBlur(14)).point(lambda p: int(p * 0.35))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 20)] * 3 + [sh]), (lx - pad, ly - pad + 6))
    img.alpha_composite(logo, (lx, ly))
    print('logo', lx, ly, lw, logo.height)
    img.convert('RGB').save(OUT, quality=95, subsampling=0)
    print('ok', OUT); sys.exit(0)

# ---- tarjeta de horario con logo ----
cx0, cy0, cx1, cy1 = 60, 1650, 1020, 1780
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((cx0, cy0 + 8, cx1, cy1 + 8), 30, fill=120)
sh = sh.filter(ImageFilter.GaussianBlur(18))
img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 30)] * 3 + [sh]))
card = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
d.rounded_rectangle((cx0, cy0, cx1, cy1), 30, fill=(255, 255, 255, 245))
img.alpha_composite(card)
logo = Image.open(LOGO).convert('RGBA'); logo = logo.crop(logo.getbbox())
lh = 92; logo = logo.resize((round(logo.width * lh / logo.height), lh), Image.LANCZOS)
lx = cx0 + 30; img.alpha_composite(logo, (lx, (cy0 + cy1) // 2 - lh // 2))
dx = lx + logo.width + 28
ImageDraw.Draw(img).line((dx, cy0 + 26, dx, cy1 - 26), fill=(214, 29, 34, 255), width=3)
tx0, tx1 = dx + 28, cx1 - 30
d = ImageDraw.Draw(img)
f1 = barlow('Bold', 36); t1 = 'HOY 24 DE DICIEMBRE'
tr = 5; w1 = sum(d.textlength(c, font=f1) for c in t1) + tr * (len(t1) - 1)
ic = 46; gap = 12
t2 = 'Te esperamos hasta las 14 hs'
s2 = 58
while True:
    f2 = barlow('Bold', s2); w2 = d.textlength(t2, font=f2)
    if ic + gap + w2 <= tx1 - tx0 or s2 < 40: break
    s2 -= 1
cxm = (tx0 + tx1) / 2
x = cxm - w1 / 2
for c in t1: d.text((x, cy0 + 20), c, font=f1, fill=(214, 29, 34)); x += d.textlength(c, font=f1) + tr
bx = int(cxm - (ic + gap + w2) / 2); by = cy0 + 64
img.alpha_composite(clock(ic, (214, 29, 34, 255)), (bx, by + (s2 - ic) // 2 + 6))
d.text((bx + ic + gap, by), t2, font=f2, fill=DARK)
print('tamaño linea 2', s2)

img.convert('RGB').save(OUT, quality=95, subsampling=0)
print('ok', OUT)
