"""Ford Ranger 2023: limpia el reflejo de quien filma en el cromado al lado de la insignia 2.2 (clip r13).

En r13 0-0.58 s (cuadros 0-14) el cromado a la derecha de la insignia refleja dos cosas de la persona que filma:
- los dedos de la mano que sostiene el celular (manchas color piel abajo, sobre el borde inferior del cromado);
- una pierna con el pie (franja vertical marron entre el filete brillante del marco de la insignia y el reflejo del cielo).
Desde el cuadro 15 (0.625 s) ademas la puerta refleja la cabeza y la remera, por eso la toma solo usa hasta 0.58 s.

Este script rellena esas dos zonas con el cromado de alrededor (la pierna con inpaint de OpenCV; los dedos con el
color del fondo oscuro de arriba, columna por columna), cuadro por cuadro, y arma r13c.mp4
(cuadros 0-14 limpios + 2 copias del ultimo, para que la interpolacion de camara lenta no mire el cuadro 15).
Los builders (rg23_talk.py y rg23_show.py) usan r13c en lugar de r13.

  RAW=<carpeta con r13.mp4> python3 rg23_r13_clean.py [debug_dir]
"""
import os, subprocess, sys, tempfile
import cv2
import numpy as np

RAW = os.environ.get('RAW', '.')
N = 15   # cuadros limpios (0-14 = 0-0.583 s)
# Franja de la pierna: borde derecho del filete brillante -> borde izquierdo del reflejo del cielo (x en 2160x3840), por cuadro.
LEG = [(1750, 1785), (1745, 1780), (1738, 1775), (1725, 1757), (1701, 1734), (1690, 1732), (1671, 1707), (1651, 1704),
       (1651, 1694), (1638, 1684), (1640, 1677), (1638, 1670), (1630, 1664), (1618, 1650), (1603, 1639)]
LEG_Y = (1462, 1888)
# Dedos: caja por cuadro clave (x0, y0, x1, y1), se interpola entre claves.
FING_KEYS = {0: (1785, 1700, 2160, 1857), 3: (1760, 1708, 2160, 1859), 6: (1735, 1745, 2130, 1859),
             9: (1750, 1772, 2055, 1855), 12: (1712, 1790, 2000, 1855), 14: (1735, 1795, 1955, 1850)}


def fing_box(k):
    ks = sorted(FING_KEYS)
    for a, b in zip(ks, ks[1:]):
        if a <= k <= b:
            f = (k - a) / (b - a)
            return tuple(round(p + (q - p) * f) for p, q in zip(FING_KEYS[a], FING_KEYS[b]))
    return FING_KEYS[ks[-1]]


def masks(img, k):
    rgb = img[:, :, ::-1].astype(np.int32)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    luma = (R * 2126 + G * 7152 + B * 722) // 10000
    h, w = luma.shape
    m = np.zeros((h, w), np.uint8)
    # pierna: tonos medios marron/malva dentro de la franja (ni el filete ni el cielo, que son mas claros y azules)
    x0, x1 = LEG[k]
    band = np.zeros_like(m); band[LEG_Y[0]:LEG_Y[1], x0 - 2:x1 + 4] = 1
    leg = (band == 1) & (luma > 40) & (luma < 145) & (B - R < 48) & (B - R > -25)
    # dedos: piel (clara, poco azul) dentro de la caja
    fx0, fy0, fx1, fy1 = fing_box(k)
    box = np.zeros_like(m); box[fy0:fy1, fx0:fx1] = 1
    fing = (box == 1) & (luma > 62) & (B - R < 62)
    out = []
    for sel, lim in ((leg, band), (fing, box)):
        mm = np.where(sel, 255, 0).astype(np.uint8)
        mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        mm = cv2.dilate(mm, np.ones((9, 9), np.uint8))
        mm[cv2.dilate(lim, np.ones((7, 7), np.uint8)) == 0] = 0   # nada fuera de la franja o la caja
        out.append(mm)
    return out   # (pierna, dedos)


NOISE = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 5.0, (400, 700, 3)).astype(np.float32), (0, 0), 0.8)


def fill_fingers(img, m, k):
    """Los dedos estan sobre el cromado oscuro: cada columna se rellena con el color del fondo que tiene arriba
    (mediana 15-45 px por encima de la mancha), suavizado entre columnas, con un grano fijo que acompana a la caja."""
    ys, xs = np.nonzero(m)
    if not len(xs): return img
    out = img.astype(np.float32); fill = out.copy()
    cols = np.unique(xs); tops = []
    for x in cols:
        ya, yb = ys[xs == x].min(), ys[xs == x].max()
        src = img[max(0, ya - 45):max(1, ya - 15), max(0, x - 3):x + 4].reshape(-1, 3)
        tops.append((x, ya, yb, np.median(src, axis=0)))
    col = np.array([t[3] for t in tops], np.float32); kk = 41
    pad = np.pad(col, ((kk // 2, kk // 2), (0, 0)), mode='edge')
    col = np.stack([np.convolve(pad[:, c], np.ones(kk) / kk, mode='valid') for c in range(3)], 1)
    fx0, fy0 = fing_box(k)[:2]
    for (x, ya, yb, _), c in zip(tops, col):
        y0, y1 = max(0, ya - 12), min(img.shape[0], yb + 12)
        nz = NOISE[(np.arange(y0, y1) - fy0 + 60) % NOISE.shape[0], (x - fx0 + 20) % NOISE.shape[1]]
        fill[y0:y1, x] = c + nz
    a = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 3.0)[..., None]
    return np.clip(out * (1 - a) + fill * a, 0, 255).astype(np.uint8)


def main():
    dbg = sys.argv[1] if len(sys.argv) > 1 else None
    tmp = tempfile.mkdtemp(prefix='r13c_')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/r13.mp4', '-frames:v', str(N), '-vsync', '0',
                    '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', f'{tmp}/s%02d.png'], check=True)
    for k in range(N):
        img = cv2.imread(f'{tmp}/s{k + 1:02d}.png')
        ml, mf = masks(img, k)
        out = fill_fingers(cv2.inpaint(img, ml, 7, cv2.INPAINT_TELEA), mf, k)
        cv2.imwrite(f'{tmp}/c{k:02d}.png', out)
        if dbg:
            os.makedirs(dbg, exist_ok=True)
            ov = img.copy()
            for m in (ml, mf):
                cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                cv2.drawContours(ov, cs, -1, (0, 0, 255), 2)
            cv2.imwrite(f'{dbg}/mask{k:02d}.png', ov[1400:1950, 1500:2160])
            cv2.imwrite(f'{dbg}/clean{k:02d}.png', out[1400:1950, 1500:2160])
    for j in (N, N + 1):   # relleno: copias del ultimo cuadro limpio
        cv2.imwrite(f'{tmp}/c{j:02d}.png', out)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', f'{tmp}/c%02d.png',
                    '-vf', 'scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '8',
                    '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                    f'{RAW}/r13c.mp4'], check=True)
    print('r13c.mp4 listo:', N, 'cuadros limpios + 2 copias')


if __name__ == '__main__':
    main()
