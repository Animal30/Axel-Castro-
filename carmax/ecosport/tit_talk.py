"""Fiat Titano Ranch 4x4 automatica (gris, patente AH 765 SL) presentada por Nahuel (31/12/2026).
Clips: carpeta de Drive 1eRSNN5WftdBbUhJqJ8P9xYPpQO9j2pAg ordenada por nombre = t01..t21 (ids en titano_ids.txt), 2160x3840 a 24 fps.
- gancho t02: Nahuel en el asiento del conductor hablando por la ventanilla ("Hay dos formas de demostrar que te esta yendo bien:
  contarlo o venir a CarMax y llevarte esta Fiat Titano"). Hasta el cuadro 45 el vidrio que baja refleja a quien filma: el video
  arranca en el 46 y el "Hay dos" (1.42-1.92 s) suena debajo de la portada (cuadro 120 de la misma toma). Desde 5.2 s la puerta
  refleja a quien filma y desde 6.04 el espejo cromado: en "CarMax" corta a la camioneta frente al cartel (t10 2.15-4.03, el
  peaton lejano de la izquierda aparece en 4.08).
- t03 frente a la camioneta: "Esta no es cualquier Titano, es la version Ranch" + 4x4 (insignia de t07) + automatica de ocho
  velocidades (palanca de t15, la ventana sigue el paneo).
- t04 (toma subjetiva, la voz es de Nahuel): 28.000 km (lateral t13), asientos de cuero (banco trasero t16 sin la luneta),
  butaca electrica (t19), pantalla con CarPlay (t15 siguiendo la pantalla), control crucero (rayo izquierdo del volante, t14)
  y camara 360 (la misma t04: la pantalla muestra la vista 360).
- t05 estribos, jaula y lona (los toca el) + t06 CTA caminando: "Si estas en Cordoba, venite a CarMax..."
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
GRADE = 'eq=contrast=1.07:saturation=1.08:gamma=1.02,colorbalance=rs=0.012:bs=-0.012:rh=0.02:bh=-0.02,vignette=PI/9'
OUTRO = '/mnt/project-files/carmax/outro-logo/carmax-logo-barrido-con-musica.mp4'
SONGS = {   # nombre: (archivo, segundo de inicio del preview de Deezer[, opciones])
    'uptown': (MUS + '/uptown.mp3', 0.0),              # Mark Ronson ft. Bruno Mars "Uptown Funk", Deezer 92734438 ("Don't believe me, just watch")
    'blinding': (MUS + '/blinding.mp3', 0.0),          # The Weeknd "Blinding Lights", Deezer 908604612
    'vivir': (MUS + '/vivir.mp3', 0.0),                # Marc Anthony "Vivir Mi Vida", Deezer 68771815
}
# Descartadas: "24K Magic" (el preview dice "shit" en 13.7 s), "Billionaire" (explicita), "Feeling Good" (sube y baja mucho: con la
# voz encima suena a que la musica sube en las pausas).
MUSL = float(os.environ.get('MUSL', -33))   # musica de fondo pareja (LUFS); la voz va a -14
def P(src, ss, nf, speed=1.0, z0=1.0, z1=1.0, ax=0.5, ay=0.5, box=None, track=False, eq=None):
    """pieza de video: nf cuadros desde ss (s) de la toma src. box = (x, y, ancho) de la ventana en la fuente 4K (alto = ancho*16/9;
    None = cuadro entero); zoom z0 -> z1 dentro de la ventana con el punto (ax, ay) fijo; track = la ventana sigue el contenido
    (flujo optico) para que un paneo se vea como camara quieta; speed 2 = un cuadro de cada dos, sin mezclar; eq = filtro eq
    de ffmpeg antes del grade (aclarar una toma oscura)."""
    return dict(src=src, ss=ss, nf=nf, speed=speed, z0=z0, z1=z1, ax=ax, ay=ay, box=box, track=track, eq=eq)
def U(aud, vid, groups): return dict(aud=aud, vid=vid, groups=groups)
UNITS = [
  U(('t02', 46 / 24, 6.86),   # "Hay dos" va debajo de la portada (ver cover()); el video arranca en el cuadro 46
    [P('t02', 46 / 24, 73, z0=1.0, z1=1.03, ay=0.4), P('t10', 2.15, 45, z0=1.0, z1=1.05)],
    [5, 5, 1, 4, 3, 2]),      # Hay dos formas de demostrar | que te esta yendo bien | contarlo | o venir a CarMax | y llevarte esta | Fiat Titano
  U(('t03', 0.05, 4.92),
    [P('t03', 0.05, 62, z0=1.0, z1=1.03, ay=0.4), P('t07', 1.0, 17, z0=1.0, z1=1.06, box=(72, 1692, 1080)),
     P('t15', 2.6, 38, z0=1.0, z1=1.03, box=(900, 1615, 1250), track=True, eq='gamma=1.15')],   # la ventana sigue la palanca
    [5, 4, 1, 1, 3]),         # la puerta tiene un rayon arriba del 4x4: la toma va sin aclarar para no resaltarlo (no se retoca)
                              # Esta no es cualquier Titano | es la version Ranch | 4x4 | automatica | de ocho velocidades
  U(('t04', 0.40, 9.70),
    [P('t13', 3.6, 43, z0=1.0, z1=1.04, ax=0.6), P('t16', 1.0, 36, z0=1.0, z1=1.03, box=(323, 1150, 1513)),
     P('t19', 0.5, 38, z0=1.0, z1=1.05, box=(322, 1300, 1300)),
     P('t15', 2.55, 44, z0=1.0, z1=1.03, box=(1000, 708, 1080), track=True),   # la ventana sigue la pantalla (Apple CarPlay, Android Auto, Camara 360)
     P('t14', 94 / 24, 33, z0=1.0, z1=1.04, ax=0.3, box=(0, 900, 1200)), P('t04', 8.483, 30, z0=1.0, z1=1.0, box=(1080, 90, 1080))],   # solo la imagen de la camara: la parte negra de la pantalla refleja a quien filma
    [3, 4, 3, 3, 1, 2, 3]),   # Tiene 28.000 KM | Trae asientos de cuero | con butaca electrica | pantalla con CarPlay | inalambrico | control crucero | y camara 360
  U(('t05', 0.15, 4.45),      # la puerta trasera y la caja reflejan a quien filma (remera rayada) hasta ~2.85 s de t05: estribos,
    [P('t13', 5.4, 38, z0=1.0, z1=1.03, box=(460, 1016, 1080)),    # jaula y lona van con tomas de t13 (el estribo termina en 6.96,
     P('t13', 2.4, 28, z0=1.0, z1=1.03, box=(960, 460, 1200)),     # antes de la moto de 7.2; la jaula termina antes del 3.6 del lateral)
     P('t05', 2.90, 37, z0=1.0, z1=1.03, ay=0.4)],                 # y vuelve a Nahuel en la caja, sincronizado con el audio de t05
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
def vpiece(out, p):
    import cv2
    n0 = round(p['ss'] * FPS); idx = [n0 + round(i * p['speed']) for i in range(p['nf'])]
    bx, by, bw = p['box'] or (0, 0, SW); bh = bw * 16 / 9
    centers = track_path(p['src'], idx, bx + bw / 2, by + bh / 2, bw, bh) if p['track'] else [np.array([bx + bw / 2, by + bh / 2])] * len(idx)
    src = frames(p['src'], idx[0], idx[-1] + 1)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-vf', f'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,' + (f"eq={p['eq']}," if p['eq'] else '') + f'{GRADE},format=yuv420p',
                            '-frames:v', str(p['nf']), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), out], stdin=subprocess.PIPE)
    k = 0; worst = 0
    for n in range(idx[0], idx[-1] + 1):
        f = src.stdout.read(SW * SH * 3)
        while k < len(idx) and idx[k] == n:
            fr = np.frombuffer(f, np.uint8).reshape(3, SH, SW)
            z = p['z0'] + (p['z1'] - p['z0']) * (k / max(1, p['nf'] - 1))
            cx, cy = centers[k]; ww, wh = bw / z, bh / z
            # el punto (ax, ay) de la ventana queda fijo al hacer zoom
            x0 = cx - bw / 2 + (bw - ww) * p['ax']; y0 = cy - bh / 2 + (bh - wh) * p['ay']
            worst = max(worst, -x0, -y0, x0 + ww - SW, y0 + wh - SH)
            s = ww / W
            M = np.float32([[s, 0, x0 - 0.5 + 0.5 * s], [0, s, y0 - 0.5 + 0.5 * s]])
            enc.stdin.write(b''.join(cv2.warpAffine(pl, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP,
                                                    borderMode=cv2.BORDER_REPLICATE).tobytes() for pl in fr))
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
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mov', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); draw_caption(img, groups, i / FPS)
        enc.stdin.write(img.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
CT = float(os.environ.get('CT', 120 / 24))   # cuadro de la portada (t02): Nahuel sonriendo con la boca cerrada en la ventanilla
CY = int(os.environ.get('CY', 1290))         # arriba del titulo: sobre la puerta, debajo del menton
def cover():
    import car_show
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{CT - 0.002:.4f}', '-i', f'{RAW}/t02.mp4', '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); img.convert('RGB').save('cover_clean.png')
    car_show.refined_title(img, 'FIAT', 'TITANO', CY); img.convert('RGB').save('cover.png')
    a1 = 46 / 24
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-i', f'{RAW}/t02.mp4', '-map', '0:v',
         '-filter_complex', f'[1:a:0]atrim={COVER_A}:{a1},asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,apad,atrim=0:0.5,'
         'aresample=48000,aformat=channel_layouts=stereo[a]', '-map', '[a]',
         '-frames:v', '12', '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', 'cover.mov'])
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
