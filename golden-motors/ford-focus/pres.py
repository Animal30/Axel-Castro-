"""Ford Focus 2017 - Alejandro presentation (Golden Motors, 2026-12-29).
Hook from take 163254 ("Ano nuevo, que mejor que arrancar con una terrible nave") over the cover photo f203200 (straight front) and 162650,
(162650 after 4.9 s and its front 3/4 end frame show a man behind the car by the Golden banner: not used),
2017 / segunda mano / 102.000 km (163740), equipment list (163530) with one matching shot per feature, Volvo base (163254),
motor 2 litros 170 caballos a cadena (163406), price (163718), closing question + address (163740). Silences between phrases cut.
python3 pres.py cut|render|cover|final out.mp4      (RAW/AUD env: footage and take audio, see fkit.py)"""
import os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'audi-q3-comparacion'))
from fkit import (W, H, FPS, AUD, OUTRO, nfr, piece, grade, src, still, seg_words, schunk, draw_caption, glass_card, icon_pin, lufs, COH)
from q3kit import hook_title, gold_text, white_line

T = lambda d: (None, None, d, 1.0, False)                   # talking, in sync with its own audio
B = lambda c, s, d, sp=1.0, rev=False: (c, s, d, sp, rev)    # b-roll
SEGS = [
    ('163254', 0.60, 1.44, [B('f203200', 0, 0.84)]),                                    # Ano nuevo (cover photo, straight front, slow push-in)
    ('163254', 2.24, 6.54, [B('162650', 2.13, 2.22), T(2.08)]),                          # (mirror -> headlight reveal, ends at 4.35 before the top of a man's head shows behind the roof at 4.5) que mejor que arrancar con una terrible nave | Mira este Ford Focus que tenemos aca (pan to the car)
    ('163740', 0.00, 2.66, [T(2.66)]),                                                   # Este es 2017, es segunda mano
    ('163740', 3.38, 4.92, [T(1.54)]),                                                   # tiene 102.000 km
    ('163530', 10.82, 14.14, [B('162824', 2.4, 0.92), B('162718', 5.6, 1.21), B('163058', 0.15, 1.19)]),   # super equipado | con tapizado de cuero (from 5.6: before it a white figure shows through the window) | freno a disco en las cuatro ruedas
    ('163530', 14.44, 17.18, [B('163058', 1.6, 0.74), B('162530', 0.0, 0.86), B('162948', 1.9, 1.14)]),    # llantas | faros antiniebla | climatizador bizona
    ('163530', 17.80, 19.26, [B('162748', 0.0, 1.46)]),                                  # velocidad crucero (steering wheel)
    ('163530', 20.70, 23.82, [B('162748', 8.2, 1.26), B('162632', 2.4, 1.86)]),          # pantalla con GPS | tenes todo lo que podes buscar en un auto (side)
    ('163254', 26.60, 28.68, [B('162530', 2.2, 2.08)]),                                  # la seguridad que tiene un Ford Focus
    ('163254', 29.12, 30.14, [B('162530', 4.28, 1.02)]),                                 # que es con base de Volvo
    ('163406', 14.02, 18.20, [B('163128', 7.3, 2.40), B('162552', 5.0, 1.78)]),          # motor 2 litros, 170 caballos (hood) | a cadena, te olvidas de renegar con (rear 3/4)
    ('163406', 18.52, 19.88, [B('162552', 6.78, 1.36)]),                                 # la correa de distribucion
    ('163718', 7.58, 10.08, [T(2.50)]),                                                  # Hoy es un auto que esta en 19 millones y medio de pesos
    ('163740', 5.36, 6.80, [T(1.44)]),                                                   # Te intereso? Te gusto lo que viste?
    ('163740', 7.18, 11.10, [T(3.92)]),                                                  # Y tenes un auto para entregar? No queres financiar una parte? Bueno, llegate y lo charlamos
]
REPL = {'163254': [(['que', 'mejor'], ['Qué', 'mejor']), (['un', 'terrible'], ['una', 'terrible'])],
        '163740': [(['102', '000', 'kilómetros'], ['102.000', 'km']), (['llégate'], ['llegate']), (['y', 'tiene'], ['tiene']),
                   (['no', 'querés'], ['¿Querés'])],          # Nahuel 12-29: he says "¿Querés financiar una parte?", not "¿No querés"
        '163530': [(['super'], ['Súper']), (['esta', 'pisado'], ['tapizado']), (['freno', 'disc', 'con'], ['freno', 'a', 'disco', 'en']),
                   (['bisona'], ['bizona']), (['gps'], ['GPS'])],
        '163406': [(['cada', 'enero'], ['a', 'cadena,'])]}
COH.update({('ford', 'focus'), ('102.000', 'km'), ('segunda', 'mano'), ('freno', 'a'), ('a', 'disco'), ('cuatro', 'ruedas'), ('faros', 'antiniebla'),
            ('climatizador', 'bizona'), ('velocidad', 'crucero'), ('2', 'litros'), ('170', 'caballos'), ('19', 'millones'), ('millones', 'y'),
            ('y', 'medio'), ('base', 'de'), ('de', 'volvo'), ('correa', 'de'), ('de', 'distribución'), ('terrible', 'nave'), ('a', 'cadena'), ('tapizado', 'de'), ('de', 'cuero'), ('un', 'auto')})
# cover 2026-12-29 (Nahuel picked the exact moment): price take 163718 at 10.03 s, the body frame 747 ("de pesos")
COVER = ('163718', 10.03, ['AÑO NUEVO', 'AUTO NUEVO'], 'FORD FOCUS', 300)
# 2026-12-29 Nahuel: no music in this one (the car is running in every take and the song fought with the engine and the voice);
# only Alejandro's take audio with the natural engine sound. v1 used RUFUS DU SOL Innerbloom from 62.90 s (upload ea66fe5b).
MUSIC = None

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
        for pi, (pc, s0, d, sp, rev) in enumerate(ps):
            clip, st = (c, a + off) if pc is None else (pc, s0)
            z = 1.0
            if pc is None and prev and prev['talk'] and prev['clip'] == clip: z = 1.0 if prev['z'] != 1.0 else 1.1   # jump cut in the same take: punch in
            out.append(dict(si=si, clip=clip, st=st, d=d, sp=sp, rev=rev, z=z, talk=pc is None)); prev = out[-1]; off += d
    return out

def cut():
    os.makedirs('p', exist_ok=True); vl, al = [], []
    redo = os.environ.get('REDO'); redo = set(int(x) for x in redo.split(',')) if redo else None
    for k, p in enumerate(plan()):
        out = f'p/v{k:03d}.mp4'; vl.append(out)
        if redo is not None and k not in redo: continue
        piece(out, p['clip'], p['st'], p['d'], p['sp'], p['z'], p['rev'], zy=0.30)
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

def render():
    ws = words(); groups = schunk(ws); st, total = starts()
    t_lleg = next(w[0] for w in ws if w[2].lower().startswith('llegate'))
    cards = [('Octavio Pinto 3181', 'Golden Motors · Córdoba', icon_pin, t_lleg - 0.1, total - 0.05)]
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
        draw_caption(img, groups, t); out = img.convert('RGB')
        if only: out.save(f'chk_{i:04d}.jpg', quality=85)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait(); print('total', round(total, 3), 'frames', n)

def cover():
    """2026-12-29 (Nahuel): "AÑO NUEVO / AUTO NUEVO" in two big gold lines, "FORD FOCUS" in white under them, over the frame he picked."""
    c, t, lines, sub, y = COVER; y = int(os.environ.get('CY', y)); size = int(os.environ.get('CS', 148))
    img = still(c, t).convert('RGBA'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); yy = y
    for ln in lines: yy = gold_text(lay, ln, yy, size)[3] + 18
    bot = white_line(lay, sub, yy + 8, 50, tr=14, font='SemiBold')
    img.alpha_composite(lay); img.convert('RGB').save('portada.png'); print('title bottom', bot)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', 'portada.png', '-t', '0.5', '-r', str(FPS),
                    '-vf', 'scale=out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-crf', '14', 'cover.mp4'], check=True)

def mix():
    """voice as recorded (static gain per take) + music at one constant level (no ducking, no swells), whole thing to -14 LUFS."""
    v, sr = sf.read('voice.wav')
    if MUSIC is None:                                       # voice only (with the take's own engine sound), cover silent
        y = np.concatenate([np.zeros((int(0.5 * sr), v.shape[1])), v])
        sf.write('mix_raw.wav', y, sr, subtype='PCM_24'); li, tp = lufs('mix_raw.wav')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'mix_raw.wav', '-af', f'volume={-14.0 - li:.2f}dB,alimiter=limit=0.89:level=disabled:attack=2:release=60',
                        '-ar', '48000', '-c:a', 'pcm_s24le', 'mix.wav'], check=True)
        print('voice only', li, tp, '->', lufs('mix.wav')); return
    mf, m0 = MUSIC
    m, msr = sf.read(mf); assert msr == sr
    cov = 0.5; n = len(v) + int(cov * sr)
    mm = m[int(m0 * sr):int(m0 * sr) + n]
    vi, _ = lufs('voice.wav')
    sf.write('mus_part.wav', mm, sr); mi, _ = lufs('mus_part.wav')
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
    os.makedirs(f'{HERE}/gen_pres', exist_ok=True); os.chdir(f'{HERE}/gen_pres'); a = sys.argv[1]
    if a == 'final': final(sys.argv[2])
    elif a == 'words': print(' | '.join(' '.join(w[2] for w in g) for g in schunk(words()))); print(starts()[1])
    else: {'cut': cut, 'render': render, 'cover': cover, 'mix': mix}[a]()
