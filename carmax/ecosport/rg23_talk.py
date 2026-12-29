"""Ford Ranger 2023 2.2 turbo automatica (gris, patente AG 029 LF) presentada por Nahuel (28/12/2026).
Clips: carpeta de Drive 1z8SJvtNYIjgQe9Q7-Xlkt-Rgww51uh4K ordenada por nombre = r01..r17 (ids en rg23_ids.txt), 2160x3840 a 24 fps
(exportes del editor de DJI): el video sale a 24 fps, sin cuadros repetidos.
- gancho r14: Nahuel parado en el estribo con la puerta abierta ("Tu amigo se compra una chata y la vive presumiendo? Bueno, mira,
  con esta le podes competir"); la portada es un cuadro de esa misma toma (cuadro 53, 2.208 s, elegido por Nahuel) y el video arranca con ella
  (feedback-cover-first-shot).
- r15 caminando al lado: ano 2023, motor 2.2 turbo (insert: insignia 2.2 de r13) y automatica (insert: foto de la palanca P R N D S).
- r16 sin el segundo "Esta Ranger": cuatro gomas nuevas (r10 rueda), estribo (r07), lona (foto de la caja con la lona: no hay video de
  la lona), y vuelve a Nahuel en "y solo 87.000 km".
- r17 CTA sentado en la camioneta, con un acercamiento en "venite".
Musica pareja y bajita todo el video (sin ducking ni subidas en las pausas), voz con ganancia fija a -14 LUFS, logo de CarMax al final.
uso: RAW=<clips + p03.png p08.png> TX=<json scribe> WORK=<dir> python3 rg23_talk.py cut | render | cover | final <cancion> out.mp4 | words
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
import kit
from kit import draw_caption
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('RAW', '.'); TX = os.environ.get('TX', '.')
W, H, FPS = 1080, 1920, 24
GRADE = 'eq=contrast=1.07:saturation=1.08:gamma=1.02,colorbalance=rs=0.012:bs=-0.012:rh=0.02:bh=-0.02,vignette=PI/9'
OUTRO = '/mnt/project-files/carmax/outro-logo/carmax-logo-barrido-con-musica.mp4'
UP = '/mnt/project-files/uploads/hearth/'
SONGS = {   # nombre: (archivo, segundo de inicio[, opciones: musl = LUFS de la musica, fade_out = s del fundido final])
    'unhinged': (UP + '2e563d51-384a-4b58-8a02-5573c5cde35f', 0.0),        # Masego "Unhinged" (Hilux SR presentando)
    'backinblack': (os.environ.get('MUS', '.') + '/backinblack.mp3', 0.79,    # AC/DC "Back In Black", preview de Deezer 92720046
                    dict(musl=-33, fade_out=0.15)),
    # 29/12 Nahuel eligio Back In Black: musica mas baja (-33 LUFS en vez de -28) y que el "I'm back in black" del final no se corte.
    # Desde 0.79 s del preview (antes 0.09) el "black" estirado (18.15-19.49 s del preview) termina justo cuando entra el logo;
    # el "Yes, I'm back in black" siguiente arranca en 19.52, asi que no se puede correr mas sin cortar ese.
    'nightcall': (os.environ.get('MUS', '.') + '/nightcall.mp3', 0.07),       # Kavinsky "Nightcall", preview de Deezer 62496771
}
MUSL = float(os.environ.get('MUSL', -28))   # musica de fondo, nivel parejo (LUFS); la voz va a -14
# Unidades: aud = (clip, a, b) en s del clip; vid = piezas (fuente, desde, cuadros, velocidad, zoom0, zoom1, ancla x, ancla y[, 'interp']).
# Cuadros a 24 fps: la unidad dura lo que suman sus piezas; el audio se rellena o corta a eso.
def U(aud, vid, groups): return dict(aud=aud, vid=vid, groups=groups)
UNITS = [
  U(('r14', 25 / 24, 5.12),   # el video arranca 0.83 s antes del cuadro de la portada y llega a ese mismo encuadre
    [('r14', 25 / 24, 66, 1.0, 1.0, 1.0, 0.5, 0.5), ('r14', 91 / 24, 31, 1.0, 1.12, 1.14, 0.56, 0.36)],
    [6, 4, 3, 3]),            # Tu amigo se compra una chata | y la vive presumiendo? | (Bueno, sin subtitulo) Mira con esta | le podes competir
  U(('r15', 16 / 24, 5.66),
    [('r15', 16 / 24, 71, 1.0, 1.0, 1.04, 0.5, 0.4), ('r13c', 0.0, 27, 0.51, 1.0, 1.06, 0.5, 0.5, 'interp'),
     ('p03', 0, 22, 1.0, 1.45, 1.58, 0.58, 0.80)],
    [6, 5, 3]),               # Esta Ranger es del ano 2023 | tiene un motor 2.2 turbo | y es automatica
                              # r13 solo hasta 0.58 s: desde el cuadro 15 (0.625 s) la puerta refleja una persona (cabeza + remera a rayas);
                              # r13c = r13 con la mano y la pierna de quien filma borradas del cromado (rg23_r13_clean.py)
  U(('r16', 17 / 24, 4.80),
    [('r10', 0.30, 32, 1.0, 1.0, 1.05, 0.5, 0.6), ('r07', 0.0, 17, 1.0, 1.0, 1.04, 0.5, 0.5),
     ('p08', 0, 15, 1.0, 1.55, 1.66, 0.38, 0.44), ('r16', 81 / 24, 34, 1.0, 1.0, 1.03, 0.5, 0.35)],
    [4, 1, 1, 4]),            # Tiene cuatro gomas nuevas | estribo | lona | y solo 87.000 KM
  U(('r17', 3 / 24, 5.22),
    [('r17', 3 / 24, 59, 1.0, 1.0, 1.02, 0.5, 0.4), ('r17', 62 / 24, 63, 1.0, 1.10, 1.12, 0.48, 0.36)],
    [5, 3, 1, 5, 3]),         # Si queres arrancar el 2027 | con esta chata | venite | que te tomamos tu usado | y hacemos financiacion
]
SKIP = {('r14', 'Bueno,')}    # se escucha pero no lleva subtitulo (muletilla)
def nfr(u): return sum(p[2] for p in u['vid'])
def starts():
    t, out = 0, []
    for u in UNITS: out.append(t); t += nfr(u) / FPS
    return out, t
def run(cmd): subprocess.run(cmd, check=True)
def vpiece(out, src, ss, nf, speed=1.0, z0=1.0, z1=1.0, ax=0.5, ay=0.5, *flags):
    D = nf / FPS
    if src.startswith('p'):   # foto: acercamiento suave con PIL (subpixel), mismo grade al codificar
        im = Image.open(f'{RAW}/{src}.png').convert('RGB'); s0 = max(W / im.width, H / im.height)
        cx, cy = ax * im.width, ay * im.height
        enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-vf', f'{GRADE},format=yuv420p', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', out], stdin=subprocess.PIPE)
        for i in range(nf):
            z = z0 + (z1 - z0) * (i / max(1, nf - 1)); cw, ch = W / (s0 * z), H / (s0 * z)
            x0 = min(max(cx - cw / 2, 0), im.width - cw); y0 = min(max(cy - ch / 2, 0), im.height - ch)
            enc.stdin.write(im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).tobytes())
        enc.stdin.close(); enc.wait(); return
    zf = f"trunc({W}*({z0}+({z1}-{z0})*min(t/{D:.4f}\\,1))/2)*2"
    vf = (f"setpts=(PTS-STARTPTS)/{speed}," + ("scale=1296:2304:flags=lanczos,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," if 'interp' in flags else '') +
          f"fps={FPS},scale=w='{zf}':h=-2:eval=frame:flags=lanczos,crop={W}:{H}:x='(iw-{W})*{ax}':y='(ih-{H})*{ay}',{GRADE},format=yuv420p")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{max(0, ss - 0.002):.4f}', '-i', f'{RAW}/{src}.mp4', '-map', '0:v:0', '-vf', vf, '-an',
         '-frames:v', str(nf), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), out])
def make_cut(only=None):
    os.makedirs('pieces', exist_ok=True); vl, al = [], []
    for ui, u in enumerate(UNITS):
        for pi, p in enumerate(u['vid']):
            o = f'pieces/v{ui:02d}_{pi}.mp4'; vl.append(o)
            if only is None or (ui, pi) in only or not os.path.exists(o): vpiece(o, *p)
        c, a, b = u['aud']; dur = nfr(u) / FPS   # el audio va de a a a + dur (b = fin de la ultima palabra + aire, solo control)
        if a + dur < b - 0.08: print(f'ojo: la unidad {ui} corta el audio en {a + dur:.3f} y la voz sigue hasta {b}')
        o = f'pieces/a{ui:02d}.wav'; al.append(o)
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/{c}.mp4', '-map', '0:a:0', '-af',
             f'atrim={a:.4f}:{a + dur:.4f},asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st={dur - 0.04:.3f}:d=0.04,apad,atrim=0:{dur:.4f}',
             '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', o])
    open('pieces/v.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in vl))
    open('pieces/a.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in al))
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'pieces/v.txt', '-f', 'concat', '-safe', '0',
         '-i', 'pieces/a.txt', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'pcm_s16le', 'cut.mov'])
def fix_words(c, ws):
    out = []
    for w in ws:
        if (c, w['text']) in SKIP: continue
        if out and w['text'] == '000' and out[-1][2] == '87': out[-1][1] = w['end']; out[-1][2] = '87.000'; continue
        txt = {'km.': 'KM'}.get(w['text'], w['text'])
        out.append([w['start'], w['end'], txt])
    return out
def caption_groups():
    st, _ = starts(); groups = []
    for u, t0 in zip(UNITS, st):
        c, a, b = u['aud']
        ws = [w for w in json.load(open(f'{TX}/{c}.json'))['words'] if w['type'] == 'word' and w['start'] >= a - 0.03 and w['end'] <= b + 0.05]
        ws = fix_words(c, ws)
        assert sum(u['groups']) == len(ws), (c, [w[2] for w in ws])
        i = 0
        for n in u['groups']:
            g = [[t0 + w[0] - a, t0 + w[1] - a, w[2].rstrip(',.')] for w in ws[i:i + n]]; i += n
            g[0][2] = g[0][2][0].upper() + g[0][2][1:] if not g[0][2].startswith('¿') else '¿' + g[0][2][1].upper() + g[0][2][2:]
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
CT = float(os.environ.get('CT', 53 / 24))    # cuadro de la portada (r14): el 53, que Nahuel eligio con una captura del video
                                             # (29/12, el cuadro 40 del video final, en 0:01); antes era el 45
CY = int(os.environ.get('CY', 1270))         # arriba del titulo: abajo, sobre el capot y la puerta (arriba esta el cartel)
def cover():
    import car_show
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{CT - 0.002:.4f}', '-i', f'{RAW}/r14.mp4', '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{GRADE}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); img.convert('RGB').save('cover_clean.png')
    car_show.refined_title(img, 'FORD', 'RANGER', CY); img.convert('RGB').save('cover.png')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
         '-frames:v', '12', '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'])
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
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', 'body.mp4', '-i', 'cut.mov', '-i', OUTRO, '-ss', f'{s0}', '-t', f'{body + 1:.2f}', '-i', path,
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
