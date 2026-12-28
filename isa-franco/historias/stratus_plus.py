# Historia "KELLER / STRATUS / PLUS 150" (1080x1920), pedida por Nahuel el 28/12: una buena foto o cuadro de video de la Stratus para historias.
# Foto REAL: cuadro 83 (3,46 s) del clip DJI 0577 del Drive de Navidad. Es el unico cuadro de la Stratus negra entera y sin personas:
# 3/4 de frente, el espejo alto entra justo (41 px del borde). En el resto de las tomas el espejo, la cola o la rueda quedan cortados,
# o aparece el presentador / gente en la calle (detector de personas limpio en 3,2-3,9 s).
# Estilo de la de "ultima semana" (aprobada): moto nitida, fondo mas oscuro y un poco frio. Aca el desenfoque va por PROFUNDIDAD
# (el piso donde apoya la rueda queda en foco, el local y las motitos de atras van desenfocados) y sin sombra agregada.
# Mascara: rembg birefnet-general-lite + limpieza a mano (las motitos de la vidriera quedaban pegadas al manubrio).
# Uso: python3 stratus_plus.py FRAME.png REMBG_MASK.png OUT.jpg
#   FRAME: ffmpeg -i 0577.mp4 -vf "select=eq(n\,83)" -frames:v 1 f83.png   (4K vertical 2160x3840)
#   REMBG_MASK: rembg con session birefnet-general-lite, only_mask=True
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

FD = os.path.expanduser('~/.fonts/')
W, H = 1080, 1920
RED1, RED2 = np.array([255, 96, 78], np.float32), np.array([190, 18, 26], np.float32)
FRAME, RMASK, OUT = sys.argv[1:4]

def F(w, s): return ImageFont.truetype(f'{FD}barlow-condensed-{w}.ttf', s)

# ---------- mascara ----------
def clean_mask(im, M):
    im = im.astype(np.int32)
    yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]]
    R, G = im[..., 0], im[..., 1]; mn = im.min(2); mx = im.max(2)
    # las dos motitos de la vidriera y el cartel quedan detras del manubrio: fuera
    z = ((xx > 1555) & (yy < 1060)) | ((xx > 1493) & (yy < 760))
    z |= (xx > 1450) & (xx < 1560) & (yy > 640) & (yy < 1000) & ((R > G + 35) | (mn > 150))
    z |= (xx > 1200) & (xx < 1320) & (yy > 640) & (yy < 700) & (mn > 170)
    # pared blanca que se ve entre la abrazadera del espejo y la comando
    z |= (xx > 1395) & (xx < 1470) & (yy > 720) & (yy < 810) & (mn > 160)
    # por encima del borde de arriba de la comando (pulsadores) solo hay scooter; el brazo del espejo se respeta
    line_y = 758 + (xx - 1452) * (823 - 758) / (1542 - 1452)
    stalk = (xx > 1440) & (xx < 1490) & (yy > 630) & (yy < 725) & (mx < 75)
    z |= (xx >= 1452) & (xx < 1565) & (yy < line_y) & (yy > 650) & ~stalk
    xl = np.where(yy < 877, 1542 - (yy - 823) * (22 / 54), 1532)
    z |= (yy >= 815) & (yy <= 905) & (xx > xl + 2) & (xx < 1600)
    z |= (xx > 1495) & (xx < 1565) & (yy > 800) & (yy < 980) & ((R > G + 25) | (mn > 140))
    M = M.copy(); M[z] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((M > 0.5).astype(np.uint8))
    big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    return M * cv2.dilate((lab == big).astype(np.uint8), np.ones((9, 9), np.uint8))

fr = np.asarray(Image.open(FRAME).convert('RGB')).astype(np.float32)
M = clean_mask(fr, np.asarray(Image.open(RMASK).convert('L')).astype(np.float32) / 255).astype(np.float32)
ys, xs = np.where(M > 0.5); bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()

# ---------- texto (primero, para saber donde termina) ----------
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

T_TOP = 215
mk_k = text_mask('KELLER', F('SemiBold', 52), tr=22)
mk_s = text_mask('STRATUS', F('Black', 240), tr=3)
mk_p = text_mask('PLUS 150', F('Bold', 104), tr=10)
G1, G2 = 26, 22
T_END = T_TOP + mk_k.height + G1 + mk_s.height + G2 + mk_p.height

# ---------- foto ----------
TOPB = T_END + 42                           # la punta del espejo, con aire bajo el titulo
BOT = 1712                                  # donde apoya la rueda (arriba de la barra de respuesta de IG)
s = (BOT - TOPB) / (by1 - by0)
ox = W / 2 - (bx0 + bx1) / 2 * s; oy = BOT - by1 * s
A = np.float32([[s, 0, ox], [0, s, oy]])
big = cv2.warpAffine(fr, A, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
# placa de fondo SIN la moto (inpaint a baja resolucion); tambien se borra el cartel rojo de la esquina derecha
# (asi el relleno de los costados no lo repite)
sm = cv2.resize(fr, (540, 960), interpolation=cv2.INTER_AREA).astype(np.uint8)
hole = (cv2.resize(M, (540, 960)) > 0.05).astype(np.uint8)
hole = cv2.dilate(hole, np.ones((7, 7), np.uint8))
hole[135:280, 495:] = 1                     # cartel vertical "brescia" (4K x 1980-2160, y 540-1120)
hole[0:165, 370:398] = 1                    # canto oscuro del edificio pegado al espejo: desenfocado parecia la sombra del espejo
plate = cv2.inpaint(sm, hole, 9, cv2.INPAINT_TELEA)
plate = cv2.resize(plate, (fr.shape[1], fr.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32)
# relleno fuera del cuadro: arriba se estira el borde (cielo liso desenfocado, sin formas repetidas); abajo, a los costados,
# el asfalto se espeja (textura pareja, sin costuras) y lleva el mismo desenfoque por profundidad que el piso real
prep = cv2.warpAffine(plate, A, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
pref = cv2.warpAffine(plate, A, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
wref = np.clip((np.arange(H, dtype=np.float32) - 1150) / 200, 0, 1)[:, None, None]
pbig = prep * (1 - wref) + pref * wref
m = cv2.warpAffine(M, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
m = np.clip(m, 0, 1)
m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 0.7)

b1 = cv2.GaussianBlur(pbig, (0, 0), 3); b2 = cv2.GaussianBlur(pbig, (0, 0), 10)
# desenfoque por PROFUNDIDAD (como una camara real): el piso donde apoya la rueda (y 4K ~3215) esta en foco; el piso que se aleja
# se va desenfocando y el local, las motitos de la vidriera y los arboles (lejos atras) van al maximo aunque toquen el manubrio.
yf = np.repeat(np.arange(fr.shape[0], dtype=np.float32)[:, None], fr.shape[1], 1)
kd = np.where(yf < 2950, np.clip((2950 - yf) / 1300, 0, 1), np.clip((yf - 3400) / 1200, 0, 0.5))
kd = cv2.warpAffine(kd, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None] * 2
inside = cv2.warpAffine(np.ones(M.shape, np.float32), A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
# dentro del cuadro el fondo cercano es el real (con el cartel tapado por la placa)
base = big * inside + pbig * (1 - inside)
signz = np.zeros(M.shape, np.float32); signz[540:1120, 1980:] = 1
signz = cv2.warpAffine(cv2.GaussianBlur(signz, (0, 0), 25), A, (W, H), flags=cv2.INTER_LINEAR)[..., None]
base = base * (1 - signz) + pbig * signz
bg = np.where(kd < 1, base * (1 - kd) + b1 * kd, b1 * (2 - kd) + b2 * (kd - 1))
far = (1 - cv2.GaussianBlur(inside[..., 0], (0, 0), 30)[..., None]) * (1 - wref)
bg = bg * (1 - far) + cv2.GaussianBlur(pbig, (0, 0), 26) * far
lum = bg @ np.array([0.299, 0.587, 0.114], np.float32)
bg = lum[..., None] + (bg - lum[..., None]) * 0.75
bg = bg * 0.66                              # moto negra: un poco menos oscuro que en la roja para que se despegue
bg = bg * np.array([0.96, 1.0, 1.05], np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H * 0.55) / (H * 0.75)) ** 2)
bg = bg * (1 - 0.35 * np.clip(r - 0.4, 0, 1)[..., None] ** 1.4)
mo = big.copy()
ml = mo @ np.array([0.299, 0.587, 0.114], np.float32)
mo = ml[..., None] + (mo - ml[..., None]) * 1.08
mo = mo + 0.08 * (mo - 128)
# sin sombra agregada: el piso alrededor de la rueda es el real (con su sombra) y queda en foco
mm = m[..., None]
sharp = np.asarray(Image.fromarray(np.clip(mo, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 60, 2))).astype(np.float32)
out = sharp * mm + bg * (1 - mm)
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
print('moto', int(ox + bx0 * s), int(ox + bx1 * s), int(oy + by0 * s), int(oy + by1 * s), 'escala', round(s, 4),
      'cuadro x', int(ox), int(ox + fr.shape[1] * s), 'y', int(oy), int(oy + fr.shape[0] * s))

# ---------- texto ----------
d = ImageDraw.Draw(img)
y = T_TOP
put(img, mk_k, W / 2, y, (255, 255, 255), shadow=0.8, blur=8, off=(0, 3))
ly = y + mk_k.height // 2
for a_, b_ in ((W / 2 - mk_k.width / 2 - 110, W / 2 - mk_k.width / 2 - 30), (W / 2 + mk_k.width / 2 + 30, W / 2 + mk_k.width / 2 + 110)):
    d.line((a_, ly, b_, ly), fill=(255, 255, 255, 255), width=4)
y = put(img, mk_s, W / 2, y + mk_k.height + G1, 'red', outline=3, shadow=0.7, blur=18)
y = put(img, mk_p, W / 2, y + G2, (255, 255, 255), shadow=0.8, blur=12)
print('fin titulo', y, 'anchos', mk_k.width, mk_s.width, mk_p.width)

img.convert('RGB').save(OUT, quality=95, subsampling=0)
print('ok', OUT)
