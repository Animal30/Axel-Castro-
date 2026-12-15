# Voge 650 DSX - showcase (Nahuel 15-12 17:46: "fijate tu que queda mejor", ni Vento ni Sweet Dreams como la Benelli).
# Musica: Kanye West 'Flashing Lights' (upload cc63d54e), entra a los 24.565 s del archivo para que el golpe fuerte del tema
# (27.065 s) caiga en el primer cambio de toma; cortes cada 2 tiempos (90.5 bpm, 0.663 s) con transiciones whip/zoom en el tiempo.
# Orden: frente 3/4 -> frente -> lateral -> detalles -> rueda trasera -> cola al final. Sin gente (detector + revision a ojo).
import os, sys
sys.path.insert(0, '/home/user/vg')
import vg
from vg import sh, FPS
B = '/home/user/vg'; tmp = B + '/ts'; os.makedirs(tmp, exist_ok=True)
BEAT = 0.663; DROP = 27.065; COVER = 0.5; OPEN = 2.0; END = 2.4
SONG = '/home/user/mt/mus/fl.wav'; S0 = DROP - COVER - OPEN
# (clip, inicio, velocidad, tiempos)
SH = [('m04', 4.00, 1.0, None),   # apertura: 3/4 de frente con el cartel de Isa Franco (intro tranquila del tema)
      ('m01', 0.20, 1.0, 2),      # GOLPE: de frente con el faro LED
      ('m07', 3.00, 1.0, 2),      # perfil completo desde abajo con arboles y cielo
      ('m02', 5.25, 0.9, 2),      # lateral: asiento, parrillas, vidriera (recortado: sin el hombre sentado adentro; termina antes de que entre Nahuel a 6.6)
      ('m12', 0.00, 1.0, 2),      # tapa del motor VOGE
      ('m03', 1.00, 1.0, 2),      # asiento -> tanque
      ('m06', 0.00, 1.0, 2),      # tablero TFT
      ('m08', 0.00, 1.0, 2),      # escape
      ('m05', 5.15, 1.0, 2),      # rueda trasera con tacos
      ('m02', 8.75, 0.64, 2)]     # cola con la patente (al final)
TR = [None, ('zoomflash', 8), ('whip-left', 8), ('whip-left', 8), ('zoom', 8), ('whip-up', 8), ('whip-left', 8), ('zoom', 8),
      ('whip-left', 8), ('whip-left', 8), ('dissolve', 10)]
def build(out):
    durs = [COVER, OPEN] + [nb * BEAT for (_, _, _, nb) in SH[1:]] + [END]
    nf = vg.frames_from_times(durs)
    pieces = [{'kind': 'still', 'png': B + '/cov/portada-showcase.png', 'n': nf[0]}]
    for i, (k, t, sp, _) in enumerate(SH): pieces.append({'kind': 'broll', 'k': k, 't': t, 'sp': sp, 'n': nf[i + 1], 'crop': {('m02', 5.25): 'crop=1728:3072:400:384,', ('m03', 1.00): 'crop=1728:3072:216:768,'}.get((k, t), '')})
    pieces.append({'kind': 'end', 'n': nf[-1]})
    if not (os.environ.get('REUSEVID') and os.path.exists(f'{tmp}/vid.mp4')): vg.build_video(pieces, TR, tmp, f'{tmp}/vid.mp4')
    total = sum(nf) / FPS
    cuts = []; acc = 0
    for n in nf[:-1]: acc += n; cuts.append(round(acc / FPS + S0, 3))
    print('cortes en el tema (s):', cuts)
    sh(f'ffmpeg -v error -y -i {tmp}/vid.mp4 -ss {S0:.3f} -i {SONG} -t {total:.3f} -map 0:v -map 1:a -af "loudnorm=I=-14:TP=-1.5,afade=t=in:d=0.15,afade=t=out:st={total-1.2:.3f}:d=1.2" '
       f'-c:v libx264 -crf {os.environ.get("CRF","20")} -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart {out}')
    print(out, round(total, 2), 's')
if __name__ == '__main__':
    build(sys.argv[1])
