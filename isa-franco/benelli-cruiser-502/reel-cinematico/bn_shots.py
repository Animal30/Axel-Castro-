# Mapa de tomas: reel del Lamborghini (cortes en s: 1.24 2.04 2.64 3.28 5.24 6.48 7.68 8.44 9.04 9.68 10.88 11.72)
# -> Benelli Cruiser 502 (clips DJI c01-c08 30 fps, c14v insignia 30 fps). Cortes a 30 fps.
CUTS = [0, 37, 61, 79, 98, 157, 194, 230, 253, 271, 290, 326, 352, 414]
FPS = 30
def dur(i): return (CUTS[i + 1] - CUTS[i]) / FPS

def ramp(d, v0, v1, vout=None, tout=0.14):
    """Entrada rapida que frena en ~0.16 s (como el original); opcional acelera antes del corte."""
    sp = [(0, v0), (0.06, v1 + (v0 - v1) * 0.35), (0.16, v1)]
    if vout: sp += [(d - tout, v1), (d, vout)]
    else: sp += [(d, v1)]
    return sp

def push(d, z0, z1, cx=0.5, cy=0.5):
    return [(0, z0, 0, cx, cy), (d, z1, 0, cx, cy, 'l')]

def punch(d, z0, z1, z2, cx=0.5, cy=0.5, tin=0.18):
    return [(0, z0, 0, cx, cy), (tin, z1, 0, cx, cy, 'o'), (d, z2, 0, cx, cy, 'l')]

SHOTS = [
    # R1 plano de presentacion: 3/4 frente con la vidriera y el cartel IsaFranco, lento
    dict(clip='c02', t0=1.70, sp=[(0, 0.5), (9, 0.5)], kf=push(dur(0), 1.0, 1.03, 0.5, 0.5)),
    # R2 insignia de cerca, empuje (clip al reves = la camara se acerca)
    dict(clip='c14v', t0=1.50, rev=True, sp=ramp(dur(1), 2.4, 0.9), kf=punch(dur(1), 1.12, 1.24, 1.28, 0.51, 0.64)),
    # R3 faro de 3/4 (c11, 60 fps; el c01 refleja al camarografo en el faro)
    dict(clip='c11', t0=28.45, sfps=60, sp=ramp(dur(2), 2.6, 0.85, 1.6), kf=punch(dur(2), 1.50, 1.58, 1.62, 0.36, 0.56)),
    # R4 rueda delantera y disco, bajo
    dict(clip='c04', t0=0.0, sp=ramp(dur(3), 2.6, 0.95, 2.4), kf=punch(dur(3), 1.0, 1.06, 1.10, 0.5, 0.55)),
    # R5 3/4 de cerca que se abre (zoom digital hacia afuera al entrar)
    dict(clip='c05', t0=0.0, sp=ramp(dur(4), 2.2, 0.85), kf=punch(dur(4), 1.22, 1.04, 1.02, 0.5, 0.5, 0.2)),
    # R6 contrapicado con cielo y edificios, golpe de zoom a mitad
    dict(clip='c04', t0=1.35, sp=ramp(dur(5), 1.8, 0.85),
         kf=[(0, 1.0, 0, 0.47, 0.55), (0.50, 1.0, 0, 0.47, 0.55, 'l'), (0.66, 1.12, 0, 0.47, 0.55, 'o'), (dur(5), 1.15, 0, 0.47, 0.55, 'l')]),
    # R7 rueda trasera y cadena
    dict(clip='c06', t0=0.0, sp=ramp(dur(6), 2.6, 0.8), kf=punch(dur(6), 1.0, 1.16, 1.20, 0.5, 0.55)),
    # R8 escapes dobles, 3/4 trasero bajo, sale con barrido
    dict(clip='c03', t0=0.0, sp=ramp(dur(7), 2.2, 1.0, 2.6, 0.15), kf=push(dur(7), 1.02, 1.06, 0.45, 0.45)),
    # R9 pliegues del asiento (como las rejillas del motor) y barrido al tanque
    dict(clip='c08', t0=0.0, sp=ramp(dur(8), 1.5, 1.0, 2.8, 0.15), kf=push(dur(8), 1.04, 1.08)),
    # R10 tablero, quieto
    dict(clip='c07', t0=0.0, sp=[(0, 0.55), (9, 0.55)], kf=punch(dur(9), 1.06, 1.10, 1.12, 0.42, 0.42, 0.15)),
    # R11 motor de cerca
    dict(clip='c03', t0=3.55, sp=ramp(dur(10), 2.6, 0.85), kf=punch(dur(10), 1.0, 1.06, 1.08, 0.5, 0.55)),
    # R12 tanque que sube (como la puerta), zoom hacia afuera
    dict(clip='c06', t0=3.55, sp=ramp(dur(11), 1.6, 1.1), kf=punch(dur(11), 1.20, 1.03, 1.0, 0.5, 0.5, 0.2)),
    # R13 cierre: la moto entera frente al local, lento, empuje suave -> logo
    dict(clip='c02', t0=5.00, sp=[(0, 0.4), (9, 0.4)], kf=push(dur(12), 1.0, 1.02, 0.5, 0.55)),
]
