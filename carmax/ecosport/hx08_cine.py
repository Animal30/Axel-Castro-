"""Showcase cinematico del Toyota Hilux SRV 3.0 4x4 2008 (13/12, Nahuel): mismo motor que amk_cine.py (cortes en los golpes de la
cancion AMG desde 17.6 s, transiciones por tipo de golpe, tomas del auto entero sin recorte). Orden: frente, 3/4, rueda, insignias,
costado, interior, trasera cerca del final, cierre con la camioneta entera.
RAW=<scratch>/nv/raw WORK=<dir> python3 hx08_cine.py <wav> 17.6 27.9"""
import os, sys
os.environ.setdefault('REFINED', '1')
import cine_long as L
import cine_show as C

HX = [('e02', 0.3, 2.02),    # portada: frente con el cartel CarMax, la camioneta entera
      ('e08', 0.0, 2.4),     # 3/4 frontal caminando hacia el costado
      ('e03', 0.0, 2.38),    # rueda BFGoodrich
      ('e04', 0.0, 2.39),    # insignia HILUX 3.0 D4D
      ('e06', 0.5, 4.08),    # costado
      ('e09', 0.0, 3.59),    # interior: tablero
      ('c05', 0.3, 3.87),    # asientos traseros
      ('e07', 0.2, 3.77),    # trasera: insignia SRV al porton
      ('e05', 0.2, 2.58),    # calco 4x4 TURBO
      ('e01', 0.0, 2.6)]     # cierre: 3/4 frontal alejandose con el cartel AUTOMOTORES
HX_FULL = {'e02', 'e08', 'e01'}
C.CARS['hx08'] = dict(song=None, t=('TOYOTA', 'HILUX SRV 4X4'), cy=int(os.environ.get('CYS', 1500)), end=0, cuts=[], shots=[])
L.SHOTS['hx08'] = HX; L.FULL['hx08'] = HX_FULL
L.NOZOOM.update({'e04'})

if __name__ == '__main__':
    wav, off, end = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    P = dict(wav=wav, offset=off, end=end, cuts=[1.72, 4.12, 6.50, 8.89, 12.47, 16.06, 19.63, 23.20, 25.58],
             types=['T', 'drop', 'drop', 'T', 'T', 'drop', 'T', 'B', 'drop'], shots=HX)
    if os.environ.get('VENTO') == '1':   # musica del Vento de Golden (15.4 s, golpe cada 0.5 s), 9 tomas sin la calco 4x4
        V = [('e02', 0.3, 1.66), ('e08', 0.0, 1.9), ('e03', 0.0, 1.85), ('e04', 0.0, 1.45), ('e06', 0.5, 2.0),
             ('e09', 0.0, 1.6), ('c05', 0.3, 1.8), ('e07', 0.2, 1.7), ('e01', 0.0, 2.4)]
        L.SHOTS['hx08'] = V
        P = dict(wav=wav, offset=off, end=end, cuts=[1.51, 3.51, 5.5, 7.01, 8.5, 10.01, 11.51, 13.0],
                 types=['B', 'T', 'B', 'T', 'B', 'T', 'T', 'T'], shots=V)
    L.PLANS['hx08'] = P; print(P['cuts'], P['types'])
    if len(sys.argv) > 4 and sys.argv[4] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); L.build('hx08')
