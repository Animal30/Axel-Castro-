"""Showcase cinematico del Citroen C4 Cactus 2019 Shine (30/11, Nahuel): mismo motor que cine_long.py (cortes en golpes de la cancion,
transiciones por tipo de golpe, tomas del auto entero sin recorte), portada con la tipografia refinada a la misma altura que el video de consignacion.
RAW=<scratch>/c4/raw (clips k01..k15 en orden de grabacion) WORK=<dir> REFINED=1 python3 c4_cine.py <wav> <offset> <end>"""
import os, sys
SCRN = '/tmp/claude-0/-home-user/74e478c3-632a-51d9-acc1-5b85b595e003/scratchpad'
os.environ.setdefault('RAW', f'{SCRN}/c4/raw'); os.environ.setdefault('REFINED', '1')
import cine_long as L
import cine_show as C

C4 = [('k15', 5.8, 6.5),     # portada: frente entero sobre la fachada lisa (la camara casi no se mueve), titulo arriba
      ('k01', 0.0, 1.77),    # trasera, insignia C4
      ('k02', 0.0, 2.17),    # logo Citroen
      ('k03', 0.0, 1.87),    # insignia CACTUS
      ('k13', 0.0, 3.0),     # rueda sola
      ('k08', 2.3, 7.0),     # costado: espejo, manija, rueda trasera
      ('k05', 1.2, 4.4),     # asientos traseros
      ('k10', 6.4, 11.0),    # consola y pantalla
      ('k06', 0.0, 1.83),    # volante
      ('k14', 4.3, 8.6)]     # cierre: del paragolpes al auto entero con el cartel
C4_FULL = {'k15', 'k14', 'k01', 'k02', 'k03'}   # sin recorte ni estabilizador (insignias y auto entero)
C.CARS['c4'] = dict(song=None, t=('CITROËN', 'C4 CACTUS'), cy=345, end=0, cuts=[], shots=[])
L.SHOTS['c4'] = C4; L.FULL['c4'] = C4_FULL
L.NOZOOM.update({'k01', 'k02', 'k03'})

if __name__ == '__main__':
    wav, off, end = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    # cortes exactos sobre los golpes medidos de la cancion (offset 17.6 s): graves fuertes (drop) 4.12 6.50 25.58, agudos (T) 1.72 8.89 12.47 19.63, bajo 23.20
    P = dict(wav=wav, offset=off, end=end, cuts=[1.72, 4.12, 6.50, 8.89, 12.47, 16.06, 19.63, 23.20, 25.58],
             types=['T', 'drop', 'drop', 'T', 'T', 'drop', 'T', 'B', 'drop'], shots=C4)
    if os.environ.get('AUTO') == '1': P = L.auto_plan(wav, C4, off, end)
    L.PLANS['c4'] = P; print(P['cuts'], P['types'])
    if len(sys.argv) > 4 and sys.argv[4] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); L.build('c4')
