"""Showcase cinematico del VW Up 2017 (1/12, Nahuel): mismo motor que cine_long.py (cortes en golpes de la cancion,
transiciones por tipo de golpe, tomas del auto entero sin recorte), portada con la tipografia refinada a la misma altura que el video de consignacion.
RAW=<scratch>/up/raw (clips k01..k15 en orden de grabacion) WORK=<dir> REFINED=1 python3 c4_cine.py <wav> <offset> <end>"""
import os, sys
SCRN = '/tmp/claude-0/-home-user/74e478c3-632a-51d9-acc1-5b85b595e003/scratchpad'
os.environ.setdefault('RAW', f'{SCRN}/up/raw'); os.environ.setdefault('REFINED', '1')
import cine_long as L
import cine_show as C

C4 = [('u01', 8.9, 9.7),     # portada: frente entero bajo el cartel
      ('u02', 0.0, 2.13),    # logo VW trasero
      ('u03', 0.0, 1.8),     # insignia up!
      ('u12', 0.0, 2.0),     # rueda sola
      ('u09', 2.0, 6.5),     # costado: espejo, puertas
      ('u04', 0.3, 3.8),     # asientos traseros
      ('u06', 0.0, 4.5),     # consola, radio y volante
      ('u07', 0.0, 2.0),     # volante
      ('u11', 2.0, 4.6),     # trasera y patente
      ('u13', 1.4, 5.6)]     # cierre: del logo VW al auto entero con el cartel
C4_FULL = {'u01', 'u13', 'u02', 'u03', 'u11'}   # sin recorte ni estabilizador (auto entero e insignias)
C.CARS['c4'] = dict(song=None, t=('VOLKSWAGEN', 'UP!'), cy=440, end=0, cuts=[], shots=[])
L.SHOTS['c4'] = C4; L.FULL['c4'] = C4_FULL
L.NOZOOM.update({'u02', 'u03'})

if __name__ == '__main__':
    wav, off, end = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    # cortes exactos sobre los golpes medidos de la cancion (offset 17.6 s): graves fuertes (drop) 4.12 6.50 25.58, agudos (T) 1.72 8.89 12.47 19.63, bajo 23.20
    P = dict(wav=wav, offset=off, end=end, cuts=[1.72, 4.12, 6.50, 8.89, 12.47, 16.06, 19.63, 23.20, 25.58],
             types=['T', 'drop', 'drop', 'T', 'T', 'drop', 'T', 'B', 'drop'], shots=C4)
    if os.environ.get('AUTO') == '1': P = L.auto_plan(wav, C4, off, end)
    L.PLANS['c4'] = P; print(P['cuts'], P['types'])
    if len(sys.argv) > 4 and sys.argv[4] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); L.build('c4')
