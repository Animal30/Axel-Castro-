# Historia "ULTIMA SEMANA DEL AÑO / ¿Y TODAVIA NO TENES TU MOTO?" (1080x1920), pedida por Nahuel el 28/12: marketinera y que no parezca IA.
# Foto REAL: ultimo cuadro del clip DJI 0551 (Drive de Navidad, Keller Crono 110 roja de tres cuartos frente al local).
# La moto queda nitida y el fondo se desenfoca de a poco segun la distancia a la moto (como una camara con poca profundidad de campo).
# Mascara: recorte de Higgsfield + espejo izquierdo y vidrio del espejo derecho rehechos a mano (ver navidad_14hs.py).
# Uso: python3 ultima_semana.py FRAME.png MASK.npy OUT.jpg
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

FD = os.path.expanduser('~/.fonts/')
W, H = 1080, 1920
RED1, RED2 = np.array([255, 96, 78], np.float32), np.array([190, 18, 26], np.float32)
FRAME, MASK, OUT = sys.argv[1:4]

def F(w, s): return ImageFont.truetype(f'{FD}barlow-condensed-{w}.ttf', s)

# ---------- foto ----------
fr = np.asarray(Image.open(FRAME).convert('RGB')).astype(np.float32)
M = np.load(MASK).astype(np.float32)
ys, xs = np.where(M > 0.5); bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
BW = 900                                    # ancho de la moto en la historia: 90 px de aire a cada lado
s = BW / (bx1 - bx0)
BOT = 1585                                  # donde apoyan las ruedas
ox = W / 2 - (bx0 + bx1) / 2 * s; oy = BOT - by1 * s
A = np.float32([[s, 0, ox], [0, s, oy]])
# el cuadro no llega a cubrir toda la historia: se rellena con espejo (despues va desenfocado)
big = cv2.warpAffine(fr, A, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
m = cv2.warpAffine(M, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
m = np.clip(m, 0, 1)
# borde 1 px hacia adentro: sin el filete claro del asfalto que quedaba en el contorno
m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 0.7)

# profundidad de campo: nitido pegado a la moto, desenfoque suave cerca, fuerte lejos
dist = nd.distance_transform_edt(m < 0.5)
# desenfoque "normalizado" sin la moto: asi el rojo de la moto no se derrama sobre el fondo (sin aureola de recorte)
inv = 1 - np.clip(cv2.dilate(m, np.ones((5, 5), np.uint8)), 0, 1)
def nblur(sig):
    num = cv2.GaussianBlur(big * inv[..., None], (0, 0), sig); den = cv2.GaussianBlur(inv, (0, 0), sig)[..., None]
    return num / np.maximum(den, 1e-3)
b1 = nblur(4); b2 = nblur(16)
k1 = np.clip(dist / 25, 0, 1)[..., None]; k2 = np.clip((dist - 40) / 160, 0, 1)[..., None]
bg = big * (1 - k1) + b1 * k1; bg = bg * (1 - k2) + b2 * k2
# fondo: mas oscuro y menos saturado para que manden la moto y el texto (parejo, sin bandas)
lum = bg @ np.array([0.299, 0.587, 0.114], np.float32)
bg = lum[..., None] + (bg - lum[..., None]) * 0.75
bg = bg * 0.62
bg = bg * np.array([0.96, 1.0, 1.05], np.float32)   # sombras apenas frias para que resalte el rojo
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H * 0.55) / (H * 0.75)) ** 2)
bg = bg * (1 - 0.35 * np.clip(r - 0.4, 0, 1)[..., None] ** 1.4)
# moto: un toque mas de contraste y color
mo = big.copy()
ml = mo @ np.array([0.299, 0.587, 0.114], np.float32)
mo = ml[..., None] + (mo - ml[..., None]) * 1.08
mo = mo + 0.08 * (mo - 128)
# sombra de contacto suave debajo de la moto
sh = cv2.GaussianBlur((m > 0.5).astype(np.float32), (0, 0), 18)
sh = np.roll(sh, 14, axis=0) * 0.35
bg = bg * (1 - sh[..., None])
mm = m[..., None]
out = mo * mm + bg * (1 - mm)
sharp = np.asarray(Image.fromarray(np.clip(mo, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 60, 2))).astype(np.float32)
out = sharp * mm + bg * (1 - mm)
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
print('moto', int(ox + bx0 * s), int(ox + bx1 * s), int(oy + by0 * s), int(oy + by1 * s))

# ---------- texto ----------
def spaced_w(d, t, f, tr): return sum(d.textlength(c, font=f) for c in t) + tr * (len(t) - 1)

def text_mask(t, f, tr=0):
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    w = int(spaced_w(d0, t, f, tr)) + 80; h = int(f.size * 1.5)
    mk = Image.new('L', (w, h), 0); d = ImageDraw.Draw(mk); x = 40
    for c in t: d.text((x, 0), c, font=f, fill=255); x += d.textlength(c, font=f) + tr
    return mk.crop(mk.getbbox())

def put(img, mk, cx, y, fill, outline=0, shadow=0.7, blur=14, off=(0, 6)):
    x = int(cx - mk.width / 2); pad = 40
    bm = Image.new('L', (mk.width + 2 * pad, mk.height + 2 * pad), 0); bm.paste(mk, (pad, pad))
    if shadow:
        s_ = bm.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * shadow))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', bm.size, 10)] * 3 + [s_]), (x - pad + off[0], y - pad + off[1]))
    if outline:
        ol = bm.filter(ImageFilter.MaxFilter(outline * 2 + 1))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', bm.size, 255)] * 3 + [ol]), (x - pad, y - pad))
    if fill == 'red':
        g = np.clip((np.arange(bm.height)[:, None] - pad) / mk.height, 0, 1)[..., None]
        col = np.broadcast_to(RED1 * (1 - g) + RED2 * g, (bm.height, bm.width, 3))
        lay = Image.fromarray(np.dstack([col, np.asarray(bm)[..., None].astype(np.float32)]).astype(np.uint8), 'RGBA')
    else:
        lay = Image.merge('RGBA', [Image.new('L', bm.size, c) for c in fill] + [bm])
    img.alpha_composite(lay, (x - pad, y - pad))
    return y + mk.height

d = ImageDraw.Draw(img)
# linea chica con rayitas
mk = text_mask('ÚLTIMA SEMANA DEL AÑO', F('SemiBold', 50), tr=9)
y = 250
put(img, mk, W / 2, y, (255, 255, 255), shadow=0.8, blur=8, off=(0, 3))
ly = y + mk.height // 2
for a_, b_ in ((W / 2 - mk.width / 2 - 100, W / 2 - mk.width / 2 - 26), (W / 2 + mk.width / 2 + 26, W / 2 + mk.width / 2 + 100)):
    d.line((a_, ly, b_, ly), fill=(255, 255, 255, 255), width=4)
y = put(img, text_mask('¿Y TODAVÍA NO TENÉS', F('Bold', 104), tr=1), W / 2, y + mk.height + 34, (255, 255, 255), shadow=0.8, blur=12)
y = put(img, text_mask('TU MOTO?', F('Black', 250), tr=2), W / 2, y + 22, 'red', outline=3, shadow=0.7, blur=18)
print('fin titulo', y)

# ---------- dias que quedan del año: 28 al 31, el 31 en rojo ----------
days = [('LUN', '28'), ('MAR', '29'), ('MIÉ', '30'), ('JUE', '31')]
cw, ch, gap = 168, 132, 22
tot = len(days) * cw + (len(days) - 1) * gap
x0 = (W - tot) // 2; y0 = 1625
shl = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(shl)
for i in range(len(days)):
    x = x0 + i * (cw + gap); ds.rounded_rectangle((x, y0 + 8, x + cw, y0 + ch + 8), 22, fill=150)
img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [shl.filter(ImageFilter.GaussianBlur(14))]))
d = ImageDraw.Draw(img)
fd, fn = F('SemiBold', 34), F('Black', 80)
for i, (dn, num) in enumerate(days):
    x = x0 + i * (cw + gap); last = i == len(days) - 1
    fill = (214, 29, 34, 255) if last else (255, 255, 255, 240)
    d.rounded_rectangle((x, y0, x + cw, y0 + ch), 22, fill=fill)
    tc = (255, 255, 255) if last else (150, 20, 26)
    nc = (255, 255, 255) if last else (30, 24, 24)
    wdn = spaced_w(d, dn, fd, 4); xx_ = x + cw / 2 - wdn / 2
    for c in dn: d.text((xx_, y0 + 10), c, font=fd, fill=tc); xx_ += d.textlength(c, font=fd) + 4
    d.text((x + cw / 2 - d.textlength(num, font=fn) / 2, y0 + 30), num, font=fn, fill=nc)

img.convert('RGB').save(OUT, quality=95, subsampling=0)
print('ok', OUT)
