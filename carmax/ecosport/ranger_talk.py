"""Ford Ranger Black presentada por Nahuel (voz + b-roll + Inner Bloom + logo final).
python3 talk.py cut|render|cover|final out.mp4 [nomusic]|words"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
import kit
from kit import chunk, draw_caption, GOLD, WHITE
from common import *
HERE = os.path.dirname(os.path.abspath(__file__))
# unit: aud = [(clip, a, b)...] concatenadas; vid = [(clip, ss, dur_out, speed, push)] (el video no tiene por qué ser continuo con el audio)
def U(aud, vid): return dict(aud=aud, vid=vid)
# v2 (Nahuel 17/12, pedido de Gonza): sin el precio ("56 millones y medio") y sin "es 4x4 y cuenta con caja de sexta" (el 4x4 ya esta en el
# gancho); la pantalla aparece en UNA sola toma (0217: bandeja del cargador justo abajo del estereo, despues la pantalla). Dos pausas con
# musica sola y tomas que no estaban: optica LED, lateral RANGER, llanta / asientos traseros, volante, cubre caja.
# v3 (Nahuel 17/12): sin "ademas de una" (queda "...magnetico, pantalla digital"); "CarPlay inalambrico" ya no va sobre el tablero del
# acompanante (0218) sino debajo del estereo: la MISMA toma 0217 empieza antes (0.85, consola debajo del estereo) en camara lenta
# interpolada y sigue sin corte en 1.55 como en v2. Musica pareja y bajita todo el video (sin subirla en las pausas, sin ducking).
# v4 (Nahuel 17/12): que diga "ademas pantalla digital": vuelve "ademas" (6.03-6.478, fin de la "s" antes del cierre de la "d" de "de") y se
# saca solo "de una"; 0.05 s de silencio + cierre de la "p" = transicion natural. Todo lo demas igual que v3.
# La toma de la pantalla (0217 desde 1.55) dura 0.4 s mas para cubrir "ademas" (llega a 3.45 s de la toma, sin personas).
# ('SIL', 0, s) = pausa (silencio digital). Cortes de audio medidos por energia: 0228 sale en 3.71 (antes de "es") y vuelve en 6.712 (cierre
# de la "p" de "pantalla", el ataque es 6.735); 0231 entra en 1.98 (ataque de "Trae").
UNITS = [
  U([('0223', 0.07, 5.30)], [('0223', 0.07, 2.74, 1.0, 0.02), ('0208', 0.40, 2.49, 0.80, 0.05)]),                         # Ranger Black 2026, 4x4, con tan solo 10.000 km y puede ser tuya
  U([('SIL', 0, 2.87)], [('0209', 2.50, 1.20, 1.0, 0.03), ('0210', 0.10, 0.85, 1.0, 0.03), ('0207', 0.00, 0.80, 1.0, 0.03)]),   # musica: optica LED, lateral RANGER, llanta
  U([('0228', 0.27, 3.71), ('0228', 6.03, 6.478), ('SIL', 0, 0.05), ('0228', 6.712, 7.62)],
    [('0217', 0.85, 1.70, 0.4118, 0.0, 'interp'), ('0217', 1.55, 3.16, 0.60, 0.02)]),                                     # CarPlay inalambrico (debajo del estereo) / cargador magnetico, ademas pantalla digital: una sola toma
  U([('SIL', 0, 4.00)], [('0220', 2.30, 1.50, 0.90, 0.03), ('0215', 1.50, 1.30, 1.0, 0.03), ('0212', 0.30, 1.20, 1.0, 0.03)]),  # musica: asientos traseros, volante, cubre caja
  U([('0231', 1.98, 3.84)], [('0231', 1.98, 1.87, 1.0, 0.02)]),                                                           # Trae tu usado que te lo cotizamos
]
FIX = {'10': '10.000'}; SKIP = {'000'}
TSTART = {('0228', 'además'): 6.05}   # el STT lo marca en 6.18, el ataque real (energia) es 6.05
def udur(u): return sum(round(p[2] * FPS) for p in u['vid']) / FPS
def starts():
    t, out = 0, []
    for u in UNITS: out.append(t); t += udur(u)
    return out, t
def piece_interp(out, clip, ss, d, speed, push):
    """como piece() pero la camara lenta se hace con cuadros interpolados (minterpolate) en vez de repetir cuadros."""
    nf = round(d * FPS); D = nf / FPS
    rot = 'transpose=2,' if clip in ROT else ''
    vf = (f"trim={ss}:{ss + d * speed + 0.3},setpts=(PTS-STARTPTS)/{speed},{rot}"
          f"scale=1242:2208:force_original_aspect_ratio=increase:flags=lanczos,crop=1242:2208,"
          f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
          f"scale=w='trunc(1242*(1+{push}*min(t/{D},1))/2)*2':h=-2:eval=frame:flags=bicubic,crop={W}:{H},{GRADE},format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/{clip}.mp4', '-map', '0:v:0', '-vf', vf, '-an',
                    '-frames:v', str(nf), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), out], check=True)
def make_cut():
    os.makedirs('pieces', exist_ok=True); vl, al = [], []
    for ui, u in enumerate(UNITS):
        for pi, p in enumerate(u['vid']):
            o = f'pieces/v{ui:02d}_{pi}.mp4'; vl.append(o)
            (piece_interp if p[5:] == ('interp',) else piece)(o, *p[:5])
        dur = udur(u); parts = []
        for si, (c, a, b) in enumerate(u['aud']):
            o = f'pieces/a{ui:02d}_{si}.wav'; parts.append(o); n = b - a
            if c == 'SIL':   # pausa: silencio digital
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', f'{n:.3f}',
                                '-c:a', 'pcm_s24le', o], check=True); continue
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/{c}.mp4', '-map', '0:a:0', '-af',
                            f'atrim={a}:{b},asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st={n - 0.04:.3f}:d=0.04',
                            '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', o], check=True)
        open(f'pieces/a{ui:02d}.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
        o = f'pieces/a{ui:02d}.wav'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'pieces/a{ui:02d}.txt', '-af', f'apad,atrim=0:{dur}',
                        '-ar', '48000', '-c:a', 'pcm_s24le', f'pieces/ac{ui:02d}.wav'], check=True)
        al.append(f'pieces/ac{ui:02d}.wav')
    open('pieces/v.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in vl))
    open('pieces/a.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in al))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'pieces/v.txt', '-f', 'concat', '-safe', '0',
                    '-i', 'pieces/a.txt', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'pcm_s16le', 'cut.mov'], check=True)
def caption_words():
    st, _ = starts(); words = []
    for u, t0 in zip(UNITS, st):
        off = 0
        for c, a, b in u['aud']:
            if c == 'SIL': off += b - a; continue
            for w in json.load(open(f'{TX}/{c}.json'))['words']:
                if w['type'] != 'word' or w['text'] in SKIP or w['text'] in {'000'}: continue
                if w['start'] < a - 0.03 or w['end'] > b + 0.05: continue
                ws = TSTART.get((c, w['text']), w['start'])
                words.append([t0 + off + ws - a, t0 + off + min(w['end'], b) - a, FIX.get(w['text'], w['text'])])
            off += b - a
    return words
def render():
    words = caption_words(); groups = []; _, total = starts(); n = round(total * FPS)
    for g in chunk(words):   # un grupo que no entra en una linea (ADEMAS PANTALLA DIGITAL) se parte: primera palabra sola
        txt = [w[2].strip('.,?!¿¡').upper() for w in g]
        if len(g) > 1 and sum(kit.F_CAP.getlength(t) for t in txt) + 22 * (len(g) - 1) > 900: groups += [g[:1], g[1:]]
        else: groups.append(g)
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mov', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); draw_caption(img, groups, i / FPS)
        enc.stdin.write(img.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
F1 = ImageFont.truetype(f'{HERE}/../../golden-motors/fonts/BarlowCondensed-ExtraBold.ttf', 120)
F2 = ImageFont.truetype(f'{HERE}/../../golden-motors/fonts/BarlowCondensed-ExtraBold.ttf', 190)
F3 = ImageFont.truetype(f'{HERE}/../../golden-motors/fonts/BarlowCondensed-ExtraBold.ttf', 270)
COVER = (os.environ.get('CC', '0222'), float(os.environ.get('CT', 0.8)))
def cover_mp4():
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'], check=True)
def cover():
    if os.environ.get('CPNG'):   # v2 (17/12): la misma portada aprobada (portada-presentando.png entregada), sin redibujarla
        Image.open(os.environ['CPNG']).convert('RGB').save('cover.png'); cover_mp4(); return
    # v2 (Nahuel 26-11): cuadro exacto de su captura = cut.mov frame 449 (portada v3: captura de Nahuel con 'cotizamos') (hallado por correlación de imagen)
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mov', '-map', '0:v:0', '-vf', 'select=eq(n\\,449)', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); img.convert('RGB').save('cover_clean.png'); d = ImageDraw.Draw(img)
    y0 = int(os.environ.get('CY', 170))
    for txt, f, col, y in [('RANGER BLACK', F1, WHITE, y0), ('4X4', F3, GOLD, y0 + 125)]:
        tw = d.textlength(txt, font=f); d.text((W / 2 - tw / 2, y), txt, font=f, fill=col + (255,), stroke_width=9, stroke_fill=(0, 0, 0, 255))
    img.convert('RGB').save('cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'], check=True)
def final(out, music=True):
    st, total = starts(); body = 0.5 + total; drop_at = 0.5 + st[1]; s0 = DROP - drop_at
    # pausas con musica sola: la musica sube SILDB con rampas de 0.3 s
    g = 10 ** (float(os.environ.get('SILDB', 8.5)) / 20) - 1   # 8.5 dB: pausas a unos -17 LUFS, 3 dB debajo de la voz
    # voz: ganancia fija medida + limitador (loudnorm dinamico subia +2 dB la frase que viene despues de una pausa en silencio)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', 'cut.mov', '-map', '0:a', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    vg = -14 - float(m.split('Summary:')[1].split('I:')[1].split('LUFS')[0])
    sp = [(0.5 + t0, 0.5 + t0 + udur(u)) for u, t0 in zip(UNITS, st) if all(c == 'SIL' for c, _, _ in u['aud'])]
    env = '+'.join(f'clip((t-{a:.3f})/0.3,0,1)*clip(({b:.3f}-t)/0.3,0,1)' for a, b in sp) or '0'
    lin = os.environ.get('LINEAR', '1') == '1'
    if lin:   # v3 (Nahuel): musica pareja y bajita todo el video, de fondo: sin ducking ni subida en las pausas, tramo estable despues del drop
        s0 = float(os.environ.get('MUS0', 66.0))
        m = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', f'{s0}', '-t', f'{body:.2f}', '-i', SONG, '-af', 'ebur128', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        mg = float(os.environ.get('MUSL', -30)) - float(m.split('Summary:')[1].split('I:')[1].split('LUFS')[0])
        mus = (f'[3:a]aresample=48000,aformat=channel_layouts=stereo,volume={mg:.2f}dB,afade=t=in:d=0.3,afade=t=out:st={body - 0.7:.2f}:d=0.7[m];'
               '[vx][m]amix=inputs=2:normalize=0:duration=first[mix];') if music else '[vx]anull[mix];'   # duration=first: la musica dura body+1 s
    else:
        mus = (f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=-15dB,volume='1+{g:.4f}*({env})':eval=frame,"
               f'afade=t=in:d=0.3,afade=t=out:st={body - 0.7:.2f}:d=0.7[m];'
               '[vx]asplit=2[v0][vv];[m][v0]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];[md][vv]amix=inputs=2:normalize=0[mix];') if music else '[vx]anull[mix];'
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[4:v]setsar=1,fps=30,format=yuv420p[o];[c][b]concat=n=2:v=1:a=0[cb];[cb][o]concat=n=2:v=1:a=0[v];'
          '[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[2:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          f'[ca][ba]concat=n=2:v=0:a=1,volume={vg:.2f}dB,alimiter=limit=0.84:level=disabled,aresample=48000[vx];' + mus +
          '[4:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5,aresample=48000[oa];[mix][oa]concat=n=2:v=0:a=1[a]')
    inp = ['-i', 'cover.mp4', '-i', 'body.mp4', '-i', 'cut.mov', '-ss', f'{s0:.3f}', '-t', f'{body + 1:.2f}', '-i', SONG, '-i', OUTRO]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', os.environ.get('CRF', '17'), '-preset', 'slow'] + (['-maxrate', os.environ['MAXRATE'], '-bufsize', os.environ.get('BUFSIZE', '14M')] if os.environ.get('MAXRATE') else []) + [
                    '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
if __name__ == '__main__':
    os.chdir(os.environ.get('WORK', f'{SCR}/es/ranger_talk')); os.makedirs('.', exist_ok=True); s = sys.argv[1]
    if s == 'cut': make_cut()
    elif s == 'render': render()
    elif s == 'cover': cover()
    elif s == 'final': final(sys.argv[2], len(sys.argv) < 4)
    elif s == 'words': print(' | '.join(f'{w[2]}@{w[0]:.2f}' for w in caption_words()), starts())
