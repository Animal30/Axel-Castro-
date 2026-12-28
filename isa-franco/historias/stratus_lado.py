# Historia "KELLER / STRATUS PLUS 150" con otra toma (1080x1920), pedida por Nahuel el 28/12 despues de rechazar la de 3/4 de frente
# ("la moto aparece como si estuviera ladeada ... usa otra toma de otro video, de otro angulo, que se vea mejor").
# Foto REAL sin relleno ni desenfoque: cuadro de 26,80 s del clip DJI 0574 del Drive de Navidad, de costado frente a la vidriera de
# Isa Franco (cartel IsaFranco / Keller arriba). Se ve tanque con la calco STRATUS 150, motor con el logo Keller, faro y caliper rojo.
# Es una toma de detalle: la cola queda fuera de cuadro y la rueda delantera toca el borde (ninguna toma de la Stratus de costado la
# muestra entera; la unica entera sin gente es la de 3/4 de frente que se ve ladeada). Detector de personas limpio en 26,05-27,80 s
# (desde 28,05 s se ve gente adentro del local, atras del vidrio).
# Uso: python3 stratus_lado.py FRAME.png OUT.jpg
#   FRAME: ffmpeg -ss 26.3 -t 0.75 -i 0574.mp4 -vsync 0 g_%02d.png  -> g_13.png (el mas nitido, 26,84 s aprox)
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = os.path.expanduser('~/.fonts/')
W, H = 1080, 1920
RED1, RED2 = np.array([255, 96, 78], np.float32), np.array([190, 18, 26], np.float32)
FRAME, OUT = sys.argv[1:3]
TOP = int(os.environ.get('TOP', 150))       # arriba del titulo (debajo de la barra de progreso y el nombre de IG)

def F(w, s): return ImageFont.truetype(f'{FD}barlow-condensed-{w}.ttf', s)
def spaced_w(d, t, f, tr): return sum(d.textlength(c, font=f) for c in t) + tr * (len(t) - 1)

def text_mask(t, f, tr=0):
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    w = int(spaced_w(d0, t, f, tr)) + 80; h = int(f.size * 1.5)
    mk = Image.new('L', (w, h), 0); d = ImageDraw.Draw(mk); x = 40
    for c in t: d.text((x, 0), c, font=f, fill=255); x += d.textlength(c, font=f) + tr
    return mk.crop(mk.getbbox())

def put(img, mk, cx, y, fill, outline=0, shadow=0.7, blur=14, off=(0, 6)):
    x = int(cx - mk.width / 2); pad = 60
    bm = Image.new('L', (mk.width + 2 * pad, mk.height + 2 * pad), 0); bm.paste(mk, (pad, pad))
    if shadow:
        s_ = bm.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(min(255, p * shadow)))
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

# ---------- foto: el cuadro entero, sin recortar ni rellenar ----------
fr = cv2.cvtColor(cv2.imread(FRAME), cv2.COLOR_BGR2RGB)
assert fr.shape[:2] == (3840, 2160), fr.shape
img = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)

# look de las historias de modelo: contraste suave, vidriera apenas mas densa para que se lea el texto blanco, viñeta leve
a = img / 255
a = a + 0.10 * (a - 0.5) * (1 - np.abs(2 * a - 1))
lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
a = lum[..., None] + (a - lum[..., None]) * 1.08
hl = np.clip((lum - 0.62) / 0.38, 0, 1)[..., None]
a = a * (1 - 0.22 * hl)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
a = a * (1 - (np.clip((r - 0.55) / 0.6, 0, 1) ** 1.6 * 0.24))[..., None]
pic = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
img = pic.convert('RGBA')

# ---------- titulo arriba, sobre la vidriera (la moto ocupa de y 360 para abajo) ----------
mk_k = text_mask('KELLER', F('SemiBold', 44), tr=18)
mk_s = text_mask('STRATUS', F('Black', 150), tr=2)
mk_p = text_mask('PLUS 150', F('Bold', 108), tr=6)
GAPX, G1 = 30, 22
d = ImageDraw.Draw(img)
y1 = TOP
put(img, mk_k, W / 2, y1, (255, 255, 255), shadow=1.0, blur=10, off=(0, 3))
ly = y1 + mk_k.height // 2
for a_, b_ in ((W / 2 - mk_k.width / 2 - 100, W / 2 - mk_k.width / 2 - 26), (W / 2 + mk_k.width / 2 + 26, W / 2 + mk_k.width / 2 + 100)):
    d.line((a_, ly, b_, ly), fill=(255, 255, 255, 255), width=4)
y2 = y1 + mk_k.height + G1
base = y2 + mk_s.height
tw = mk_s.width + GAPX + mk_p.width
x0 = W / 2 - tw / 2
put(img, mk_s, x0 + mk_s.width / 2, y2, 'red', outline=3, shadow=0.95, blur=18)
put(img, mk_p, x0 + mk_s.width + GAPX + mk_p.width / 2, base - mk_p.height, (255, 255, 255), shadow=1.1, blur=14)
print('titulo', y1, base, 'ancho', int(tw))

img.convert('RGB').save(OUT, quality=95, subsampling=0)
print('ok', OUT)
