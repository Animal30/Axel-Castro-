# José (dueño de Isa Franco, 86 años) hablando a cámara - 3 videos (Nahuel 16-12 19:22).
# Base: /home/user/vg/vg.py (piezas con cuadros exactos + transiciones numpy). Aca: EDL por frases con recorte
# automatico de silencios largos (corte en el minimo de energia), punch-in alternado en cada salto de la toma
# hablada, b-roll que tapa frases enteras, subtitulos Barlow con palabra activa roja debajo del menton,
# musica con sidechain debajo de la voz, portada 0.5 s al inicio y logo color de Isa Franco al final.
import json, re, os, sys, subprocess
import numpy as np
sys.path.insert(0, '/home/user/vg')
import vg
from vg import sh, FPS, W, H
J = '/home/user/jf'
EXO = '/home/user/loc/raw/Exotic 150/dji_export_20261211_'
CYG = '/home/user/cy/raw/dji_export_20261211_'
IFR = '/home/user/if/raw/dji_export_20261201_'
SRC = {**{f'c{i}': f'{J}/raw/c{i}.mp4' for i in range(1, 8)},
       'ex07': EXO + '152016_1797171444609_editor.mp4', 'ex08': EXO + '152040_1797171430488_editor.mp4',
       'ex09': EXO + '152156_1797171422070_editor.mp4', 'ex11': EXO + '152512_1797171386673_editor.mp4',
       'cy02': CYG + '145522_1797171865034_editor.mp4', 'cy05': CYG + '145608_1797171828442_editor.mp4',
       'cy06': CYG + '145620_1797171817466_editor.mp4', 'cy08': CYG + '145710_1797171798803_editor.mp4',
       'cy09': CYG + '145730_1797171788795_editor.mp4', 'cy10': CYG + '145744_1797171779402_editor.mp4',
       'cy12': CYG + '150112_1797171745354_editor.mp4',
       'i1': IFR + '164011_1796154011963_editor.mp4', 'i2': IFR + '164048_1796154048640_editor.mp4',
       'i8': IFR + '164302_1796154182689_editor.mp4', 'i13': IFR + '164748_1796154468400_editor.mp4', 'i14': IFR + '164759_1796154479521_editor.mp4',
       # Keller (Nahuel 16-12 20:30): Crono Full 110 y Miracle 150 de estudio (logo IsaFranco quitado con kel_clean.py),
       # Miracle 150 al aire libre (solo tramos sin texto: 0-0.8, 4.95-7.3, 11.7-13.5), Exotic y Sygnus del local nuevo
       'cf': f'{J}/kel/clean/cf.mp4', 'ms': f'{J}/kel/clean/ms.mp4', 'mo': '/home/user/loc/raw/Miracle 150/Miracle 150 todos los colores',
       'e19': EXO + '151432_1797171595775_editor.mp4', 'cy13': CYG + '150300_1797171728849_editor.mp4',
       # Exotic hechas con IA (Drive carpeta Keller Exotic 150 Scooter): estudio de colores (logo IsaFranco arriba: recortar) y bajo el agua
       'xa': f'{J}/kel/ai/ex_ai1.mov', 'xu': f'{J}/kel/ai/ex_ai2.mov',
       # Sygnus 150 hecha con IA (Higgsfield 17-12, a partir de nuestra toma real 150112 @3 s): foto de estudio, clip quieto de 3 s
       'cg': f'{J}/kel/cyg/cg.mp4'}
vg.src = lambda k: f'"{SRC[k]}"'
COVER = 0.5; END = 2.4; GAPMAX = 0.42; KEEP = 0.13; Z2 = 1.13
_orig_render = vg.render
def render(p, out):
    if p['kind'] == 'talk':
        z = p.get('z', 1.0); n = p['n'] + p.get('pre', 0) + p.get('post', 0)
        crop = f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.30," if z != 1.0 else ''
        # tpad: si el clip se termina antes (cuadros extra del fundido al logo), repite el ultimo cuadro
        sh(f'ffmpeg -v error -y -ss {p["t"]:.4f} -i {vg.src(p["k"])} -vf "{crop}scale={W}:{H}:flags=lanczos,fps={FPS},{vg.VF},tpad=stop=30:stop_mode=clone" -an -frames:v {n} -c:v libx264 -crf 10 -preset fast -pix_fmt yuv420p {out}')
        return out
    return _orig_render(p, out)
vg.render = render

_pcm = {}
def pcm(k):
    if k not in _pcm:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC[k], '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        _pcm[k] = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    return _pcm[k]
def snap(k, t, lo, hi):
    """punto de corte = minimo de energia (ventanas de 10 ms) dentro de [lo, hi] (t si lo>=hi)"""
    if hi - lo < 0.006: return round(float(t), 4)
    a = pcm(k); sr = 16000; w = 160; best = t; bv = 1e9
    for c in np.arange(lo, hi + 1e-6, 0.005):
        i = int(c * sr)
        if i - w < 0 or i + w > len(a): continue
        v = float(np.mean(a[i - w // 2:i + w // 2] ** 2))
        if v < bv * 0.85: bv = v; best = c
    return round(float(best), 4)
_tx = {}
def words(k):
    if k not in _tx: _tx[k] = [x for x in json.load(open(f'{J}/tx/{k}.json'))['words'] if x['type'] == 'word']
    return _tx[k]

def plan(PH):
    """PH: lista de frases (clip, t_inicio_primera_palabra, t_fin_ultima_palabra, pic[, opciones]).
    opciones: pre/post (aire al inicio/fin de la frase), cut=[(a,b)] palabras a sacar (tartamudeos, muletillas).
    Los silencios internos > GAPMAX se recortan dejando ~0.26 s. Devuelve [clip, s, e, frase]."""
    subs = []
    for pi, ph in enumerate(PH):
        k, w0, w1, pic = ph[:4]; opt = ph[4] if len(ph) > 4 else {}
        allw = words(k)
        ws = [x for x in allw if x['start'] >= w0 - 0.03 and x['end'] <= w1 + 0.03]
        ws = [x for x in ws if not any(a <= x['start'] < b for a, b in opt.get('cut', []))]
        def nb(x, d):
            i = allw.index(x) + d; return allw[i] if 0 <= i < len(allw) else None
        def cut_after(x, keep):
            hi = x['end'] + keep; n = nb(x, 1)
            if n: hi = min(hi, n['start'] - 0.03)
            return snap(k, hi, max(hi - 0.04, x['end'] + 0.02), hi)
        def cut_before(x, keep):
            lo = x['start'] - keep; p = nb(x, -1)
            if p: lo = max(lo, p['end'] + 0.03)
            return snap(k, lo, lo, min(lo + 0.04, x['start'] - 0.02))
        cur = opt['start'] if 'start' in opt else cut_before(ws[0], opt.get('pre', 0.12))
        for a, b in zip(ws, ws[1:]):
            forced = nb(a, 1) is not b      # hay palabras sacadas en el medio
            if b['start'] - a['end'] > GAPMAX or forced:
                subs.append((k, cur, cut_after(a, 0.12), pi)); cur = cut_before(b, 0.14)
        subs.append((k, cur, opt['end'] if 'end' in opt else cut_after(ws[-1], opt.get('post', 0.16)), pi))
    xs = []                                     # xcut=[(a,b)]: corte dentro de una palabra (ej. 'estaba' -> 'está')
    for k, s, e, pi in subs:
        o = PH[pi][4] if len(PH[pi]) > 4 else {}
        for a, b in sorted(o.get('xcut', [])):
            if s < a and b < e:
                xs.append((k, s, a, pi)); s = b
                for x in words(k):
                    if a <= x['start'] < b: x['start'] = b
        xs.append((k, s, e, pi))
    subs = xs
    out = []
    for k, s, e, pi in subs:
        if out and out[-1][0] == k and out[-1][2] - 0.25 <= s <= out[-1][2] + 0.02: s = out[-1][2]
        out.append([k, s, e, pi])
    return out

def build(name, PH, cover_png, mus, mus0, musl=-23.0, trans=None, fix=None, drop_from_subs=(), sub_groups=None, out=None):
    tmp = f'{J}/build/{name}'; os.makedirs(tmp, exist_ok=True); os.makedirs(J + '/out', exist_ok=True)
    SS = plan(PH)
    nf = vg.frames_from_times([COVER] + [e - s for _, s, e, _ in SS] + [END])
    sn = nf[1:-1]
    # contiguo con el anterior (audio sin corte)?
    cont = [i > 0 and SS[i][0] == SS[i - 1][0] and abs(SS[i][1] - SS[i - 1][2]) < 0.005 for i in range(len(SS))]
    # audio: tramos continuos unidos
    runs = []
    for i, (k, s, e, pi) in enumerate(SS):
        d = sn[i] / FPS
        if cont[i]: runs[-1]['d'] += d
        else: runs.append({'k': k, 's': s, 'd': d})
    # inicio real (en el clip) de cada subsegmento segun el audio unido
    st = []; ri = -1
    for i in range(len(SS)):
        if not cont[i]: ri += 1; t = runs[ri]['s']
        st.append(t); t += sn[i] / FPS
    # video
    pieces = [{'kind': 'still', 'png': cover_png, 'n': nf[0]}]
    z = 1.0; prev_talk = None; i = 0
    while i < len(SS):
        k, s, e, pi = SS[i]; pic = PH[pi][3]
        if pic is None:
            if prev_talk is not None and prev_talk[0] == k and not cont[i]: z = Z2 if z == 1.0 else 1.0
            elif prev_talk is not None and prev_talk[0] != k: z = 1.0
            pieces.append({'kind': 'talk', 'k': k, 't': st[i], 'n': sn[i], 'z': z}); prev_talk = (k, i); i += 1
        else:
            j = i; n = 0
            while j < len(SS) and SS[j][3] == pi: n += sn[j]; j += 1
            # pic = toma (k, t, sp[, crop]) o lista de tomas (k, t, sp, crop, hasta): cada una dura hasta el tiempo 'hasta'
            # del clip hablado (corte seco en el borde de palabra); la ultima llega al final de la frase
            shots = pic if isinstance(pic, list) else [pic]
            def off(T, i=i, j=j):
                f = 0
                for q in range(i, j):
                    s0 = st[q]; d = sn[q]
                    if T <= s0: return f
                    if T < s0 + d / FPS: return f + int(round((T - s0) * FPS))
                    f += d
                return f
            cuts = [off(b[4]) for b in shots[:-1]] + [n]; prev = 0
            for q, b in enumerate(shots):
                pieces.append({'kind': 'broll', 'k': b[0], 't': b[1], 'sp': b[2], 'n': cuts[q] - prev,
                               'crop': b[3] if len(b) > 3 and b[3] else '', 'sub': q > 0})
                prev = cuts[q]
            i = j
    pieces.append({'kind': 'end', 'n': nf[-1]})
    tr = [None] * (len(pieces) - 1)
    for a in range(1, len(pieces) - 2):
        if pieces[a]['kind'] == 'broll' and pieces[a + 1]['kind'] == 'broll' and not pieces[a + 1].get('sub'): tr[a] = ('dissolve', 6)
    for a, kind in (trans or {}).items(): tr[a] = kind
    tr[-1] = ('dissolve', 8)
    print('piezas:', ' | '.join(f"{p['kind'][0]}:{p.get('k','')}{'@'+str(p.get('z')) if p.get('z',1)!=1 else ''}:{p['n']}" for p in pieces))
    if not (os.environ.get('REUSEVID') and os.path.exists(f'{tmp}/vid.mp4')): vg.build_video(pieces, tr, tmp, f'{tmp}/vid.mp4')
    total = sum(nf) / FPS
    aud = []
    for j, r in enumerate(runs):
        fa = f'{tmp}/a{j}.wav'; d = r['d']
        sh(f'ffmpeg -v error -y -ss {r["s"]:.4f} -i {vg.src(r["k"])} -t {d:.4f} -vn -af "highpass=f=80,afade=t=in:d=0.012,afade=t=out:st={d-0.03:.4f}:d=0.03" -ar 48000 -ac 1 {fa}')
        aud.append(fa)
    open(f'{tmp}/a.txt', 'w').write(''.join(f"file '{p}'\n" for p in aud))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/a.txt -c copy {tmp}/voice_raw.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice_raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9,adelay={int(round(COVER*1000))}:all=1,apad=whole_dur={total:.3f}" -ar 48000 {tmp}/voice.wav')
    sh(f'ffmpeg -v error -y -ss {mus0:.3f} -i {mus} -t {total:.3f} -af "loudnorm=I={musl}:TP=-3,afade=t=in:d=0.25,afade=t=out:st={total-1.5:.3f}:d=1.5" -ar 48000 -ac 2 {tmp}/bed.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice.wav -i {tmp}/bed.wav -filter_complex "[1:a][0:a]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=350[b];[0:a][b]amix=inputs=2:duration=first:normalize=0,alimiter=level_in=1.36:limit=0.84:level=disabled[a]" -map "[a]" -ar 48000 -c:a aac -b:a 192k {tmp}/mix.m4a')
    # ---- subtitulos ----
    off = COVER; L = []
    for i, (k, s, e, pi) in enumerate(SS):
        s0 = st[i]; s1 = s0 + sn[i] / FPS
        for x in words(k):
            if x['start'] >= s0 - 0.03 and x['start'] < s1 - 0.03:
                t = re.sub(r'[,.¿?¡!:;"…—]+', '', x['text']).strip()
                if t.lower() in drop_from_subs: continue
                L.append([t, x['start'] - s0 + off, min(x['end'], s1) - s0 + off])
        off += sn[i] / FPS
    for a, b in (fix or {}).items():           # correcciones de texto (palabra -> texto)
        for w in L:
            if w[0].lower() == a: w[0] = b
    groups = []; j = 0
    for gt in sub_groups:
        g = []
        while ' '.join(x[0].lower() for x in g) != gt.lower():
            if j >= len(L) or len(' '.join(x[0] for x in g)) > len(gt): raise SystemExit(f'subtitulo no coincide: {gt!r} vs {[x[0] for x in g]} (sigue {[x[0] for x in L[j:j+6]]})')
            g.append(L[j]); j += 1
        groups.append(g)
    if j != len(L): raise SystemExit(f'sobran palabras: {[x[0] for x in L[j:]]}')
    endcut = (sum(nf) - nf[-1] - 4) / FPS
    def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
    hdr = open('/home/user/sub1/s.ass').read().split('[Events]')[0].replace(',700,1', f",{os.environ.get('MV','760')},1") + "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    ev = ''
    for gi, g in enumerate(groups):
        nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else 1e9
        for i, w in enumerate(g):
            en = g[i + 1][1] if i + 1 < len(g) else min(w[2] + 0.25, nxt - 0.02, endcut)
            txt = ' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if jj == i else x[0].upper()) for jj, x in enumerate(g))
            ev += f"Dialogue: 0,{ts(w[1])},{ts(en)},S,,0,0,0,,{txt}\n"
    open(f'{tmp}/s.ass', 'w').write(hdr + ev)
    out = out or f'{J}/out/{name}.mp4'
    sh(f'ffmpeg -v error -y -i {tmp}/vid.mp4 -i {tmp}/mix.m4a -vf "ass={tmp}/s.ass" -map 0:v -map 1:a -c:v libx264 -crf {os.environ.get("CRF","20")} -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -t {total:.3f} -movflags +faststart {out}')
    json.dump({'SS': SS, 'st': st, 'sn': sn, 'nf': nf}, open(f'{tmp}/plan.json', 'w'))
    print(out, round(total, 2), 's', os.path.getsize(out) // 1024 // 1024, 'MB')
    print(' | '.join(' '.join(x[0] for x in g) for g in groups))
    return total

def timeline(PH):
    """para planear: tiempo de salida de cada frase"""
    SS = plan(PH); t = COVER; res = []
    for k, s, e, pi in SS:
        res.append((pi, k, s, e, round(t, 2))); t += e - s
    return res, t + END
