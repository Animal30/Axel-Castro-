# Voge 650 DSX - presentacion (Nahuel 15-12 17:46): sin silencios, b-roll segun lo que dice, transiciones whip entre b-rolls,
# subtitulos Barlow con la palabra activa en rojo debajo del menton, portada con el titulo arriba de su cabeza, Masego bajita de fondo,
# logo color de Isa Franco al final.
# v2 (Nahuel 15-12 19:17): arranca hablando apenas termina la portada (sin la subida de camara muda), musica 2 dB mas baja,
# v3 (Nahuel 15-12 19:37): portada = el momento exacto de su captura (0:12.200 del video = m14 cuadro 487), entera,
# con VOGE 650 DSX 150 px justo arriba de su cabeza (ver cov.py). Lo demas igual a v2. Fuente: Drive 1W1orWFMpnE79e6x91IjCyuXw70naBOnd (m01-m12 b-roll, m13-m16 Nahuel hablando).
import json, re, os, sys
sys.path.insert(0, '/home/user/vg')
import vg
from vg import sh, FPS
B = '/home/user/vg'; tmp = B + '/tp'; os.makedirs(tmp, exist_ok=True); os.makedirs(B + '/out', exist_ok=True)
COVER = 0.5; END = 2.4
# (clip de audio, a0, a1, modo, video)  modo: 'v' voz, 's' sin voz (solo musica); video: None = imagen propia del clip, (clip, t, vel) = b-roll
SEG = [('m13', 1.00, 5.15, 'v', None),                  # gancho: si estas buscando una moto para salir de la rutina...
       ('m14', 0.55, 4.12, 'v', None),                  # esta es una Voge 650 DSX, una trail pensada
       ('m14', 4.12, 5.44, 'v', ('m03', 0.80, 1.0, 'crop=1728:3072:216:768,')),  # para quienes buscan comodidad -> asiento (recorte abajo: sin la calle con gente)
       ('m14', 5.44, 6.06, 'v', ('m02', 5.45, 1.0, 'crop=1728:3072:400:384,')),  # versatilidad y -> lateral con parrillas (recorte: sin el hombre sentado en la vidriera)
       ('m14', 6.06, 6.84, 'v', ('m08', 0.00, 1.0)),    # potencia -> escape
       ('m14', 6.84, 8.14, 'v', None),                  # tanto en ciudad como en ruta (plano abierto)
       ('m15', 0.22, 3.80, 'v', ('m12', 0.00, 0.55)),   # motor monocilindrico de 650 cc -> tapa del motor VOGE en camara lenta
       ('m15', 3.92, 5.10, 'v', ('m05', 0.00, 1.0)),    # refrigeracion liquida -> cubierta y radiador
       ('m15', 5.26, 9.16, 'v', ('m07', 0.00, 1.0)),    # (bueno) control ABS, freno de disco en ambas ruedas -> disco + abre a las dos ruedas
       ('m15', 9.42, 10.43, 'v', ('m06', 0.30, 1.0)),   # pantalla digital -> tablero (sin 'y ademas')
       ('m15', 11.18, 14.02, 'v', None),                # el punto bueno de esta moto es que tiene una configuracion especial
       ('m15', 14.28, 16.30, 'v', ('m11', 1.80, 0.75)), # para disfrutar de caminos que no sean de asfalto -> cubierta de tacos desde abajo
       ('m16', 0.48, 7.25, 'v', None)]                  # modelo 2024, 4.500 km, consultame
WHIP = {(2, 3): 'whip-left', (3, 4): 'whip-left', (6, 7): 'whip-left', (7, 8): 'whip-left', (8, 9): 'whip-left'}
NT = 8
nf = vg.frames_from_times([COVER] + [a1 - a0 for _, a0, a1, _, _ in SEG] + [END])
segn = nf[1:-1]
# audio: tramos contiguos del mismo clip se unen (sin fundidos en el medio de una palabra)
runs = []
for i, (k, a0, a1, mode, _) in enumerate(SEG):
    d = segn[i] / FPS
    if runs and runs[-1]['k'] == k and abs(runs[-1]['a0'] + runs[-1]['d'] - a0) < 0.02 and runs[-1]['mode'] == mode:
        runs[-1]['d'] += d; runs[-1]['segs'].append(i)
    else: runs.append({'k': k, 'a0': a0, 'd': d, 'mode': mode, 'segs': [i]})
# inicio exacto (en el clip) de cada segmento segun el audio unido
seg_a0 = {}
for r in runs:
    t = r['a0']
    for i in r['segs']: seg_a0[i] = t; t += segn[i] / FPS
GAIN = {'m13': 0.0, 'm14': 0.0, 'm15': 0.0, 'm16': 0.0}
def build(out):
    pieces = [{'kind': 'still', 'png': B + '/cov/portada-presentacion.png', 'n': nf[0]}]
    for i, (k, a0, a1, mode, pic) in enumerate(SEG):
        if pic is None: pieces.append({'kind': 'talk', 'k': k, 't': seg_a0[i], 'n': segn[i]})
        else: pieces.append({'kind': 'broll', 'k': pic[0], 't': pic[1], 'sp': pic[2], 'n': segn[i], 'crop': pic[3] if len(pic) > 3 else ''})
    pieces.append({'kind': 'end', 'n': nf[-1]})
    tr = [None] * (len(pieces) - 1)
    for (a, b), kind in WHIP.items(): tr[a + 1] = (kind, NT)   # +1 por la portada
    tr[-1] = ('dissolve', 8)
    if not (os.environ.get('REUSEVID') and os.path.exists(f'{tmp}/vid.mp4')): vg.build_video(pieces, tr, tmp, f'{tmp}/vid.mp4')
    total = sum(nf) / FPS
    aud = []
    for j, r in enumerate(runs):
        fa = f'{tmp}/a{j}.wav'; d = r['d']
        if r['mode'] == 's': sh(f'ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t {d:.4f} {fa}')
        else: sh(f'ffmpeg -v error -y -ss {r["a0"]:.4f} -i {vg.src(r["k"])} -t {d:.4f} -vn -af "highpass=f=90,volume={GAIN[r["k"]]}dB,afade=t=in:d=0.015,afade=t=out:st={d-0.04:.4f}:d=0.04" -ar 48000 -ac 1 {fa}')
        aud.append(fa)
    open(f'{tmp}/a.txt', 'w').write(''.join(f"file '{p}'\n" for p in aud))
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/a.txt -c copy {tmp}/voice_raw.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice_raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9,adelay={int(round(COVER*1000))}:all=1,apad=whole_dur={total:.3f}" {tmp}/voice.wav')
    # musica: Masego 'Unhinged' (upload 2e563d51) desde 31.04 s (la parte que le gusto en la Benelli v5), bajita debajo de la voz
    MUS = os.environ.get('MUS', '/home/user/bn/mus/unhinged.wav'); MUS0 = float(os.environ.get('MUS0', '31.04')); MUSL = float(os.environ.get('MUSL', '-23'))
    H0 = COVER + (segn[0] / FPS if SEG[0][3] == 's' else 0.15); IG = 10 ** (float(os.environ.get('INTRODB', '3')) / 20)
    env = f"if(lt(t,{H0-0.3:.3f}),{IG:.4f},if(lt(t,{H0:.3f}),{IG:.4f}-(t-{H0-0.3:.3f})*{(IG-1)/0.3:.4f},1))"
    sh(f'ffmpeg -v error -y -ss {MUS0} -i {MUS} -t {total:.3f} -af "loudnorm=I={MUSL}:TP=-3,afade=t=in:d=0.3,afade=t=out:st={total-1.4:.3f}:d=1.4,volume=eval=frame:volume=\'{env}\'" -ar 48000 -ac 2 {tmp}/bed.wav')
    sh(f'ffmpeg -v error -y -i {tmp}/voice.wav -i {tmp}/bed.wav -filter_complex "[1:a][0:a]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=350[b];[0:a][b]amix=inputs=2:duration=first:normalize=0,alimiter=level_in=1.36:limit=0.84:level=disabled[a]" -map "[a]" -ar 48000 -c:a aac -b:a 192k {tmp}/mix.m4a')
    # subtitulos
    off = COVER; subs = []
    for i, (k, a0, a1, mode, _) in enumerate(SEG):
        s0 = seg_a0[i]; s1 = s0 + segn[i] / FPS
        if mode == 's': off += segn[i] / FPS; continue
        J = json.load(open(f'/home/user/mt/tx/{k}.json'))
        ws = [x for x in J['words'] if x.get('type') == 'word' and x['start'] >= s0 - 0.05 and x['start'] < s1 - 0.02]
        L = []
        for x in ws:
            if k == 'm15' and abs(x['start'] - 5.34) < 0.02: continue          # muletilla 'Bueno' (queda en el audio)
            L.append((re.sub(r'[,.¿?¡!:;"…—\-]+', '', x['text']).strip(), x['start'] - s0 + off, x['end'] - s0 + off, bool(re.search(r'[,.?!]$', x['text']))))
        if L: L[-1] = L[-1][:3] + (True,)
        j = 0
        while j < len(L):
            s = [x[0].lower() for x in L[j:j + 4]]
            if s[:4] == ['seiscientos', 'cincuenta', 'centímetros', 'cúbicos']: subs.append(('650 centímetros cúbicos', L[j][1], L[j + 3][2], L[j + 3][3])); j += 4; continue
            if s[:4] == ['cuatro', 'mil', 'quinientos', 'kilómetros']: subs.append(('4.500 kilómetros', L[j][1], L[j + 3][2], L[j + 3][3])); j += 4; continue
            if s[:3] == ['voge', '650', 'dsx']: subs.append(('Voge 650 DSX', L[j][1], L[j + 2][2], L[j + 2][3])); j += 3; continue
            subs.append(L[j]); j += 1
        off += segn[i] / FPS
    # grupos fijos (revisados a mano): "y" con la palabra siguiente, numero junto a su unidad, sin cortar "nuevos caminos"
    GR = ['si estás buscando', 'una moto', 'para salir', 'de la rutina', 'y buscar', 'nuevos caminos', 'prestale atención', 'a esto',
          'esta es', 'una voge 650 dsx', 'una trail pensada', 'para quienes buscan', 'comodidad', 'versatilidad', 'y potencia', 'tanto en ciudad', 'como en ruta',
          'cuenta con un motor', 'monocilíndrico de', '650 centímetros cúbicos', 'refrigeración líquida', 'tiene control abs', 'al igual que', 'freno de disco',
          'en ambas ruedas', 'pantalla digital', 'el punto bueno', 'de esta moto', 'es que tiene', 'una configuración', 'especial', 'para disfrutar', 'de caminos',
          'que no sean', 'de asfalto', 'este es un modelo', 'del año 2024', 'y tiene tan solo', '4.500 kilómetros', 'así que si', 'te gustó', 'esta moto',
          'no dudes', 'en consultarme']
    groups = []; j = 0
    for gt in GR:
        g = []
        while ' '.join(x[0].lower() for x in g) != gt:
            if j >= len(subs) or len(' '.join(x[0] for x in g)) > len(gt): raise SystemExit(f'subtitulo no coincide: {gt!r} vs {[x[0] for x in g]}')
            g.append(subs[j]); j += 1
        groups.append(g)
    if j != len(subs): raise SystemExit(f'sobran palabras: {[x[0] for x in subs[j:]]}')
    FS = {'650 centímetros cúbicos': 74}
    endcut = (sum(nf) - nf[-1] - 4) / FPS     # el ultimo subtitulo se va antes del fundido al logo
    def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
    hdr = open('/home/user/sub1/s.ass').read().split('[Events]')[0].replace(',700,1', f",{os.environ.get('MV','760')},1") + "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    ev = ''
    for gi, g in enumerate(groups):
        nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else 1e9
        for i, w in enumerate(g):
            en = g[i + 1][1] if i + 1 < len(g) else min(w[2] + 0.15, nxt - 0.02, endcut)
            fs = FS.get(' '.join(x[0].lower() for x in g)); pre = f'{{\\fs{fs}}}' if fs else ''
            txt = pre + ' '.join((f"{{\\c&H463BFB&}}{x[0].upper()}{{\\c&HFFFFFF&}}" if j == i else x[0].upper()) for j, x in enumerate(g))
            ev += f"Dialogue: 0,{ts(w[1])},{ts(en)},S,,0,0,0,,{txt}\n"
    open(f'{tmp}/s.ass', 'w').write(hdr + ev)
    sh(f'ffmpeg -v error -y -i {tmp}/vid.mp4 -i {tmp}/mix.m4a -vf "ass={tmp}/s.ass" -map 0:v -map 1:a -c:v libx264 -crf {os.environ.get("CRF","20")} -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -t {total:.3f} -movflags +faststart {out}')
    print(out, round(total, 2), 's'); print(' | '.join(' '.join(x[0] for x in g) for g in groups))
if __name__ == '__main__':
    build(sys.argv[1])
