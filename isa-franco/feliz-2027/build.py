# Isa Franco "2026 -> 2027" (31/12, Nahuel): replica del reel de Bajaj Dominar (IG DhnV7B5tqOF, 12.08 s, 24 fps):
# "2026" en letras de puntos inclinado, entra la moto, se va el 6, se prende la luz de dia y su forma completa "2027",
# frase abajo, despues "FELIZ AÑO NUEVO", glitch y logo a color sobre blanco. Misma musica y mismos tiempos que el original.
# Moto: Keller Quasar 250 (clip DJI 0595 frente a la vidriera de Isa Franco): vista de costado, la optica (barra de luz
# arriba + carcasa rayada a la derecha) forma un 7. Movimiento real START -> 5.5 s, despues queda quieta como el original.
# Uso: python3 build.py SRC_DIR REF.mp4 isafranco-logo-final-video.png OUT.mp4   (ONLY=n,n,... renderiza solo esos cuadros para revisar)
#   SRC_DIR: cuadros de 0595 desde 3.42 s escalados a 1080x1920 (ffmpeg -ss 3.40 -t 2.25 -i 0595.mp4 -vf scale=1080:1920
#            -vsync 0 s_%03d.png) y despues limpiar.py (borra un reflejo gris con forma de persona en la vidriera).
#            s_k es el cuadro (81+k)/23.976 s; s_051 = 5.5055 s es el cuadro final.
# START = 3.67 s: antes, en el borde izquierdo, asoma un poste gris detras de la scooter roja que el detector de personas marca.
import sys, os, subprocess, tempfile, numpy as np, cv2
from PIL import Image, ImageDraw
SRC, REF, LOGO, OUT = sys.argv[1:5]
W, H, FPS, NF = 1080, 1920, 24, 290
SFPS, K0 = 24000 / 1001, 81
START, END = 3.67, 5.5055
def src_frame(k): return cv2.cvtColor(cv2.imread(f'{SRC}/s_{k:03d}.png'), cv2.COLOR_BGR2RGB).astype(np.float32)
def src_at(s):  # cuadro interpolado en el tiempo s del clip
    x = s * SFPS - K0; k = int(np.floor(x)); f = x - k
    a = src_frame(max(1, min(54, k))); b = src_frame(max(1, min(54, k + 1)))
    return a * (1 - f) + b * f

# ---------- color de noche: menos exposicion, rojos vivos, sombras frias, vineta ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.45 * np.clip((((xx - 560) / 760) ** 2 + ((yy - 820) / 1150) ** 2) ** 0.5 - 0.35, 0, 1) ** 1.3
def grade(img):
    x = img / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    red = np.clip((r - np.maximum(g, b)) * 3.0, 0, 1)[..., None]
    x = x * 0.50
    x = np.where(x < 0.5, 0.5 * (2 * x) ** 1.35, 1 - 0.5 * (2 * (1 - np.clip(x, 0, 1))) ** 1.1)
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = Y + (x - Y) * (0.45 + 0.85 * red)
    x = x + np.clip(1 - Y * 3, 0, 1) * np.array([-0.006, 0.004, 0.022], np.float32)
    x = x * VIG[..., None]
    return np.clip(x * 255, 0, 255)

# ---------- letras de puntos 5x7 ----------
G = {
 '0': ['.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.'],
 '2': ['.###.', '#...#', '....#', '...#.', '..#..', '.#...', '#####'],
 '6': ['..##.', '.#...', '#....', '####.', '#...#', '#...#', '.###.'],
 'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
 'N': ['#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#'],
 'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
 'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
 'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
 'V': ['#...#', '#...#', '#...#', '#...#', '#...#', '.#.#.', '..#..'],
 'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
 'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
 'S': ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
 'F': ['#####', '#....', '#....', '####.', '#....', '#....', '#....'],
 'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
 'I': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'],
 'Z': ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
 ',': ['..', '..', '..', '..', '##', '.#', '#.'],
 '.': ['..', '..', '..', '..', '..', '##', '##'],
 ' ': ['..', '..', '..', '..', '..', '..', '..'],
}
ACC = {'Ñ': ('N', ['.##.#', '#.##.']), 'Á': ('A', ['...#.', '..#..'])}
def text_dots(s, p):
    """lista de (col, fila) de cada punto; filas negativas para acentos"""
    pts = []; c0 = 0
    for ch in s:
        base, acc = ACC.get(ch, (ch, None)); g = G[base]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == '#': pts.append((c0 + c, r))
        if acc:
            for r, row in enumerate(acc):
                for c, v in enumerate(row):
                    if v == '#': pts.append((c0 + c, r - 2.2))
        c0 += len(g[0]) + 1
    return pts, c0 - 1
def dots_layer(pts, p, origin, ang, alpha_of=None, size=0.80):
    """puntos cuadrados (supermuestreo 1.5x); origin = esquina sup-izq del bloque, ang = grados (sube a la derecha)"""
    S4 = 3; lay = Image.new('L', (W * S4 // 2, H * S4 // 2), 0)
    sc = S4 / 2; d = ImageDraw.Draw(lay)
    ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    for i, (c, r) in enumerate(pts):
        a = 1.0 if alpha_of is None else alpha_of(i, c, r)
        if a <= 0.01: continue
        u, v = (c + 0.5) * p, (r + 0.5) * p
        x = origin[0] + u * ca + v * sa; y = origin[1] - u * sa + v * ca
        h = p * size / 2
        poly = [(x + dx * ca + dy * sa, y - dx * sa + dy * ca) for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h))]
        d.polygon([(px * sc, py * sc) for px, py in poly], fill=int(255 * a))
    lay = lay.resize((W, H), Image.LANCZOS)
    return np.asarray(lay).astype(np.float32) / 255
def put_text(img, m, col=(255, 255, 255), sh=0.70):
    s = cv2.GaussianBlur(m, (0, 0), 5) * sh
    img = img * (1 - s[..., None])
    return img * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]

ANG = 16.0; P = 16.0
XR, YR = 321, 640   # esquina sup-der del '202': su esquina inf-der queda justo a la izquierda de la optica
pts2026, ncol = text_dots('2026', P)
ca, sa = np.cos(np.radians(ANG)), np.sin(np.radians(ANG))
OX = XR - 17 * P * ca; OY = YR + 17 * P * sa
is6 = [c >= 18 for c, r in pts2026]
rng = np.random.default_rng(2027); delay6 = rng.uniform(0, 0.22, len(pts2026))
TAG = ['AÑO NUEVO,', 'RUTAS NUEVAS.', 'NO TE FRENES.']; PT = 3.6
FEL = ['FELIZ', 'AÑO NUEVO']; PF = 6.0

# ---------- luz de dia en forma de 7 ----------
fz = src_frame(51)
poly = np.array([(352, 652), (358, 626), (424, 598), (438, 574), (500, 576), (502, 752), (452, 752), (452, 618), (430, 626), (366, 660)], np.int32)
reg = np.zeros((H, W), np.uint8); cv2.fillPoly(reg, [poly], 1)
lum = fz.mean(2); m7 = ((lum > 150) & (reg > 0)).astype(np.float32)
m7 = cv2.morphologyEx(m7, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
core = cv2.GaussianBlur(m7, (0, 0), 1.2); b1 = cv2.GaussianBlur(m7, (0, 0), 10); b2 = cv2.GaussianBlur(m7, (0, 0), 38)
def light(img, on):
    if on <= 0: return img
    img = img * (1 - core[..., None] * on) + np.array([255, 255, 255], np.float32) * core[..., None] * on
    img = img + (b1[..., None] * np.array([210, 228, 255], np.float32) * 1.6 + b2[..., None] * np.array([150, 185, 255], np.float32) * 1.4) * on
    return np.clip(img, 0, 255)

def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def s_of(t): return START + (END - START) * ease((t - 0.5) / 1.5)
FZG = grade(fz)
# cierre: logo a color sobre fondo blanco (isafranco-logo-final-video.png), como todas las presentaciones de Isa Franco.
# Nahuel (02/01/2027) no quiere el logo blanco armado de la web; a este le dice "el logo de Isa Franco que es blanco".
lgf = np.asarray(Image.open(LOGO).convert('RGB')).astype(np.float32)
BG = float(np.median(lgf[:100]))                                   # blanco del fondo del archivo (~254)
ys_, xs_ = np.where(lgf.min(2) < 235); lgc = lgf[ys_.min() - 12:ys_.max() + 13, xs_.min() - 12:xs_.max() + 13]
LW = 860; INK = cv2.resize(np.clip(BG - lgc, 0, 255), (LW, int(lgc.shape[0] * LW / lgc.shape[1])), interpolation=cv2.INTER_AREA)

tmp = tempfile.mkdtemp(dir=os.environ.get('TMPDIR')); os.makedirs(f'{tmp}/f')
ONLY = os.environ.get('ONLY')
for n in (range(NF) if not ONLY else [int(v) for v in ONLY.split(',')]):
    t = n / FPS
    if t < 9.875:
        if t < 2.0 - 1e-6:
            sa_, sb_ = s_of(t - 1 / 48), s_of(t + 1 / 48)
            img = grade(np.mean([src_at(s) for s in np.linspace(sa_, sb_, 5)], axis=0)) if t >= 0.5 else grade(src_at(START))
        else:
            img = FZG.copy()
        img = light(img, 1.0 if t >= 3.375 else 0.0)
        # 2026 / 202
        fo = 1.0 - np.clip((t - 7.10) / 0.30, 0, 1)
        if fo > 0:
            def a_of(i, c, r):
                if not is6[i]: return fo
                return 1.0 - np.clip((t - 0.95 - delay6[i]) / 0.10, 0, 1)
            img = put_text(img, dots_layer(pts2026, P, (OX, OY), ANG, a_of))
        # frase
        ta = np.clip((t - 3.45) / 0.25, 0, 1) * fo
        if ta > 0:
            for j, line in enumerate(TAG):
                pts, _ = text_dots(line, PT)
                o = (OX + (7 * P + 22 + j * 11 * PT) * sa, OY + (7 * P + 22 + j * 11 * PT) * ca)
                img = put_text(img, dots_layer(pts, PT, o, ANG, lambda i, c, r: ta, size=0.85) * 0.92, sh=0.6)
        # FELIZ AÑO NUEVO
        fa = np.clip((t - 8.25) / 0.12, 0, 1)
        if fa > 0:
            for j, line in enumerate(FEL):
                pts, _ = text_dots(line, PF)
                img = put_text(img, dots_layer(pts, PF, (40, 690 + j * 11 * PF), 0, lambda i, c, r: fa, size=0.82))
        if t >= 9.79:  # glitch de salida
            g = (t - 9.79) / 0.085; dx = int(8 + 70 * g)
            out = img.copy(); out[..., 0] = np.roll(img[..., 0], dx, 1); out[..., 2] = np.roll(img[..., 2], -dx, 1)
            r2 = np.random.default_rng(n)
            for _ in range(int(6 + 10 * g)):
                y0 = int(r2.uniform(0, H - 60)); hh = int(r2.uniform(10, 90)); out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], int(r2.uniform(-140, 140) * g), 1)
            img = out
    else:
        # blanco con el logo: entra estirado, barrido y con los canales RGB corridos (como el original), se acomoda a los 10.4 s
        # y despues hace un zoom muy suave hasta el final
        e = ease((t - 9.875) / 0.5); sx = (1 + 1.6 * (1 - e) ** 2) * (1 + 0.03 * max(0.0, t - 10.375) / 1.7)
        sy = 1 + 0.03 * max(0.0, t - 10.375) / 1.7; dx = int(45 * (1 - e))
        lw, lh = int(LW * sx), int(INK.shape[0] * sy); a = cv2.resize(INK, (lw, lh), interpolation=cv2.INTER_AREA)
        if dx > 2: a = np.mean([np.roll(a, k, 1) for k in range(-dx, dx + 1, max(1, dx // 6))], axis=0)
        ink = np.zeros((H, W, 3), np.float32); x0 = (W - lw) // 2; y0 = (H - lh) // 2
        for ch, off in ((0, dx), (1, 0), (2, -dx)):
            xs = x0 + off; X0 = max(0, xs); X1 = min(W, xs + lw)
            ink[y0:y0 + lh, X0:X1, ch] = a[:, X0 - xs:X1 - xs, ch]
        img = BG - ink
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{tmp}/f/{n:04d}.png', compress_level=1)
if ONLY: print(tmp); sys.exit()
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/f/%04d.png', '-i', REF, '-map', '0:v', '-map', '1:a',
                '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT], check=True)
print(OUT, NF, 'cuadros', tmp)
