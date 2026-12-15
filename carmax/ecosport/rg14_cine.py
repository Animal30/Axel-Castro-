"""Showcase cinematico de la Ford Ranger 2.2 2014 negra (14/12; antes Hilux SRV 2008): mismo motor que amk_cine.py (cortes en los golpes de la
cancion AMG desde 17.6 s, transiciones por tipo de golpe, tomas del auto entero sin recorte). Orden: frente, 3/4, rueda, insignias,
costado, interior, trasera cerca del final, cierre con la camioneta entera.
RAW=<scratch>/nv/raw WORK=<dir> python3 hx08_cine.py <wav> 17.6 27.9"""
import os, sys
os.environ.setdefault('REFINED', '1')
import cine_long as L
import cine_show as C

HX = [('f04', 0.5, 2.22),    # portada: frente 3/4 de la Ranger entera
      ('f01', 0.0, 2.4),     # frente
      ('f03', 0.0, 2.38),    # rueda
      ('f02', 0.0, 2.39),    # insignia 2.2 6 speed
      ('f12', 0.0, 3.58),    # tablero
      ('f07', 0.3, 3.89),    # volante Ford
      ('f11', 0.2, 3.77),    # interior
      ('f06', 0.3, 3.87),    # trasera 3/4
      ('f05', 0.2, 2.58),    # barra antivuelco RANGER
      ('f14', 6.8, 9.12)]    # cierre: la camioneta en diagonal bajo el cartel CarMax
HX_FULL = {'f14', 'f04', 'f06'}
C.CARS['hx08'] = dict(song=None, t=('FORD', 'RANGER'), cy=int(os.environ.get('CYS', 1500)), end=0, cuts=[], shots=[])
L.SHOTS['hx08'] = HX; L.FULL['hx08'] = HX_FULL
L.NOZOOM.update({'f02'})

if __name__ == '__main__':
    wav, off, end = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    P = dict(wav=wav, offset=off, end=end, cuts=[1.72, 4.12, 6.50, 8.89, 12.47, 16.06, 19.63, 23.20, 25.58],
             types=['T', 'drop', 'drop', 'T', 'T', 'drop', 'T', 'B', 'drop'], shots=HX)
    if os.environ.get('VENTO') == '1':   # musica del Vento (15.4 s), portada = cuadro de la captura de Nahuel (f04 1.633 s)
        V = [('f04', 1.633, 2.53), ('f01', 0.0, 2.0), ('f03', 0.0, 1.99), ('f02', 0.0, 1.51), ('f09', 4.0, 5.5),
             ('f07', 0.3, 1.81), ('f11', 0.2, 1.69), ('f06', 0.3, 1.79), ('f05', 0.2, 2.6)]
        # f04 hasta 2.53: desde 2.6 s se refleja una persona en el guardabarros; f12 (tablero) tiene una cabeza en el espejo retrovisor desde 0.8 s -> palanca f09; cierre = barra RANGER (f05): en f14 desde 4.4 s se reflejan personas en la puerta negra
        L.SHOTS['hx08'] = V
        P = dict(wav=wav, offset=off, end=end, cuts=[1.51, 3.51, 5.5, 7.01, 8.5, 10.01, 11.51, 13.0],
                 types=['B', 'T', 'B', 'T', 'B', 'T', 'T', 'T'], shots=V)
    L.PLANS['hx08'] = P; print(P['cuts'], P['types'])
    if len(sys.argv) > 4 and sys.argv[4] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); L.build('hx08')
