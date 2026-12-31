"""Fiat Titano Ranch 4x4 automatica (gris, patente AH 765 SL) presentada por Nahuel (31/12/2026).
Clips: carpeta de Drive 1eRSNN5WftdBbUhJqJ8P9xYPpQO9j2pAg ordenada por nombre = t01..t21 (ids en titano_ids.txt), 2160x3840 a 24 fps.
- gancho t02: Nahuel en el asiento del conductor hablando por la ventanilla ("Hay dos formas de demostrar que te esta yendo bien:
  contarlo o venir a CarMax y llevarte esta Fiat Titano"). Hasta el cuadro 45 el vidrio que baja refleja a quien filma: el video
  arranca en el 46 y el "Hay dos" (1.42-1.92 s) suena debajo de la portada. Portada = el cuadro 56 de t02 tal cual se ve en el video
  (Nahuel lo eligio con una captura: es el cuadro 10 del cuerpo, con el mismo zoom), con el titulo FIAT TITANO. La chapa de abajo de
  la puerta refleja la mano de quien filma con la camara: video de t02c (tit_t02_clean.py), audio de t02. Desde 5.2 s la puerta
  refleja a quien filma y desde 6.04 el espejo cromado: en "CarMax" corta a la camioneta frente al cartel (t10 2.15-4.03, el
  peaton lejano de la izquierda aparece en 4.08).
- t03 frente a la camioneta: "Esta no es cualquier Titano, es la version Ranch" + 4x4 (insignia de t07) + automatica de ocho
  velocidades (palanca de t15, ventana fija: el paneo de la toma se ve tal cual; la rodilla de quien filma queda en negro con
  darken()).
- t04 (toma subjetiva, la voz es de Nahuel), en tres tramos para sacar las pausas largas: 28.000 km (lateral t13) | asientos de
  cuero (banco trasero t16 sin la luneta) y butaca electrica (t19) | pantalla con CarPlay (t15 con la pantalla entera y un paneo
  lento; una persona lejana que asoma detras del auto estacionado, del otro lado del parabrisas, se borra con fill(); la
  figura blanca y roja de la izquierda es un cartel pintado en la pared y queda), control crucero (t14 entera: termina con el
  volante completo; las rodillas de quien filma, debajo del aro, quedan en negro con darken()) y camara 360 (la misma t04).
- t05 Nahuel senalando estribos, jaula y lona y "No le hace falta nada": video de t05c = t05 sin el reflejo de quien filma
  (tit_t05_clean.py); el audio sale de t05. + t06 CTA caminando: "Si estas en Cordoba, venite a CarMax..."
31/12/2026 (Nahuel, por Gonzalo): sin LUTs ni correccion de color; solo nitidez. Nada de ventanas con seguimiento (se ven "derretidas").
Musica pareja y bajita todo el video (sin ducking), voz con ganancia fija a -14 LUFS, logo de CarMax al final.
uso: RAW=<clips> TX=<json scribe> MUS=<previews> WORK=<dir> python3 tit_talk.py cut | render | cover | final <cancion> out.mp4 | words
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
from kit import draw_caption
RAW = os.environ.get('RAW', '.'); TX = os.environ.get('TX', '.'); MUS = os.environ.get('MUS', '.')
W, H, FPS = 1080, 1920, 24
SW, SH = 2160, 3840
GRADE = 'unsharp=5:5:0.4:5:5:0'   # solo nitidez en la luma: sin LUT ni cambio de color (Gonzalo, 31/12/2026). tit_show lo cambia
TO_RGB = 'scale=in_color_matrix=bt709:in_range=limited,format=rgb24'          # yuv bt709 -> rgb sin correr colores
TO_YUV = 'scale=out_color_matrix=bt709:out_range=limited,format=yuv420p'      # rgb -> yuv bt709
TAGS = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
OUTRO = '/mnt/project-files/carmax/outro-logo/carmax-logo-barrido-con-musica.mp4'
SONGS = {   # nombre: (archivo, segundo de inicio del preview de Deezer[, opciones])
    'uptown': (MUS + '/uptown.mp3', 0.0),              # Mark Ronson ft. Bruno Mars "Uptown Funk", Deezer 92734438 ("Don't believe me, just watch")
    'blinding': (MUS + '/blinding.mp3', 0.0),          # The Weeknd "Blinding Lights", Deezer 908604612
    'vivir': (MUS + '/vivir.mp3', 0.0),                # Marc Anthony "Vivir Mi Vida", Deezer 68771815
}
# Descartadas: "24K Magic" (el preview dice "shit" en 13.7 s), "Billionaire" (explicita), "Feeling Good" (sube y baja mucho: con la
# voz encima suena a que la musica sube en las pausas).
MUSL = float(os.environ.get('MUSL', -33))   # musica de fondo pareja (LUFS); la voz va a -14
def P(src, ss, nf, speed=1.0, z0=1.0, z1=1.0, ax=0.5, ay=0.5, box=None, track=False, eq=None, pan=(0, 0), dark=None, fill=None):
    """pieza de video: nf cuadros desde ss (s) de la toma src. box = (x, y, ancho) de la ventana en la fuente 4K (alto = ancho*16/9;
    None = cuadro entero); zoom z0 -> z1 dentro de la ventana con el punto (ax, ay) fijo; track = la ventana sigue el contenido
    (flujo optico) para que un paneo se vea como camara quieta; speed 2 = un cuadro de cada dos, sin mezclar; eq = filtro eq
    de ffmpeg antes del grade (aclarar una toma oscura); pan = (dx, dy) px 4K que la ventana se corre en linea recta y pareja
    durante la pieza (un paneo lento, no seguimiento); dark = zona a oscurecer (ver darken()); fill = figuras a borrar (ver fill())."""
    return dict(src=src, ss=ss, nf=nf, speed=speed, z0=z0, z1=z1, ax=ax, ay=ay, box=box, track=track, eq=eq, pan=pan, dark=dark, fill=fill)
# rodillas (jean azul) de quien filma sentado al volante, en coordenadas de salida 1080x1920 (cuadro de la pieza: contorno)
KNEE_LEVER = dict(close=[(0, 1920)], grow=12, feather=6, keys={   # t15 3.0 s, ventana (305, 1280, 1440): abajo a la izquierda
    0: [(0, 1500), (100, 1505), (200, 1450), (300, 1428), (380, 1435), (450, 1490), (500, 1560), (560, 1640), (620, 1720), (680, 1800), (720, 1880), (740, 1920)],
    6: [(0, 1500), (100, 1475), (200, 1440), (250, 1435), (300, 1445), (350, 1480), (400, 1540), (450, 1610), (500, 1690), (550, 1760), (600, 1840), (640, 1920)],
    12: [(0, 1480), (50, 1455), (100, 1440), (150, 1438), (200, 1450), (250, 1490), (300, 1550), (350, 1620), (400, 1700), (450, 1780), (500, 1860), (530, 1920)],
    18: [(0, 1470), (25, 1462), (50, 1460), (100, 1465), (150, 1490), (200, 1540), (250, 1600), (300, 1670), (350, 1750), (400, 1830), (420, 1870), (440, 1920)],
    24: [(0, 1510), (20, 1530), (40, 1545), (60, 1560), (80, 1590), (100, 1620), (115, 1660), (130, 1700), (140, 1750), (150, 1800), (155, 1860), (160, 1920)],
    30: [(0, 1640), (10, 1650), (20, 1660), (30, 1680), (40, 1700), (50, 1720), (55, 1750), (60, 1780), (62, 1820), (64, 1860), (66, 1890), (68, 1920)],
    37: [(0, 1920)] * 12})
# t14 97/24 s cuadro entero: todo lo que queda debajo del aro (10 px por debajo del borde del aro) y, a la derecha, desde 16 px
# por encima de la rodilla que tapa la consola. Sin llave de brillo: la rodilla tiene partes claras que si no se asoman.
_WX = [0, 100, 200, 300, 500, 700, 800, 900, 950, 980, 1000, 1020, 1040, 1080]
KNEE_WHEEL = dict(close=[(1080, 1920), (0, 1920)], grow=0, feather=5, key=None, keys={k: list(zip(_WX, ys)) for k, ys in {
    0: [1490, 1570, 1600, 1622, 1627, 1622, 1600, 1540, 1490, 1478, 1470, 1470, 1470, 1464],
    5: [1485, 1552, 1580, 1597, 1601, 1597, 1575, 1520, 1480, 1471, 1465, 1462, 1459, 1448],
    10: [1480, 1535, 1560, 1572, 1575, 1572, 1550, 1500, 1470, 1468, 1456, 1450, 1441, 1424],
    15: [1540, 1482, 1520, 1537, 1542, 1537, 1515, 1460, 1445, 1443, 1440, 1438, 1430, 1414],
    20: [1600, 1430, 1480, 1502, 1510, 1502, 1480, 1420, 1420, 1420, 1419, 1410, 1401, 1389],
    25: [1589, 1408, 1458, 1479, 1485, 1479, 1458, 1409, 1409, 1408, 1408, 1397, 1389, 1379],
    29: [1580, 1390, 1440, 1460, 1465, 1460, 1440, 1400, 1400, 1400, 1399, 1386, 1381, 1364]}.items()})
# t15 2.4 s (la pantalla): por el parabrisas, desenfocada, una persona parada detras del auto estacionado (cara clara, ropa oscura)
# aparece en el cuadro 22 de la pieza. Elipse (cx, cy, rx, ry) ajustada a la cabeza (y al torso cuando se ve), en coordenadas de
# salida por cuadro de la pieza; radio 0 = no se toca. La figura blanca y roja de la vidriera de la izquierda es un cartel: queda.
FILL_SCREEN = [
    {18: (596, 761, 0, 0), 19: (596, 761, 6, 5), 20: (596, 761, 8, 7), 22: (598, 760, 10, 8), 24: (602, 758, 11, 11),
     30: (603, 758, 12, 13), 34: (604, 751, 13, 14), 40: (605, 746, 13, 14), 44: (606, 752, 13, 25), 48: (607, 754, 12, 28),
     50: (606, 754, 12, 28)},
    # un auto azul pasa por la calle y por su ventanilla se ve la cabeza de quien maneja (cuadros 88-94 de t15, ~20 px en 4K):
    # elipse sobre la cara y el pelo (toda la ventanilla oscura), a ojo en la salida de la pieza; en el cuadro 95 ya no se ve
    {27: (628, 788, 0, 0), 28: (588, 783, 18, 12), 29: (560, 780, 22, 13), 30: (513, 768, 26, 13), 31: (477, 767, 26, 13),
     32: (441, 762, 24, 13), 33: (405, 757, 20, 12), 34: (368, 752, 20, 12), 35: (332, 748, 19, 12), 36: (295, 744, 18, 12),
     37: (258, 740, 0, 0)}]
def U(aud, vid, groups): return dict(aud=aud, vid=vid, groups=groups)
UNITS = [
  U(('t02', 46 / 24, 6.86),   # "Hay dos" va debajo de la portada (ver cover()); el video arranca en el cuadro 46
    [P('t02c', 46 / 24, 73, z0=1.0, z1=1.03, ay=0.4), P('t10', 2.15, 45, z0=1.0, z1=1.05)],   # t02c: sin el reflejo de la mano
    [5, 5, 1, 4, 3, 2]),      # Hay dos formas de demostrar | que te esta yendo bien | contarlo | o venir a CarMax | y llevarte esta | Fiat Titano
  U(('t03', 0.05, 4.92),
    [P('t03', 0.05, 62, z0=1.0, z1=1.03, ay=0.4), P('t07', 1.0, 17, z0=1.0, z1=1.06, box=(72, 1692, 1080)),
     P('t15', 3.0, 38, box=(305, 1280, 1440), dark=KNEE_LEVER)],   # palanca: ventana fija, la palanca cruza el cuadro con el paneo
    [5, 4, 1, 1, 3]),         # la puerta tiene un rayon arriba del 4x4: la toma va sin aclarar para no resaltarlo (no se retoca)
                              # Esta no es cualquier Titano | es la version Ranch | 4x4 | automatica | de ocho velocidades
  U(('t04', 0.40, 1.86),      # "Tiene 28.000 km" y corta la pausa (Nahuel: "ahi nomas trae asientos de cuero")
    [P('t13', 3.6, 35, z0=1.0, z1=1.04, ax=0.6)],
    [3]),                     # Tiene 28.000 KM
  U(('t04', 2.20, 4.88),
    [P('t16', 1.0, 35, z0=1.0, z1=1.03, box=(323, 1150, 1513)), P('t19', 0.5, 29, z0=1.0, z1=1.05, box=(322, 1300, 1300))],
    [4, 3]),                  # Trae asientos de cuero | con butaca electrica
  U(('t04', 5.12, 9.70),
    [P('t15', 2.4, 51, box=(540, 0, 1620), pan=(-540, 0), fill=FILL_SCREEN),   # la pantalla entera (Apple CarPlay, Android Auto,
                              # Camara 360); la ventana deja afuera las rodillas de abajo y se corre lento con el paneo
     P('t14', 97 / 24, 30, dark=KNEE_WHEEL),   # cuadro entero: en el corte se ve el circulo completo; debajo del aro, oscuro
     P('t04', 8.483, 28, z0=1.0, z1=1.0, box=(1080, 90, 1080))],   # solo la imagen de la camara: la parte negra de la pantalla refleja a quien filma
    [3, 1, 2, 3]),            # pantalla con CarPlay | inalambrico | control crucero | y camara 360
  U(('t05', 0.15, 4.45),      # Nahuel senala estribos, jaula y lona: video de t05c (sin el reflejo de quien filma), audio de t05
    [P('t05c', 0.15, 103, z0=1.0, z1=1.04, ay=0.4)],
    [4, 3, 5]),               # Esta equipada con estribos | jaula y lona | No le hace falta nada
  U(('t06', 0.10, 4.25),
    [P('t06', 0.10, 100, z0=1.0, z1=1.03, ay=0.4)],
    [4, 3, 5, 5]),            # Si estas en Cordoba | venite a CarMax | que te cotizamos tu usado | mientras le damos una vuelta
]
COVER_A = 1.417               # el audio de la portada: t02 de 1.417 a 46/24 s ("Hay dos")
def nfr(u): return sum(p['nf'] for p in u['vid'])
def starts():
    t, out = 0, []
    for u in UNITS: out.append(t); t += nfr(u) / FPS
    return out, t
def run(cmd): subprocess.run(cmd, check=True)
def frames(src, n0, n1, fmt='yuv444p', scale=None):
    """cuadros n0..n1-1 de la toma (planos yuv444p 4K, o gris a otra escala)"""
    vf = f'select=between(n\\,{n0}\\,{n1 - 1})' + (f',scale={scale}' if scale else '')
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/{src}.mp4', '-vf', vf, '-fps_mode', 'passthrough',
                         '-pix_fmt', fmt, '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    return p
def track_path(src, idx, cx, cy, w, h):
    """centro de la ventana en cada cuadro de idx (4K): mediana del flujo optico (Lucas-Kanade) en el 60 % central de la ventana,
    a media resolucion"""
    import cv2
    p = frames(src, idx[0], idx[-1] + 1, 'gray', '1080:1920')
    fr = {}
    for n in range(idx[0], idx[-1] + 1):
        buf = p.stdout.read(1080 * 1920)
        if n in idx: fr[n] = np.frombuffer(buf, np.uint8).reshape(1920, 1080)
    p.stdout.close(); p.wait()
    c = [np.array([cx / 2, cy / 2])]
    for a, b in zip(idx[:-1], idx[1:]):
        x, y = c[-1]; mask = np.zeros((1920, 1080), np.uint8)
        mask[max(0, int(y - h / 4 * 0.6)):int(y + h / 4 * 0.6), max(0, int(x - w / 4 * 0.6)):int(x + w / 4 * 0.6)] = 255
        p0 = cv2.goodFeaturesToTrack(fr[a], 400, 0.01, 8, mask=mask)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(fr[a], fr[b], p0, None, winSize=(31, 31), maxLevel=3)
        c.append(c[-1] + np.median((p1 - p0)[st[:, 0] == 1].reshape(-1, 2), axis=0))
    return [np.array([cx, cy]) + 2 * (q - c[0]) for q in c]
def window(p, k, center):
    """ventana de la pieza p en el cuadro k: (x0, y0, ancho) en la fuente 4K"""
    bx, by, bw = p['box'] or (0, 0, SW); bh = bw * 16 / 9
    z = p['z0'] + (p['z1'] - p['z0']) * (k / max(1, p['nf'] - 1))
    cx, cy = center; ww, wh = bw / z, bh / z
    # el punto (ax, ay) de la ventana queda fijo al hacer zoom
    return cx - bw / 2 + (bw - ww) * p['ax'], cy - bh / 2 + (bh - wh) * p['ay'], ww
def warp(fr, x0, y0, ww):
    """planos yuv444p 4K (3, SH, SW) -> bytes yuv444p W x H de la ventana (Lanczos)"""
    import cv2
    s = ww / W
    M = np.float32([[s, 0, x0 - 0.5 + 0.5 * s], [0, s, y0 - 0.5 + 0.5 * s]])
    return b''.join(cv2.warpAffine(pl, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP,
                                   borderMode=cv2.BORDER_REPLICATE).tobytes() for pl in fr)
def darken(buf, dark, k):
    """lleva a negro (sin color) la zona del poligono con cuadros clave (coordenadas de salida, cuadro k de la pieza): las rodillas
    de quien filma en las tomas del interior. Las partes claras (cromados, brillos) no se tocan."""
    import cv2
    ks = sorted(dark['keys']); kk = min(max(k, ks[0]), ks[-1])
    a = max(x for x in ks if x <= kk); b = min(x for x in ks if x >= kk); t = 0 if a == b else (kk - a) / (b - a)
    pts = (1 - t) * np.array(dark['keys'][a], np.float32) + t * np.array(dark['keys'][b], np.float32)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(np.vstack([pts, np.array(dark['close'], np.float32)])).astype(np.int32)], 255)
    if dark['grow']: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * dark['grow'] + 1,) * 2))
    m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), dark['feather'])
    pl = np.frombuffer(buf, np.uint8).reshape(3, H, W).astype(np.float32)
    a = m * np.clip((75 - pl[0]) / 25, 0, 1) if dark.get('key', 1) else m
    pl[0] -= (pl[0] - np.minimum(pl[0], 19)) * a; pl[1] -= (pl[1] - 128) * a; pl[2] -= (pl[2] - 128) * a
    return np.clip(pl + 0.5, 0, 255).astype(np.uint8).tobytes()
def fill(buf, figs, k):
    """borra figuras chicas y desenfocadas del fondo (gente lejos, por un vidrio): cada elipse se rellena con el color del
    entorno limpio (convolucion normalizada, sigma 7, y 14 donde casi no hay entorno) y un poco de grano; queda como el resto
    del fondo desenfocado, sin vetas que titilen de un cuadro a otro. El borde de la pantalla (la linea celeste brillante y el marco negro de abajo) ni
    se toca ni se usa: la linea se busca en cada columna hasta 20 filas arriba del primer tramo oscuro y se ajusta una recta."""
    import cv2
    m = np.zeros((H, W), np.uint8)
    for keys in figs:
        ks = sorted(keys); kk = min(max(k, ks[0]), ks[-1])
        a = max(x for x in ks if x <= kk); b = min(x for x in ks if x >= kk); t = 0 if a == b else (kk - a) / (b - a)
        cx, cy, rx, ry = [(1 - t) * p + t * q for p, q in zip(keys[a], keys[b])]
        if rx >= 2 and ry >= 2: cv2.ellipse(m, (round(cx), round(cy)), (round(rx), round(ry)), 0, 0, 360, 255, -1)
    if not m.any(): return buf
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = max(0, xs.min() - 70), min(W, xs.max() + 71), max(0, ys.min() - 70), min(H, ys.max() + 71)
    pl = np.frombuffer(buf, np.uint8).reshape(3, H, W).astype(np.float32); sub = pl[:, y0:y1, x0:x1]; ms = m[y0:y1, x0:x1]
    h, w = ms.shape; dk = (sub[0] < 60).astype(np.int32)
    run = np.vstack([np.zeros((1, w), np.int32), np.cumsum(dk, 0)]); r8 = (run[8:] - run[:-8]) == 8
    r8[:max(0, ys.min() - y0 - 10)] = False
    first = np.where(r8.any(0), r8.argmax(0) - 2, h)
    blue = (sub[0] > 150) & (sub[1] > 143); xs_, ts_ = [], []
    for c in range(w):
        f = first[c]
        if f >= h: continue
        r = np.nonzero(blue[max(0, f - 20):f, c])[0]
        if not len(r): continue
        r = r + max(0, f - 20); t = r[-1]
        while t - 1 in r or t - 2 in r: t -= 1 if t - 1 in r else 2   # el tramo celeste mas bajo (huecos de 1 fila)
        xs_.append(c); ts_.append(t)
    top = first.astype(np.float64)
    if len(xs_) >= 8:
        xs_, ts_ = np.array(xs_), np.array(ts_, float); ok = np.ones(len(xs_), bool)
        for _ in range(3):
            a1, b1 = np.polyfit(xs_[ok], ts_[ok], 1); ok = np.abs(ts_ - (a1 * xs_ + b1)) < 3
        top = np.minimum(top, a1 * np.arange(w) + b1 - 1)
    bez = np.arange(h)[:, None] >= np.floor(top)[None, :]
    hard = cv2.dilate(ms, np.ones((5, 5), np.uint8)) > 0
    known = ((~hard) & (~bez)).astype(np.float32); inp = np.empty_like(sub)
    d7 = cv2.GaussianBlur(known, (0, 0), 7); d14 = cv2.GaussianBlur(known, (0, 0), 14); wgt = np.clip(d7 / 0.15, 0, 1)
    for c in range(3):
        n7 = cv2.GaussianBlur(sub[c] * known, (0, 0), 7); n14 = cv2.GaussianBlur(sub[c] * known, (0, 0), 14)
        inp[c] = wgt * n7 / np.maximum(d7, 1e-4) + (1 - wgt) * n14 / np.maximum(d14, 1e-4)
    a = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), 1.5) * (~bez)
    rng = np.random.default_rng(k)
    for c in range(3):
        f = inp[c] + (rng.normal(0, 1.0, inp[c].shape) if c == 0 else 0)
        sub[c] = sub[c] * (1 - a) + f * a
    pl[:, y0:y1, x0:x1] = sub
    return np.clip(pl + 0.5, 0, 255).astype(np.uint8).tobytes()
def vpiece(out, p):
    n0 = round(p['ss'] * FPS); idx = [n0 + round(i * p['speed']) for i in range(p['nf'])]
    bx, by, bw = p['box'] or (0, 0, SW); bh = bw * 16 / 9; pan = np.array(p.get('pan', (0, 0)), float)
    centers = track_path(p['src'], idx, bx + bw / 2, by + bh / 2, bw, bh) if p['track'] else \
        [np.array([bx + bw / 2, by + bh / 2]) + pan * (k / max(1, len(idx) - 1)) for k in range(len(idx))]
    src = frames(p['src'], idx[0], idx[-1] + 1)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-vf', f'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,' + (f"eq={p['eq']}," if p['eq'] else '') + f'{GRADE},format=yuv420p',
                            '-frames:v', str(p['nf']), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS)] + TAGS + [out], stdin=subprocess.PIPE)
    k = 0; worst = 0
    for n in range(idx[0], idx[-1] + 1):
        f = src.stdout.read(SW * SH * 3)
        while k < len(idx) and idx[k] == n:
            x0, y0, ww = window(p, k, centers[k]); wh = ww * 16 / 9
            worst = max(worst, -x0, -y0, x0 + ww - SW, y0 + wh - SH)
            buf = warp(np.frombuffer(f, np.uint8).reshape(3, SH, SW), x0, y0, ww)
            if p.get('dark'): buf = darken(buf, p['dark'], k)
            if p.get('fill'): buf = fill(buf, p['fill'], k)
            enc.stdin.write(buf)
            k += 1
    src.stdout.close(); src.wait(); enc.stdin.close(); assert enc.wait() == 0
    if worst > 1: print(f'ojo: {out} ({p["src"]}) la ventana sale del cuadro hasta {worst:.0f} px')
def make_cut(only=None):
    os.makedirs('pieces', exist_ok=True); vl, al = [], []
    for ui, u in enumerate(UNITS):
        for pi, p in enumerate(u['vid']):
            o = f'pieces/v{ui:02d}_{pi}.mp4'; vl.append(o)
            if only is None or (ui, pi) in only or not os.path.exists(o): vpiece(o, p)
        c, a, b = u['aud']; dur = nfr(u) / FPS
        if a + dur < b - 0.08: print(f'ojo: la unidad {ui} corta el audio en {a + dur:.3f} y la voz sigue hasta {b}')
        o = f'pieces/a{ui:02d}.wav'; al.append(o)
        fin = 'afade=t=in:d=0.005' if ui == 0 else 'afade=t=in:d=0.02'   # la unidad 0 sigue al audio de la portada sin corte
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/{c}.mp4', '-map', '0:a:0', '-af',
             f'atrim={a:.4f}:{a + dur:.4f},asetpts=PTS-STARTPTS,highpass=f=80,{fin},afade=t=out:st={dur - 0.04:.3f}:d=0.04,apad,atrim=0:{dur:.4f}',
             '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', o])
    open('pieces/v.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in vl))
    open('pieces/a.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in al))
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'pieces/v.txt', '-f', 'concat', '-safe', '0',
         '-i', 'pieces/a.txt', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'pcm_s16le', 'cut.mov'])
def fix_words(ws):
    out = []
    for w in ws:
        t = w['text'].rstrip(',.:')
        if out and t == '000' and out[-1][2] == '28': out[-1][1] = w['end']; out[-1][2] = '28.000'; continue
        if out and t == 'y' and out[-1][2] == 'vení': out[-1][1] = w['end']; out[-1][2] = 'veni'; continue   # "venite" (scribe: vení y te)
        if out and t == 'te' and out[-1][2] == 'veni': out[-1][1] = w['end']; out[-1][2] = 'venite'; continue
        out.append([w['start'], w['end'], {'km': 'KM'}.get(t, t)])
    return out
def caption_groups():
    st, _ = starts(); groups = []
    for ui, (u, t0) in enumerate(zip(UNITS, st)):
        c, a, b = u['aud']; a0 = COVER_A if ui == 0 else a
        ws = [w for w in json.load(open(f'{TX}/{c}.json'))['words'] if w['type'] == 'word' and w['start'] >= a0 - 0.03 and w['end'] <= b + 0.05]
        ws = fix_words(ws)
        assert sum(u['groups']) == len(ws), (c, [w[2] for w in ws])
        i = 0
        for n in u['groups']:
            g = [[max(0.0, t0 + w[0] - a), max(0.05, t0 + w[1] - a), w[2]] for w in ws[i:i + n]]; i += n
            g[0][2] = g[0][2][0].upper() + g[0][2][1:]
            groups.append(g)
    return groups
def render():
    groups = caption_groups(); _, total = starts(); n = round(total * FPS)
    # ida y vuelta a rgb con la matriz bt709 en los dos sentidos (con la de bt601 a la vuelta la imagen se oscurecia un poco)
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mov', '-vf', TO_RGB, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-vf', TO_YUV, '-c:v', 'libx264', '-crf', '14', '-preset', 'medium'] + TAGS + ['body.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); draw_caption(img, groups, i / FPS)
        enc.stdin.write(img.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
CF = int(os.environ.get('CF', 56))   # cuadro de t02 de la portada: el de la captura de Nahuel ("ni un microsegundo mas ni menos")
CY = int(os.environ.get('CY', 1290))  # arriba del titulo: sobre la puerta, debajo del menton
def cover():
    """la portada es el cuadro CF de t02 exactamente como se ve en el cuerpo (misma ventana, mismo zoom, misma nitidez) + titulo"""
    import car_show
    p = UNITS[0]['vid'][0]; k = CF - round(p['ss'] * FPS); assert p['src'] == 't02c' and 0 <= k < p['nf']
    bx, by, bw = p['box'] or (0, 0, SW)
    src = frames('t02c', CF, CF + 1); fr = np.frombuffer(src.stdout.read(SW * SH * 3), np.uint8).reshape(3, SH, SW); src.stdout.close(); src.wait()
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', f'{W}x{H}', '-i', '-',
                          '-vf', f'{GRADE},{TO_RGB}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         input=warp(fr, *window(p, k, (bx + bw / 2, by + bw * 8 / 9))), capture_output=True, check=True).stdout
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); img.convert('RGB').save('cover_clean.png')
    car_show.refined_title(img, 'FIAT', 'TITANO', CY); img.convert('RGB').save('cover.png')
    a1 = 46 / 24
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-i', f'{RAW}/t02.mp4', '-map', '0:v',
         '-filter_complex', f'[1:a:0]atrim={COVER_A}:{a1},asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,apad,atrim=0:0.5,'
         'aresample=48000,aformat=channel_layouts=stereo[a]', '-map', '[a]', '-vf', TO_YUV,
         '-frames:v', '12', '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '12'] + TAGS + ['-c:a', 'pcm_s16le', 'cover.mov'])
def lufs(args):
    m = subprocess.run(['ffmpeg', '-hide_banner', '-nostats'] + args + ['-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(m.split('Summary:')[1].split('I:')[1].split('LUFS')[0])
def final(song, out):
    path, s0, *rest = SONGS[song]; opt = rest[0] if rest else {}; _, total = starts(); body = 0.5 + total
    musl = float(os.environ['MUSL']) if 'MUSL' in os.environ else opt.get('musl', MUSL); fo = opt.get('fade_out', 0.7)
    vg = -14 - lufs(['-i', 'cut.mov', '-map', '0:a'])
    mg = musl - lufs(['-ss', f'{s0}', '-t', f'{body:.2f}', '-i', path, '-map', '0:a:0'])
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[3:v]setsar=1,fps=24,format=yuv420p[o];[c][b][o]concat=n=3:v=1:a=0[v];'
          '[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[2:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          f'[ca][ba]concat=n=2:v=0:a=1,volume={vg:.2f}dB,alimiter=limit=0.89:level=disabled,aresample=48000[vx];'
          f'[4:a]aresample=48000,aformat=channel_layouts=stereo,volume={mg:.2f}dB,afade=t=in:d=0.3,afade=t=out:st={body - fo:.3f}:d={fo},apad,atrim=0:{body:.4f}[m];'
          '[vx][m]amix=inputs=2:normalize=0:duration=first[mix];'
          '[3:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5,aresample=48000[oa];[mix][oa]concat=n=2:v=0:a=1[a]')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mov', '-i', 'body.mp4', '-i', 'cut.mov', '-i', OUTRO, '-ss', f'{s0}', '-t', f'{body + 1:.2f}', '-i', path,
         '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-maxrate', '9M', '-bufsize', '18M',
         '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
         '-movflags', '+faststart', out])
    print(song, 'voice gain', round(vg, 2), 'music gain', round(mg, 2))
if __name__ == '__main__':
    os.chdir(os.environ.get('WORK', '.')); s = sys.argv[1]
    if s == 'cut': make_cut({tuple(map(int, x.split('.'))) for x in os.environ['ONLY'].split(',')} if os.environ.get('ONLY') else None)
    elif s == 'render': render()
    elif s == 'cover': cover()
    elif s == 'final': final(sys.argv[2], sys.argv[3])
    elif s == 'words':
        for g in caption_groups(): print(f'{g[0][0]:6.2f}-{g[-1][1]:6.2f}', ' '.join(w[2] for w in g))
        print(starts())
