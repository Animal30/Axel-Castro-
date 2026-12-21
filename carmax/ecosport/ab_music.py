"""Showcase horizontal (girado 90 grados, con el intro 'POR FAVOR / GIRA TU CELULAR') de la Amarok blanca con cancion nueva.
21/12, Nahuel: cambiarle la musica y usar un tema que no haga falta repetir (la version del 27/11 estiraba la cancion del reel
Dbwa5lPC002 repitiendo compases). Mismas tomas y mismo orden que v3 (AB2 de cine_long.py), mismo intro (los 78 cuadros del video
entregado, ROT_INTRO). Musica: Kaleo "Way Down We Go" (preview de 30 s de Deezer, track 104936008, sin letra explicita) desde
7.10 s de la preview: 22.7 s de corrido, sin loop. Patron pisoton/palma a 82 BPM (pisotones en 8.615, 13.015, 15.929, 20.329,
26.912 de la cancion; palma en 10.82); la bateria completa entra en 21.78 (14.68 del video) justo en el corte a la toma que va
de la puerta a la camioneta entera (0453). Fuentes ajustadas para que todas las tomas queden entre 0.9x y 1.14x (sin interpolar).\nEntregado: final.mp4 (25.3 s, 27.2 MB, -14.4 LUFS) en carmax/cinematicos/carmax-amarok-blanca-largo-con-musica.mp4; 0 personas.
RAW=<dir con 0446..0462> WORK=<dir> ROT=1 ROT_INTRO=<rot_es.mp4> MAXRATE=9M BUFSIZE=18M python3 ab_music.py <waydown.wav> [plan]"""
import os, sys
os.environ.setdefault('REFINED', '1')
import cine_long as L
AB3 = [('0454', 8.0, 9.5),     # portada: camioneta entera bajo el cartel (igual que v3)
       ('0450', 0.0, 2.2),     # insignia AMAROK
       ('0448', 0.0, 1.96),    # rueda sola (0.90x, sin interpolar)
       ('0446', 0.0, 3.2),     # logo VW de la parrilla al frente
       ('0462', 3.5, 8.5),     # puerta abierta / interior hasta la camioneta entera
       ('0461', 0.3, 1.75),    # volante (1.43 s, justo antes de la entrada de la bateria)
       ('0453', 6.55, 11.25),  # de la puerta a la camioneta entera de tres cuartos (entra la bateria)
       ('0448', 4.0, 6.7)]     # cierre: se aleja hasta la camioneta entera bajo el cartel
WAYDOWN = dict(offset=7.10, end=22.70, cuts=[1.515, 3.72, 5.915, 8.829, 13.229, 14.68, 19.812],
               types=['B', 'T', 'B', 'B', 'B', 'drop', 'B'])
if __name__ == '__main__':
    wav = sys.argv[1]
    P = dict(wav=wav, shots=AB3, **WAYDOWN); car = 'amarok-blanca'
    L.PLANS[car] = P; L.SHOTS[car] = AB3; L.FULL[car] = L.AB2_FULL; L.NOZOOM.update({'0450', '0452'})
    b = [0.0] + P['cuts'] + [P['end']]
    for i, (clip, ss, se) in enumerate(AB3):
        d = (round(b[i + 1] * 30) - round(b[i] * 30)) / 30
        print(f"{i} {clip} {ss}-{se} {b[i]:6.3f}-{b[i + 1]:6.3f} d={d:.3f} speed={(se - ss) / d:.3f} in={P['types'][i - 1] if i else '-'} full={clip in L.AB2_FULL}")
    if len(sys.argv) > 2 and sys.argv[2] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); L.build(car)
    if os.environ.get('ROT') == '1': L.rot_wrap('con.mp4', 'rot_con.mp4'); remux(wav)

def remux(wav, intro=2.6):
    """audio final de una sola codificacion: 2.6 s de silencio (intro) + la cancion desde offset con fade in de 20 ms (sin clic
    al arrancar) y fade out de 0.8 s, loudnorm -14; se pega sobre el video de rot_con.mp4 sin recodificarlo -> final.mp4"""
    import subprocess, wave, numpy as np
    o, e = WAYDOWN['offset'], WAYDOWN['end']; sr = 48000
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{o}', '-i', wav, '-af', f'atrim=0:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,'
                    f'afade=t=out:st={e - 0.8:.3f}:d=0.8,aresample={sr},loudnorm=I=-14:TP=-1.5,aresample={sr}', '-ar', str(sr), '-ac', '2',
                    '-c:a', 'pcm_s16le', 'mus.wav'], check=True)
    w = wave.open('mus.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)[:round(e * sr)]; w.close()
    x = np.concatenate([np.zeros((round(intro * sr), 2), np.int16), x])
    w = wave.open('aud_full.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'rot_con.mp4', '-i', 'aud_full.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', str(sr), '-t', f'{intro + e:.3f}', '-movflags', '+faststart', 'final.mp4'], check=True)
