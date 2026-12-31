"""Borra el reflejo de quien filma (remera rayada y jean) en la puerta trasera y en la caja de t05 (Fiat Titano, 31/12/2026).
Nahuel pidio su toma senalando estribos, jaula y lona. Quien filma se refleja en la puerta trasera del cuadro 4 hasta el final
(al final solo en el borde izquierdo) y, mas tenue, en el lateral de la caja del ~30 al final. Dentro de elipses de borde suave que siguen el reflejo (cuadros clave abajo, en coordenadas 1080x1920;
x2 en la fuente 4K) la chapa se reemplaza por una version suavizada que respeta los bordes (cv2.edgePreservingFilter: la manija,
los cantos de las puertas y los brillos quedan) con el grano original encima. La piel y la camisa de Nahuel quedan afuera.
uso: RAW=<clips> python3 tit_t05_clean.py [cuadro ...]  ->  RAW/t05c.mp4 con el mismo audio
     con cuadros: solo guarda previas (normal y aclarada) de esos cuadros en ./prev_NNN.png"""
import os, subprocess, sys
import numpy as np, cv2
RAW = os.environ.get('RAW', '.')
SW, SH, N = 2160, 3840, 110
X0, Y0, X1, Y1 = 0, 1880, 1400, 3040        # zona de trabajo en la fuente 4K
# (cx, cy, ancho, alto) en 1080x1920; hasta el cuadro 42 la elipse B arranca a la derecha del canto de la puerta para no desenfocarlo
A = {4: (176, 1175, 230, 340), 20: (160, 1170, 230, 350), 36: (162, 1195, 230, 380), 48: (150, 1245, 250, 360),
     56: (120, 1240, 250, 360), 64: (75, 1280, 190, 340), 72: (70, 1280, 170, 310), 80: (50, 1220, 130, 320), 84: (45, 1235, 110, 300),
     86: (55, 1270, 110, 260), 90: (30, 1280, 90, 240), 94: (30, 1240, 90, 260), 98: (50, 1150, 100, 200), 102: (50, 1170, 110, 200),
     106: (40, 1160, 100, 200), 109: (40, 1160, 100, 200)}
B = {30: (560, 1200, 110, 330), 34: (556, 1205, 110, 340), 38: (560, 1200, 120, 340), 42: (555, 1200, 140, 350), 46: (458, 1215, 190, 350),
     50: (420, 1220, 200, 360), 54: (378, 1225, 210, 370), 60: (340, 1220, 200, 340), 66: (338, 1215, 200, 340), 72: (295, 1220, 210, 340),
     78: (285, 1220, 210, 340), 84: (265, 1228, 210, 330), 86: (275, 1240, 200, 300), 90: (252, 1240, 210, 300), 94: (215, 1240, 200, 300),
     98: (195, 1205, 190, 270), 102: (205, 1195, 190, 260), 106: (195, 1165, 180, 250), 109: (195, 1165, 180, 250)}
def at(keys, n, ramp_in, ramp_out):
    ks = sorted(keys)
    if n < ks[0] or n > ks[-1]: return None, 0.0
    for a, b in zip(ks, ks[1:]):
        if a <= n <= b:
            t = (n - a) / (b - a); r = [(1 - t) * p + t * q for p, q in zip(keys[a], keys[b])]; break
    else: r = list(keys[ks[-1]])
    s = 1.0
    if ramp_in: s = min(s, (n - ks[0] + 1) / ramp_in)
    if ramp_out: s = min(s, (ks[-1] - n + 1) / ramp_out)
    return r, max(0.0, min(1.0, s))
def mask(n):
    m = np.zeros((Y1 - Y0, X1 - X0), np.float32)
    for keys, ri, ro in ((A, 0, 0), (B, 3, 0)):
        r, s = at(keys, n, ri, ro)
        if r is None or s <= 0: continue
        cx, cy, w, h = [2 * v for v in r]
        e = np.zeros_like(m); cv2.ellipse(e, (int(cx - X0), int(cy - Y0)), (int(w / 2), int(h / 2)), 0, 0, 360, 1.0, -1)
        m = np.maximum(m, cv2.GaussianBlur(e, (0, 0), 28) * s)
    return m
def clean(fr, n):
    """fr: (SH, SW, 3) uint8 en YUV; devuelve el cuadro limpio"""
    m = mask(n)
    if m.max() <= 0: return fr
    roi = fr[Y0:Y1, X0:X1]
    sm = cv2.edgePreservingFilter(roi, flags=cv2.RECURS_FILTER, sigma_s=100, sigma_r=0.25)
    sm = cv2.edgePreservingFilter(sm, flags=cv2.RECURS_FILTER, sigma_s=100, sigma_r=0.25)
    f = roi.astype(np.float32); grain = f - cv2.GaussianBlur(f, (0, 0), 1.5)
    y, u, v = roi[..., 0].astype(np.int16), roi[..., 1].astype(np.int16), roi[..., 2].astype(np.int16)
    ex = ((y > 140) | ((v > 138) & (y > 60))).astype(np.uint8)          # piel y camisa de Nahuel, brillos amarillos
    ex = cv2.GaussianBlur(cv2.dilate(ex, np.ones((31, 31), np.uint8)).astype(np.float32), (0, 0), 8)
    m = (m * (1 - ex))[..., None]
    out = fr.copy(); out[Y0:Y1, X0:X1] = np.clip(f * (1 - m) + (sm.astype(np.float32) + 0.8 * grain) * m, 0, 255).astype(np.uint8)
    return out
def read_frames():
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/t05.mp4', '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    for n in range(N):
        b = p.stdout.read(SW * SH * 3)
        if len(b) < SW * SH * 3: break
        yield n, np.ascontiguousarray(np.frombuffer(b, np.uint8).reshape(3, SH, SW).transpose(1, 2, 0))
    p.stdout.close(); p.wait()
def yuv2bgr(fr):
    return cv2.cvtColor(np.ascontiguousarray(fr[..., [0, 2, 1]]), cv2.COLOR_YCrCb2BGR)   # aproximado, solo para previas
if __name__ == '__main__':
    only = [int(x) for x in sys.argv[1:]]
    if only:
        for n, fr in read_frames():
            if n not in only: continue
            for tag, im in (('orig', fr), ('limpio', clean(fr, n))):
                c = cv2.resize(yuv2bgr(im)[1800:3100, 0:1300], (650, 650), interpolation=cv2.INTER_AREA)
                lut = np.clip(((np.arange(256) / 255.0) ** (1 / 1.6)) * 255 * 1.05, 0, 255).astype(np.uint8)
                cv2.imwrite(f'prev_{n:03d}_{tag}.png', np.vstack([c, cv2.LUT(c, lut)]))
        sys.exit()
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', f'{SW}x{SH}', '-r', '24', '-i', '-',
                            '-i', f'{RAW}/t05.mp4', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '8', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-c:a', 'copy', f'{RAW}/t05c.mp4'], stdin=subprocess.PIPE)
    for n, fr in read_frames():
        enc.stdin.write(np.ascontiguousarray(clean(fr, n).transpose(2, 0, 1)).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    print('t05c listo')
