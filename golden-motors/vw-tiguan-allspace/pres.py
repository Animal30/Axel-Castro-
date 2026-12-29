"""VW Tiguan (Allspace, 7 asientos) 2018 - Renzo presentations (Golden Motors, 2026-12-29). Two versions with different hooks:
  p1: hook take 160558 ("¿Te querés ir de vacaciones y la señora te dice que está cansada de viajar incómoda...? Mirá lo que tengo")
      + 160920 whole (2018, 1.4 turbo nafta, DSG de 6, climatizador, crucero, computadora a bordo, chiches) + 161040 whole.
  p2: hook take 160704 ("Escuchá, tu señora te manda videos de dónde se pueden ir de vacaciones... quedate acá que tenemos una Tiguan
      1.4 turbo DSG de 6 año 2018 muy linda y obviamente 7 asientos", "te dejamos con algunas tomas" left out)
      + 160920 from "tiene climatizador" (its first half repeats the specs) + 161040 whole.
161040 = 121 mil km, único dueño, service de aceite y filtros, tanque lleno, 29 millones, recibimos menor, financiar, "no dudes en consultarnos".
Silences between phrases cut, B-roll on every spec Renzo names (TSI badge, gear lever, climate panel, wheel, cluster, seats, 3 rows).
Music: OneRepublic "Good Life" (Deezer preview 672219392, 95.7 BPM), one 8-bar loop, constant level 17.5 LU under the voice.
VAR=p1|p2 python3 pres.py cut|render|cover|mix|final out.mp4      (work folder gen_<VAR>/, footage: see tkit.py)"""
import os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'audi-q3-comparacion')]
from tkit import (W, H, FPS, AUD, OUTRO, GOLD, WHITE, BF, nfr, piece, photo_piece, is_photo, still, seg_words, schunk, draw_caption,
                  glass_card, icon_pin, lufs, ease, COH)
from q3kit import gold_text, white_line

VAR = os.environ.get('VAR', 'p1')
T = lambda d: (None, None, d, 1.0, False, 1.0, 0.42)                                   # Renzo, in sync with his own audio
B = lambda c, s, d, sp=1.0, rev=False, z=1.0, zy=0.42: (c, s, d, sp, rev, z, zy)       # b-roll (z/zy: crop into the 4K frame)

MID = [                                                                                # 160920 from "tiene climatizador"
    ('160920', 7.14, 8.40, [B('155532', 0.00, 1.26, z=1.30, zy=0.80)]),                # tiene climatizador (climate panel)
    ('160920', 8.40, 9.30, [B('155524', 0.00, 0.90)]),                                 # crucero (steering wheel with the cruise buttons)
    ('160920', 9.30, 11.10, [B('155654', 1.70, 1.80, z=1.50, zy=0.35)]),               # computadora a bordo (cluster with the centre display)
    ('160920', 11.44, 13.55, [T(2.11)]),                                               # tiene todos los chiches para que puedas (Renzo walks out, the front stays)
]
TAIL = [                                                                               # 161040 whole
    ('161040', 0.74, 5.62, [T(2.76), B('155334', 2.60, 2.12)]),                        # Esta Tiguan tiene 121 mil km | es único dueño, está muy bien mantenida (rear wheel -> side; 155426 has a man behind the glass)
    ('161040', 6.40, 9.68, [T(3.28)]),                                                 # Nosotros la vamos a entregar con service de aceite y filtros recién realizados
    ('161040', 9.76, 12.82, [T(3.06)]),                                                # y vamos a ver cómo se da el negocio y puede ser con tanque lleno también
    ('161040', 13.22, 17.70, [T(4.48)]),                                               # El precio de este vehículo es 29 millones de pesos, recibimos menor, podemos financiar una parte
    ('161040', 17.84, 18.55, [T(0.71)]),                                               # como siempre
    ('161040', 18.95, 20.82, [T(1.00), B('f204308', 0, 0.87)]),                        # vemos cómo buscar la vuelta | para que sea tuya (front 3/4 photo)
    ('161040', 21.06, 22.08, [T(1.02)]),                                               # No dudes en consultarnos (+ address card)
]
if VAR == 'p1':
    SEGS = [
        ('160558', 0.70, 7.05, [T(6.35)]),                                             # hook
        ('160558', 7.96, 8.82, [B('155206', 0.30, 0.86)]),                             # Mirá lo que tengo (the car straight on, the camera walks in)
        ('160920', 0.82, 1.78, [B('155206', 1.16, 0.96)]),                             # esta Tiguan (same shot goes on)
        ('160920', 2.00, 3.90, [T(1.90)]),                                             # es año 2018 (Renzo walks along the car, until 'motor' starts)
        ('160920', 3.90, 5.60, [B('154744', 0.00, 1.70)]),                             # motor 1.4 turbo nafta (TSI badge, pull back)
        ('160920', 5.88, 7.10, [B('155532', 1.10, 1.22, z=1.45, zy=0.95)]),            # DSG de 6 (gear lever)
    ] + MID + [
        ('160920', 13.74, 15.92, [B('160128', 4.60, 2.18)]),                           # viajar cómodo y no falte nada (the three rows from the boot) + 7 ASIENTOS label
    ] + TAIL
    LABELS = [(len(SEGS) - len(TAIL) - 1, ['7 ASIENTOS'])]                             # (segment index, lines): not said in p1, so it is a label
    COVER = ('160558', 0.30, ['¿TE QUERÉS IR', 'DE VACACIONES?'], 'VW TIGUAN · 7 ASIENTOS', 286, 104)   # Renzo sitting in the open boot (smile, mouth closed)
else:
    SEGS = [
        ('160704', 0.00, 5.58, [T(5.58)]),                                             # hook
        ('160704', 6.20, 10.04, [T(1.68), B('154744', 0.00, 1.06), B('155532', 1.10, 1.10, z=1.45, zy=0.95)]),  # quedate acá que tenemos una Tiguan | 1.4 turbo (TSI) | DSG de 6 (lever)
        ('160704', 10.34, 12.10, [B('155304', 1.00, 1.76)]),                           # año 2018 muy linda (VW badge, pull back to the whole front)
        ('160704', 12.40, 13.56, [B('160128', 4.60, 1.16)]),                           # y obviamente 7 asientos (the three rows from the boot)
    ] + MID + [
        ('160920', 13.74, 15.92, [B('155654', 11.60, 2.18)]),                          # viajar cómodo y no falte nada (front seat -> rear rows; before 11.3 a man shows through the window)
    ] + TAIL
    LABELS = []
    COVER = ('161040', 14.05, ['¿LOS CHICOS YA', 'NO ENTRAN?'], 'VW TIGUAN · 7 ASIENTOS', 300, 118)  # Renzo beside the car (eyes on camera, mouth closed)

REPL = {'160558': [(['el', 'señor'], ['la', 'señora']), (['cansado'], ['cansada']), (['incómodo'], ['incómoda']), (['mira'], ['Mirá']),
                   (['escúchame'], ['Escuchame'])],
        '160704': [(['escucha'], ['Escuchá']), (['tus', 'amigos', 'te', 'mandan'], ['tu', 'señora', 'te', 'manda']), (['a', 'vocaciones'], ['de', 'vacaciones']), (['donde'], ['dónde']),
                   (['viajen', 'y', 'llegan', 'incómodas'], ['viajan', 'incómodos']), (['quédate'], ['quedate']), (['t1'], ['Tiguan']),
                   (['1', '4', 'turbo', 'dsg6'], ['1.4', 'turbo', 'DSG', 'de', '6'])],
        '160920': [(['t1'], ['Tiguan']), (['1', '4', 'turbo', 'nafta'], ['1.4', 'turbo', 'nafta']), (['computador'], ['computadora'])],
        '161040': [(['121', 'mil', 'kilómetros'], ['121', 'mil', 'km']), (['servida', 'a', 'aceite'], ['service', 'de', 'aceite'])]}
COH.update({('vw', 'tiguan'), ('1.4', 'turbo'), ('turbo', 'nafta'), ('dsg', 'de'), ('de', '6'), ('año', '2018'), ('121', 'mil'), ('mil', 'km'),
            ('único', 'dueño'), ('29', 'millones'), ('millones', 'de'), ('de', 'pesos'), ('7', 'asientos'), ('computadora', 'a'), ('a', 'bordo'),
            ('service', 'de'), ('de', 'aceite'), ('tanque', 'lleno'), ('recibimos', 'menor'), ('de', 'vacaciones'), ('tu', 'señora'), ('la', 'señora'),
            ('los', 'nenes'), ('los', 'chicos'), ('una', 'parte'), ('sea', 'tuya')})
MUSIC = '/root/g7/mus/goodlife.wav'
GL_BEATS = [0.07, 0.697, 1.416, 2.113, 2.763, 3.529, 4.156, 4.807, 5.433, 6.06, 6.687, 7.338, 7.964, 8.591, 9.218, 9.845, 10.495, 11.122, 11.749,
            12.399, 13.026, 13.653, 14.28, 14.907, 15.534, 16.161, 16.811, 17.438, 18.065, 18.692, 19.319, 19.969, 20.596, 21.223, 21.85, 22.477,
            23.127, 23.754, 24.381, 25.008, 25.658, 26.285, 26.912, 27.539, 28.166, 28.793]

def check():
    for c, a, b, ps in SEGS: assert abs(sum(p[2] for p in ps) - (b - a)) < 0.02, (c, a, b, sum(p[2] for p in ps))
check()
def seg_len(s): return sum(nfr(p[2]) for p in s[3]) / FPS
def starts():
    t, out = 0, []
    for s in SEGS: out.append(t); t += seg_len(s)
    return out, t

def plan():
    out, prev = [], None
    for si, (c, a, b, ps) in enumerate(SEGS):
        off = 0.0
        for pi, (pc, s0, d, sp, rev, z, zy) in enumerate(ps):
            clip, st = (c, a + off) if pc is None else (pc, s0)
            if pc is None:
                z, zy = 1.0, 0.30
                if prev and prev['talk'] and prev['clip'] == clip: z = 1.0 if prev['z'] != 1.0 else 1.1     # jump cut in the same take: punch in
            out.append(dict(si=si, clip=clip, st=st, d=d, sp=sp, rev=rev, z=z, zy=zy, talk=pc is None)); prev = out[-1]; off += d
    return out

def cut():
    os.makedirs('p', exist_ok=True); vl, al = [], []
    redo = os.environ.get('REDO'); redo = set(int(x) for x in redo.split(',')) if redo else None
    for k, p in enumerate(plan()):
        out = f'p/v{k:03d}.mp4'; vl.append(out)
        if redo is not None and k not in redo: continue
        if is_photo(p['clip']): photo_piece(out, p['clip'], p['d'], z1=1.05)
        else: piece(out, p['clip'], p['st'], p['d'], p['sp'], p['z'], p['rev'], zy=p['zy'])
    gains = {}
    for c in set(s[0] for s in SEGS):                       # one static gain per take (original audio, no processing)
        x, _ = sf.read(f'{AUD}/o{c}.wav'); m = np.abs(x).mean(1); act = m > 0.02
        gains[c] = 10 ** (-17.5 / 20) / np.sqrt((x[act] ** 2).mean())
    for si, (c, a, b, ps) in enumerate(SEGS):
        dur = seg_len(SEGS[si]); out = f'p/a{si:02d}.wav'; al.append(out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{AUD}/o{c}.wav', '-af',
                        f'atrim={a}:{a + dur},asetpts=PTS-STARTPTS,volume={gains[c]:.4f},afade=t=in:d=0.015,afade=t=out:st={dur - 0.03:.3f}:d=0.03,apad,atrim=0:{dur}',
                        '-ar', '48000', '-ac', '2', out], check=True)
    open('p/v.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in vl))
    open('p/a.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in al))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/v.txt', '-c', 'copy', 'cutv.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'p/a.txt', '-c:a', 'pcm_s24le', 'voice.wav'], check=True)

def words():
    st, _ = starts(); out = []
    for (c, a, b, ps), t0 in zip(SEGS, st):
        for s, e, txt, brk in seg_words(c, a, b, REPL.get(c, ())): out.append([t0 + s - a, t0 + e - a, txt, brk])
    return out

def spaced(d, y, text, font, fill, tr, alpha=255, stroke=0):
    ws = [d.textlength(ch, font=font) for ch in text]; tot = sum(ws) + tr * (len(text) - 1); x = W / 2 - tot / 2
    for ch, w in zip(text, ws):
        d.text((x, y), ch, font=font, fill=fill + (alpha,), stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.8))); x += w + tr
def draw_label(img, lines, t, t0, t1, y=330):
    """big white label at the top (showcase style), fades in and out with the shot."""
    p = ease((t - t0 - 0.1) / 0.35); q = 1 - ease((t - (t1 - 0.3)) / 0.25); a = int(255 * p * q)
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); yy = y + int((1 - p) * 26)
    for k, ln in enumerate(lines):
        sz = 140 if k == 0 else 92; spaced(d, yy, ln, BF('ExtraBold', sz), WHITE if k == 0 else GOLD, 3, a, 3); yy += int(sz * 1.08)
    sh = lay.filter(ImageFilter.GaussianBlur(12)); sa = np.array(sh)[..., 3] * 0.5
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(Image.fromarray(sa.astype(np.uint8)))
    img.alpha_composite(shadow); img.alpha_composite(lay)

def render():
    ws = words(); groups = schunk(ws); st, total = starts()
    t_end = next(w[0] for w in ws if w[2].lower().startswith('dudes')) - 0.25
    cards = [('Octavio Pinto 3181', 'Golden Motors · Córdoba', icon_pin, t_end, total - 0.05)]
    labels = [(lines, st[si], st[si] + seg_len(SEGS[si])) for si, lines in LABELS]
    print(' | '.join(' '.join(w[2] for w in g) for g in groups)); n = int(round(total * FPS))
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'cutv.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'body.mp4'], stdin=subprocess.PIPE)
    only = os.environ.get('ONLY'); only = set(int(x) for x in only.split(',')) if only else None
    for i in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: print('short', i); break
        t = i / FPS
        if only and i not in only: enc.stdin.write(raw); continue
        img = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
        for title, sub, ic, t0, t1 in cards: glass_card(img, W / 2, 330, title, sub, ic, t, t0, t1)
        for lines, t0, t1 in labels:
            if t0 <= t < t1: draw_label(img, lines, t, t0, t1)
        draw_caption(img, groups, t); out = img.convert('RGB')
        if only: out.save(f'chk_{i:04d}.jpg', quality=85)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait(); print('total', round(total, 3), 'frames', n)

def cover():
    """hook in two big gold lines + "VW TIGUAN · 7 ASIENTOS" in white under them, above Renzo and the car (Focus cover layout)."""
    c, t, lines, sub, y, size = COVER; y = int(os.environ.get('CY', y)); size = int(os.environ.get('CS', size))
    img = still(c, t).convert('RGBA'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); yy = y
    for ln in lines: yy = gold_text(lay, ln, yy, size)[3] + 18
    bot = white_line(lay, sub, yy + 6, 46, tr=12, font='SemiBold')
    img.alpha_composite(lay); img.convert('RGB').save('portada.png'); print('title bottom', bot)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'portada.png', '-t', '0.5', '-r', str(FPS),
                    '-vf', 'scale=out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-crf', '14', 'cover.mp4'], check=True)

def music_bed(n, sr):
    """Good Life preview from its first beat, with one jump back of 32 beats (8 bars) on a beat, 80 ms crossfade, until n samples."""
    m, msr = sf.read(MUSIC); assert msr == sr
    j, i = 44, 12; a0, aj, ai = (int(GL_BEATS[k] * sr) for k in (0, j, i)); xf = int(0.08 * sr)
    first = m[a0:aj + xf].copy(); second = m[ai:].copy()
    r = np.linspace(0, 1, xf)[:, None]; first[-xf:] = first[-xf:] * (1 - r) + second[:xf] * r
    bed = np.concatenate([first, second[xf:]]); assert len(bed) >= n, (len(bed) / sr, n / sr)
    return bed[:n]

def mix():
    """voice as recorded (static gain per take) + music at one constant level (no ducking, no swells), whole thing to -14 LUFS."""
    v, sr = sf.read('voice.wav'); cov = 0.5; n = len(v) + int(cov * sr)
    mm = music_bed(n, sr)
    vi, _ = lufs('voice.wav'); sf.write('mus_part.wav', mm, sr); mi, _ = lufs('mus_part.wav')
    g = 10 ** ((vi - 17.5 - mi) / 20)
    t = np.arange(n) / sr; total = n / sr
    env = np.clip(t / 0.25, 0, 1) * np.clip((total - t) / 1.0, 0, 1)
    y = mm * (g * env)[:, None]; y[int(cov * sr):] += v
    sf.write('mix_raw.wav', y, sr, subtype='PCM_24'); li, tp = lufs('mix_raw.wav'); gain = -14.0 - li
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'mix_raw.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89:level=disabled:attack=2:release=60',
                    '-ar', '48000', '-c:a', 'pcm_s24le', 'mix.wav'], check=True)
    print('voice', vi, 'music', mi, 'music gain dB', round(20 * np.log10(g), 1), 'mix', lufs('mix.wav'))

def final(out):
    mix()
    total = starts()[1] + 0.5
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', 'body.mp4', '-filter_complex', '[0:v][1:v]concat=n=2:v=1:a=0[v]', '-map', '[v]',
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'cb.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cb.mp4', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'pcm_s24le', '-t', f'{total:.4f}', 'cb_a.mov'], check=True)
    fc = ('[0:v]setsar=1,fps=24[b];[1:v]setsar=1,fps=24,scale=1080:1920[o];[0:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
          "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0:enable='lt(t,1.3)'[oa];[b][ba][o][oa]concat=n=2:v=1:a=1[v][a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cb_a.mov', '-i', OUTRO, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)

if __name__ == '__main__':
    os.makedirs(f'{HERE}/gen_{VAR}', exist_ok=True); os.chdir(f'{HERE}/gen_{VAR}'); a = sys.argv[1]
    if a == 'final': final(sys.argv[2])
    elif a == 'words': print(' | '.join(' '.join(w[2] for w in g) for g in schunk(words()))); print(starts()[1])
    else: {'cut': cut, 'render': render, 'cover': cover, 'mix': mix}[a]()
