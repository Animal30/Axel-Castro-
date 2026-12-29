"""Toyota Corolla presentando v2 (2026-12-28, pedido de Nahuel):
- sin el precio ("Por 23 millones y medio,"): la ultima unidad arranca en "Este auto puede ser tuyo".
- sin "para tener el kilometraje que tiene": queda "Como veran, los asientos de cuero estan bastante bien. Tiene controles al volante,
  aire acondicionado y transmision automatica" (v2b: Nahuel pidio que siga hasta "estan bastante bien"; corte en el cierre de la /p/ de "para").
- "aire acondicionado" sobre el panel delantero (k12 desde 4.0 s: pantalla + climatizador) y "transmision" sobre la palanca (k12 desde 0.3 s).
- subtitulos con el voseo bien escrito: comprás, sabés, enviame.
Musica: el 505 original no esta guardado. Hasta el empalme S (pausa entre "cuidado." y "Como") va el audio del video entregado; desde ahi,
mezcla nueva con la misma cadena de cor_talk.final(): voz de los clips + preview de Deezer del 505 (pista 14633829, misma grabacion,
cubre el video desde el segundo ~12.24). Ganancia y desfasaje fino se miden contra el audio entregado (paso fit).
Clips: carpeta de Drive 1fu5VapNH3LjkC7RsZBkrYJEp8sWAwQPD ordenada por nombre = k01..k23 (k01-k16 tomas, k17-k23 Nahuel hablando).
La voz original iba con DN=1: kXX_dn.wav = noisereduce.reduce_noise(stationary=False, prop_decrease=0.8) del audio 48 kHz de cada toma
(k17, k18, k21, k23). Con eso la voz reconstruida coincide con la entregada (desfasaje 0) y el preview queda en 12.24106 s con -15.16 dB
(residuo -52 dB): el empalme no se nota.
uso: DN=1 RAW=<clips> TX=<json scribe> WORK=<dir> python3 cor_v2.py cut | render | words
     ... fit OLD.mp4 PREVIEW.mp3 PORTADA.png      (deja cover.mp4 y old_final.wav en WORK)
     ... final OLD.mp4 PREVIEW.mp3 SALIDA.mp4 12.24106 -15.16
     ... portada k20 242 358 0.88 PORTADA.png   (v3, 2026-12-28: Nahuel al lado del auto en una toma sin usar; rehace cover.mp4.
         La portada vieja era el mismo cuadro que la del showcase. Titulo al 88 %: entre el cartel y la cabeza de Nahuel)
     v4 (2026-12-29, asientos de cuero): V=4 ... piece 2 1 pieces/v02_1s.mp4, cut.mov con esa pieza en lugar de v02_1 + v02_2,
         V=4 ... render, ... mux SALIDA.mp4 (desde cero: V=4 ... cut, render y final como arriba)
     v5 y v6 igual: V=6 ... piece 1 2 pieces/v6_01_2.mp4 (el panel central con la cámara quieta, necesita opencv), cut.mov con la lista
         de piezas de la v5 cambiando v5_01_2 por v6_01_2, V=6 ... render, ... mux SALIDA.mp4
"""
import os, sys, json, subprocess, numpy as np, soundfile as sf
import cor_talk as C
from common import FPS, OUTRO, RAW, GRADE
U = C.U
OLD = list(C.UNITS)
NEW = [OLD[0], OLD[1],
  U([('k21', 0.30, 4.34), ('k21', 4.38, 6.76), ('k21', 8.42, 12.50)],
    [('k21F', 0.30, 4.04, 1.0, 0.03), ('k11F', 0.0, 42 / 30, 1.0, 0.02), ('k08F', 1.0, 35 / 30, 1.0, 0.02),
     ('k08F', 6.3, 45 / 30, 1.0, 0.02), ('k12F', 4.0, 33 / 30, 1.0, 0.02), ('k12F', 0.3, 39 / 30, 1.0, 0.02)]),
  # los cortes a k08 (puerta) y a la palanca caen en el cuadro en que cambia el subtitulo (563 y 676 del video final)
  # 180.000 km (Nahuel) | "como veran, los asientos de cuero" k11 (antes de 1.55 entra una moto por el parabrisas)
  # | "estan bastante bien" k08 puerta y asiento del acompanante (gente en 0.2-0.8 y 4.6-5.6) | "tiene controles al volante"
  # k08 6.3-7.8 (k07 tiene dedos en el hueco del volante y rodillas de quien filmo) | panel (aire) | palanca (transmision)
  U([('k23', 1.4733, 4.64)], [('k23F', 1.4733, 95 / 30, 1.0, 0.03)]),          # "Este auto puede ser tuyo. Enviame un mensaje y vení a verlo."
]
C.FIX.update({'compras': 'comprás', 'sabes': 'sabés', 'Envíame': 'Enviame', 'cuero': 'cuero,', 'bien': 'bien.'})   # cuero, y bien.: solo para cortar los subtitulos (no se ven)
# v4 (2026-12-29, Nahuel): en "Como verán, los asientos de cuero están bastante bien" se veía el tablero (k11 entero) y después
# la puerta (k08). "Cuando hablo de un lugar específico del auto, se tiene que mostrar esa parte": ahora va una sola toma de los
# asientos de cuero, k11 recortado al asiento del conductor (ventana 864x1536 de la mitad de abajo del 4K: deja afuera el parabrisas,
# por donde pasa gente), 77 cuadros = 42 + 35 de antes, así todo lo demás (tiempos, subtítulos, audio) queda igual. V=4 lo activa.
CROP = {'k11S': ('k11', 864, 1536, 448, 2304),     # nombre: (toma, ancho, alto, x, y) en la fuente 2160x3840
        'k10S': ('k10', 1400, 2490, 380, 1350),    # v5: asiento trasero sin la ventana (por la ventana se ve un motociclista y un conductor)
        'k13B': ('k13', 960, 1707, 680, 1027),     # v5: logo DUAL VVT-i; desde 3.1 s (antes la puerta refleja las piernas de quien filmo)
        'k11I': ('k11', 1260, 2240, 300, 1600)}    # v5: interior (volante, puerta, asiento) sin el parabrisas
def piece_crop(out, name, ss, d, speed=1.0, push=0.02):
    clip, w, h, x, y = CROP[name]; nf = round(d * FPS); D = nf / FPS
    vf = (f"trim={ss}:{ss + d * speed + 0.3},setpts=(PTS-STARTPTS)/{speed},fps={FPS},crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,"
          f"{'unsharp=5:5:0.4:5:5:0,' if w < 1080 else ''}scale=w='trunc(1080*(1+{push}*min(t/{D},1))/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1920,"
          f"{GRADE},format=yuv420p")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{RAW}/{clip}.mp4', '-map', '0:v:0', '-vf', vf, '-an', '-frames:v', str(nf),
         '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), out])
_piece = C.piece
C.piece = lambda out, clip, ss, d, speed=1.0, push=0.05: (piece_crop if clip in CROP else _piece)(out, clip, ss, d, speed, push)
NEW4 = [NEW[0], NEW[1], U(NEW[2]['aud'], [NEW[2]['vid'][0], ('k11S', 0.30, 77 / 30, 1.0, 0.02)] + NEW[2]['vid'][3:]), NEW[3]]
# v5 (2026-12-29, Nahuel sobre la v4): para "los asientos de cuero" quiere la toma de asientos del segundo 8 (k10, asiento trasero) y en
# el segundo 8, donde dice "buena mecánica", otra parte del auto. Ahora: "buena mecánica," = logo DUAL VVT-i del motor (k13), "un interior
# cómodo para ir con la familia" = interior k11 (volante, puerta y asiento), y k10 pasa a "los asientos de cuero". Cortes en el cuadro
# en que cambia el subtitulo (medido en el video: 233 y 262, o sea 218 y 247 del cuerpo). k01 queda igual hasta su cuadro 79 (empuje escalado).
NEW5 = [NEW[0], U(NEW[1]['aud'], [('k01F', 1.0, 79 / 30, 1.0, 0.02 * 79 / 104), ('k13B', 3.1, 29 / 30, 1.0, 0.02), ('k11I', 0.0, 70 / 30, 1.0, 0.02),
                                  NEW[1]['vid'][2]]),
        U(NEW[2]['aud'], [NEW[2]['vid'][0], ('k10S', 0.3, 77 / 30, 1.0, 0.02)] + NEW[2]['vid'][3:]), NEW[3]]
# v6 (2026-12-29, Nahuel sobre la v5): la toma de "un interior cómodo" (k11I: volante, puerta y asiento) "es horrible"; pidió una que
# enfoque más directo el panel delantero (o una de afuera), bien centrada, que la cámara no se mueva tanto y en HD. Ahora: k11 desde
# 3.9 s, el panel central entre los dos asientos delanteros, ventana 1246x2215 debajo del parabrisas (por la calle pasan motos, un taxi y
# gente casi todo el tiempo) que sigue el paneo de la toma cuadro a cuadro (phaseCorrelate del interior): el tablero queda quieto y solo
# queda el empuje suave de siempre. Mismo largo (70 cuadros), mismos cortes y mismo audio que la v5.
TRACK = {'k11T': ('k11', 1246, 1246 * 16 / 9, 792, 1600)}   # nombre: (toma, ancho, alto, x, y) en el primer cuadro; después la ventana sigue
# a la toma (en 70 cuadros va 776 px a la izquierda y baja hasta 25 px: por eso 1246 de ancho y arriba en 1600, debajo de la calle)
def track_path(clip, n0, nf, w, h, x, y):
    """centro de la ventana en cada cuadro (4K, bordes de pixel), siguiendo el tablero y la consola: mediana del flujo óptico (Lucas-Kanade)
    de sus esquinas, a media resolución. (Con phaseCorrelate de toda la ventana quedaba ~1 px/cuadro de deriva: mezcla el cuero de los
    asientos, que está más cerca y se corre más, con el tablero.)"""
    import cv2
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/{clip}.mp4', '-vf', f'select=between(n\\,{n0}\\,{n0 + nf - 1}),scale=1080:1920',
                          '-fps_mode', 'passthrough', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], check=True, capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080); c = [np.array([(x + w / 2) / 2, (y + h / 2) / 2])]
    for i in range(1, nf):
        cx, cy = c[-1]; mask = np.zeros((1920, 1080), np.uint8)
        mask[int(cy - h / 4):int(cy + h / 4 * 0.3), int(cx - w / 4 * 0.6):int(cx + w / 4 * 0.6)] = 255   # tablero + consola: 60 % central, 65 % de arriba
        p0 = cv2.goodFeaturesToTrack(fr[i - 1], 400, 0.01, 8, mask=mask)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(fr[i - 1], fr[i], p0, None, winSize=(31, 31), maxLevel=3)
        c.append(c[-1] + np.median((p1 - p0)[st[:, 0] == 1].reshape(-1, 2), axis=0))
    return np.array([x + w / 2, y + h / 2]) + 2 * (np.array(c) - c[0])
def piece_track(out, name, ss, d, speed=1.0, push=0.02):
    """como piece_crop, pero la ventana sigue el paneo (cámara quieta) y el recorte es subpixel (cv2.warpAffine, Lanczos)"""
    import cv2
    clip, w, h, x, y = TRACK[name]; n0 = round(ss * FPS); nf = round(d * FPS); P = track_path(clip, n0, nf, w, h, x, y)
    SW, SH = 2160, 3840
    assert all(P[:, 0] - w / 2 >= 0) and all(P[:, 0] + w / 2 <= SW) and all(P[:, 1] - h / 2 >= 0) and all(P[:, 1] + h / 2 <= SH), 'ventana fuera del cuadro'
    src = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/{clip}.mp4', '-vf', f'select=between(n\\,{n0}\\,{n0 + nf - 1})',
                            '-fps_mode', 'passthrough', '-pix_fmt', 'yuv444p', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                            '-vf', f'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,{GRADE},format=yuv420p',
                            '-frames:v', str(nf), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(FPS), out], stdin=subprocess.PIPE)
    for i in range(nf):
        f = np.frombuffer(src.stdout.read(SW * SH * 3), np.uint8).reshape(3, SH, SW)
        k = w / (1 + push * min(i / nf, 1)) / 1080           # px de fuente por px de salida (empuje al centro, igual que piece_crop)
        cx, cy = P[i]
        M = np.float32([[k, 0, cx - 0.5 + (0.5 - 540) * k], [0, k, cy - 0.5 + (0.5 - 960) * k]])   # salida -> fuente
        enc.stdin.write(b''.join(cv2.warpAffine(p, M, (1080, 1920), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP,
                                                borderMode=cv2.BORDER_REPLICATE).tobytes() for p in f))
    src.stdout.close(); src.wait(); enc.stdin.close(); assert enc.wait() == 0
C.piece = lambda out, clip, ss, d, speed=1.0, push=0.05: (piece_crop if clip in CROP else piece_track if clip in TRACK else _piece)(out, clip, ss, d, speed, push)
NEW6 = [NEW5[0], U(NEW5[1]['aud'], NEW5[1]['vid'][:2] + [('k11T', 3.9, 70 / 30, 1.0, 0.02)] + NEW5[1]['vid'][3:]), NEW5[2], NEW5[3]]
if os.environ.get('V') == '4': NEW = NEW4
elif os.environ.get('V') == '5': NEW = NEW5
elif os.environ.get('V') == '6': NEW = NEW6
S = 17.39            # empalme viejo -> nuevo (s del video final): pausa entre "cuidado." y "Como"
XF = 0.04            # cruce del empalme
def run(cmd): subprocess.run(cmd, check=True)
def body_audio(units, out, tmp):
    """la parte de audio de cor_talk.make_cut(), sin renderizar video"""
    os.makedirs(tmp, exist_ok=True); al = []
    for ui, u in enumerate(units):
        dur = sum(round(p[2] * FPS) for p in u['vid']) / FPS; parts = []
        for si, (c, a, b) in enumerate(u['aud']):
            o = f'{tmp}/a{ui:02d}_{si}.wav'; parts.append(o); n = b - a
            dn = f'{RAW}/{c}_dn.wav'; asrc = dn if (os.environ.get('DN') == '1' and os.path.exists(dn)) else f'{RAW}/{c}.mp4'
            run(['ffmpeg', '-y', '-loglevel', 'error', '-i', asrc, '-map', '0:a:0', '-af',
                 f'atrim={a}:{b},asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st={n - 0.04:.3f}:d=0.04',
                 '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', o])
        open(f'{tmp}/a{ui:02d}.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
        run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/a{ui:02d}.txt', '-af', f'apad,atrim=0:{dur}',
             '-ar', '48000', '-c:a', 'pcm_s24le', f'{tmp}/ac{ui:02d}.wav'])
        al.append(f'{tmp}/ac{ui:02d}.wav')
    open(f'{tmp}/a.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in al))
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/a.txt', '-c:a', 'pcm_s16le', out])
def total(units): return sum(sum(round(p[2] * FPS) for p in u['vid']) for u in units) / FPS
def portada(clip, n, top, sc, out):
    """portada desde el cuadro n (30 fps) de una toma, con el grade del video y TOYOTA / COROLLA a escala sc;
    top = arriba de las letras (sin la sombra)"""
    from PIL import Image
    from common import W, H, GRADE
    import car_show
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/{clip}.mp4', '-vf',
                                   f'select=eq(n\\,{n}),scale={W}:{H}:flags=lanczos,{GRADE}', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); car_show.refined_title(layer, 'TOYOTA', 'COROLLA', 200)   # letras desde y=220
    bb = layer.getbbox(); t = layer.crop(bb); t = t.resize((round(t.width * sc), round(t.height * sc)), Image.LANCZOS)
    img.alpha_composite(t, (round(W / 2 - t.width / 2), top - round((220 - bb[1]) * sc)))
    img.convert('RGB').save(out)
def cover_mp4(png):
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', png, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
         '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'cover.mp4'])
VX = ('[0:a]aresample=48000,aformat=channel_layouts=stereo[ca];[1:a]aresample=48000,aformat=channel_layouts=stereo[ba];'
      '[ca][ba]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[vx];')
def mix(body_wav, preview, out, body, at, gain_db, music=True, outro=True):
    """la cadena de audio de cor_talk.final() con el preview como musica, puesto en el segundo `at` del video"""
    ns = max(0, int(round(at * 48000)))
    fc = VX + (f'[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay=delays={ns}S:all=1,volume={gain_db:.3f}dB,'
               f'afade=t=out:st={body - 0.7:.2f}:d=0.7,apad,atrim=0:{body + 1:.2f}[m];'
               '[vx]asplit=2[v0][vv];[m][v0]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];'
               + ('[md][vv]amix=inputs=2:normalize=0[mix];' if music else '[md]volume=0[mz];[mz][vv]amix=inputs=2:normalize=0[mix];'))
    if outro: fc += '[3:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5,aresample=48000[oa];[mix][oa]concat=n=2:v=0:a=1[a]'
    else: fc += '[mix]anull[a]'
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', body_wav, '-i', preview, '-i', OUTRO, '-filter_complex', fc,
         '-map', '[a]', '-c:a', 'pcm_f32le', '-ar', '48000', out])
def music_only(body_wav, preview, out, body, at):
    """musica ducked (ganancia 0 dB) sin la voz: para medir contra el audio entregado"""
    ns = max(0, int(round(at * 48000)))
    fc = VX + (f'[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay=delays={ns}S:all=1,'
               f'afade=t=out:st={body - 0.7:.2f}:d=0.7,apad,atrim=0:{body + 1:.2f}[m];'
               '[m][vx]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[a]')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', body_wav, '-i', preview, '-filter_complex', fc,
         '-map', '[a]', '-c:a', 'pcm_f32le', '-ar', '48000', out])
def voice_only(body_wav, out):
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', body_wav, '-filter_complex', VX + '[vx]anull[a]',
         '-map', '[a]', '-c:a', 'pcm_f32le', '-ar', '48000', out])
def rd(p):
    a, sr = sf.read(p, dtype='float64'); return a if a.ndim == 2 else a[:, None].repeat(2, 1)
def shift(x, lag, n):
    """y[t] = x[t + lag] (relleno con ceros), largo n"""
    y = np.zeros((n, 2))
    if lag >= 0: k = max(0, min(n, len(x) - lag)); y[:k] = x[lag:lag + k]
    else: k = max(0, min(n + lag, len(x))); y[-lag:-lag + k] = x[:k]
    return y
def best_lag(x, y, a0, a1, maxlag):
    """lag que maximiza la correlacion de x[t] con y[t + lag] en la ventana a0..a1 (FFT)"""
    seg = x[a0:a1, 0]; ref = y[a0 - maxlag:a1 + maxlag, 0]; n = 1
    while n < len(seg) + len(ref): n *= 2
    c = np.fft.irfft(np.conj(np.fft.rfft(seg, n)) * np.fft.rfft(ref, n), n)[:2 * maxlag + 1]
    return int(np.argmax(c)) - maxlag
def fit(old_mp4, preview, cover_png, at0=12.241):
    """mide el desfasaje fino y la ganancia del preview contra el audio entregado (antes del primer cambio)"""
    cover_mp4(cover_png); body_audio(OLD, 'old_body.wav', 'old_pieces'); T = 0.5 + total(OLD)
    voice_only('old_body.wav', 'vx_old.wav'); music_only('old_body.wav', preview, 'md_old.wav', T, at0)
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', old_mp4, '-map', '0:a:0', '-c:a', 'pcm_f32le', '-ar', '48000', 'old_final.wav'])
    o, v, m = rd('old_final.wav'), rd('vx_old.wav'), rd('md_old.wav'); sr = 48000; N = len(o)
    a0, a1 = int(13.0 * sr), int(18.6 * sr)                  # ventana comun (antes del primer cambio)
    lv = best_lag(o, v, a0, a1, 2400); vv = shift(v, lv, N)
    r = o - vv                                               # = musica ducked del entregado + ruido AAC
    lm = best_lag(r, m, a0, a1, 4800); mm = shift(m, lm, N)
    x, y = r[a0:a1].ravel(), mm[a0:a1].ravel(); g = float((x * y).sum() / (y * y).sum()); res = x - g * y
    db = lambda s: 10 * np.log10((s ** 2).mean() + 1e-20)
    print(json.dumps(dict(voice_lag=lv, music_lag=lm, at=round(at0 - lm / sr, 5), gain_db=round(20 * np.log10(abs(g)), 2), g_sign=float(np.sign(g)),
                          old_db=round(db(o[a0:a1].ravel()), 1), voice_db=round(db(vv[a0:a1].ravel()), 1), music_db=round(db(x), 1), residual_db=round(db(res), 1))))
def final(old_mp4, preview, out, at, gain_db):
    T = 0.5 + total(NEW)
    body_audio(NEW, 'new_body.wav', 'new_pieces')
    mix('new_body.wav', preview, 'new_mix.wav', T, at, gain_db)
    o, n = rd('old_final.wav'), rd('new_mix.wav'); sr = 48000
    s = int(S * sr); L = int(XF * sr); w = np.linspace(0, np.pi / 2, L)[:, None]
    a = np.concatenate([o[:s - L // 2], o[s - L // 2:s - L // 2 + L] * np.cos(w) + n[s - L // 2:s - L // 2 + L] * np.sin(w), n[s - L // 2 + L:]])
    sf.write('a_v2.wav', a.astype(np.float32), sr, subtype='FLOAT')
    fc = ('[0:v]setsar=1[c];[1:v]setsar=1[b];[2:v]setsar=1,fps=30,format=yuv420p[o];[c][b]concat=n=2:v=1:a=0[cb];[cb][o]concat=n=2:v=1:a=0[v]')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', 'body.mp4', '-i', OUTRO, '-i', 'a_v2.wav', '-filter_complex', fc,
         '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out])
if __name__ == '__main__':
    os.chdir(os.environ['WORK']); s = sys.argv[1]
    if s == 'cut': C.UNITS[:] = NEW; C.make_cut()
    elif s == 'render': C.UNITS[:] = NEW; C.render()
    elif s == 'words': C.UNITS[:] = NEW; print(' | '.join(f'{w[2]}@{w[0]:.2f}' for w in C.caption_words()), total(NEW))
    elif s == 'fit': fit(*sys.argv[2:5])
    elif s == 'portada': portada(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]); cover_mp4(sys.argv[6])
    elif s == 'final': final(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), float(sys.argv[6]))
    elif s == 'piece':   # una sola pieza de NEW: piece UNIDAD INDICE SALIDA (v4: solo la de los asientos, el resto queda como estaba)
        c, ss, d, sp, pu = NEW[int(sys.argv[2])]['vid'][int(sys.argv[3])]
        (C.piece_full(sys.argv[4], c[:-1], ss, d, sp, pu) if c.endswith('F') else C.piece(sys.argv[4], c, ss, d, sp, pu))
    elif s == 'mux':     # mux OUT: portada + cuerpo + logo con el a_v2.wav ya hecho (v4: el audio no cambia)
        fc = '[0:v]setsar=1[c];[1:v]setsar=1[b];[2:v]setsar=1,fps=30,format=yuv420p[o];[c][b]concat=n=2:v=1:a=0[cb];[cb][o]concat=n=2:v=1:a=0[v]'
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'cover.mp4', '-i', 'body.mp4', '-i', OUTRO, '-i', 'a_v2.wav', '-filter_complex', fc,
             '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
             '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', sys.argv[2]])
