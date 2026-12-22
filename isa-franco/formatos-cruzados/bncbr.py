# Benelli Cruiser 502 con el formato del reel de la Voge (replica del Honda CBR DcdoNVNtahI): 60 fps, 12 tomas,
# rampas de velocidad en los golpes, golpes de zoom con giro ("loop"), color atardecer, logo color.
import sys, os
sys.path.insert(0, '/home/user/rp')
from shots import ramps, pulses, B1, CUTS
from grade_dusk_bn import grade
FPS = 60; SFPS = 30; SHUTTER = 1.0; NL, ND = 144, 12
RAW = '/home/user/bn'; NAME = 'bncbr'

SHOTS = [
    # 0 · apertura: 3/4 frente con la vidriera y el cartel IsaFranco, la camara gira hacia el costado, rampas y giro holandes
    dict(clip='c02', t0=0.30, sp=ramps(0.50, B1, peak=1.9, end=(3.30, 0.30)),
         kf=pulses(3.817, B1, 1.0, 1.12, [(0, -3.0), (0.7, -6.0), (1.4, 0.0), (3.0, 8.0), (3.817, 5.0)], c=(0.5, 0.5))),
    # 1 · cola con la patente
    dict(clip='c05', t0=8.70, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.14, 0, 0.5, 0.55), (0.483, 1.05, 0, 0.5, 0.55, 's')]),
    # 2 · escapes dobles de cerca
    dict(clip='c03', t0=0.00, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.02, 0, 0.45, 0.45), (0.483, 1.10, 0, 0.45, 0.45, 's')]),
    # 3 · insignia Benelli del tanque
    dict(clip='c14v', t0=0.25, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.10, 0, 0.5, 0.62), (0.467, 1.16, 0, 0.5, 0.62, 's')]),
    # 4 · moto entera de 3/4 trasero frente al local, quieta, zoom hacia afuera
    dict(clip='c02', t0=5.20, sp=[(0, 0.85), (5, 0.85)],
         kf=[(0, 1.08, 0, 0.5, 0.55), (0.467, 1.0, 0, 0.5, 0.55, 's')]),
    # 5 · rueda trasera y cadena: golpes de zoom con giro, ida y vuelta (loop)
    dict(clip='c06', t0=0.00, sp=[(0, 0.95), (5, 0.95)],
         kf=[(0.00, 1.00, 0, 0.50, 0.55), (0.40, 1.06, 1, 0.50, 0.55, 's'),
             (0.46, 1.45, 8, 0.50, 0.56, 'o'), (0.70, 1.55, 9, 0.50, 0.56, 'l'),
             (0.76, 2.10, 5, 0.50, 0.58, 'o'), (0.90, 2.20, 5, 0.50, 0.58, 'l'),
             (0.97, 1.75, 2, 0.50, 0.56, 'o'), (1.10, 1.55, 0, 0.50, 0.55, 's'),
             (1.20, 1.62, 1, 0.50, 0.55, 'l'), (1.27, 2.00, 6, 0.50, 0.57, 'o'),
             (1.36, 2.10, 6, 0.50, 0.57, 'l'), (1.42, 1.60, 2, 0.50, 0.55, 'o'),
             (1.55, 1.12, -3, 0.50, 0.55, 's'), (1.75, 1.10, -2, 0.50, 0.55, 'l'),
             (1.883, 1.30, 5, 0.50, 0.55, 'i')]),
    # 6 · de frente: golpes de zoom al faro (c11, 60 fps; siempre zoom >= 1.5 y encuadre bajo: atras hay un estacionamiento con gente)
    dict(clip='c11', t0=27.80, sfps=60, sp=[(0, 0.88), (5, 0.88)],
         kf=[(0.00, 1.50, -5, 0.36, 0.56), (0.35, 1.54, -4, 0.36, 0.56, 'l'),
             (0.45, 1.90, 2, 0.36, 0.54, 'o'), (0.68, 2.00, 3, 0.36, 0.54, 'l'),
             (0.76, 2.70, 5, 0.36, 0.52, 'o'), (0.95, 2.80, 5, 0.36, 0.52, 'l'),
             (1.02, 2.10, 2, 0.36, 0.54, 'o'), (1.17, 1.90, 0, 0.36, 0.55, 's'),
             (1.26, 2.50, 4, 0.36, 0.53, 'o'), (1.40, 2.60, 4, 0.36, 0.53, 'l'),
             (1.48, 1.70, -2, 0.36, 0.55, 'o'), (1.65, 1.52, -4, 0.36, 0.56, 's'),
             (1.80, 1.54, -4, 0.36, 0.56, 'l'), (1.90, 1.70, 2, 0.36, 0.56, 'i')]),
    # 7 · de costado hacia el motor con el logo Benelli, golpes de zoom con giro
    dict(clip='c03', t0=3.30, sp=[(0, 0.85), (5, 0.85)],
         kf=[(0.00, 1.00, 0, 0.50, 0.60), (0.35, 1.08, 1, 0.50, 0.60, 'l'),
             (0.47, 1.50, 7, 0.52, 0.64, 'o'), (0.68, 1.60, 8, 0.52, 0.64, 'l'),
             (0.78, 2.10, 13, 0.54, 0.66, 'o'), (0.90, 2.20, 13, 0.54, 0.66, 'l'),
             (0.97, 1.80, 7, 0.53, 0.65, 'o'), (1.17, 1.65, 4, 0.53, 0.65, 's'),
             (1.28, 2.00, 9, 0.54, 0.66, 'o'), (1.36, 2.05, 9, 0.54, 0.66, 'l'),
             (1.43, 1.60, 4, 0.53, 0.65, 'o'), (1.62, 1.45, 2, 0.52, 0.64, 's'),
             (1.883, 1.70, 6, 0.53, 0.65, 'i')]),
    # 8 · rueda delantera con el disco
    dict(clip='c04', t0=0.00, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.10, 2, 0.45, 0.58), (0.45, 1.12, 2, 0.45, 0.58, 'l')]),
    # 9 · tablero
    dict(clip='c07', t0=0.00, sp=[(0, 0.8), (5, 0.8)],
         kf=[(0, 1.12, 0, 0.42, 0.42), (0.483, 1.08, 0, 0.42, 0.42, 'l')]),
    # 10 · tanque con el logo y el chasis
    dict(clip='c05', t0=0.20, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.12, 0, 0.5, 0.45), (0.60, 1.06, 4, 0.5, 0.45, 's')]),
    # 11 · cierre: contrapicado de 3/4 frente con cielo y edificios
    dict(clip='c04', t0=1.80, sp=[(0, 0.85), (5, 0.85)],
         kf=[(0, 1.04, 0, 0.47, 0.5), (0.80, 1.08, 1, 0.47, 0.5, 'l')]),
]
