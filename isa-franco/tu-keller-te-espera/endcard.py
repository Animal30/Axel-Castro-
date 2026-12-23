# Cierre del reel (cuadros 288-462 a 25 fps): titulo "Tu Keller te espera" + animacion del logo de Isa Franco.
# Replica los tiempos medidos cuadro a cuadro en la referencia. Las letras del titulo son mascaras sacadas del
# promedio de los cuadros quietos de la referencia (end/tu.png, keller.png, te.png); el fondo de grano es propio.
import os, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
RED = np.array([194, 6, 28], np.float32); WHITE = np.array([252, 252, 252], np.float32)
LOGO_COLOR = '/home/user/cy/logo/isafranco-logo-color.png'
LOGO_STICKER = '/home/user/cy/logo/isafranco-sticker.png'
rng = np.random.default_rng(7)

def _m(n): return cv2.imread(os.path.join(HERE, 'end', n + '.png'), 0).astype(np.float32) / 255
TU, KEL, TE = _m('tu'), _m('keller'), _m('te')
TEX = cv2.GaussianBlur(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 2.0)
TEX = cv2.resize(TEX / TEX.std() * 1.4, (W, H))

def grain_bg(i):
    g = 20 + TEX + rng.normal(0, 2.8, (H, W)).astype(np.float32)
    for _ in range(rng.integers(2, 6)):          # motas de polvo
        x, y = rng.integers(0, W), rng.integers(0, H); r = int(rng.integers(1, 3)); v = float(rng.choice([-10, 18, 30]))
        cv2.circle(g, (int(x), int(y)), r, 20 + v, -1)
    return np.repeat(g[..., None], 3, 2)

def place(m, s, dx=0, dy=0, cx=540, cy=960, blur=0):
    A = np.array([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy + dy]], np.float32)
    out = cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_CUBIC)
    if blur > 1:
        k = np.zeros((1, int(blur)), np.float32); k[:] = 1 / int(blur)
        out = cv2.filter2D(out, -1, k)
    return np.clip(out, 0, 1)

def lerp_tab(tab, i):
    ks = sorted(tab)
    if i <= ks[0]: return tab[ks[0]]
    if i >= ks[-1]: return tab[ks[-1]]
    for a, b in zip(ks[:-1], ks[1:]):
        if a <= i <= b:
            p = (i - a) / (b - a); va, vb = tab[a], tab[b]
            return tuple(x + (y - x) * p for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * p

TU_A = {288: 0, 289: .35, 290: .6, 291: .85, 292: 1}
TU_Y = {289: 60, 290: 53, 291: 36, 292: 26, 293: 19, 294: 15, 295: 11, 296: 8, 297: 5, 298: 4, 299: 3, 300: 2, 301: 1, 302: 0}
TE_A = {298: 0, 299: .35, 300: .55, 301: .75, 302: .9, 303: 1}
TE_Y = {299: 60, 300: 48, 301: 32, 302: 23, 303: 16, 304: 11, 305: 7, 306: 4, 307: 3, 308: 2, 309: 1, 311: 0}
# Keller: entra desde la izquierda con desenfoque de movimiento (escala, desplazamiento x, largo del desenfoque, alfa)
KEL_IN = {292: (1.20, -260, 260, .85), 293: (1.17, -70, 160, 1), 294: (1.15, -12, 40, 1), 295: (1.135, 0, 0, 1)}
KEL_S = {295: 1.135, 296: 1.126, 297: 1.121, 298: 1.094, 299: 1.071, 300: 1.052, 301: 1.037, 302: 1.025, 303: 1.017, 304: 1.010, 305: 1.005, 306: 1.0}
SHINE = {322: -60, 323: 100, 324: 170, 325: 320, 326: 520, 327: 720, 328: 920, 329: 1150}

def title(i):
    img = grain_bg(i)
    hold = 1.0 + 0.034 * min(max((i - 308) / (362 - 308), 0), 1)
    if i >= 289:
        a = lerp_tab(TU_A, i); dy = lerp_tab(TU_Y, i)
        m = place(TU, hold, 0, dy) * a
        img = img * (1 - m[..., None]) + WHITE * m[..., None]
    if i >= 292:
        if i <= 295: s, dx, bl, a = KEL_IN[i]
        else: s, dx, bl, a = lerp_tab(KEL_S, i), 0, 0, 1
        m = place(KEL, s * hold, dx, 0, blur=bl) * a
        col = np.broadcast_to(RED, (H, W, 3)).copy()
        if i in SHINE and 322 <= i <= 329:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = (xx + (yy - 960) * 0.35) - SHINE[i]           # banda inclinada como la cursiva
            g = np.exp(-(d / 70) ** 2) * 0.85
            col = col * (1 - g[..., None]) + np.array([255, 200, 212], np.float32) * g[..., None]
        img = img * (1 - m[..., None]) + col * m[..., None]
    if i >= 299:
        a = lerp_tab(TE_A, i); dy = lerp_tab(TE_Y, i)
        m = place(TE, hold, 0, dy) * a
        img = img * (1 - m[..., None]) + WHITE * m[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)

# ---------- logo ----------
R = {366: 62, 367: 137, 368: 217, 369: 240, 370: 256, 371: 266, 372: 274, 373: 280, 374: 280, 375: 274, 376: 270,
     377: 274, 378: 278, 379: 280, 382: 280, 383: 270, 384: 255, 385: 234, 386: 204, 387: 161, 388: 0}
LS = {370: 1.10, 371: 1.06, 372: 1.02, 373: 1.0}
WIPE = {394: 250, 395: 326, 396: 397, 397: 481, 398: 667, 399: 737, 400: 817, 401: 883, 402: 953, 403: 974, 404: 1010, 405: 1080}
# 388-393: como la X de la referencia, la primera letra del logo sale del circulo, se achica y vuela a su lugar
FLY = {388: (0.55, 1.60, 70), 389: (0.77, 1.38, 30), 390: (0.87, 1.21, 12), 391: (0.93, 1.10, 4), 392: (0.97, 1.05, 0), 393: (1.0, 1.0, 0)}
_lc = Image.open(LOGO_COLOR).convert('RGB').crop((23, 711, 921, 902))
_lw = 420
LOGO_C = np.array(_lc.resize((_lw, int(_lc.height * _lw / _lc.width)), Image.LANCZOS)).astype(np.float32)
_st = Image.open(LOGO_STICKER).convert('RGBA'); _st = _st.crop(_st.getchannel('A').getbbox())
_sw = 785; _st = _st.resize((_sw, int(_st.height * _sw / _st.width)), Image.LANCZOS)
ST = np.array(_st).astype(np.float32)
CX, CY = 540, 900

SLANT, SLANT_Y = 0.435, 126  # corte inclinado como la cursiva del logo (entre la I y la s)
def slant_mask(edge, ramp, x0, sh, sw):
    xs = np.arange(sw)[None, :] + x0
    e = edge + SLANT * (SLANT_Y - np.arange(sh)[:, None])
    return np.clip((e - xs) / ramp + 0.5, 0, 1).astype(np.float32)

def logo(i):
    img = np.zeros((H, W, 3), np.float32)
    if i < 366: return img.astype(np.uint8)
    if i <= 388:
        r = lerp_tab(R, i)
        if r > 0:
            m = np.zeros((H * 2, W * 2), np.float32)
            cv2.circle(m, (CX * 2, CY * 2), int(r * 2), 1.0, -1, lineType=cv2.LINE_AA)
            m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)
            soft = {366: 9, 367: 5, 368: 2}.get(i, 0)
            if soft: m = cv2.GaussianBlur(m, (0, 0), soft)
            img = img * (1 - m[..., None]) + 255 * m[..., None]
            if i >= 370:
                s = lerp_tab(LS, i) if i <= 373 else 1.0
                if i >= 383: s = r / 280 * 0.92
                lw = max(2, int(_lw * s)); lh = max(2, int(LOGO_C.shape[0] * s))
                lg = cv2.resize(LOGO_C, (lw, lh), interpolation=cv2.INTER_AREA)
                x0, y0 = CX - lw // 2, CY - lh // 2
                sub = img[y0:y0 + lh, x0:x0 + lw]; mm = m[y0:y0 + lh, x0:x0 + lw, None]
                img[y0:y0 + lh, x0:x0 + lw] = sub * (1 - mm) + lg * mm
    if 388 <= i <= 393:
        p, sc, bl = FLY[i]
        sh, sw = ST.shape[:2]; x0 = CX - sw // 2
        pw = WIPE[394] - x0 + 60
        pc = ST[:, :pw].copy()
        pc[..., 3] *= slant_mask(WIPE[394], 8, x0, sh, pw)
        pc[..., :3] *= pc[..., 3:] / 255
        nw, nh = max(2, int(pw * sc)), max(2, int(sh * sc))
        pc = cv2.resize(pc, (nw, nh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        if bl: pc = cv2.blur(pc, (int(bl) | 1, 1))
        fx = x0 + (WIPE[394] - x0) / 2  # centro final de la pieza
        cx = CX + (fx - CX) * p
        ox, oy = int(round(cx - nw / 2)), int(round(CY - nh / 2))
        a = pc[..., 3:] / 255
        img[oy:oy + nh, ox:ox + nw] = img[oy:oy + nh, ox:ox + nw] * (1 - a) + pc[..., :3]
    if i >= 394:
        edge = lerp_tab(WIPE, i)
        sh, sw = ST.shape[:2]; x0, y0 = CX - sw // 2, CY - sh // 2
        a = ST[..., 3:] / 255
        a = a * slant_mask(edge, 8 if i == 394 else 40, x0, sh, sw)[..., None]
        img[y0:y0 + sh, x0:x0 + sw] = img[y0:y0 + sh, x0:x0 + sw] * (1 - a) + ST[..., :3] * a
    return np.clip(img, 0, 255).astype(np.uint8)

def frame(i):
    if i <= 362: return title(i)
    return logo(i)

if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/user/tk/endsheet.jpg'
    idx = [288, 289, 290, 292, 293, 294, 296, 300, 303, 310, 324, 326, 362, 366, 368, 370, 373, 385, 387, 396, 398, 400, 410, 462]
    tiles = []
    for i in idx:
        t = cv2.resize(frame(i), (180, 320)); cv2.putText(t, f'{i}', (3, 14), 0, 0.45, (255, 255, 0), 1); tiles.append(t)
    rows = [np.hstack(tiles[k:k + 12]) for k in range(0, len(tiles), 12)]
    cv2.imwrite(out, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))
