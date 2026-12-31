"""Borra el reflejo de la mano de quien filma (con la camara) en la chapa de la puerta, abajo de la primera toma de la
presentacion de la Fiat Titano (t02 desde el cuadro 46; la portada es el cuadro 56). 31/12/2026.
Dentro de una elipse de borde suave que sigue el reflejo (cuadros clave de t02 abajo, en coordenadas de salida 1080x1920 de la
primera toma, que es el cuadro entero: x2 en la fuente 4K) la chapa se reemplaza por una version suavizada que respeta los
bordes (cv2.edgePreservingFilter: el cromado y los cantos quedan) con el grano original encima. Lo claro (cromado, camisa) no se toca.
uso: RAW=<clips> python3 tit_t02_clean.py [cuadro ...]  ->  RAW/t02c.mp4 con el mismo audio
     con cuadros: solo guarda previas (normal y aclarada) de esos cuadros en ./prev2_NNN.png"""
import os, subprocess, sys
import numpy as np, cv2
RAW = os.environ.get('RAW', '.')
SW, SH = 2160, 3840
X0, Y0, X1, Y1 = 0, 3200, 1600, 3840         # zona de trabajo en la fuente 4K (abajo de la puerta)
# (cx, cy, ancho, alto) en 1080x1920, cuadro de t02; la mano (nudillos), la camara a su izquierda y el antebrazo hacia abajo
K = {40: (450, 1805, 680, 320), 46: (440, 1805, 680, 320), 56: (410, 1795, 700, 320), 66: (370, 1785, 680, 320),
     76: (350, 1805, 680, 320), 86: (300, 1850, 600, 270), 90: (285, 1865, 560, 240), 95: (265, 1880, 0, 0)}
# desde el ~92 el reflejo queda como una nube tenue en el borde de abajo, pegada al cromado: no se toca (retocarlo dejaba cortes)
def at(n):
    ks = sorted(K)
    if n < ks[0] or n > ks[-1]: return None
    for a, b in zip(ks, ks[1:]):
        if a <= n <= b:
            t = (n - a) / (b - a); return [(1 - t) * p + t * q for p, q in zip(K[a], K[b])]
    return list(K[ks[-1]])
def mask(n):
    m = np.zeros((Y1 - Y0, X1 - X0), np.float32); r = at(n)
    if r is None: return m
    cx, cy, w, h = [2 * v for v in r]
    cv2.ellipse(m, (int(cx - X0), int(cy - Y0)), (int(w / 2), int(h / 2)), 0, 0, 360, 1.0, -1)
    return cv2.GaussianBlur(m, (0, 0), 24)
def below_crease(y):
    """1 debajo del canto claro de la puerta (el ultimo brillo > 140 seguido de 60 filas de chapa pareja), 0 arriba: el cromado
    y sus reflejos no se tocan"""
    h, w = y.shape; out = np.ones((h, w), np.float32); br = y > 140; dk = (y < 135).astype(np.int32)
    run = np.vstack([np.zeros((1, w), np.int32), np.cumsum(dk, 0)])          # filas parejas acumuladas
    for x in range(w):
        rows = np.nonzero(br[:, x])[0]
        if not len(rows): continue
        cut = rows[-1]                                  # sin chapa pareja debajo: se protege hasta el ultimo brillo
        for r in rows:
            if r + 61 <= h and run[r + 61, x] - run[r + 1, x] == 60: cut = r; break
        out[:min(h, cut + 16), x] = 0
    return cv2.GaussianBlur(out, (0, 0), 6)
def clean(fr, n):
    """fr: (SH, SW, 3) uint8 en YUV; devuelve el cuadro limpio"""
    m = mask(n)
    if m.max() <= 0: return fr
    roi = fr[Y0:Y1, X0:X1]
    m = m * below_crease(roi[..., 0])
    sm = cv2.edgePreservingFilter(roi, flags=cv2.RECURS_FILTER, sigma_s=100, sigma_r=0.25)
    sm = cv2.edgePreservingFilter(sm, flags=cv2.RECURS_FILTER, sigma_s=100, sigma_r=0.25)
    f = roi.astype(np.float32); grain = f - cv2.GaussianBlur(f, (0, 0), 1.5)
    ex = (roi[..., 0] > 150).astype(np.uint8)                              # cromado y brillos
    ex = cv2.GaussianBlur(cv2.dilate(ex, np.ones((21, 21), np.uint8)).astype(np.float32), (0, 0), 6)
    m = (m * (1 - ex))[..., None]
    out = fr.copy(); out[Y0:Y1, X0:X1] = np.clip(f * (1 - m) + (sm.astype(np.float32) + 0.8 * grain) * m, 0, 255).astype(np.uint8)
    return out
def read_frames():
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/t02.mp4', '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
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
        lut = np.clip(((np.arange(256) / 255.0) ** (1 / 1.6)) * 255 * 1.05, 0, 255).astype(np.uint8)
        for n, fr in read_frames():
            if n not in only: continue
            a = cv2.resize(yuv2bgr(fr)[3100:3840, 0:1700], (850, 370), interpolation=cv2.INTER_AREA)
            b = cv2.resize(yuv2bgr(clean(fr, n))[3100:3840, 0:1700], (850, 370), interpolation=cv2.INTER_AREA)
            cv2.imwrite(f'prev2_{n:03d}.png', np.vstack([np.hstack([a, b]), np.hstack([cv2.LUT(a, lut), cv2.LUT(b, lut)])]))
            if n >= max(only): break
        sys.exit()
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', f'{SW}x{SH}', '-r', '24', '-i', '-',
                            '-i', f'{RAW}/t02.mp4', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '8', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-c:a', 'copy', f'{RAW}/t02c.mp4'], stdin=subprocess.PIPE)
    for n, fr in read_frames():
        enc.stdin.write(np.ascontiguousarray(clean(fr, n).transpose(2, 0, 1)).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    print('t02c listo')
