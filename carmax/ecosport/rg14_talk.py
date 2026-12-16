"""Ford Ranger 2.2 4x2 2014 negra (14/12), presentada por el vendedor de remera verde; antes: Toyota Hilux 2008 4x4 (13/12) presentada por Nahuel, un solo clip hablado (h3) + b-roll h1 h2 h4. (voz + b-roll + musica + logo final).
python3 talk.py cut|render|cover|final out.mp4 [nomusic]|words"""
import numpy as np
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
import kit
import kinetic
from kit import chunk, draw_caption, GOLD, WHITE
KIN = os.environ.get('KIN') == '1'
if KIN: draw_caption = kinetic.draw_caption
from common import *
SONG = os.environ.get('SONGF', SONG); DROP = float(os.environ.get('DROPT', DROP))
HERE = os.path.dirname(os.path.abspath(__file__))
# unit: aud = [(clip, a, b)...] concatenadas; vid = [(clip, ss, dur_out, speed, push)] (el video no tiene por qué ser continuo con el audio)
def U(aud, vid): return dict(aud=aud, vid=vid)
UNITS = [
  U([('f15', 0.30, 3.52)], [('f15F', 0.30, 3.22, 1.0, 0.02)]),                                   # gancho "Si sos fan de la linea Ford..."
  U([('f14', 0.28, 2.72)], [('f14F', 0.28, 2.44, 1.0, 0.02)]),   # "Me acaba de ingresar esta increible camioneta"
  U([('f14', 2.82, 5.66)], [('f14F', 2.82, 2.84, 1.0, 0.02)]),   # "Es una Ford Ranger 2014"
  U([('f14', 5.68, 8.52)], [('f10F', 0.2, 2.84, 1.0, 0.03)]),                                   # "Tiene 179.000 km 4x2"
  U([('f15', 3.66, 4.84)], [('f11F', 0.3, 1.18, 1.0, 0.03)]),                                   # "Mira lo que es este interior"
  # pausa de 1.5 s + "bastante bien cuidado" sobre una sola toma panoramica del tablero (Nahuel 16/12: sin "esta increible", sin la palanca,
  # y despues sin "La verdad que" ni en audio ni en subtitulo; la toma arranca 0.53 s mas tarde y la voz cae sobre los mismos cuadros que en v4);
  # f12r = f12 sin la cabeza que se reflejaba en el espejo (rg14_mirror_fix.py)
  U([('SIL', 0, 1.48), ('f15', 14.66, 15.98)], [('f12rF', 0.83, 2.80, 1.0, 0.03)]),
  U([('f15', 17.88, 19.56)], [('f13F', 0.1, 1.68, 0.9, 0.03)]),                                  # "y los asientos son super comodos"
  U([('f18', 2.10, 3.34), ('f18', 3.90, 7.34)], [('f18F', 2.10, 1.24, 1.0, 0.02), ('f18F', 3.90, 3.44, 1.0, 0.02)]),    # cierre (toma f18, elegida por Nahuel)
]
FIX = {'179': '179.000', 'kilómetros,': 'KM,', '4x2.': '4X2.', 'Déjame': 'Dejame', 'supercómodos.': 'súper cómodos.'}; SKIP = set()
# partes de audio que se escuchan pero no llevan subtitulo: {(clip, inicio)} (vacio: "La verdad que" se saco entero, audio incluido)
NOSUB = set()
def udur(u): return sum(round(p[2] * FPS) for p in u['vid']) / FPS
def starts():
    t, out = 0, []
    for u in UNITS: out.append(t); t += udur(u)
    return out, t
# limpieza del paso del colectivo en los primeros segundos (solo k12, CLEAN=1): corte grave y denoise con ventana suave
K12CLEAN_UNUSED = "highpass=f=125:enable='between(t,0.9,2.3)',afftdn=nr=16:nf=-42:enable='between(t,0.9,2.3)',"
def make_cut():
    os.makedirs('pieces', exist_ok=True); vl, al = [], []
    for ui, u in enumerate(UNITS):
        for pi, (c, ss, d, sp, pu) in enumerate(u['vid']):
            o = f'pieces/v{ui:02d}_{pi}.mp4'; vl.append(o); (piece_full(o, c[:-1], ss, d, sp, pu) if c.endswith('F') else piece(o, c, ss, d, sp, pu))
        dur = udur(u); parts = []
        for si, (c, a, b) in enumerate(u['aud']):
            o = f'pieces/a{ui:02d}_{si}.wav'; parts.append(o); n = b - a
            if c == 'SIL':   # pausa: silencio digital (la musica sube sola por el sidechain)
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-t', f'{n}', '-i', 'anullsrc=r=48000:cl=stereo',
                                '-c:a', 'pcm_s24le', o], check=True); continue
            dn = f'{RAW}/{c}_dn.wav'; asrc = dn if (os.environ.get('DN') == '1' and os.path.exists(dn)) else f'{RAW}/{c}.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', asrc, '-map', '0:a:0', '-af',
                            f'atrim={a}:{b},asetpts=PTS-STARTPTS,highpass=f=80,' + ('afftdn=nr=10:nf=-40,loudnorm=I=-17:TP=-2:LRA=7,' if c == 'km3' else '') + (K12CLEAN_UNUSED if (c == 'k12' and os.environ.get('CLEAN') == '1') else '') + f'afade=t=in:d=0.02,afade=t=out:st={n - 0.04:.3f}:d=0.04',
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

def piece_full(out, clip, ss, d, speed=1.0, push=0.03):
    """toma del auto entero: sin recorte (la fuente ya es 9:16), solo empuje suave y el mismo grade"""
    nf = round(d * FPS); D = nf / FPS
    vf = (f"trim={ss}:{ss + d * speed + 0.3},setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale=1080:1920:flags=lanczos,"
          f"scale=w='trunc(1080*(1+{push}*min(t/{D},1))/2)*2':h=-2:eval=frame:flags=bicubic,crop={W}:{H},{GRADE},format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/{clip}.mp4', '-map', '0:v:0', '-vf', vf, '-an', '-frames:v', str(nf),
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), out], check=True)
def caption_words():
    st, _ = starts(); words = []
    for u, t0 in zip(UNITS, st):
        off = 0
        for c, a, b in u['aud']:
            if c == 'SIL' or (c, a) in NOSUB: off += b - a; continue
            for w in json.load(open(f'{TX}/{c}.json'))['words']:
                if w['type'] != 'word' or w['text'] in SKIP or w['text'] in {'000'}: continue
                if w['start'] < a - 0.03 or w['end'] > b + 0.05: continue
                words.append([t0 + off + w['start'] - a, t0 + off + min(w['end'], b) - a, FIX.get(w['text'], w['text'])])
            off += b - a
    for w in words: w[2] = w[2].replace('!', '')
    for i in range(1, len(words)):
        if words[i - 1][2][-1] in '.?!': words[i][2] = words[i][2][0].upper() + words[i][2][1:]
    for i in range(len(words) - 1):
        if words[i][2].lower() == 'uno' and words[i + 1][2].lower().startswith('cero'):
            words[i:i + 2] = [[words[i][0], words[i + 1][1], '1.0']]; break
    for i in range(len(words) - 3):   # "ciento quince mil kilometros" -> "115.000 KM"
        if words[i][2].lower() == 'ciento' and words[i + 3][2].lower().startswith('kil'):
            words[i:i + 4] = [[words[i][0], words[i + 2][1], '115.000'], [words[i + 3][0], words[i + 3][1], 'KM']]; break
    for i, w in enumerate(words):   # sin "pesos": el numero se queda en pantalla hasta la palabra siguiente
        if w[2] == '28.900.000' and i + 2 < len(words) and words[i + 1][2].startswith('pesos'):
            w[1] = words[i + 2][0] - 0.02; del words[i + 1]; break
    return words
def phrase_chunk(words):
    """grupos por frase: nunca cruza un punto o coma; frases de hasta 4 palabras en un solo renglon, las largas en partes parejas de 2-3"""
    import math
    phr, cur = [], []
    for w in words:
        cur.append(w)
        if w[2][-1] in '.,?!': phr.append(cur); cur = []
    if cur: phr.append(cur)
    out = []
    for p in phr:
        if len(p) == 1 and out and len(out[-1]) < 4 and out[-1][-1][2][-1] not in '.?!': out[-1] += p; continue
        if len(p) <= 4: out.append(p); continue
        k = math.ceil(len(p) / 3); sz = [len(p) // k + (1 if i < len(p) % k else 0) for i in range(k)]; i = 0
        for s in sz: out.append(p[i:i + s]); i += s
    return out
def render():
    words = caption_words(); groups = phrase_chunk(words)
    for g in groups:
        for w in g: w[2] = w[2].rstrip(',.')
    _, total = starts(); n = round(total * FPS)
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
COVER = (os.environ.get('CC', '0238'), float(os.environ.get('CT', 0.3)))
def hook_title(img, lines, y0):
    # portada con la frase gancho arriba (Nahuel 11/12): Barlow ExtraBold, linea 1 blanca, linea 2 naranja, sombra suave + borde fino, sin banda oscura
    from PIL import ImageFilter
    size = int(os.environ.get('CHS', 130))
    while True:
        f = ImageFont.truetype(f'{HERE}/../../golden-motors/fonts/BarlowCondensed-ExtraBold.ttf', size)
        if max(f.getlength(l) for l in lines) <= 960: break
        size -= 4
    lh = round(size * 1.02); sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i, l in enumerate(lines):
        x = (W - f.getlength(l)) / 2; ds.text((x + 4, y0 + i * lh + 6), l, font=f, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        x = (W - f.getlength(l)) / 2
        d.text((x, y0 + i * lh), l, font=f, fill=(255, 255, 255) if i == 0 else (238, 120, 14), stroke_width=3, stroke_fill=(20, 20, 20))
def cover():
    # portada v2 (captura de Nahuel, cuadro hallado por correlacion de la cara): CSRC=f14:2.067 CHOOK='SI SOS FAN DE FORD|MIRÁ ESTA RANGER' CY=820
    if os.environ.get('CSRC'):   # portada desde una toma original: CSRC=clip:segundo
        cl, ct = os.environ['CSRC'].split(':')
        raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', ct, '-i', f'{RAW}/{cl}.mp4', '-vf', f'scale=1080:1920:flags=lanczos,{GRADE}', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    else: raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', 'cut.mov', '-map', '0:v:0', '-vf', 'select=eq(n\\,' + os.environ.get('CF', '485') + ')', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); img.convert('RGB').save('cover_clean.png'); d = ImageDraw.Draw(img)
    if os.environ.get('CHOOK'): hook_title(img, os.environ['CHOOK'].split('|'), int(os.environ.get('CY', 340)))
    else:
        import car_show; car_show.refined_title(img, 'FORD', 'RANGER', int(os.environ.get('CY', 330)))
    img.convert('RGB').save('cover.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'cover.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'], check=True)
def final(out, music=True):
    st, total = starts(); body = 0.5 + total; drop_at = 0.5 + st[1]; s0 = 0.0 if os.environ.get('MUS0') == '1' else DROP - drop_at
    mus = (f'[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=-7dB,volume=if(lt(t\\,23)\\,1.5\\,1):eval=frame,afade=t=in:d=0.3,afade=t=out:st={body - 0.7:.2f}:d=0.7[m];'
           '[vx]asplit=2[v0][vv];[m][v0]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=350[md];[md][vv]amix=inputs=2:normalize=0[mix];') if music else '[vx]anull[mix];'
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[4:v]setsar=1,fps=30,format=yuv420p[o];[c][b]concat=n=2:v=1:a=0[cb];[cb][o]concat=n=2:v=1:a=0[v];'
          '[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[2:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          '[ca][ba]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[vx];' + mus +
          '[4:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5,aresample=48000[oa];[mix][oa]concat=n=2:v=0:a=1[a]')
    inp = ['-i', 'cover.mp4', '-i', 'body.mp4', '-i', 'cut.mov', '-ss', f'{s0:.3f}', '-t', f'{body + 1:.2f}', '-i', SONG, '-i', OUTRO]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inp + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
if __name__ == '__main__':
    os.chdir(os.environ.get('WORK', f'{SCR}/up/work')); os.makedirs('.', exist_ok=True); s = sys.argv[1]
    if s == 'cut': make_cut()
    elif s == 'render': render()
    elif s == 'cover': cover()
    elif s == 'final': final(sys.argv[2], len(sys.argv) < 4)
    elif s == 'words': print(' | '.join(f'{w[2]}@{w[0]:.2f}' for w in caption_words()), starts())
