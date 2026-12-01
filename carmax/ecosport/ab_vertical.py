"""Showcase VERTICAL 9:16 (feed) de la Amarok blanca 2016 de CarMax (carpeta nueva, tomas horizontales 4K).
Tomas del auto entero = encajadas al ancho con fondo desenfocado (nunca se corta el auto); detalles (insignias, rueda, volante) =
recorte vertical a pantalla completa desde el 4K. Cortes y transiciones sobre los golpes de la cancion (cine_long.auto_plan).
RAW=<scratch>/new/raw WORK=<dir> REFINED=1 python3 ab_vertical.py <wav> <offset> <end> [plan]"""
import os, sys, subprocess
SCRN = '/tmp/claude-0/-home-user/74e478c3-632a-51d9-acc1-5b85b595e003/scratchpad'
os.environ.setdefault('RAW', f'{SCRN}/new/raw'); os.environ.setdefault('REFINED', '1')
import cine_long as L, cine_show as C, car_show as cs
from common import GRADE, FPS
from PIL import Image

# (clip, ss, se, modo, x) modo: fit = auto entero con fondo desenfocado; crop = recorte vertical (x = posicion horizontal 0..1)
SH = [('0454', 8.0, 9.5, 'fit', 0.5),    # portada: frente entero
      ('0450', 0.0, 2.2, 'fit', 0.5),   # insignia AMAROK
      ('0448', 0.0, 1.9, 'c45', 0.1),  # rueda
      ('0446', 0.0, 3.2, 'fit', 0.5),   # logo VW y retroceso
      ('0461', 0.3, 2.2, 'c45', 0.5),   # volante
      ('0452', 0.0, 2.4, 'fit', 0.5),   # TDI
      ('0462', 3.5, 8.5, 'fit', 0.5),    # puerta abierta, interior, camioneta entera
      ('0453', 6.6, 11.2, 'fit', 0.5)]   # cierre: del costado a la camioneta entera con el cartel
C.CARS['abv'] = dict(song=None, t=('VOLKSWAGEN', 'AMAROK'), cy=330, tscale=0.9, end=0, cuts=[], shots=[])

def make_piece(out, clip, ss, d, sp, mode, x, first):
    """mode: fit = cuadro completo encajado al ancho; c45 = recorte 4:5 (detalle mas cerca, sin cortar el sujeto); ambos sobre fondo suave"""
    nf = round(d * FPS); D = nf / FPS; src = f'{cs.RAW}/{clip}.mp4'; tmp = out + '.t.mp4'; trf = out + '.trf'
    mi = f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if sp < 0.9 else f",fps={FPS}"
    tr = f"trim={ss}:{ss + d * sp + 0.3},setpts=(PTS-STARTPTS)/{sp}"
    push = 0.0 if first else 0.03
    cr = f",crop=ih*0.8:ih:(iw-ih*0.8)*{x}:0" if mode == 'c45' else ''
    sc = 'scale=1296:1620' if mode == 'c45' else 'scale=1296:730'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-map', '0:v:0', '-vf', f"{tr}{cr},{sc}:flags=lanczos{mi},format=yuv420p", '-an',
                    '-t', f'{d + 0.2:.3f}', '-c:v', 'libx264', '-crf', '11', '-preset', 'fast', tmp], check=True)
    stab = ''
    if mode == 'c45':
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-vf', f'vidstabdetect=shakiness=6:accuracy=12:result={trf}', '-f', 'null', '-'], check=True)
        stab = f"vidstabtransform=input={trf}:smoothing=18:optzoom=1:interpol=bicubic,"
    vf = (f"[0:v]{stab}split[a][b];"
          f"[a]scale=108:192:force_original_aspect_ratio=increase,crop=108:192,gblur=sigma=2.2,scale=1080:1920:flags=bicubic,eq=brightness=-0.16:saturation=0.85[bg];"
          f"[b]scale=w='trunc(1080*(1+{push}*min(t/{D},1))/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:ih[fg];"
          f"[bg][fg]overlay=(W-w)/2:(H-h)/2,{GRADE},format=yuv420p[v]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-filter_complex', vf, '-map', '[v]', '-an', '-frames:v', str(nf),
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), out], check=True)
    os.remove(tmp)
    if os.path.exists(trf): os.remove(trf)

def build(P):
    size = (1080, 1920); cuts = P['cuts']; end = P['end']; types = P['types']
    b = [0.0] + cuts + [end]; fr = [round(v * FPS) for v in b]; os.makedirs('p', exist_ok=True); durs = []
    for i, (clip, ss, se, mode, x) in enumerate(SH):
        d = (fr[i + 1] - fr[i]) / FPS; sp = (se - ss) / d; durs.append(d)
        print('abv', i, clip, mode, ss, f'{b[i]:.2f}-{b[i + 1]:.2f} d={d:.2f} speed={sp:.2f}', flush=True)
        pf = f'p/{i:02d}.mp4'; pr = f'p/r{i:02d}.mp4'
        if os.path.exists(pf + '.ok'): continue
        make_piece(pr, clip, ss, d, sp, mode, x, i == 0)
        L.fx_piece(pr, pf, d, None if i == 0 else types[i - 1], types[i] if i < len(types) else None, mode != 'c45', size, nozoom=(i == 0))
        os.remove(pr); open(pf + '.ok', 'w').close()
    C.title_layer('abv', size).save('title.png')
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', 'p/00.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    im = Image.frombytes('RGB', size, raw).convert('RGBA'); im.alpha_composite(Image.open('title.png')); im.convert('RGB').save('cover.png')
    with open('list.txt', 'w') as f:
        for i in range(len(SH)): f.write(f"file 'p/{i:02d}.mp4'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'body.mp4'], check=True)
    total = sum(durs); fo = max(0.3, durs[0] - 0.45)
    vf = f"[1:v]format=rgba,fade=t=out:st={fo:.2f}:d=0.35:alpha=1[t];[0:v][t]overlay=0:0:eof_action=pass,format=yuv420p[v]"
    for music in (True, False):
        aud = (['-ss', f'{P["offset"]}', '-i', P['wav']], f";[2:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={total - 0.8:.3f}:d=0.8,"
               "aresample=48000,loudnorm=I=-14:TP=-1.5,aresample=48000[a]") if music else \
              (['-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=48000:cl=stereo'], ';[2:a]anull[a]')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'body.mp4', '-loop', '1', '-t', f'{total:.3f}', '-i', 'title.png'] + aud[0] +
                       ['-filter_complex', vf + aud[1], '-map', '[v]', '-map', '[a]', '-t', f'{total:.3f}', '-c:v', 'libx264', '-crf', '18',
                        '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'con.mp4' if music else 'sin.mp4'], check=True)

if __name__ == '__main__':
    wav, off, end = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    P = L.auto_plan(wav, [(c, s, e) for c, s, e, _, _ in SH], off, end); print(P['cuts'], P['types'])
    if len(sys.argv) > 4 and sys.argv[4] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); build(P)
