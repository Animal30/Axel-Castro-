# Historia de cierre de Navidad (segunda historia, va despues de la de la Keller Crono 110): agradecimiento a la familia Isa Franco.
# Uso: python3 navidad_gracias.py FONDO.png LOGO.png OUT.jpg
#   FONDO.png = fondo navideno generado en Higgsfield (nano_banana_3, 24/12): pared bordo oscuro con bokeh dorado,
#   ramas de pino con esferas rojas y doradas en las esquinas de arriba, piso oscuro con un circulo de luz al centro.
#   El logo va "apoyado" en ese circulo de luz. Tipografias: Great Vibes (Gracias), Barlow Condensed, Russo One cursiva
#   (la misma de la primera historia) para FELIZ NAVIDAD.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = os.path.expanduser('~/.fonts/')
W, H = 1080, 1920
GOLD1, GOLD2 = np.array([250, 226, 160], np.float32), np.array([200, 150, 62], np.float32)
RED1, RED2 = np.array([255, 74, 61], np.float32), np.array([184, 16, 26], np.float32)
BG, LOGO, OUT = sys.argv[1:4]

def font(name, s): return ImageFont.truetype(FD + name, s)

def text_mask(t, f, tr=0, shear=0.0):
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    w = int(sum(d0.textlength(c, font=f) for c in t) + tr * (len(t) - 1)) if tr else int(d0.textlength(t, font=f))
    h = int(f.size * 1.6)
    m = Image.new('L', (w + 80 + int(h * shear), h), 0); d = ImageDraw.Draw(m); x = 40 + int(h * shear)
    if tr:
        for c in t: d.text((x, f.size * 0.2), c, font=f, fill=255); x += d.textlength(c, font=f) + tr
    else:
        d.text((x, f.size * 0.2), t, font=f, fill=255)   # sin tracking: respeta las ligaduras de la letra cursiva
    if shear: m = m.transform(m.size, Image.AFFINE, (1, shear, 0, 0, 1, 0), Image.BICUBIC)
    return m.crop(m.getbbox())

def grad_layer(big, c1, c2, pad, mh):
    g = np.clip((np.arange(big.height)[:, None] - pad) / mh, 0, 1)[..., None]
    col = np.broadcast_to(c1 * (1 - g) + c2 * g, (big.height, big.width, 3))
    return Image.fromarray(np.dstack([col, np.asarray(big)[..., None].astype(np.float32)]).astype(np.uint8), 'RGBA')

def place(img, m, cx, y, fill, outline=0, shadow=0.6, blur=14, off=(0, 5), glow=0):
    x = int(cx - m.width / 2); pad = 50
    big = Image.new('L', (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    if glow:   # halo calido muy suave detras del dorado
        gl = big.filter(ImageFilter.GaussianBlur(22)).point(lambda p: int(p * glow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, c) for c in (255, 190, 90)] + [gl]), (x - pad, y - pad))
    if shadow:
        sh = big.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 8)] * 3 + [sh]), (x - pad + off[0], y - pad + off[1]))
    if outline:
        ol = big.filter(ImageFilter.MaxFilter(outline * 2 + 1))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 255)] * 3 + [ol]), (x - pad, y - pad))
    if fill == 'gold': layer = grad_layer(big, GOLD1, GOLD2, pad, m.height)
    elif fill == 'red': layer = grad_layer(big, RED1, RED2, pad, m.height)
    else: layer = Image.merge('RGBA', [Image.new('L', big.size, c) for c in fill] + [big])
    img.alpha_composite(layer, (x - pad, y - pad))
    return y + m.height

img = Image.open(BG).convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
d = ImageDraw.Draw(img)

# linea chica con rayitas a los costados
m = text_mask('A TODA LA FAMILIA ISA FRANCO', font('barlow-condensed-SemiBold.ttf', 40), tr=7)
y0 = 600
place(img, m, W / 2, y0, 'gold', shadow=0.7, blur=8, off=(0, 3))
lx0, lx1 = W / 2 - m.width / 2, W / 2 + m.width / 2; ly = y0 + m.height // 2
for a, b in ((lx0 - 90, lx0 - 24), (lx1 + 24, lx1 + 90)):
    d.line((a, ly, b, ly), fill=(225, 190, 115, 255), width=3)

y = place(img, text_mask('Gracias', font('GreatVibes-Regular.ttf', 250)), W / 2, y0 + 70, 'gold', shadow=0.7, blur=12, glow=0.22)
y = place(img, text_mask('por un año más rodando juntos', font('barlow-condensed-SemiBold.ttf', 62)), W / 2, y + 34, (255, 255, 255), shadow=0.75, blur=10, off=(0, 3))

# separador: linea dorada con un rombo al centro
yd = y + 52
d.line((W / 2 - 150, yd, W / 2 - 22, yd), fill=(225, 190, 115, 255), width=2)
d.line((W / 2 + 22, yd, W / 2 + 150, yd), fill=(225, 190, 115, 255), width=2)
d.polygon([(W / 2, yd - 10), (W / 2 + 10, yd), (W / 2, yd + 10), (W / 2 - 10, yd)], fill=(236, 205, 130, 255))

y = place(img, text_mask('¡FELIZ NAVIDAD!', font('RussoOne-Regular.ttf', 84), tr=3, shear=0.18), W / 2, yd + 50, 'red', outline=3, shadow=0.6, blur=14)
print('fin del texto', y)

# logo oficial apoyado en el circulo de luz del piso
logo = Image.open(LOGO).convert('RGBA'); logo = logo.crop(logo.getbbox())
lw = 560; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
lx, lyy = (W - lw) // 2, 1450 - logo.height // 2
a = logo.split()[-1]; pad = 60
big = Image.new('L', (logo.width + 2 * pad, logo.height + 2 * pad), 0); big.paste(a, (pad, pad))
sh = big.filter(ImageFilter.GaussianBlur(20)).point(lambda p: int(p * 0.6))
img.alpha_composite(Image.merge('RGBA', [Image.new('L', big.size, 5)] * 3 + [sh]), (lx - pad, lyy - pad + 14))
img.alpha_composite(logo, (lx, lyy))
print('logo', lx, lyy, lw, logo.height)

img.convert('RGB').save(OUT, quality=95, subsampling=0)
print('ok', OUT)
