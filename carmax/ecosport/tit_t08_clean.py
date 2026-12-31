"""Borra el reflejo de quien filma en el paragolpes de t08 (Fiat Titano, toma del faro del showcase, 31/12/2026).
Quien filma (ropa oscura, los codos abiertos sosteniendo la camara) se refleja en la chapa debajo del faro, sobre el reflejo de la
calle, desde el cuadro 0 hasta el final de la toma; el showcase usa los cuadros 0-46 (x2), asi que se limpian 0-47 (si algun dia la
toma se alarga, hay que seguir los cuadros clave). Dentro de un poligono por cuadro (cuadros clave cada 4, en coordenadas 4K) la chapa
se rellena con el entorno limpio de esa misma fila: convolucion normalizada con un nucleo ancho y bajo (el reflejo de la calle son
franjas horizontales), con un poco de grano. El plastico negro del antiniebla (Y < 58) y el cromo del giro (Y > 200) ni se tocan
ni se usan.
uso: RAW=<clips> python3 tit_t08_clean.py [cuadro ...]  ->  RAW/t08c.mp4 con el mismo audio
     con cuadros: solo guarda previas (original y limpio, normal y aclarado) de esos cuadros en ./t08prev_NNN.png"""
import os, subprocess, sys
import numpy as np, cv2
RAW = os.environ.get('RAW', '.')
SW, SH, LAST = 2160, 3840, 47
# poligono del reflejo: arriba izq, arriba medio, arriba der, codo der, abajo der, abajo izq, pierna izq, codo izq (4K)
KEYS = {
    0:  [(1227, 2213), (1400, 2213), (1547, 2233), (1573, 2387), (1540, 2567), (1307, 2553), (1293, 2380), (1227, 2333)],
    4:  [(1207, 2197), (1340, 2197), (1520, 2211), (1547, 2373), (1513, 2533), (1267, 2527), (1260, 2373), (1200, 2327)],
    8:  [(1173, 2157), (1320, 2157), (1480, 2171), (1500, 2327), (1487, 2480), (1253, 2480), (1240, 2327), (1171, 2287)],
    12: [(1167, 2131), (1307, 2128), (1433, 2140), (1473, 2267), (1453, 2380), (1240, 2384), (1227, 2267), (1163, 2240)],
    16: [(1147, 2123), (1287, 2120), (1400, 2131), (1429, 2253), (1413, 2373), (1213, 2376), (1200, 2260), (1144, 2227)],
    20: [(1133, 2109), (1273, 2107), (1380, 2117), (1407, 2247), (1389, 2353), (1200, 2357), (1187, 2253), (1131, 2220)],
    24: [(1131, 2077), (1253, 2073), (1340, 2083), (1373, 2207), (1357, 2317), (1173, 2320), (1167, 2227), (1123, 2193)],
    28: [(1133, 2056), (1233, 2053), (1320, 2061), (1344, 2193), (1327, 2300), (1167, 2304), (1157, 2207), (1127, 2180)],
    32: [(1133, 2051), (1227, 2048), (1307, 2056), (1327, 2180), (1313, 2273), (1167, 2277), (1157, 2193), (1131, 2173)],
    36: [(1133, 2043), (1213, 2040), (1287, 2048), (1309, 2160), (1293, 2233), (1160, 2237), (1149, 2173), (1131, 2153)],
    40: [(1123, 2029), (1200, 2027), (1267, 2035), (1291, 2147), (1273, 2220), (1149, 2224), (1139, 2160), (1120, 2140)],
    44: [(1113, 2024), (1187, 2021), (1260, 2029), (1280, 2133), (1264, 2197), (1140, 2200), (1131, 2147), (1112, 2127)],
}
GROW, FEATHER, BLACK, CHROME = 18, 6, 58, 200
TEX = float(os.environ.get("TEX", 0.0))   # textura fina copiada (0 = solo el color suave: la textura copiada traia cantos de la parrilla)
# pendiente de las franjas del reflejo de la calle a lo ancho de la silueta (cuanto baja la franja por cada pixel hacia la derecha),
# medida con la correlacion de los perfiles a la izquierda y a la derecha de la silueta (cuadros 0-46)
SLOPE = {0: 0.38, 12: 0.37, 16: 0.18, 47: 0.17}
X0, Y0, X1, Y1 = 600, 1700, 2120, 2950     # zona de trabajo en la fuente 4K (con margen para el corte inclinado y la textura)
def poly(n):
    ks = sorted(KEYS); n = min(max(n, ks[0]), ks[-1])
    a = max(k for k in ks if k <= n); b = min(k for k in ks if k >= n); t = 0 if a == b else (n - a) / (b - a)
    return (1 - t) * np.array(KEYS[a], np.float32) + t * np.array(KEYS[b], np.float32)
def slope(n):
    ks = sorted(SLOPE); n = min(max(n, ks[0]), ks[-1])
    a = max(k for k in ks if k <= n); b = min(k for k in ks if k >= n); t = 0 if a == b else (n - a) / (b - a)
    return (1 - t) * SLOPE[a] + t * SLOPE[b]
def shear(img, s, xc, inv=False, interp=cv2.INTER_LINEAR):
    """inclina las filas para que las franjas del reflejo queden horizontales (inv: vuelve atras)"""
    s = -s if inv else s; h, w = img.shape[:2]
    M = np.float32([[1, 0, 0], [s, 1, -s * xc]])
    return cv2.warpAffine(img, M, (w, h), flags=interp | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
def clean(fr, n):
    """fr: (SH, SW, 3) uint8 en YUV; devuelve el cuadro limpio"""
    if n > LAST: return fr
    roi = fr[Y0:Y1, X0:X1].astype(np.float32); h, w = roi.shape[:2]
    pts = poly(n) - (X0, Y0)
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(pts).astype(np.int32)], 255)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * GROW + 1,) * 2)) > 0
    y = roi[..., 0]
    black = cv2.dilate((y < BLACK).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    chrome = cv2.dilate((y > CHROME).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    hard = m & ~black
    known = (~cv2.dilate(hard.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~black & ~chrome).astype(np.float32)
    s = slope(n); xs = np.nonzero(m.any(0))[0]; xa, xb = xs.min(), xs.max(); xc = (xa + xb) / 2; dx = int(xb - xa + 30)
    rs = shear(roi, s, xc); ks = (shear(known, s, xc) > 0.99).astype(np.float32)
    # 1) color de fondo: convolucion normalizada con nucleo ancho y bajo sobre las franjas ya horizontales
    d1 = cv2.GaussianBlur(ks, (0, 0), sigmaX=45, sigmaY=4); d2 = cv2.GaussianBlur(ks, (0, 0), sigmaX=110, sigmaY=9)
    wgt = np.clip(d1 / 0.12, 0, 1); est = np.empty_like(rs)
    for c in range(3):
        n1 = cv2.GaussianBlur(rs[..., c] * ks, (0, 0), sigmaX=45, sigmaY=4); n2 = cv2.GaussianBlur(rs[..., c] * ks, (0, 0), sigmaX=110, sigmaY=9)
        est[..., c] = wgt * n1 / np.maximum(d1, 1e-4) + (1 - wgt) * n2 / np.maximum(d2, 1e-4)
    est = cv2.GaussianBlur(est, (0, 0), sigmaX=6, sigmaY=2)
    # 2) textura fina copiada de la misma franja a la izquierda (mitad izquierda) y a la derecha (mitad derecha)
    hf = rs - cv2.GaussianBlur(rs, (0, 0), 2.5)
    kv = cv2.erode(ks, np.ones((9, 9), np.uint8))
    def shift(a, d):
        o = np.zeros_like(a)
        if d > 0: o[:, d:] = a[:, :-d]
        else: o[:, :d] = a[:, -d:]
        return o
    tl, vl = shift(hf, dx), shift(kv, dx); tr, vr = shift(hf, -dx), shift(kv, -dx)
    t = np.clip((np.arange(w) - xa) / max(1, xb - xa), 0, 1)[None, :]
    wl = (1 - np.clip((t - 0.35) / 0.3, 0, 1)) * vl; wr = np.clip((t - 0.35) / 0.3, 0, 1) * vr
    sw = wl + wr; wl2 = np.where(sw < 0.5, vl, wl); wr2 = np.where(sw < 0.5, vr * (1 - vl), wr); sw2 = np.maximum(wl2 + wr2, 1e-4)
    tex = (tl * wl2[..., None] + tr * wr2[..., None]) / sw2[..., None] * np.clip(wl2 + wr2, 0, 1)[..., None]
    fill = shear(est + TEX * np.clip(tex, -5, 5), s, xc, inv=True)
    a = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), FEATHER) * (~black)
    fill[..., 0] += np.random.default_rng(n).normal(0, 0.8, (h, w))
    out = fr.copy(); out[Y0:Y1, X0:X1] = np.clip(roi * (1 - a[..., None]) + fill * a[..., None] + 0.5, 0, 255).astype(np.uint8)
    return out
def read_frames():
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/t08.mp4', '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    n = 0
    while True:
        b = p.stdout.read(SW * SH * 3)
        if len(b) < SW * SH * 3: break
        yield n, np.ascontiguousarray(np.frombuffer(b, np.uint8).reshape(3, SH, SW).transpose(1, 2, 0)); n += 1
    p.stdout.close(); p.wait()
def yuv2bgr(fr):
    return cv2.cvtColor(np.ascontiguousarray(fr[..., [0, 2, 1]]), cv2.COLOR_YCrCb2BGR)   # aproximado, solo para previas
if __name__ == '__main__':
    only = [int(x) for x in sys.argv[1:]]
    if only:
        lut = np.clip(((np.arange(256) / 255.0) ** (1 / 1.5)) * 255, 0, 255).astype(np.uint8)
        for n, fr in read_frames():
            if n not in only: continue
            a, b = [cv2.resize(yuv2bgr(im)[1950:2650, 1000:1700], (525, 525), interpolation=cv2.INTER_AREA) for im in (fr, clean(fr, n))]
            cv2.imwrite(f't08prev_{n:03d}.png', np.vstack([np.hstack([a, b]), np.hstack([cv2.LUT(a, lut), cv2.LUT(b, lut)])]))
            if n >= max(only): break
        sys.exit()
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', f'{SW}x{SH}', '-r', '24', '-i', '-',
                            '-i', f'{RAW}/t08.mp4', '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '8', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-c:a', 'copy', f'{RAW}/t08c.mp4'], stdin=subprocess.PIPE)
    for n, fr in read_frames():
        enc.stdin.write(np.ascontiguousarray(clean(fr, n).transpose(2, 0, 1)).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    print('t08c listo')
