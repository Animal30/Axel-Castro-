"""Ford Ranger 2023: borra a la persona parada dentro del local en r08 (la toma de la portada del showcase).

En r08, por encima del capot, se ve el interior del local: detras de una caja blanca, justo debajo de una lampara colgante,
hay una persona parada (silueta oscura, unos 30x35 px en 4K) desde que el capot deja de taparla (~2.5 s) hasta el final.
Es chiquita y oscura sobre pared oscura, pero la regla es cero personas (car-showcase-people-check).

Este script sigue la lampara cuadro por cuadro (template matching), marca los pixeles oscuros de la silueta en una caja
fija debajo de la lampara y los rellena con la pared de los costados, fila por fila (sin tomar luz de la caja blanca
ni de la lampara). Arma r08c.mp4 con todos los cuadros.
rg23_show.py usa r08c para la primera toma y para la portada.

  RAW=<carpeta con r08.mp4> python3 rg23_r08_clean.py [debug_dir]
"""
import os, subprocess, sys
import cv2
import numpy as np

RAW = os.environ.get('RAW', '.')
W, H = 2160, 3840
REF = 113                      # cuadro de la portada (4.708 s): lampara con centro en LIGHT
LIGHT = (1834, 1721)
BOX = (-30, 6, 28, 42)         # silueta relativa a la lampara: x0, y0, x1, y1
SX0, SY0, SX1, SY1 = 1500, 1450, 2160, 2050   # zona donde se sigue la lampara (gris, para no guardar cuadros enteros)


def frames():
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/r08.mp4', '-map', '0:v:0',
                          '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def luma(rgb):
    return (rgb[..., 0].astype(np.int32) * 2126 + rgb[..., 1].astype(np.int32) * 7152 + rgb[..., 2].astype(np.int32) * 722) // 10000


def track(grays):
    """Centro de la lampara por cuadro (None si el capot la tapa o no se la encuentra)."""
    pos = {REF: LIGHT}
    for step in (-1, 1):
        k, (x, y) = REF, LIGHT
        tpl = grays[REF][y - 15 - SY0:y + 15 - SY0, x - 40 - SX0:x + 40 - SX0]
        while 0 <= k + step < len(grays):
            k += step; g = grays[k]
            x0, y0 = x - 40 - 25 - SX0, y - 15 - 25 - SY0
            win = g[max(0, y0):y0 + 30 + 50, max(0, x0):x0 + 80 + 50]
            if win.shape[0] < 31 or win.shape[1] < 81: break
            r = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(r)
            if sc < 0.55: break
            x, y = max(0, x0) + loc[0] + 40 + SX0, max(0, y0) + loc[1] + 15 + SY0
            pos[k] = (x, y)
            tpl = g[y - 15 - SY0:y + 15 - SY0, x - 40 - SX0:x + 40 - SX0]
    return pos


def mask_for(rgb, c):
    x, y = c; L = luma(rgb)
    bx0, by0, bx1, by1 = x + BOX[0], y + BOX[1], x + BOX[2], y + BOX[3]
    ring = L[by0 - 14:by1 + 6, bx0 - 20:bx1 + 20]
    wall = np.median(ring[(ring > 22) & (ring < 46)]) if ((ring > 22) & (ring < 46)).sum() > 50 else 30
    m = np.zeros((H, W), np.uint8)
    sub = L[by0:by1, bx0:bx1]
    m[by0:by1, bx0:bx1] = np.where((sub < wall - 5) & (sub < 40), 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    lim = np.zeros_like(m); lim[by0 - 3:by1 + 3, bx0 - 4:bx1 + 4] = 1
    m[(lim == 0) | (L > 46)] = 0     # nada fuera de la caja, ni la caja blanca, ni el capot, ni la lampara
    return m


def fill_rows(rgb, m):
    """Rellena cada fila de la mancha interpolando entre la pared de la izquierda y la de la derecha (solo pixeles de pared,
    sin la caja blanca, la lampara ni el capot, para que no se corra luz hacia adentro), suavizado y con grano."""
    f = rgb.astype(np.float32); L = luma(rgb); fill = f.copy()
    ys = np.unique(np.nonzero(m)[0])
    for y in ys:
        xs = np.nonzero(m[y])[0]; xa, xb = xs.min(), xs.max()
        def side(a, b):
            seg = f[y, max(0, a):b]; ok = (L[y, max(0, a):b] > 18) & (L[y, max(0, a):b] < 46)
            return np.median(seg[ok], axis=0) if ok.sum() >= 3 else None
        lc, rc = side(xa - 14, xa - 2), side(xb + 3, xb + 15)
        if lc is None and rc is None: continue
        lc = rc if lc is None else lc; rc = lc if rc is None else rc
        t = np.linspace(0, 1, xb - xa + 1)[:, None]
        fill[y, xa:xb + 1] = lc * (1 - t) + rc * t
    y0, y1 = ys.min() - 4, ys.max() + 5; xs_all = np.nonzero(m)[1]; x0, x1 = xs_all.min() - 4, xs_all.max() + 5
    reg = cv2.GaussianBlur(fill[y0:y1, x0:x1], (0, 0), 2.0)
    reg += np.random.default_rng(int(y0 * 7 + x0)).normal(0, 1.6, reg.shape).astype(np.float32)
    fill[y0:y1, x0:x1] = reg
    a = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 1.5)[..., None]
    a[m > 0] = 1.0
    return np.clip(f * (1 - a) + fill * a, 0, 255).astype(np.uint8)


def main():
    dbg = sys.argv[1] if len(sys.argv) > 1 else None
    grays = [cv2.cvtColor(np.ascontiguousarray(f[SY0:SY1, SX0:SX1]), cv2.COLOR_RGB2GRAY) for f in frames()]
    pos = track(grays)
    print('lampara seguida en cuadros', min(pos), '-', max(pos), 'de', len(grays))
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                            '-vf', 'scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '8',
                            '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                            f'{RAW}/r08c.mp4'], stdin=subprocess.PIPE)
    n = 0
    for k, f in enumerate(frames()):
        out = f
        if k in pos:
            m = mask_for(f, pos[k])
            if m.any():
                out = fill_rows(f, m); n += 1
                if dbg and k % 6 == 5:
                    os.makedirs(dbg, exist_ok=True); x, y = pos[k]
                    a = cv2.cvtColor(np.ascontiguousarray(f[y - 60:y + 80, x - 90:x + 90]), cv2.COLOR_RGB2BGR)
                    b = cv2.cvtColor(np.ascontiguousarray(out[y - 60:y + 80, x - 90:x + 90]), cv2.COLOR_RGB2BGR)
                    cs, _ = cv2.findContours(m[y - 60:y + 80, x - 90:x + 90].copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    a2 = a.copy(); cv2.drawContours(a2, cs, -1, (0, 0, 255), 1)
                    cv2.imwrite(f'{dbg}/k{k:03d}.png', cv2.resize(np.hstack([a2, a, b]), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
        enc.stdin.write(np.ascontiguousarray(out).tobytes())
    enc.stdin.close(); enc.wait()
    print('r08c.mp4 listo:', n, 'cuadros retocados')


if __name__ == '__main__':
    main()
