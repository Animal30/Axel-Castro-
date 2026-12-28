"""VW Nivus showcase cinemático con otra canción (misma portada y mismo look que nivus_cine_vento.py).

Nahuel 2026-12-28: la música del Vento ya está muy usada; mostrar opciones con canciones de otros autos.
Cada canción tiene su propia grilla de cortes (golpes medidos) y el orden de tomas sigue sus reglas:
frente primero, después costados, llanta y detalles, interior, motor, y la cola al final cerrando con el auto entero.
Portada (15 cuadros fijos): el final de la 0247 (frente 3/4 bajo el cartel) con VOLKSWAGEN / NIVUS. Regla de Nahuel (28/12): la primera
toma después de la portada es la misma toma de la portada, así que el cuerpo arranca con la 0247 (parrilla -> frente) y termina
justo en el cuadro de la portada. Desde 2.4 s aparece un señor de remera negra detrás del auto en el borde izquierdo (la portada
vieja mostraba su brazo): la 0247 va con un recorte 1.2x pegado al borde derecho que lo deja afuera.

  RAW=<carpeta con 0246.mp4..0266.mp4> MUS=<carpeta con sweet.wav kaleo.wav flash.wav> WORK=<carpeta> \
  python3 nivus_music.py <sweet|kaleo|flash> all <salida.mp4>        (o cover / cut / final <salida.mp4> / info)

Clips: Drive 1BOn2iESyVYAqdwoIPTE3nTBYYilpawDL (ids en nivus_ids.txt), DJI 4K 59.94 fps verticales.
Canciones: sweet.wav = Eurythmics "Sweet Dreams" versión de IG (upload 72e8139d-5ad8-4e98-a675-c0817a0b29bb, la del showcase de la
Amarok blanca de Golden); kaleo.wav = Kaleo "Way Down We Go" (preview Deezer 104936008, la de la Amarok blanca de CarMax);
flash.wav = Kanye West "Flashing Lights" (upload cc63d54e-b5d6-4cb5-86db-e6844885b57a, la del Strada; tramo sin malas palabras,
termina antes de "She don't believe" a los 48.50 s).
"""
import os, sys, json, subprocess
W, H, FPS = 1080, 1920, 30
RAW = os.environ.get('RAW', 'raw'); MUS = os.environ.get('MUS', 'mus'); WORK = os.environ.get('WORK', 'work')
OLD = '/mnt/project-files/carmax/nivus/carmax-nivus-showcase-cinematico-musica-vento.mp4'
GRADE = ('eq=contrast=1.12:saturation=0.93:gamma=0.98,colorbalance=rs=-0.02:bs=0.03:rh=0.03:bh=-0.02,'
         'vignette=PI/6,noise=alls=5:allf=t')
LEAD = 0.5          # portada
CY = int(os.environ.get('CY', 430))   # alto del título (como la portada anterior)
CLIPLEN = {'0246': 3.57, '0247': 3.27, '0248': 1.52, '0249': 0.98, '0250': 4.05, '0251': 5.19, '0252': 3.72,
           '0253': 4.02, '0254': 0.50, '0255': 1.33, '0256': 3.52, '0257': 7.74, '0260': 8.04, '0266': 6.00}
# nombre: (clip, inicio, zoom base, velocidad, fin limpio del clip, empuje)   zoom 1.0 = cuadro completo
# Personas revisadas con el detector cada 0.1 s y a ojo (2026-12-28): 0251 tiene un señor detrás del capó desde 0.8 s hasta 2.1 s,
# 0248 refleja al que filma en la puerta desde 0.6 s, 0256 muestra las zapatillas del que filma bajo el volante (no se usa).
TC = 3.15          # segundo de la 0247 donde termina la primera toma (y de donde sale la portada)
ANCHOR = {'portada': (1.0, 0.5)}   # recorte pegado a la derecha: el señor de la izquierda queda afuera
SHOT = {
    'portada':  ('0247', None, 1.20, None, TC, 0.00),   # parrilla VW -> frente 3/4 bajo el cartel (toma de la portada)
    'frente':   ('0246', 0.00, 1.00, 0.70, 3.50, 0.03),   # 3/4 delantero derecho con el faro y el cartel, recorre el costado
    'lateral':  ('0251', 3.30, 1.00, 0.60, 5.15, 0.04),   # costado izquierdo bajo el techo del local
    'faro2':    ('0251', 0.00, 1.00, 0.60, 0.72, 0.04),   # faro izquierdo (limpio hasta 0.72 s)
    'llanta':   ('0249', 0.00, 1.08, 0.60, 0.95, 0.04),
    'highline': ('0248', 0.05, 1.08, 0.60, 0.55, 0.04),   # limpio hasta 0.55 s
    'volante':  ('0257', 0.00, 1.05, None, 1.60, 0.03),   # se aleja del logo hasta ver volante + tablero entero (1.6 s)
    'palanca':  ('0253', 0.10, 1.08, 0.60, 1.40, 0.04),
    'pantalla': ('0253', 2.10, 1.08, 0.60, 3.95, 0.04),   # climatizador y pantalla
    'asientos': ('0260', 0.30, 1.08, 0.60, 1.90, 0.04),
    'motor':    ('0266', 1.00, 1.08, 0.60, 2.90, 0.04),
    'cola':     ('0250', None, 1.00, None, 3.95, 0.00),   # trasera -> 3/4 trasero -> costado: cierra el video, cuadro completo
}
# canción: archivo, T0 = segundo de la canción en el cuadro 0 (portada), cortes en segundos de la canción (el primero = fin de
# la portada, el último = fin del video), tomas en orden, tomas con flash, fade final (s)
SONGS = {
    # Sweet Dreams IG: drop a los 26.71 s, bombo cada 0.476 s; cortes cada 4 golpes (8 en la primera, 2 en llanta y badge),
    # el cierre dura hasta el final del tema
    'sweet': dict(f='sweet.wav', T0=26.21, cuts=[26.71, 30.52, 31.47, 32.43, 34.34, 36.25, 38.15, 40.05, 41.96, 46.80],
                  order=['portada', 'llanta', 'highline', 'lateral', 'volante', 'palanca', 'asientos', 'motor', 'cola'],
                  flash={0}, fade=0.9),
    # Way Down We Go: pisotones cada 2 tiempos (1.46 s); a los 21.77 s entra la batería entera (sobre el faro, con flash)
    # y desde ahí corta en cada tiempo (0.73 s)
    'kaleo': dict(f='kaleo.wav', T0=9.57,
                  cuts=[10.07, 12.99, 14.45, 17.38, 18.84, 20.31, 21.77, 22.50, 23.23, 23.96, 25.43, 29.92],
                  order=['portada', 'lateral', 'volante', 'palanca', 'asientos', 'pantalla', 'faro2', 'llanta', 'highline',
                         'motor', 'cola'],
                  flash={0, 6}, fade=0.8),
    # Flashing Lights: entra el beat a los 27.09 s, 89 BPM (0.664 s); cortes cada 4, 2 o 1 tiempo; termina antes de la
    # estrofa ("She don't believe", 48.50 s)
    'flash': dict(f='flash.wav', T0=26.59,
                  cuts=[27.09, 29.75, 32.42, 33.08, 33.75, 35.07, 37.72, 39.04, 40.36, 41.69, 44.36, 48.30],
                  order=['portada', 'lateral', 'llanta', 'highline', 'faro2', 'volante', 'palanca', 'asientos', 'pantalla',
                         'motor', 'cola'],
                  flash={0}, fade=0.75),
}


def frames(song):
    s = SONGS[song]; c = s['cuts']
    return [(round((c[i] - s['T0'] - LEAD) * FPS), round((c[i + 1] - s['T0'] - LEAD) * FPS)) for i in range(len(c) - 1)]


def plan(song):
    s = SONGS[song]; out = []
    for i, (name, (a, b)) in enumerate(zip(s['order'], frames(song))):
        clip, ss, base, sp, end, push = SHOT[name]; d = (b - a) / FPS
        if name == 'portada':     # termina en el cuadro de la portada, a 0.75x como máximo
            sp = min(0.75, (end - 0.30) / d); ss = end - d * sp
        elif name == 'cola':        # termina en el último cuadro limpio del recorrido, sin pasar de 0.75x
            sp = min(0.75, (end - 0.30) / d); ss = end - d * sp
        elif name == 'volante':   # que el alejamiento termine (volante entero) sin cortar el movimiento
            sp = min(0.85, max(0.5, (end - ss) / d))
        else:                     # nunca pasar del tramo limpio: si no alcanza, más cámara lenta (mínimo 0.4x)
            sp = max(0.4, min(sp, (end - ss) / d))
        assert ss + d * sp <= end + 0.01, (name, ss, d, sp, end)
        out.append(dict(i=i, name=name, clip=clip, ss=round(ss, 3), d=d, nf=b - a, speed=round(sp, 3), base=base,
                        push=push, flash=i in s['flash'], anchor=ANCHOR.get(name, (0.5, 0.5))))
    return out


def chain(p, bw, bh):
    ax, ay = p.get('anchor', (0.5, 0.5))
    return (f"scale={bw}:{bh}:force_original_aspect_ratio=increase:flags=lanczos,crop={bw}:{bh},"
            f"scale=w='trunc({bw}*(1+{p['push']}*min(t/{p['d']},1))/2)*2':h=-2:eval=frame:flags=bicubic,"
            f"crop={W}:{H}:x='(iw-{W})*{ax}':y='(ih-{H})*{ay}',{GRADE}")


def piece(o, p):
    D = p['d']; base = p['base']
    rate = f'fps={FPS}' if p['speed'] >= 0.5 else f'framerate=fps={FPS}'   # menos de 30 cuadros reales: mezcla suave
    bw = round(W * base / 2) * 2; bh = round(H * base / 2) * 2
    vf = (f"trim={p['ss']}:{p['ss'] + D * p['speed'] + 0.3},setpts=(PTS-STARTPTS)/{p['speed']},{rate},"
          + chain(p, bw, bh) + ","
          + ("eq=brightness='0.30*max(0,1-t/0.16)':eval=frame," if p['flash'] else '') + "format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f"{RAW}/{p['clip']}.mp4", '-map', '0:v:0', '-vf', vf, '-an',
                    '-frames:v', str(p['nf']), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), o], check=True)


def cover():
    """Portada: el último cuadro de la primera toma (0247 en TC, mismo recorte y color) con VOLKSWAGEN / NIVUS en Barlow
    Condensed ExtraBold, blanco y naranja con borde negro, como la portada anterior."""
    from PIL import Image, ImageDraw, ImageFont
    clip, _, base, _, end, push = SHOT['portada']
    p = dict(push=push, d=1.0, anchor=ANCHOR['portada']); bw = round(W * base / 2) * 2; bh = round(H * base / 2) * 2
    t = end - 0.75 / FPS          # el cuadro donde termina la toma (0.75x)
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.4f}', '-i', f'{RAW}/{clip}.mp4', '-map', '0:v:0',
                                   '-vf', chain(p, bw, bh), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw); img.save(f'{WORK}/cover_clean.png')
    fd = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../golden-motors/fonts/BarlowCondensed-ExtraBold.ttf')
    d = ImageDraw.Draw(img)
    for txt, size, col, y in [('VOLKSWAGEN', 120, (255, 255, 255), CY), ('NIVUS', 190, (238, 120, 14), CY + 105)]:
        f = ImageFont.truetype(fd, size); tw = d.textlength(txt, font=f)
        d.text((W / 2 - tw / 2, y), txt, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
    img.save(f'{WORK}/cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{WORK}/cover.png', '-frames:v', '15', '-r', str(FPS),
                    '-c:v', 'libx264', '-crf', '10', '-preset', 'slow', '-pix_fmt', 'yuv420p', f'{WORK}/cover.mp4'], check=True)


def cut(song):
    d = f'{WORK}/{song}'; os.makedirs(d, exist_ok=True); lst = []
    only = os.environ.get('ONLY')    # p. ej. ONLY=0: rehace solo esas tomas y reusa las demás
    for p in plan(song):
        o = f"{d}/c{p['i']:02d}.mp4"; lst.append(o)
        if only is None or str(p['i']) in only.split(',') or not os.path.exists(o): piece(o, p)
    open(f'{d}/c.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in lst))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/c.txt', '-c', 'copy',
                    f'{d}/body.mp4'], check=True)


def loud(path, t0, t):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', f'{t0:.3f}', '-t', f'{t:.3f}', '-i', path,
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary'):]
    return float(tail.split('I:')[1].split('LUFS')[0])


def final(song, out):
    s = SONGS[song]; d = f'{WORK}/{song}'; T = s['cuts'][-1] - s['T0']; nf = 15 + frames(song)[-1][1]
    assert abs(nf / FPS - T) < 0.05, (nf, T)
    T = nf / FPS
    g = -14.0 - loud(f"{MUS}/{s['f']}", s['T0'], T)
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[c][b]concat=n=2:v=1:a=0[v];'
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,"
          f"alimiter=limit=0.89:level=disabled:attack=3:release=60,afade=t=in:d=0.04,afade=t=out:st={T - s['fade']:.3f}:d={s['fade']}[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/cover.mp4', '-i', f'{d}/body.mp4',
                    '-ss', f"{s['T0']:.3f}", '-t', f'{T + 0.2:.3f}', '-i', f"{MUS}/{s['f']}",
                    '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', f'{T:.4f}',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)


if __name__ == '__main__':
    song, step = sys.argv[1], sys.argv[2]; os.makedirs(WORK, exist_ok=True)
    if step == 'info':
        for p in plan(song): print(p)
        print('total', 15 + frames(song)[-1][1], 'frames')
    if step == 'cover' or (step == 'all' and not os.path.exists(f'{WORK}/cover.mp4')): cover()
    if step in ('cut', 'all'): cut(song)
    if step in ('final', 'all'): final(song, sys.argv[3])
