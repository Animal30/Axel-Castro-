# Motor de las presentaciones de Navidad (Isa Franco, material del 23-12-2026).
# Uso: python3 nv.py <plan> <salida.mp4>   (planes en plans.py)
# - Corta los silencios: dentro de cada segmento detecta las islas de voz (energia en ventanas de 10 ms) y deja
#   ~0.14 s de aire real entre frases. La imagen nativa sigue a la voz (jump cut), el b-roll corre continuo.
# - 23.976 fps nativos (sin cuadros duplicados), cortes cuantizados a cuadro con difusion del error (sincronia < medio cuadro).
# - Subtitulos palabra por palabra (Whisper large-v3) estilo Isa Franco: Barlow 84 bold, palabra activa roja, debajo del menton.
# - Musica: cama baja bajo la voz, muda mientras suena el motor, sube en la portada y en el logo final.
import os, sys, json, re, subprocess, hashlib
import numpy as np
from scipy.io import wavfile
import pyloudnorm as pyln
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plans import P
N = '/home/user/nav'; FPS = 24000 / 1001; SR = 48000
COVER_F = 12; END_F = 58                       # 0.5 s de portada, 2.42 s de logo
GRADE = 'hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.7:3:3:0,eq=contrast=1.04:saturation=1.06'
FD = os.path.expanduser('~/.fonts/')
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(c[:300]); print(r.stderr[-2000:]); sys.exit(1)
    return r.stdout
_A = {}
def aud(c):
    if c not in _A:
        sr, x = wavfile.read(f'{N}/a48/{c}.wav'); _A[c] = x.astype(np.float32) / 32768
    return _A[c]
def edb(c):
    x = aud(c); h = SR // 100; n = len(x) // h
    return 20 * np.log10(np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, axis=1)) + 1e-9)
_E = {}
def E(c):
    if c not in _E: _E[c] = edb(c)
    return _E[c]
TH = -31.0; MAXGAP = 0.30; PAD_IN = 0.07; PAD_OUT = 0.09
def islands(c, a0, a1, xi=False, xo=False):
    e = E(c); i0, i1 = int(round(a0 * 100)), int(round(a1 * 100))
    sp = e[i0:i1] > TH
    idx = np.where(sp)[0]
    if len(idx) == 0: return [(a0, a1)]
    runs = []; s = idx[0]; p = idx[0]
    for k in idx[1:]:
        if (k - p) / 100 > MAXGAP: runs.append((s, p + 1)); s = k
        p = k
    runs.append((s, p + 1))
    out = []
    for j, (s, t) in enumerate(runs):
        st = a0 + s / 100 - PAD_IN; en = a0 + t / 100 + PAD_OUT
        if j == 0: st = a0 if xi else max(a0 - 0.0, st)
        if j == len(runs) - 1: en = a1 if xo else min(a1 + 0.06, en)
        out.append((max(0, st), en))
    # descartar islas de menos de 60 ms (clicks, respiraciones sueltas)
    out = [o for o in out if o[1] - o[0] > 0.06 + PAD_IN + PAD_OUT - 0.02 or len(out) == 1]
    return out
def words(c):
    T = json.load(open(f'{N}/tr_large-v3.json'))
    return [w for s in T[c] for w in s['words']]

def build(key, out):
    p = P[key]; tmp = f'{N}/t_{key}'; os.makedirs(tmp, exist_ok=True)
    # 1) piezas de audio
    pieces = []  # (seg, clip, s0, s1, t_out, motor)
    t = COVER_F / FPS
    segT = []
    for si, (c, a0, a1, vis, o) in enumerate(p['segs']):
        T0 = t
        e = o.get('eng')
        e = None if e is None else (a0 if e is True else float(e))
        isl = []
        # nunca pisar el audio del segmento siguiente si es del mismo clip (evita repetir el arranque de la palabra que sigue)
        lim = a1 + 0.06
        if si + 1 < len(p['segs']) and p['segs'][si + 1][0] == c and p['segs'][si + 1][1] >= a0: lim = min(lim, p['segs'][si + 1][1])
        if e is None: isl = [(x, min(y, lim), False) for (x, y) in islands(c, a0, a1, o.get('xi', False), o.get('xo', False))]
        else:
            if e - a0 > 0.2: isl = [(x, min(y, e), False) for (x, y) in islands(c, a0, e, o.get('xi', False), True)]
            isl.append((e, a1, True))
        for (s0, s1, en) in isl:
            pieces.append((si, c, s0, s1, t, en)); t += s1 - s0
        segT.append((T0, t))
    T_end = t
    # 2) piezas de video en tiempo de salida
    vp = []  # (t0, t1, clip, src_t0, opts)
    for si, (c, a0, a1, vis, o) in enumerate(p['segs']):
        T0, T1 = segT[si]; tt = T0
        for vi, v in enumerate(vis):
            vc, vs, vd = v[:3]; vo = {**o, **v[3]} if len(v) > 3 else o
            te = T1 if (vd is None or vi == len(vis) - 1) else min(T1, tt + vd)
            if vc == '=':
                for (sj, pc, s0, s1, pt, _en) in pieces:
                    if sj != si: continue
                    a = max(tt, pt); b = min(te, pt + s1 - s0)
                    if b - a > 1e-6: vp.append((a, b, pc, s0 + (a - pt), o, True))
            else:
                vp.append((tt, te, vc, vs, vo, False))
            tt = te
    # 3) cuantizar a cuadros y renderizar
    parts = []
    for k, (a, b, vc, vs, o, nat) in enumerate(vp):
        F0 = round(a * FPS); F1 = round(b * FPS); n = F1 - F0
        if n <= 0: continue
        sf = round((vs + (F0 / FPS - a)) * FPS)
        z = o.get('z', 1.0) if nat else o.get('bz', 1.0)
        ax, ay = o.get('ax', 0.5), o.get('ay', 0.30)
        zf = f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{ax}:(ih-ih/{z})*{ay}," if z != 1.0 else ''
        cmd = (f'-ss {(sf - 0.25) / FPS:.4f} -i {N}/mz/{vc}.mp4 -frames:v {n} -vf "{zf}scale=1080:1920:flags=lanczos,{GRADE},setsar=1" '
               f'-r 24000/1001 -an -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p')
        f = f'{N}/cache/' + hashlib.md5(cmd.encode()).hexdigest()[:16] + '.mp4'
        if not os.path.exists(f): sh(f'ffmpeg -nostdin -v error -y {cmd} {f}.tmp.mp4 && mv {f}.tmp.mp4 {f}')
        parts.append(f)
    # portada y logo final
    cov = cover(key, p, tmp)
    sh(f'ffmpeg -nostdin -v error -y -loop 1 -framerate 24000/1001 -i {cov} -frames:v {COVER_F} -c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/cover.mp4')
    endcard(tmp)
    open(f'{tmp}/v.txt', 'w').write(''.join(f"file '{q}'\n" for q in [f'{tmp}/cover.mp4'] + parts + [f'{tmp}/end.mp4']))
    sh(f'ffmpeg -nostdin -v error -y -f concat -safe 0 -i {tmp}/v.txt -c copy {tmp}/vid.mp4')
    NF = int(sh(f'ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 {tmp}/vid.mp4').strip())
    total = NF / FPS
    # 4) voz (muestra exacta), cada clip igualado en sonoridad
    meter = pyln.Meter(SR)
    gain = {}
    for c in sorted(set(x[1] for x in pieces)):
        ys = [aud(c)[int(s0 * SR):int(s1 * SR)] for (sj, pc, s0, s1, pt, en) in pieces if pc == c and not en]
        ys = np.concatenate(ys) if ys else np.zeros(1)
        L = meter.integrated_loudness(ys) if len(ys) > SR * 0.5 else float('nan')
        gain[c] = 10 ** ((-16 - L) / 20) if np.isfinite(L) else 1.0
    V = np.zeros(int(total * SR) + SR, np.float32); MOT = []
    for (sj, c, s0, s1, pt, en) in pieces:
        y = aud(c)[int(round(s0 * SR)):int(round(s1 * SR))].copy()
        if en:   # motor: a -17 LUFS propio (que suene fuerte pero sin tapar ni romper)
            Lm = meter.integrated_loudness(y); y *= 10 ** ((p.get('eng_lufs', -17) - Lm) / 20); MOT.append((pt, pt + s1 - s0))
            fi = int(0.02 * SR); fo = int(0.25 * SR)
        else:
            y *= gain[c]; fi = int(0.012 * SR); fo = int(0.03 * SR)
        y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo)
        o = int(round(pt * SR)); V[o:o + len(y)] += y
    V = V[:int(total * SR)]
    VV = V.copy()
    for (a, b) in MOT: VV[int(a * SR):int(b * SR)] = 0
    L = meter.integrated_loudness(VV); V *= 10 ** ((-17 - L) / 20)   # -17 mono = -14 LUFS en estereo
    # 5) musica
    M = music(p['music'], total)
    env = np.ones(len(V), np.float32)
    tt = np.arange(len(V)) / SR
    first = segT[0][0]; endc = T_end
    g_bed = 1.0; g_intro = 10 ** (7 / 20); g_end = 10 ** (9 / 20)
    env[:] = g_bed
    env[tt < first - 0.15] = g_intro
    m = (tt >= first - 0.15) & (tt < first + 0.25); env[m] = g_intro + (g_bed - g_intro) * (tt[m] - (first - 0.15)) / 0.4
    for (E0, E1) in MOT:
        FO = 0.5; HOLD = 0.25; FI = 1.5
        m = (tt >= E0 - FO) & (tt < E0); env[m] *= ((E0 - tt[m]) / FO) ** 2
        m = (tt >= E0) & (tt < E1 + HOLD); env[m] = 0
        m = (tt >= E1 + HOLD) & (tt < E1 + HOLD + FI); env[m] *= ((tt[m] - E1 - HOLD) / FI) ** 2
    m = (tt >= endc - 0.1) & (tt < endc + 0.35); env[m] = np.maximum(env[m], g_bed + (g_end - g_bed) * (tt[m] - endc + 0.1) / 0.45)
    env[tt >= endc + 0.35] = g_end
    m = tt > total - 0.9; env[m] *= ((total - tt[m]) / 0.9).clip(0, 1) ** 1.5
    mus = M[:len(V)] * env[:, None]
    mix = mus + V[:, None]
    print('voz', round(meter.integrated_loudness(V), 1), 'LUFS; musica bajo la voz', round(meter.integrated_loudness(mus[int(first * SR):int(endc * SR)]), 1),
          'LUFS; mezcla', round(meter.integrated_loudness(mix), 1), 'LUFS, pico', round(20 * np.log10(np.max(np.abs(mix))), 2), 'dBFS')
    wavfile.write(f'{tmp}/mix.wav', SR, mix.astype(np.float32))
    # 6) subtitulos
    subs = sub_tokens(key, p, pieces)
    ass = f'{tmp}/s.ass'; write_ass(ass, subs, p, T_end)
    sh(f'ffmpeg -nostdin -v error -y -i {tmp}/vid.mp4 -i {tmp}/mix.wav -vf "ass={ass}" -map 0:v -map 1:a -af "alimiter=limit=0.89:level=disabled:attack=3:release=60" -c:v libx264 -crf 20 -maxrate 14M -bufsize 28M -preset slow -pix_fmt yuv420p '
       f'-colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 24000/1001 -c:a aac -b:a 192k -ar 48000 -movflags +faststart {out}')
    json.dump(dict(pieces=pieces, vp=vp, segT=segT, mot=MOT), open(f'{tmp}/timeline.json', 'w'))
    print(out, round(total, 2), 's', NF, 'cuadros')

def music(name, total):
    # vista previa de 30 s: toca start->b, salta a 'a' (mismo punto musical, buscado por cromagrama) y sigue; si hace falta repite
    cfg = MUS[name]
    sr, x = wavfile.read(f'{N}/mus/{name}.wav'); x = x.astype(np.float32) / 32768
    s0 = cfg.get('start', 0.0); a, b = cfg['loop']; xf = int(0.03 * SR); need = (total + 0.6) * SR
    def join(y, z):
        w = np.linspace(0, 1, xf)[:, None]
        return np.concatenate([y[:-xf], y[-xf:] * (1 - w) + z[:xf] * w, z[xf:]])
    y = x[int(s0 * SR):]
    if len(y) < need:
        y = x[int(s0 * SR):int(b * SR)]
        while len(y) + len(x) - int(a * SR) < need: y = join(y, x[int(a * SR):int(b * SR)])
        y = join(y, x[int(a * SR):])
    y = y[:int(total * SR) + SR].copy()
    # emparejar el volumen a lo largo del tema (la cama no tiene que crecer debajo de la voz)
    h = SR // 2; n = len(y) // h; r = np.sqrt(np.mean(y[:n * h].reshape(n, h, 2) ** 2, axis=(1, 2))) + 1e-6
    k = 7; rs = np.convolve(np.pad(r, (k // 2, k // 2), mode='edge'), np.ones(k) / k, mode='valid')
    gdb = np.clip(-20 * np.log10(rs / np.median(rs)) * cfg.get('flat', 0.8), -8, 4)
    g = np.interp(np.arange(len(y)), np.arange(n) * h + h / 2, 10 ** (gdb / 20)).astype(np.float32)
    y *= g[:, None]
    meter = pyln.Meter(SR); L = meter.integrated_loudness(y[:int(total * SR)])
    y *= 10 ** ((cfg.get('lufs', -33) - L) / 20)
    fi = int(0.2 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]
    return y
MUS = {
    'linus': dict(start=0.0, loop=(3.889, 18.599), lufs=-32),     # Vince Guaraldi Trio, Linus and Lucy (Deezer 104271082)
    'bookert': dict(start=0.0, loop=(5.689, 17.903), lufs=-32),   # Booker T. & the M.G.'s, Jingle Bells (Deezer 677933)
    'sarajevo': dict(start=0.0, loop=(2.763, 14.408), lufs=-32),  # Trans-Siberian Orchestra, Christmas Eve / Sarajevo 12/24 (Deezer 14615458)
}

# ---------- subtitulos ----------
FIX = {'mira': 'mirá', 'buscas': 'buscás', 'llevas': 'llevás', 'gastideslizante': 'antideslizante', 'isafranco': 'Isa Franco',
       'quasa': 'Quasar', 'pensa': 'pensá', 'quédate': 'quedate', 'déjanos': 'dejanos', 'retiras': 'retirás', 'esto': 'este',
       'discos': 'disco', 'como': 'cómo', 'mirá': 'mirá'}
FILLER = {'bueno'}
SEQ = [(('buscar', 'la'), 'buscarla'), (('4', 'millones', 'y', 'medio'), '4 millones y medio'), (('4', 'millones', 'y', '100', 'mil', 'pesos'), '4.100.000 pesos'),
       (('4', 'millones', '100', 'mil', 'pesos'), '4.100.000 pesos'), (('2', 'millones'), '2 millones')]
def clean(w):
    w = w.strip(); q0 = w.startswith('¿'); q1 = w.rstrip('.,').endswith('?')
    w = re.sub(r'^[¿¡"…]+|[,.¿?¡!:;"…]+$', '', w)
    return ('¿' if q0 else '') + w + ('?' if q1 else '')
def sub_tokens(key, p, pieces):
    toks = []
    for si, (c, a0, a1, vis, o) in enumerate(p['segs']):
        e = o.get('eng'); hi = a1 if e is None else (a0 if e is True else float(e))
        P_ = [(s0, s1, pt) for (sj, pc, s0, s1, pt, en) in pieces if sj == si and not en]
        if not P_: continue
        W = words(c)
        U = []   # unir numeros: '1' '.930' '.000' -> '1.930.000'
        for (a, b, w, pr) in W:
            w = w.strip()
            if U and re.match(r'^\.\d{3}', w): U[-1] = (U[-1][0], b, U[-1][2] + w, pr)
            else: U.append((a, b, w, pr))
        for (a, b, w, pr) in U:
            mid = (a + b) / 2
            if not (a0 <= mid < hi): continue
            # pieza que contiene el centro de la palabra, o la mas cercana
            best = min(P_, key=lambda q: 0 if q[0] <= mid < q[1] else min(abs(mid - q[0]), abs(mid - q[1])))
            s0, s1, pt = best
            aa = min(max(a, s0), s1 - 0.08); bb = max(min(b, s1), aa + 0.08)
            toks.append([clean(w), pt + aa - s0, pt + bb - s0, bool(re.search(r'[.?!,]$', w))])
        if toks: toks[-1][3] = True     # fin de segmento = fin de frase
    toks.sort(key=lambda x: x[1])
    # mid-phrase override: 'como' solo se corrige a 'cómo' en 'escuchá cómo suena' / 'como verás' queda 'como'
    out = []; i = 0
    while i < len(toks):
        low = [x[0].lower() for x in toks[i:i + 6]]
        hit = None
        for seq, rep in SEQ:
            if tuple(low[:len(seq)]) == seq: hit = (seq, rep); break
        if hit:
            seq, rep = hit; out.append([rep, toks[i][1], toks[i + len(seq) - 1][2], toks[i + len(seq) - 1][3]]); i += len(seq); continue
        w = toks[i][0]; lw = w.lower().strip('¿?')
        if lw in FILLER: i += 1; continue
        if lw == 'como' and not (i > 0 and toks[i - 1][0].lower() in ('escuchá', 'escucha')): pass
        elif lw in FIX: w = FIX[lw]
        out.append([w, toks[i][1], toks[i][2], toks[i][3]]); i += 1
    return out
FUNC = {'y', 'de', 'la', 'en', 'con', 'que', 'un', 'una', 'el', 'te', 'tu', 'por', 'para', 'los', 'las', 'a', 'al', 'es', 'lo', 'mi', 'su', 'si', 'del', 'le', 'les', 'muy', 'más', 'tan', 'pero', 'como', 'cómo', 'o', 'esta', 'este', 'tus'}
def group_cost(g, gap=0.0):
    txt = ' '.join(x[0] for x in g); n = len(g); ch = len(txt)
    if n > 1 and (ch > 20 or n > 4 or (n == 4 and ch > 18)): return 1e9
    c = 1.0 + (20 - min(ch, 20)) / 20 * 0.6
    last = g[-1][0].lower(); prev = g[-2][0].lower() if n > 1 else ''
    if n > 1 and last in FUNC and not (prev, last) == ('así', 'que'): c += 4
    if n > 1 and last == 'no' and prev != 'si': c += 4
    if n == 1 and ' ' not in g[0][0] and len(g[0][0]) < 7: c += 1.5
    if gap > 0.12: c -= 0.8      # la frase respira ahi: buen lugar para cortar
    if g[-1][2] - g[0][1] < 0.25: c += 3   # un grupo que dura menos de 0.25 s no se llega a leer
    return c
def write_ass(path, subs, p, tmax=1e9):
    # frases: corte en puntuacion o pausa > 0.3 s; dentro de cada frase, grupos de 1-4 palabras (<= 20 letras) por programacion dinamica
    phrases = []; ph = []
    for w in subs:
        if ph and (ph[-1][3] or w[1] - ph[-1][2] > 0.30): phrases.append(ph); ph = []
        ph.append(w)
    if ph: phrases.append(ph)
    groups = []
    for ph in phrases:
        n = len(ph); best = [0.0] + [1e18] * n; prev = [0] * (n + 1)
        for j in range(1, n + 1):
            for i in range(max(0, j - 4), j):
                c = best[i] + group_cost(ph[i:j], (ph[j][1] - ph[j - 1][2]) if j < n else 1.0)
                if c < best[j]: best[j] = c; prev[j] = i
        cut = []; j = n
        while j > 0: cut.append((prev[j], j)); j = prev[j]
        for (i, j) in reversed(cut): groups.append(ph[i:j])
    def ts(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           f"Style: S,Barlow,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,6,2,2,60,60,{p.get('mv', 760)},1\n\n[Events]\n"
           "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")
    ev = ''
    for gi, g in enumerate(groups):
        nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else 1e9
        for i, w in enumerate(g):
            en = g[i + 1][1] if i + 1 < len(g) else min(w[2] + 0.18, nxt - 0.02, tmax - 0.02)
            txt = ' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if j == i else x[0].upper()) for j, x in enumerate(g))
            ev += f"Dialogue: 0,{ts(w[1])},{ts(en)},S,,0,0,0,,{txt}\n"
    open(path, 'w').write(hdr + ev)
    print(' | '.join(' '.join(x[0] for x in g) for g in groups))

# ---------- portada y logo ----------
def cover(key, p, tmp):
    cf = p.get('cover')
    if not cf: return None
    c, ct, cy = cf
    sh(f'ffmpeg -nostdin -v error -y -ss {ct} -i {N}/raw/{c}.mp4 -frames:v 1 -vf "scale=1080:1920:flags=lanczos,{GRADE}" {tmp}/cover_raw.png')
    im = title_img(Image.open(f'{tmp}/cover_raw.png'), cy, *p['title'])
    im.save(f'{tmp}/cover.png'); return f'{tmp}/cover.png'
def title_img(im, cy, small, big, maxw=900):
    im = im.convert('RGBA')
    s1 = 150
    while ImageFont.truetype(FD + 'barlow-condensed-Black.ttf', s1).getlength(big) > maxw: s1 -= 4
    fb = ImageFont.truetype(FD + 'barlow-condensed-Black.ttf', s1)
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).text((540, cy), big, font=fb, fill=255, anchor='mm')
    bb = mask.getbbox(); H = bb[3] - bb[1]
    shm = mask.transform(im.size, Image.AFFINE, (1, 0, -3, 0, 1, -5)).filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.35))
    im = Image.composite(Image.new('RGBA', im.size, (0, 0, 0, 255)), im, shm)
    edge = mask.filter(ImageFilter.MaxFilter(5)); im = Image.composite(Image.new('RGBA', im.size, (255, 255, 255, 255)), im, edge)
    grad = Image.new('RGBA', im.size); gd = ImageDraw.Draw(grad); top = (255, 96, 78); bot = (190, 18, 26)
    for y in range(bb[1], bb[3] + 1):
        t = (y - bb[1]) / max(H, 1); gd.line([(0, y), (1080, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    im.paste(grad, (0, 0), mask)
    # linea chica espaciada arriba (KELLER) con sombra suave
    fs = ImageFont.truetype(FD + 'barlow-condensed-SemiBold.ttf', 56); sp = 14
    tw = sum(fs.getlength(ch) + sp for ch in small) - sp; x0 = 540 - tw / 2; y = bb[1] - 34
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = x0
    for ch in small: d.text((x, y), ch, font=fs, fill='white', anchor='ls'); x += fs.getlength(ch) + sp
    ly = y - 19; d.line([(x0 - 170, ly), (x0 - 36, ly)], fill=(255, 255, 255, 255), width=3); d.line([(x0 + tw + 36, ly), (x0 + tw + 170, ly)], fill=(255, 255, 255, 255), width=3)
    sha = lay.split()[3].filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.45))
    im = Image.composite(Image.new('RGBA', im.size, (0, 0, 0, 255)), im, sha); im.alpha_composite(lay)
    return im.convert('RGB')
def endcard(tmp):
    lg = Image.open('/home/user/cy/logo/isafranco-logo-color.png').convert('RGB').crop((23, 711, 921, 902)); w = 860
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    bg = Image.new('RGB', (1080, 1920), (255, 255, 255)); bg.paste(lg, ((1080 - w) // 2, (1920 - lg.height) // 2)); bg.save(f'{tmp}/end.png')
    sh(f'ffmpeg -nostdin -v error -y -loop 1 -framerate 24000/1001 -i {tmp}/end.png -frames:v {END_F} -vf "zoompan=z=\'1.0+0.015*on/24\':d=1:s=1080x1920:fps=24000/1001,fade=t=in:d=0.25:color=white" '
       f'-c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/end.mp4')

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
