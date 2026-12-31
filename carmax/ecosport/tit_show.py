"""Fiat Titano Ranch 4x4 (gris, AH 765 SL): showcase cinematico, solo la camioneta, con tres canciones (31/12/2026).
Como el showcase de la Ranger 2023 (rg23_show.py): flash en el primer corte, x2 exacto (un cuadro si y otro no, sin mezclar), cortes
en los tiempos de la cancion. SIN LUT ni grano (Gonzalo, 31/12/2026): solo la nitidez de tit_talk.GRADE, color natural. Sin seguimiento
(Nahuel: se veia "derretido"): ventanas fijas o paneos en linea recta. Las piezas se renderizan con tit_talk.vpiece (ventanas en 4K).
Portada (12 cuadros): t10 en 4.65 s, el frente entero bajo el cartel de CarMax, con FIAT / TITANO; el cuerpo arranca con esa misma
toma desde ese cuadro (feedback-cover-first-shot).
Orden: frente, faro, costado, rueda, insignia 4x4, volante, pantalla, butaca electrica, asientos traseros y la cola al final.
Personas (detector cada 0.2 s + a ojo en 4K aclarado): t10 tiene un peaton lejos en el borde izquierdo 4.08-4.6 s y un hombre entra por
la derecha desde 6.2 s -> el frente va de 4.65 a 6.1; t13 una moto con dos personas desde 7.2 s -> el costado va de 2.6 a 7.0; t11 el
guardabarros refleja a quien filma 1.6-3.8 s -> la rueda va de 0 a 1.5; t12 la manija cromada del porton refleja la cara de quien filma
(y las letras FIAT y la chapa su silueta) hasta ~3 s -> la cola son los ultimos 34 cuadros (3.125-4.5 s); t09 y t17 (letras FIAT de la parrilla, insignia 4x4 de la caja) reflejan a quien filma: no van;
t18 y t20 tienen ciclistas y motos por las ventanillas: no van; t15 (pantalla): por el parabrisas una persona lejana desde el cuadro 76
y la cabeza de quien maneja un auto que pasa (88-94) -> la misma ventana y el mismo relleno de la presentacion (screen()); t14 (volante):
las rodillas de quien filma desde el cuadro ~52 -> todo lo que queda debajo del aro va a negro (knee()); t08 (faro): quien filma se
refleja en el paragolpes debajo del faro toda la toma -> t08c (tit_t08_clean.py, limpia los cuadros 0-47; el faro usa 0-46).
  RAW=<clips> MUS=<previews> WORK=<dir> python3 tit_show.py <cancion> info|cover|cut|final [salida.mp4]
"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tit_talk as T
W, H, FPS = 1080, 1920, 24
RAW = os.environ.get('RAW', 'raw'); MUS = os.environ.get('MUS', 'mus'); WORK = os.environ.get('WORK', 'work')
LEAD = 12                                   # cuadros de portada (0.5 s)
CT = 4.65                                   # cuadro de la portada en t10 (y arranque de la primera toma)
CY = int(os.environ.get('CY', 1350))        # arriba del titulo de la portada: con 1350 TITANO termina en y 1630, dentro del recorte del feed (240-1680)
# nombre: (clip, inicio s, velocidad, fin limpio s, caja (x, y, ancho) en 4K o None, zoom final, ancla, eq)
SHOT = {
    'frente':   ('t10', CT, 1.0, 6.10, None, 1.04, (0.5, 0.5), None),               # frente entero bajo el cartel, girando despacio
    'faro':     ('t08c', 0.0, 2.0, 1.96, None, 1.03, (0.5, 0.5), None),             # faro -> frente 3/4 con el cartel (t08c: sin el reflejo, cuadros 0-47)
    'costado':  ('t13', 2.6, 2.0, 7.00, None, 1.03, (0.6, 0.5), None),              # de la cola 3/4 al costado (antes de la moto)
    'rueda':    ('t11', 0.0, 1.0, 1.50, None, 1.04, (0.5, 0.5), None),              # llanta trasera (antes del reflejo)
    'insignia': ('t07', 1.0, 1.0, 6.00, (72, 1692, 1080), 1.06, (0.5, 0.5), None),   # 4x4 y espejo cromado; sin aclarar: hay un rayon arriba del 4x4
    'volante':  ('t14', 0.0, 2.0, 5.29, None, 1.00, (0.5, 0.5), None),              # logo FIAT -> volante entero (termina al final de t14)
    'pantalla': ('t15', 2.55, 1.0, 4.38, None, 1.00, (0.5, 0.5), None),             # pantalla (CarPlay, Android Auto, camara 360): ventana de screen()
    'asientos': ('t16', 0.0, 2.0, 4.40, None, 1.03, (0.5, 0.5), None),              # asientos traseros de cuero
    'butaca':   ('t19', 0.5, 1.0, 2.45, (322, 1300, 1300), 1.05, (0.5, 0.5), None),  # botones de la butaca electrica (sin la ventanilla)
    'cola':     ('t12', 75 / 24, 1.0, 4.50, None, 1.03, (0.5, 0.5), None),          # porton FIAT / TITANO alejandose: cierra el video (antes, la manija refleja una cara)
}
# cancion: preview de Deezer (30 s), tiempos (s del preview) detectados con librosa, primer corte c0 = indice del tiempo, orden y tiempos por toma
SONGS = {
    # David Guetta ft. Sia "Titanium" (1461868062): el volante entra con el primer "titanium" (15.63 s)
    'titanium': dict(f='titanium.mp3', beats=[9.47, 9.94, 10.40, 10.89, 11.38, 11.87, 12.35, 12.82, 13.28, 13.75, 14.21, 14.70, 15.16, 15.63, 16.11,
                                              16.60, 17.07, 17.53, 18.02, 18.51, 18.99, 19.48, 19.97, 20.43, 20.90, 21.36, 21.83, 22.31, 22.78, 23.27, 23.73],
                     order=['frente', 'faro', 'costado', 'rueda', 'insignia', 'volante', 'pantalla', 'butaca', 'asientos', 'cola'],
                     n=[3, 2, 4, 2, 2, 5, 3, 2, 4, 3], fade=0.6),
    # Imagine Dragons "Believer" (528330441): arranca con el primer "Pain!" (7.08 s) y el volante entra con el segundo (14.77 s)
    'believer': dict(f='believer.mp3', beats=[7.08, 7.57, 8.03, 8.52, 9.01, 9.50, 9.96, 10.45, 10.91, 11.40, 11.89, 12.35, 12.84, 13.33, 13.79,
                                              14.28, 14.77, 15.26, 15.72, 16.21, 16.67, 17.16, 17.65, 18.11, 18.60, 19.09, 19.55, 20.04, 20.53, 20.99, 21.46],
                     order=['frente', 'faro', 'costado', 'rueda', 'insignia', 'pantalla', 'volante', 'butaca', 'asientos', 'cola'],
                     n=[3, 2, 4, 2, 2, 3, 5, 2, 4, 3], fade=0.45),
    # Avicii "Levels" (14383880): arranca cuando entra el riff (6.15 s)
    'levels': dict(f='levels.mp3', beats=[6.15, 6.62, 7.08, 7.57, 8.03, 8.52, 8.99, 9.47, 9.94, 10.43, 10.89, 11.38, 11.84, 12.31, 12.79, 13.28,
                                          13.75, 14.23, 14.70, 15.19, 15.65, 16.14, 16.60, 17.09, 17.55, 18.04, 18.51, 18.99, 19.46, 19.95, 20.41],
                   order=['frente', 'faro', 'costado', 'rueda', 'insignia', 'volante', 'pantalla', 'butaca', 'asientos', 'cola'],
                   n=[3, 2, 4, 2, 2, 5, 3, 2, 4, 3], fade=0.6),
}
# t14 (volante): las rodillas de quien filma (jean) asoman abajo a la derecha desde el cuadro ~52 y despues debajo de todo el aro.
# Linea de oscurecer por cuadro de t14 en las columnas tit_talk._WX (el primer valle oscuro debajo del borde del aro, revisado a ojo
# cuadro por cuadro); 1920 = nada. Desde el cuadro 97 sigue la de la presentacion (tit_talk.KNEE_WHEEL).
KNEE_SRC = {
    50: [1920, 1920, 1920, 1920, 1920, 1920, 1920, 1920, 1920, 1920, 1920, 1920, 1920, 1920],
    54: [1920, 1920, 1920, 1920, 1920, 1920, 1920, 1900, 1878, 1847, 1829, 1809, 1789, 1770],
    56: [1920, 1920, 1920, 1920, 1920, 1920, 1920, 1885, 1857, 1827, 1812, 1790, 1788, 1753],
    58: [1920, 1920, 1920, 1920, 1920, 1920, 1920, 1868, 1838, 1805, 1790, 1782, 1767, 1736],
    61: [1898, 1916, 1910, 1916, 1912, 1890, 1890, 1828, 1803, 1781, 1767, 1750, 1733, 1701],
    64: [1870, 1899, 1901, 1900, 1898, 1859, 1858, 1803, 1771, 1750, 1732, 1717, 1702, 1669],
    67: [1819, 1854, 1868, 1886, 1874, 1819, 1826, 1770, 1739, 1710, 1694, 1675, 1656, 1619],
    70: [1767, 1816, 1829, 1837, 1839, 1803, 1789, 1736, 1694, 1662, 1642, 1627, 1609, 1551],
    73: [1745, 1776, 1796, 1808, 1807, 1777, 1751, 1697, 1651, 1620, 1600, 1577, 1552, 1521],
    76: [1724, 1749, 1771, 1782, 1778, 1753, 1723, 1663, 1622, 1592, 1566, 1538, 1524, 1494],
    79: [1675, 1734, 1753, 1758, 1748, 1718, 1693, 1626, 1576, 1551, 1521, 1510, 1510, 1471],
    82: [1646, 1691, 1725, 1726, 1721, 1689, 1664, 1597, 1548, 1515, 1494, 1484, 1469, 1458],
    85: [1596, 1664, 1692, 1707, 1698, 1672, 1644, 1572, 1522, 1487, 1462, 1451, 1441, 1461],
    88: [1565, 1631, 1655, 1666, 1680, 1655, 1625, 1552, 1501, 1466, 1453, 1419, 1414, 1465],
    91: [1538, 1605, 1655, 1669, 1661, 1638, 1607, 1531, 1479, 1441, 1421, 1417, 1414, 1468],
    94: [1508, 1572, 1636, 1650, 1643, 1620, 1587, 1509, 1457, 1428, 1419, 1416, 1414, 1468],
    96: [1489, 1556, 1620, 1636, 1632, 1608, 1575, 1494, 1440, 1424, 1415, 1414, 1418, 1470]}
def knee(n0, sp):
    """darken() de la toma del volante que arranca en el cuadro n0 de t14 a velocidad sp (claves por cuadro de la pieza)"""
    keys = dict(KNEE_SRC); keys.update({97 + k: [y for _, y in v] for k, v in T.KNEE_WHEEL['keys'].items()})
    return dict(T.KNEE_WHEEL, keys={(n - n0) / sp: list(zip(T._WX, ys)) for n, ys in keys.items()})
def screen(n0, nf):
    """la pantalla con la ventana fija y el paneo lento de la presentacion (t15 desde el cuadro 58: x0 = 540 - 10.8 k, ancho 1620) y
    su relleno (tit_talk.FILL_SCREEN: la persona lejana del parabrisas y quien maneja el auto que pasa), corridos al cuadro n0"""
    d = n0 - 58
    return dict(box=(540 - 10.8 * d, 0, 1620), pan=(-10.8 * (nf - 1), 0), fill=[{k - d: v for k, v in f.items()} for f in T.FILL_SCREEN])
def cuts(song):
    s = SONGS[song]; b = s['beats']; c0 = b[0]; T0 = c0 - LEAD / FPS; k = 0; fr = [LEAD]
    for n in s['n']: k += n; fr.append(round((b[k] - T0) * FPS))
    return T0, list(zip(fr[:-1], fr[1:]))
def plan(song):
    T0, fr = cuts(song); out = []
    for i, (name, (a, b)) in enumerate(zip(SONGS[song]['order'], fr)):
        clip, ss, sp, end, box, z1, (ax, ay), eq = SHOT[name]; nf = b - a
        if name == 'volante': ss = round(end - (nf - 1) * sp / FPS - 0.5 / FPS, 4)   # termina con el volante entero
        last = ss + (nf - 1) * sp / FPS
        assert last <= end + 1e-6, (song, name, round(last, 3), end)
        if i == 0: eq = "brightness='0.30*max(0,1-t/0.16)':eval=frame"   # flash en el primer corte
        n0 = round(ss * FPS); extra = screen(n0, nf) if name == 'pantalla' else dict(dark=knee(n0, sp)) if name == 'volante' else {}
        box = extra.pop('box', box)
        out.append((name, T.P(clip, ss, nf, speed=sp, z0=1.0, z1=z1, ax=ax, ay=ay, box=box, eq=eq, **extra)))
    return out
def cover():
    from PIL import Image
    import car_show
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{CT - 0.002:.4f}', '-i', f'{RAW}/t10.mp4', '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{T.GRADE},{T.TO_RGB}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); img.convert('RGB').save(f'{WORK}/cover_clean.png')
    car_show.refined_title(img, 'FIAT', 'TITANO', CY); img.convert('RGB').save(f'{WORK}/cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{WORK}/cover.png', '-frames:v', str(LEAD), '-r', str(FPS),
                    '-vf', T.TO_YUV, '-c:v', 'libx264', '-crf', '10', '-preset', 'slow'] + T.TAGS + [f'{WORK}/cover.mp4'], check=True)
def cut(song):
    d = f'{WORK}/{song}'; os.makedirs(d, exist_ok=True); lst = []; only = os.environ.get('ONLY')
    T.RAW = RAW
    for i, (name, p) in enumerate(plan(song)):
        o = f'{d}/c{i:02d}_{name}.mp4'; lst.append(o)
        if only is None or name in only.split(',') or not os.path.exists(o): T.vpiece(o, p)
    open(f'{d}/c.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in lst))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/c.txt', '-c', 'copy', f'{d}/body.mp4'], check=True)
def loud(path, t0, t):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', f'{t0:.3f}', '-t', f'{t:.3f}', '-i', path, '-af', 'ebur128=peak=true',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rfind('Summary'):].split('I:')[1].split('LUFS')[0])
def final(song, out):
    s = SONGS[song]; d = f'{WORK}/{song}'; T0, fr = cuts(song); nf = fr[-1][1]; Tt = nf / FPS
    g = -14.0 - loud(f"{MUS}/{s['f']}", T0, Tt)
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[c][b]concat=n=2:v=1:a=0[v];'
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,"
          f"alimiter=limit=0.89:level=disabled:attack=3:release=60,afade=t=in:d=0.04,afade=t=out:st={Tt - s['fade']:.3f}:d={s['fade']}[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/cover.mp4', '-i', f'{d}/body.mp4',
                    '-ss', f'{T0:.3f}', '-t', f'{Tt + 0.2:.3f}', '-i', f"{MUS}/{s['f']}",
                    '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', f'{Tt:.4f}',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
    print(song, 'music gain', round(g, 2), 'total', round(Tt, 2))
if __name__ == '__main__':
    song, step = sys.argv[1], sys.argv[2]; os.makedirs(WORK, exist_ok=True)
    if step == 'info':
        T0, fr = cuts(song); print('T0', round(T0, 3), 'total', fr[-1][1], 'cuadros =', round(fr[-1][1] / FPS, 2), 's')
        for name, p in plan(song): print(name, p['src'], 'ss', p['ss'], 'nf', p['nf'], 'x', p['speed'], 'hasta', round(p['ss'] + (p['nf'] - 1) * p['speed'] / FPS, 2))
    if step == 'cover': cover()
    if step == 'cut': cut(song)
    if step == 'final': final(song, sys.argv[3])
