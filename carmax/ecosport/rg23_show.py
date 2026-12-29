"""Ford Ranger 2023 (gris, AG 029 LF): showcase cinematico con tres opciones de musica (28/12/2026).
Mismo look que el showcase de la Nivus (nivus_music.py): grade cine, flash en el primer corte, cortes en los golpes de cada cancion.
Portada (12 cuadros): el final de r08 (frente 3/4 entero bajo el cartel de CarMax, solo la camioneta) con FORD / RANGER abajo, sobre
la vereda; el cuerpo arranca con esa misma toma y termina en el cuadro de la portada (feedback-cover-first-shot).
Orden: frente, rueda, insignia 2.2, estribo, volante, asientos traseros y la cola al final. No van: la pantalla (r02: el tablero
queda casi negro y la pantalla refleja la silueta del que filma, 3.4-4.4 s) ni el costado (r12 5-7.4: la ventanilla delantera
refleja la cara del que filma 5.3-6.0 s y del otro lado de la calle hay gente chiquita, una detras del auto naranja desde 7.1 s).
Clips: Drive 1z8SJvtNYIjgQe9Q7-Xlkt-Rgww51uh4K (ids en rg23_ids.txt), 2160x3840 a 24 fps: el video sale a 24 fps; las tomas que
necesitan camara lenta (insignia, cola) van con cuadros interpolados (minterpolate).
Personas (detector cada 0.1 s + a ojo, 28/12): r12 tiene una moto con dos personas en el borde izquierdo (1.5-2.0 s), gente lejos en
la vereda (3.2-4.3, 7.5-8.8 s) -> solo 0-1.35 y 5.0-7.4; r11 refleja al que filma en el portón hasta 2.1 s (no se usa); r13: desde 0.625 s la puerta
refleja a una persona (cabeza y remera a rayas) -> solo 0-0.58, y antes el cromado refleja la mano y una pierna
de quien filma -> se usa r13c (retocado con rg23_r13_clean.py); r09 refleja la mano y el celular en el cromado (no se usa); r05 tiene gente afuera
(no se usa). r08 0-0.9 marca el reflejo del espejo en el guardabarros (no es una persona); desde 2.5 s, adentro del local,
hay una persona parada detras de una caja blanca -> se usa r08c (retocado con rg23_r08_clean.py), tambien para la portada.
r03 (volante): desde 3.3 s entra abajo a la derecha el jean de quien filma -> la toma termina en 3.25 s.
  RAW=<r01..r17.mp4> MUS=<thunder.mp3 seven.mp3 devil.mp3> WORK=<dir> python3 rg23_show.py <thunder|seven|devil> all|cover|cut|final|info [salida.mp4]
"""
import os, sys, subprocess
W, H, FPS = 1080, 1920, 24
RAW = os.environ.get('RAW', 'raw'); MUS = os.environ.get('MUS', 'mus'); WORK = os.environ.get('WORK', 'work')
GRADE = ('eq=contrast=1.12:saturation=0.93:gamma=0.98,colorbalance=rs=-0.02:bs=0.03:rh=0.03:bh=-0.02,'
         'vignette=PI/6,noise=alls=5:allf=t')
LEAD = 12                       # cuadros de portada (0.5 s)
END = float(os.environ.get('END', 4.75))   # segundo de r08 donde termina la primera toma (la portada es el cuadro anterior)
CY = int(os.environ.get('CY', 1330))       # titulo abajo, sobre la vereda
# nombre: (clip, inicio, zoom base, fin limpio, empuje, ancla)
SHOT = {
    'portada':  ('r08c', None, 1.00, END, 0.00, (0.5, 0.5)),   # se aleja del frente hasta la camioneta entera bajo el cartel (r08c: sin la persona del local)
    'llanta':   ('r10', 1.00, 1.00, 4.80, 0.03, (0.5, 0.5)),    # rueda delantera -> guardabarros y cartel (antes del reflejo del sol)
    'insignia': ('r13c', 0.00, 1.00, 0.58, 0.03, (0.5, 0.5)),   # 2.2 / 6 AUTO: r13 retocado (rg23_r13_clean.py), hasta 0.58 s
    'costado':  ('r12', 5.00, 1.00, 7.40, 0.02, (0.5, 0.5)),    # costado con el estribo, caminando hacia el frente
    'estribo':  ('r07', 0.00, 1.00, 2.25, 0.03, (0.5, 0.5)),    # estribo y umbral RANGER
    'volante':  ('r03', None, 1.00, 3.25, 0.02, (0.5, 0.5)),    # logo Ford -> volante entero (desde 3.3 s entra el jean de quien filma abajo a la derecha)
    'pantalla': ('r02', 2.20, 1.00, 4.45, 0.03, (0.5, 0.5)),    # tablero y pantalla
    'asientos': ('r06', 0.25, 1.00, 4.50, 0.03, (0.5, 0.5)),    # asientos traseros
    'cola':     ('r12', 0.00, 1.00, 1.35, 0.02, (0.5, 0.5)),    # 3/4 trasero con la optica: cierra el video
}
# sombras levantadas antes del grade, por toma (la pantalla r02 las necesitaba; quedo afuera, ver arriba)
LIFT = {'pantalla': "curves=all='0/0 0.12/0.2 0.35/0.48 0.7/0.8 1/1',"}
ORDER = ['portada', 'llanta', 'insignia', 'estribo', 'volante', 'asientos', 'cola']
# cancion: preview de Deezer (30 s), periodo de tiempo P y fase, primer corte c0 (golpe fuerte), tiempos por toma
SONGS = {
    # AC/DC "Thunderstruck" (92720102): 133.4 BPM, acentos en 6.56 / 8.36 / 9.26; el primer corte cae en el acento de 6.56
    'thunder': dict(f='thunder.mp3', P=0.44991, c0=6.56, beats=[8, 6, 2, 5, 7, 7, 4], fade=0.8),
    # The White Stripes "Seven Nation Army" (1153182282): 125.0 BPM; golpe grande a los 14.80 s = inicio del volante
    'seven': dict(f='seven.mp3', P=0.47983, c0=5.20, beats=[8, 6, 2, 4, 6, 6, 4], fade=0.8),
    # Hippie Sabotage "Devil Eyes" (3693115182): 150 BPM (medio tiempo 75); el bajo entra a los 9.72 s, sobre la primera toma
    'devil': dict(f='devil.mp3', P=0.39989, c0=9.72, beats=[8, 7, 2, 5, 7, 7, 4], fade=0.6),
}
def cut_frames(song):
    s = SONGS[song]; T0 = s['c0'] - LEAD / FPS; c, k = [], 0
    c.append(s['c0'])
    for n in s['beats']: k += n; c.append(s['c0'] + k * s['P'])
    fr = [round((x - T0) * FPS) for x in c]
    return T0, list(zip(fr[:-1], fr[1:]))
def plan(song):
    T0, fr = cut_frames(song); out = []
    for i, (name, (a, b)) in enumerate(zip(ORDER, fr)):
        clip, ss, base, end, push, anchor = SHOT[name]; nf = b - a; d = nf / FPS
        if ss is None: sp = 1.0; ss = end - d   # sin inicio fijo: la toma termina en su fin limpio
        else: sp = min(1.0, (end - ss) / d)
        assert ss >= 0 and sp >= 0.55, (name, ss, sp)
        out.append(dict(i=i, name=name, clip=clip, ss=round(ss, 4), nf=nf, d=d, speed=round(sp, 4), base=base, push=push,
                        anchor=anchor, interp=sp < 0.999, flash=(i == 0), lift=LIFT.get(name, '')))
    return out
def chain(p):
    ax, ay = p['anchor']; bw = round(W * p['base'] / 2) * 2; bh = round(H * p['base'] / 2) * 2
    return (f"scale={bw}:{bh}:force_original_aspect_ratio=increase:flags=lanczos,crop={bw}:{bh},"
            f"scale=w='trunc({bw}*(1+{p['push']}*min(t/{p['d']:.4f}\\,1))/2)*2':h=-2:eval=frame:flags=bicubic,"
            f"crop={W}:{H}:x='(iw-{W})*{ax}':y='(ih-{H})*{ay}',{p.get('lift', '')}{GRADE}")
def piece(o, p):
    pre = f"setpts=(PTS-STARTPTS)/{p['speed']},"
    if p['interp']: pre += 'scale=1296:2304:flags=lanczos,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,'
    vf = (pre + f'fps={FPS},' + chain(p) + ',' + ("eq=brightness='0.30*max(0,1-t/0.16)':eval=frame," if p['flash'] else '') + 'format=yuv420p')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f"{max(0, p['ss'] - 0.002):.4f}", '-i', f"{RAW}/{p['clip']}.mp4", '-map', '0:v:0',
                    '-vf', vf, '-an', '-frames:v', str(p['nf']), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), o], check=True)
def cover():
    """Portada: el ultimo cuadro de la primera toma (r08 en END - 1/24, mismo color) con FORD / RANGER (refined_title)."""
    from PIL import Image
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import car_show
    p = dict(anchor=(0.5, 0.5), base=1.0, push=0.0, d=1.0); t = END - 1 / FPS
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{t - 0.002:.4f}', '-i', f'{RAW}/r08c.mp4', '-map', '0:v:0',
                                   '-vf', chain(p), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); img.convert('RGB').save(f'{WORK}/cover_clean.png')
    car_show.refined_title(img, 'FORD', 'RANGER', CY); img.convert('RGB').save(f'{WORK}/cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{WORK}/cover.png', '-frames:v', str(LEAD), '-r', str(FPS),
                    '-c:v', 'libx264', '-crf', '10', '-preset', 'slow', '-pix_fmt', 'yuv420p', f'{WORK}/cover.mp4'], check=True)
def cut(song):
    d = f'{WORK}/{song}'; os.makedirs(d, exist_ok=True); lst = []
    only = os.environ.get('ONLY')
    for p in plan(song):
        o = f"{d}/c{p['i']:02d}.mp4"; lst.append(o)
        if only is None or str(p['i']) in only.split(',') or not os.path.exists(o): piece(o, p)
    open(f'{d}/c.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in lst))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/c.txt', '-c', 'copy', f'{d}/body.mp4'], check=True)
def loud(path, t0, t):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', f'{t0:.3f}', '-t', f'{t:.3f}', '-i', path, '-af', 'ebur128=peak=true',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rfind('Summary'):].split('I:')[1].split('LUFS')[0])
def final(song, out):
    s = SONGS[song]; d = f'{WORK}/{song}'; T0, fr = cut_frames(song); nf = fr[-1][1]; T = nf / FPS
    g = -14.0 - loud(f"{MUS}/{s['f']}", T0, T)
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[c][b]concat=n=2:v=1:a=0[v];'
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,"
          f"alimiter=limit=0.89:level=disabled:attack=3:release=60,afade=t=in:d=0.04,afade=t=out:st={T - s['fade']:.3f}:d={s['fade']}[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/cover.mp4', '-i', f'{d}/body.mp4',
                    '-ss', f'{T0:.3f}', '-t', f'{T + 0.2:.3f}', '-i', f"{MUS}/{s['f']}",
                    '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', f'{T:.4f}',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
if __name__ == '__main__':
    song, step = sys.argv[1], sys.argv[2]; os.makedirs(WORK, exist_ok=True)
    if step == 'info':
        T0, fr = cut_frames(song); print('T0', round(T0, 3), 'total', fr[-1][1], 'frames =', round(fr[-1][1] / FPS, 2), 's')
        for p in plan(song): print(p['i'], p['name'], p['clip'], 'ss', p['ss'], 'nf', p['nf'], 'd', round(p['d'], 2), 'speed', p['speed'], 'interp' if p['interp'] else '')
    if step == 'cover' or (step == 'all' and not os.path.exists(f'{WORK}/cover.mp4')): cover()
    if step in ('cut', 'all'): cut(song)
    if step in ('final', 'all'): final(song, sys.argv[3])
