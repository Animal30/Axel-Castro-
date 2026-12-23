# Tomas del reel "Tu Keller te espera" con material de Isa Franco. Mismos cortes que la referencia (25 fps, 463 cuadros).
# kf = (t, zoom, rotacion, cx, cy[, curva]); sp = velocidad de la fuente por tramos; sfps = fps de la fuente.
# Fuentes (raw/): cyNN = Keller Sygnus 150 (Drive, 2026-12-11), exNN = Keller Exotic 150 (2026-12-11), sNN = local nuevo (2026-12-01).
import sys
sys.path.insert(0, '/home/user/tk')
from grade_tk import grade
FPS = 25; SFPS = 60; SHUTTER = 0.5
RAW = '/home/user/tk/raw'; NAME = 'tu-keller-te-espera'
ST = lambda z, cx=0.5, cy=0.5: [(0, z, 0, cx, cy)]
H1 = [(0, 0.5), (9, 0.5)]   # media velocidad (tomas de 60 fps: detalle quieto y prolijo)
N1 = [(0, 1.0), (9, 1.0)]

SHOTS = [
    # 1 (0.00-2.20) Sygnus rojo entero frente al local (cartel Keller/IsaFranco y vidriera con motos), la camara gira
    #   y se acerca lento; la moto queda entera todo el tiempo (las detecciones de la vidriera son motos, revisadas)
    dict(n=55, clip='cy02', t0=0.02, sp=[(0, 0.32), (9, 0.32)], kf=[(0, 1.0, 0, 0.45, 0.5), (2.2, 1.035, 0, 0.47, 0.5, 'i')]),
    # 2-6 golpes de logo (4-5 cuadros cada uno)
    dict(n=4, clip='cy05', t0=2.25, sp=H1, kf=ST(2.0, 0.57, 0.25)),      # "Keller" del Sygnus
    dict(n=4, clip='s01', t0=0.00, sfps=30, sp=H1, kf=ST(1.15, 0.465, 0.55)),  # cartel IsaFranco / Keller del local
    dict(n=4, clip='s02', t0=13.75, sfps=30, sp=H1, kf=ST(2.4, 0.565, 0.767)),  # Keller del frente de la Crono roja
    dict(n=4, clip='cy05', t0=0.25, sp=H1, kf=ST(1.4, 0.55, 0.38)),      # SYGNUS 150
    dict(n=5, clip='ex09', t0=0.20, sp=H1, kf=ST(1.4, 0.44, 0.52)),      # EXOTIC 150
    # 7-8 ruedas y discos con la camara en movimiento
    dict(n=8, clip='ex08', t0=0.30, sp=N1, kf=ST(1.15)),
    dict(n=16, clip='cy04', t0=0.30, sp=N1, kf=ST(1.1)),
    # 9 salon: filas de scooters Keller, barrido rapido (whip) y sigue el salon
    dict(n=35, kind='whip', na=13, nw=13, nb=9,
         A=dict(clip='s02', t0=0.30, sfps=30, sp=N1, kf=ST(1.1)),
         B=dict(clip='s02', t0=2.60, sfps=30, sp=N1, kf=ST(1.1)),
         M=dict(clip='s02', t0=5.20, sfps=30, sp=N1, kf=ST(1.1))),
    # 10 frente del Exotic, zoom hacia el escudo (x2 en 1 s, como la referencia)
    dict(n=26, clip='ex05', t0=5.75, sp=H1,
         kf=[(0, 1.0, 0, 0.5, 0.5), (0.64, 1.70, 0, 0.42, 0.47, 'l'), (1.04, 1.98, 0, 0.38, 0.45, 'o')]),
    # 11-14 detalles
    dict(n=9, clip='cy10', t0=0.80, sp=H1, kf=ST(1.2)),
    dict(n=11, clip='cy09', t0=1.70, sp=H1, kf=[(0, 1.2, 0, 0.5, 0.45), (0.44, 1.22, 0, 0.5, 0.45, 'l')]),
    dict(n=10, clip='ex11', t0=2.00, sp=H1, kf=[(0, 1.2, 0, 0.5, 0.5), (0.4, 1.28, 0, 0.5, 0.5, 'l')]),
    dict(n=10, clip='cy08', t0=0.80, sp=H1, kf=ST(1.15)),
    # 15 cola del Exotic con golpe de zoom en el tiempo fuerte (8.48 s)
    dict(n=21, clip='ex12', t0=0.55, sp=H1,
         kf=[(0, 1.1, 0, 0.5, 0.5), (0.43, 1.1, 0, 0.5, 0.5, 'l'), (0.44, 1.16, 0, 0.5, 0.5, 'l'), (0.84, 1.17, 0, 0.5, 0.5, 'l')]),
    # 16 recorrido por la fila de motos Keller rojas del salon
    dict(n=66, clip='s08', t0=0.20, sfps=30, sp=N1, kf=[(0, 1.22, 0, 0.5, 0.5), (2.64, 1.05, 0, 0.5, 0.5, 'o')]),
    # 17-19 titulo "Tu Keller te espera" + logo de Isa Franco
    dict(n=175, kind='end'),
]
