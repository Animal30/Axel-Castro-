# Voge 650 DSX con el formato del reel del Lamborghini (el de la Benelli): 30 fps, 13 cortes del original,
# cada toma entra con un movimiento rapido que frena, plano general al principio y al final, color calido de alto contraste.
import sys
sys.path.insert(0, '/home/user/rp/bn')
from bn_shots import CUTS, dur, ramp, push, punch
from grade3 import grade2 as grade
FPS = 30; SFPS = 60; SHUTTER = 0.5; NL, ND = 72, 6
RAW = '/home/user/mt/raw'; NAME = 'vglam'

SHOTS = [
    # R1 plano de presentacion: 3/4 frente, moto centrada con el cartel IsaFranco Keller, lento
    #    (m02 solo 0-0.24 s: desde 0.28 s entra en cuadro una persona sentada dentro del local)
    dict(clip='m02', t0=0.00, sp=[(0, 0.19), (9, 0.19)], kf=push(dur(0), 1.04, 1.07, 0.49, 0.55)),
    # R2 de frente, empuje hacia el faro (clip al reves; encuadre bajo para dejar afuera el cartel de al lado)
    dict(clip='m01', t0=1.20, rev=True, sp=ramp(dur(1), 2.4, 0.9), kf=punch(dur(1), 1.25, 1.36, 1.40, 0.5, 0.56)),
    # R3 faro de 3/4 con cielo
    dict(clip='m11', t0=0.30, sp=ramp(dur(2), 2.6, 0.85, 1.6), kf=punch(dur(2), 1.0, 1.08, 1.12, 0.5, 0.45)),
    # R4 rueda delantera y disco
    dict(clip='m07', t0=0.00, sp=ramp(dur(3), 2.6, 0.95, 2.4), kf=punch(dur(3), 1.0, 1.06, 1.10, 0.5, 0.55)),
    # R5 de cerca del motor que se abre a la moto entera con cielo y edificios
    dict(clip='m12', t0=1.00, sp=ramp(dur(4), 2.2, 0.85), kf=punch(dur(4), 1.22, 1.04, 1.02, 0.5, 0.5, 0.2)),
    # R6 contrapicado 3/4 frente con arboles y cielo, golpe de zoom a mitad
    dict(clip='m07', t0=1.60, sp=ramp(dur(5), 1.8, 0.85),
         kf=[(0, 1.0, 0, 0.5, 0.55), (0.50, 1.0, 0, 0.5, 0.55, 'l'), (0.66, 1.12, 0, 0.5, 0.55, 'o'), (dur(5), 1.15, 0, 0.5, 0.55, 'l')]),
    # R7 chasis hacia la rueda trasera (m05 antes de 6.7 s: despues entra una persona)
    dict(clip='m05', t0=5.30, sp=ramp(dur(6), 2.0, 0.8), kf=punch(dur(6), 1.0, 1.14, 1.18, 0.5, 0.55)),
    # R8 escape, 3/4 trasero bajo, sale con barrido (m08 antes de 1.7 s)
    dict(clip='m08', t0=0.00, sp=ramp(dur(7), 2.0, 1.0, 2.6, 0.15), kf=push(dur(7), 1.02, 1.06, 0.5, 0.5)),
    # R9 costura del asiento y barrido al tanque (m03 despues de 1.1 s)
    dict(clip='m03', t0=1.25, sp=ramp(dur(8), 1.5, 1.0, 2.8, 0.15), kf=push(dur(8), 1.04, 1.08, 0.5, 0.6)),
    # R10 tablero, quieto
    dict(clip='m06', t0=0.00, sp=[(0, 0.55), (9, 0.55)], kf=punch(dur(9), 1.06, 1.10, 1.12, 0.45, 0.42, 0.15)),
    # R11 motor y panel "650DS VOGE"
    dict(clip='m05', t0=3.00, sp=ramp(dur(10), 2.6, 0.85), kf=punch(dur(10), 1.0, 1.06, 1.08, 0.5, 0.5)),
    # R12 manubrio hacia el tanque rojo, zoom hacia afuera
    dict(clip='m06', t0=2.40, sp=ramp(dur(11), 1.6, 1.1), kf=punch(dur(11), 1.20, 1.03, 1.0, 0.5, 0.5, 0.2)),
    # R13 cierre: la moto entera de costado con arboles y cielo, lento -> logo
    dict(clip='m07', t0=4.60, sp=[(0, 0.5), (9, 0.5)], kf=push(dur(12), 1.0, 1.04, 0.5, 0.5)),
]
