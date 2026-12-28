# Historia "KELLER / STRATUS / PLUS 150" (1080x1920), pedida por Nahuel el 28/12: una buena foto o cuadro de video de la Stratus para historias.
# Foto REAL: cuadro 83 (3,46 s) del clip DJI 0577 del Drive de Navidad. Es el unico cuadro de la Stratus negra entera y sin personas:
# 3/4 de frente, el espejo alto entra justo (41 px del borde). En el resto de las tomas el espejo, la cola o la rueda quedan cortados,
# o aparece el presentador / gente en la calle (detector de personas limpio en 3,2-3,9 s).
# v1 (rechazada 28/12): fondo desenfocado tipo camara + moto recortada -> "no uses mas ese fondo desenfocado", "la moto parece ladeada
# y que esta flotando". v2 (esta): la foto ENTERA y nitida, sin recortar la moto (sigue apoyada en su piso real).
#  - Enderezada: la camara apuntaba un poco hacia abajo y girada; las verticales fugan a un punto debajo-izquierda. Girando 10 grados
#    ese punto queda justo debajo de la moto: la moto se ve derecha y los postes abren apenas hacia afuera, como mirando hacia abajo.
#  - Moto grande y centrada (espejo en y 150, rueda en y 1523) y el titulo ABAJO sobre el asfalto real: asi casi no hay fondo inventado.
#  - Lo que falta se completa sin desenfocar y sin manchas: cielo (plano de color del cielo real + grano), alero del local (frente blanco,
#    borde oscuro y cara de abajo siguiendo sus lineas reales medidas en el cuadro 4K), pilar gris en lugar del cartel rojo "brescia"
#    del local vecino (color real de la pared que se ve al lado del cartel, con caida de luz suave). Solo escalones y asfalto de las
#    esquinas van con LaMa (ventanas de 512 px), con una franja de 8 px fundida y grano igualado al asfalto real (sin raya en el empalme).
# Uso: python3 stratus_plus.py FRAME.png REMBG_MASK.png LAMA.onnx OUT.jpg
#   FRAME: ffmpeg -i 0577.mp4 -vf "select=eq(n\,83)" -frames:v 1 f83.png   (4K vertical 2160x3840)
#   REMBG_MASK: rembg con session birefnet-general-lite, only_mask=True (solo para medir la caja de la moto)
#   LAMA.onnx: https://huggingface.co/Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx (entrada fija 512x512)
import sys, os
import numpy as np, cv2
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = os.path.expanduser('~/.fonts/')
W, H = 1080, 1920
RED1, RED2 = np.array([255, 96, 78], np.float32), np.array([190, 18, 26], np.float32)
FRAME, RMASK, LAMA, OUT = sys.argv[1:5]
ROT = float(os.environ.get('ROT', 10.0))    # grados antihorario: deja el punto de fuga de las verticales justo debajo de la moto

def F(w, s): return ImageFont.truetype(f'{FD}barlow-condensed-{w}.ttf', s)

# ---------- mascara (solo para la caja de la moto) ----------
def clean_mask(im, M):
    im = im.astype(np.int32)
    yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]]
    R, G = im[..., 0], im[..., 1]; mn = im.min(2); mx = im.max(2)
    z = ((xx > 1555) & (yy < 1060)) | ((xx > 1493) & (yy < 760))
    z |= (xx > 1450) & (xx < 1560) & (yy > 640) & (yy < 1000) & ((R > G + 35) | (mn > 150))
    line_y = 758 + (xx - 1452) * (823 - 758) / (1542 - 1452)
    stalk = (xx > 1440) & (xx < 1490) & (yy > 630) & (yy < 725) & (mx < 75)
    z |= (xx >= 1452) & (xx < 1565) & (yy < line_y) & (yy > 650) & ~stalk
    M = M.copy(); M[z] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((M > 0.5).astype(np.uint8))
    return lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])

fr = np.asarray(Image.open(FRAME).convert('RGB'))
M = clean_mask(fr, np.asarray(Image.open(RMASK).convert('L')).astype(np.float32) / 255)
ys, xs = np.where(M)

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

# titulo ABAJO, sobre el asfalto real (asi la moto puede ir grande y casi no hay que inventar fondo)
mk_k = text_mask('KELLER', F('SemiBold', 44), tr=18)
mk_s = text_mask('STRATUS', F('Black', 150), tr=2)
mk_p = text_mask('PLUS 150', F('Bold', 108), tr=6)
GAPX, G1 = 30, 20
LINE2_BOT = 1728                            # base de STRATUS / PLUS 150 (arriba de la barra de respuesta de IG)

# ---------- foto enderezada y ubicada ----------
c = ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2)
R = cv2.getRotationMatrix2D(c, ROT, 1.0)
P = np.stack([xs, ys, np.ones_like(xs)], 1).astype(np.float32) @ R.T
bx0, by0 = P.min(0); bx1, by1 = P.max(0)
TOPB = int(os.environ.get('TOPB', 150))    # punta del espejo (debajo de la barra de progreso y el nombre de IG)
BOT = LINE2_BOT - mk_s.height - G1 - mk_k.height - 46   # donde apoya la rueda, con aire sobre el titulo
s = (BOT - TOPB) / (by1 - by0)
Sm = np.array([[s, 0, W / 2 - (bx0 + bx1) / 2 * s], [0, s, BOT - by1 * s], [0, 0, 1]])
T = (Sm @ np.vstack([R, [0, 0, 1]]))[:2]
# primero se achica la foto con INTER_AREA (nitida, sin aliasing) y despues se rota/ubica
pre = cv2.resize(fr, (round(fr.shape[1] * s), round(fr.shape[0] * s)), interpolation=cv2.INTER_AREA)
T2 = T.copy(); T2[:, :2] /= s
can = cv2.warpAffine(pre, T2.astype(np.float32), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)  # sin borde negro que oscurezca el canto
valid = cv2.warpAffine(np.ones(pre.shape[:2], np.uint8), T2.astype(np.float32), (W, H), flags=cv2.INTER_NEAREST, borderValue=0)
valid = cv2.erode(valid, np.ones((7, 7), np.uint8))
# cartel rojo "brescia" del local vecino: se tapa con la pared gris del pilar donde esta colgado.
# Geometria medida en el cuadro 4K: canto izquierdo del cartel, linea de arriba de la persiana, borde del escalon
xL = lambda y: 2156 - 0.2826 * (y - 513)
ytop = lambda x: 227 - 0.353 * (x - 1553)
yplat = lambda x: 1107 + 0.1 * (x - 1950)
xcl = lambda y: 1320 - 0.17 * y                # canto izquierdo del alero (vertical con la fuga de la toma)
Ti = cv2.invertAffineTransform(T.astype(np.float64))
yc_, xc_ = np.mgrid[0:H, 0:W].astype(np.float32)
x4 = Ti[0, 0] * xc_ + Ti[0, 1] * yc_ + Ti[0, 2]
y4 = Ti[1, 0] * xc_ + Ti[1, 1] * yc_ + Ti[1, 2]
bike = cv2.warpAffine(M.astype(np.uint8), T.astype(np.float32), (W, H), flags=cv2.INTER_NEAREST, borderValue=0)
bike_d = cv2.dilate(bike, np.ones((15, 15), np.uint8)) > 0
# alfa con borde suave de 1 px (distancia en px del lienzo)
aw = np.clip((x4 - xL(y4) + 3) * s + 0.5, 0, 1) * np.clip((yplat(x4) - y4) * s + 0.5, 0, 1) * np.clip((y4 - ytop(x4)) * s + 0.5, 0, 1)
aw[cv2.dilate(bike, np.ones((3, 3), np.uint8)) > 0] = 0   # pegado a la moto (el espejo toca el cartel)
wall = aw > 0
hole = (valid == 0) & ~bike_d & ~wall
sky = hole & (x4 < xcl(y4) - 4) & (y4 < 600)
print('moto x', int(bx0 * s + Sm[0, 2]), int(bx1 * s + Sm[0, 2]), 'y', int(TOPB), BOT, 'escala', round(s, 4), 'relleno %', round(100 * hole.mean(), 1))
dbg = os.environ.get('DEBUG_HOLE')
if dbg:
    d_ = can.copy(); d_[hole] = (255, 0, 255); d_[wall] = (0, 255, 255); d_[sky] = (0, 120, 255); cv2.imwrite(dbg, cv2.cvtColor(d_, cv2.COLOR_RGB2BGR))

# ---------- relleno LaMa por pasos de 512 px ----------
sess = ort.InferenceSession(LAMA, providers=['CPUExecutionProvider'])
def lama(rgb, m):
    x = (rgb.astype(np.float32) * (1 - m[..., None].astype(np.float32))).transpose(2, 0, 1)[None] / 255   # el hueco va en negro, como en el entrenamiento
    out = sess.run(None, {'image': x.astype(np.float32), 'mask': m.astype(np.float32)[None, None]})[0][0].transpose(1, 2, 0)
    return np.clip(out, 0, 255)

img = can.astype(np.float32)
rng = np.random.default_rng(83)
def grain(sd, shape):
    n = cv2.GaussianBlur(rng.normal(0, 1, shape).astype(np.float32), (0, 0), 0.6)
    return n / n.std() * sd

# pared del pilar: color real de la pared que se ve a la derecha del cartel, apenas mas oscura arriba (sombra del alero)
ref = (x4 > 2118) & (x4 < 2158) & (y4 > 960) & (y4 < 1088) & (valid > 0) & ~bike_d
base = img[ref].mean(0)
sd = float(np.median(np.abs(img - cv2.GaussianBlur(img, (0, 0), 1.5))[ref]) * 1.48)
t = np.clip((y4 - ytop(x4)) / (yplat(x4) - ytop(x4)), 0, 1)[..., None]
lf = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 45); lf /= lf.std()
hx = np.clip((x4 - 2100) / 700, 0, 1)[..., None]     # un poco mas de luz hacia afuera, como en la foto
wcol = base[None, None] * ((0.84 + 0.16 * t) * (1 + 0.04 * hx) * (1 + 0.02 * lf[..., None])) + grain(sd, (H, W))[..., None]
img = (img * (1 - aw[..., None]) + wcol * aw[..., None]).astype(np.float32)
print('pared', base.round(1), 'grano', round(sd, 2))

def surface(known, feats=()):
    """color de una superficie lisa: modelo lineal ajustado a lo real + correccion que empalma con el borde de la foto"""
    A = np.stack([f_[known] for f_ in feats] + [np.ones(int(known.sum()), np.float32)], 1)
    coef = np.linalg.lstsq(A, img[known], rcond=None)[0]
    syn = np.stack(list(feats) + [np.ones((H, W), np.float32)], -1) @ coef
    w_ = known.astype(np.float32)
    bw = cv2.GaussianBlur(w_, (0, 0), 22)
    corr = cv2.GaussianBlur((img - syn) * w_[..., None], (0, 0), 22) / (bw[..., None] + 1e-4) * np.clip(bw / 0.12, 0, 1)[..., None]
    sd_ = float(np.median(np.abs(img - cv2.GaussianBlur(img, (0, 0), 1.5))[known]) * 1.48)
    return (syn + corr).astype(np.float32), sd_

inframe = (valid > 0) & ~bike_d
# cielo: plano ajustado al cielo real cercano (sin postes ni cables)
lumc = img @ np.array([0.299, 0.587, 0.114], np.float32)
gx = np.abs(cv2.Sobel(lumc, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(lumc, cv2.CV_32F, 0, 1))
cand = inframe & (y4 < 450) & (x4 > 10) & (x4 < xcl(y4) - 60) & (gx < 40)
cand &= lumc > np.median(lumc[cand]) - 14
skyv, sd_s = surface(cand, (xc_, yc_))
img[sky] = (skyv + grain(sd_s, (H, W))[..., None])[sky]
print('cielo grano', round(sd_s, 2), 'px', int(sky.sum()))

# alero del local: frente blanco, borde oscuro y cara de abajo, siguiendo sus lineas reales hacia arriba
yfu = lambda x: 28 - 0.6 * (x - 1500)          # arriba del borde oscuro
yfl = lambda x: 86 - 0.61 * (x - 1500)         # abajo del borde oscuro
top = hole & ~sky & (y4 < ytop(x4) + 2) & (x4 > xcl(y4) - 6)
face_k = inframe & (x4 > 1330) & (x4 < 1545) & (y4 < yfu(x4) - 5)
fasc_k = inframe & (x4 > 1490) & (x4 < 1660) & (y4 > yfu(x4) + 7) & (y4 < yfl(x4) - 7)
u = ((y4 - yfl(x4)) / (ytop(x4) - yfl(x4))).astype(np.float32)
und_k = inframe & (x4 > 1560) & (x4 < 2150) & (u > 0.06) & (u < 0.94)
face, sd1 = surface(face_k)
fasc, sd2 = surface(fasc_k)
und, sd3 = surface(und_k, (u,))
a1 = np.clip((y4 - yfu(x4)) * s + 0.5, 0, 1).astype(np.float32)[..., None]
a2 = np.clip((y4 - yfl(x4)) * s + 0.5, 0, 1).astype(np.float32)[..., None]
col = face * (1 - a1) + fasc * a1
col = col * (1 - a2) + und * a2
col += grain(max(sd1, sd3), (H, W))[..., None]
img[top] = col[top]
print('alero px', int(top.sum()), 'frente', face_k.sum(), 'borde', fasc_k.sum(), 'abajo', und_k.sum())

todo = hole & ~sky & ~top
# en el asfalto LaMa rehace tambien una franja de 8 px de foto, y despues se funde de a poco (sin linea en el empalme)
asf = hole & ~sky & ~top & (y4 > 2300)
dist_in = cv2.distanceTransform((~asf).astype(np.uint8), cv2.DIST_L2, 5)
marg = (~hole) & (valid > 0) & ~bike_d & ~wall & (dist_in <= 8) & (y4 > 2300)
real_m = img.copy()
todo = todo | marg
WS = 512
xs_ = [0, 284, W - WS]; ys_ = list(range(0, H - WS, 176)) + [H - WS]
for it in range(14):
    if not todo.any(): break
    cand = []
    for y0 in ys_:
        for x0 in xs_:
            t = todo[y0:y0 + WS, x0:x0 + WS]
            if t.any(): cand.append((1 - t.mean(), y0, x0))
    cand.sort(reverse=True)
    n_done = 0
    for k, (_, y0, x0) in enumerate(cand):
        t = todo[y0:y0 + WS, x0:x0 + WS].copy()
        if not t.any(): continue
        # ventanas con poco contexto esperan; si ninguna sirve, se hace la mejor igual
        if 1 - t.mean() < 0.45 and not (k == 0 and n_done == 0): continue
        # se rellena solo la parte del hueco hasta 220 px de lo conocido; lo mas lejano espera al paso siguiente
        dist = cv2.distanceTransform(t.astype(np.uint8), cv2.DIST_L2, 5)
        fillm = t & (dist <= 220)
        res = lama(img[y0:y0 + WS, x0:x0 + WS].astype(np.uint8), t)
        reg = img[y0:y0 + WS, x0:x0 + WS]
        reg[fillm] = res[fillm]
        todo[y0:y0 + WS, x0:x0 + WS] = t & ~fillm
        n_done += 1
    print('paso', it, 'ventanas', n_done, 'falta %', round(100 * todo.mean(), 2))

am = np.clip(1 - (dist_in - 0.5) / 8, 0, 1)[..., None]   # 1 en el borde del hueco, 0 a 8 px dentro de la foto
img = np.where(marg[..., None], real_m * (1 - am) + img * am, img).astype(np.float32)

# grano: LaMa deja el asfalto un poco mas liso que la foto; se le suma el grano que le falta
lam = hole & ~sky & ~top & (y4 > 2300)          # solo el asfalto (no los escalones ni la vereda)
hp = img - cv2.GaussianBlur(img, (0, 0), 1.2)
realg = inframe & (y4 > 2400) & (cv2.erode(inframe.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0)
fillg = cv2.erode(lam.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
sr, sf = float(np.std(hp[realg])), float(np.std(hp[fillg]))
if sf < sr:
    ex = grain(np.sqrt(sr ** 2 - sf ** 2), (H, W))
    lw = cv2.GaussianBlur(lam.astype(np.float32), (0, 0), 3)
    img = img + (ex * lw)[..., None]
print('grano asfalto foto', round(sr, 2), 'relleno', round(sf, 2))

# costura: suavizado muy leve SOLO sobre el borde entre foto y relleno (unos pocos px)
fake = hole & ~wall                         # la pared tiene borde propio (canto nitido), no se suaviza
edge = (cv2.dilate(fake.astype(np.uint8), np.ones((5, 5), np.uint8)) & cv2.dilate((~fake & ~wall).astype(np.uint8), np.ones((5, 5), np.uint8))) > 0
edge &= y4 <= 2300                          # el asfalto ya empalma fundido; ahi el suavizado se veia como una raya
img = np.where(edge[..., None], cv2.GaussianBlur(img, (0, 0), 1.0), img)
cv2.imwrite(OUT.replace('.jpg', '_raw.png'), cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))

# ---------- look (como las historias de modelo: contraste suave, cielo apenas mas denso, sin desenfoque) ----------
a = img / 255
a = a + 0.10 * (a - 0.5) * (1 - np.abs(2 * a - 1))
lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
a = lum[..., None] + (a - lum[..., None]) * 1.08
hl = np.clip((lum - 0.62) / 0.38, 0, 1)[..., None]
a = a * (1 - 0.22 * hl)                     # baja el cielo blanco para que se lea el texto blanco
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
a = a * (1 - (np.clip((r - 0.55) / 0.6, 0, 1) ** 1.6 * 0.24))[..., None]
pic = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
img = pic.convert('RGBA')

# ---------- texto ----------
d = ImageDraw.Draw(img)
y2 = LINE2_BOT - mk_s.height                # STRATUS rojo + PLUS 150 blanco en una linea, apoyados en la misma base
y1 = y2 - G1 - mk_k.height
put(img, mk_k, W / 2, y1, (255, 255, 255), shadow=0.85, blur=8, off=(0, 3))
ly = y1 + mk_k.height // 2
for a_, b_ in ((W / 2 - mk_k.width / 2 - 100, W / 2 - mk_k.width / 2 - 26), (W / 2 + mk_k.width / 2 + 26, W / 2 + mk_k.width / 2 + 100)):
    d.line((a_, ly, b_, ly), fill=(255, 255, 255, 255), width=4)
tw = mk_s.width + GAPX + mk_p.width
x0 = W / 2 - tw / 2
put(img, mk_s, x0 + mk_s.width / 2, y2, 'red', outline=3, shadow=0.7, blur=16)
put(img, mk_p, x0 + mk_s.width + GAPX + mk_p.width / 2, LINE2_BOT - mk_p.height, (255, 255, 255), shadow=0.85, blur=12)
print('titulo', y1, LINE2_BOT, 'ancho', int(tw))

img.convert('RGB').save(OUT, quality=95, subsampling=0)
print('ok', OUT)
