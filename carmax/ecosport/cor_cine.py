"""Showcase cinematico del Toyota Corolla XEi 2016 (10/12, Nahuel): mismo motor que cine_long.py (cortes en golpes de la cancion,
transiciones por tipo de golpe, tomas del auto entero sin recorte), portada con la tipografia refinada a la misma altura que el video de consignacion.
RAW=<scratch>/spin/raw (clips k01..k15 en orden de grabacion) WORK=<dir> REFINED=1 python3 c4_cine.py <wav> <offset> <end>"""
import os, sys
SCRN = '/tmp/claude-0/-home-user/74e478c3-632a-51d9-acc1-5b85b595e003/scratchpad'
os.environ.setdefault('RAW', f'{SCRN}/cor/raw'); os.environ.setdefault('REFINED', '1')
import cine_long as L
import cine_show as C

C4 = [('k16r', 0.0, 1.5),    # portada: auto entero bajo el cartel, empuje hacia el espejo (k16 al reves)
      ('k02', 0.2, 2.1),     # llanta y costado
      ('k06', 0.4, 1.9),     # insignia COROLLA
      ('k05', 5.6, 7.2),     # trasera entera
      ('k07', 0.5, 2.0),     # interior: insignia Toyota y volante
      ('k12', 0.3, 1.8),     # interior: palanca y climatizador
      ('k10', 0.5, 2.15),    # interior: asientos traseros
      ('k11', 3.0, 4.5),     # interior: tablero y pantalla
      ('k15', 5.2, 7.3)]     # cierre: costado completo bajo el cartel
C4_FULL = {'k16r', 'k06', 'k05', 'k15'}   # sin recorte ni estabilizador (auto entero e insignias)
C.CARS['c4'] = dict(song=None, t=('TOYOTA', 'COROLLA'), cy=400, end=0, cuts=[], shots=[])
L.SHOTS['c4'] = C4; L.FULL['c4'] = C4_FULL
L.NOZOOM.update({'k06'})

if __name__ == '__main__':
    wav, off, end = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    # cortes exactos sobre los golpes medidos de la cancion (offset 17.6 s): graves fuertes (drop) 4.12 6.50 25.58, agudos (T) 1.72 8.89 12.47 19.63, bajo 23.20
    P = dict(wav=wav, offset=off, end=end, cuts=[1.72, 4.12, 6.50, 8.89, 12.47, 16.06, 19.63, 23.20, 25.58],
             types=['T', 'drop', 'drop', 'T', 'T', 'drop', 'T', 'B', 'drop'], shots=C4)
    if os.environ.get('AUTO') == '1': P = L.auto_plan(wav, C4, off, end)
    if os.environ.get('MAN') == '1': P = dict(wav=wav, offset=off, end=end, cuts=[1.63, 3.63, 5.23, 6.83, 8.33, 9.93, 11.63, 13.23], types=['B', 'T', 'T', 'T', 'B', 'T', 'T', 'T'], shots=C4)
    if os.environ.get('VENTO') == '1': P = dict(wav=wav, offset=off, end=end, cuts=[1.51, 3.51, 5.5, 7.01, 8.5, 10.01, 11.51, 13.0], types=['B', 'T', 'B', 'T', 'B', 'T', 'T', 'T'], shots=C4)
    L.PLANS['c4'] = P; print(P['cuts'], P['types'])
    if len(sys.argv) > 4 and sys.argv[4] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); L.build('c4')
