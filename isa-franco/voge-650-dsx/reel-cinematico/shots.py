# Tomas de la replica (cortes en el cuadro exacto del reel de referencia, 60 fps).
# kf = (t relativo, zoom, giro en grados, cx, cy, curva del tramo que termina en este punto)
#   zoom 1 = el minimo que cubre el cuadro para ese giro; cx, cy = punto de la fuente que va al centro.
CUTS = [0, 229, 258, 287, 315, 343, 456, 570, 683, 710, 739, 775, 823]

def ramps(base, beats, peak=2.6, end=None):
    """Rampas de velocidad: lento entre golpes, rapido en cada golpe de musica."""
    sp = [(0.0, base)]
    for b in beats:
        sp += [(b - 0.09, base), (b - 0.01, peak), (b + 0.03, peak), (b + 0.11, base)]
    if end: sp += [(end[0] - 0.15, base), (end[0], end[1])]
    sp.append((5.0, sp[-1][1]))
    return sp

def pulses(t_end, beats, z0, z1, r_path, c=(0.5, 0.5), amp=0.045):
    """Empuje lento de z0 a z1 con un golpecito de zoom en cada golpe de musica y un giro de r_path."""
    import numpy as np
    pts = sorted(set([0.0, t_end] + [b - 0.05 for b in beats] + [b + 0.03 for b in beats] + [b + 0.30 for b in beats]))
    kf = []
    rt = [a for a, _ in r_path]; rv = [v for _, v in r_path]
    for t in pts:
        if t < 0 or t > t_end: continue
        z = z0 + (z1 - z0) * t / t_end
        hit = any(abs(t - (b + 0.03)) < 1e-6 for b in beats)
        e = 'o' if hit else 's'
        kf.append((t, z * (1 + amp if hit else 1.0), float(np.interp(t, rt, rv)), c[0], c[1], e))
    return kf

B1 = [0.50, 1.00, 1.45, 1.95, 2.40, 2.88]          # golpes donde el reel acelera en la primera toma

SHOTS = [
    # 0 · 0.00-3.82 apertura: moto entera de frente 3/4 con el cartel IsaFranco, la camara se acerca (clip al reves),
    #     rampas de velocidad en cada golpe y giro holandes que pasa de un lado al otro
    dict(clip='m04', t0=6.20, rev=True, sp=ramps(0.62, B1, peak=2.4, end=(3.30, 0.32)),
         kf=pulses(3.817, B1, 1.0, 1.14, [(0, -3.0), (0.7, -6.0), (1.4, 0.0), (3.0, 8.0), (3.817, 5.0)], c=(0.47, 0.47))),
    # 1 · 3.82-4.30 cola con el faro trasero
    dict(clip='m02', t0=8.75, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.14, 0, 0.42, 0.52), (0.483, 1.05, 0, 0.45, 0.52, 's')]),
    # 2 · 4.30-4.78 escape de cerca
    dict(clip='m08', t0=0.02, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.02, 0, 0.55, 0.45), (0.483, 1.10, 0, 0.55, 0.45, 's')]),
    # 3 · 4.78-5.25 faro delantero de cerca
    dict(clip='m11', t0=0.0, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.10, 0, 0.45, 0.40), (0.467, 1.16, 0, 0.45, 0.40, 's')]),
    # 4 · 5.25-5.72 moto entera de costado, quieta, zoom hacia afuera
    dict(clip='m12', t0=4.30, sp=[(0, 0.85), (5, 0.85)],
         kf=[(0, 1.10, 0, 0.52, 0.40), (0.467, 1.02, 0, 0.52, 0.40, 's')]),
    # 5 · 5.72-7.60 parte trasera: golpes de zoom con giro hacia el escape, ida y vuelta (loop)
    dict(clip='m08', t0=2.35, sp=[(0, 0.95), (5, 0.95)],
         kf=[(0.00, 1.00, 0, 0.55, 0.42), (0.40, 1.06, 1, 0.56, 0.43, 's'),
             (0.46, 1.45, 8, 0.60, 0.46, 'o'), (0.70, 1.55, 9, 0.61, 0.46, 'l'),
             (0.76, 2.20, 5, 0.64, 0.48, 'o'), (0.90, 2.30, 5, 0.64, 0.48, 'l'),
             (0.97, 1.75, 2, 0.60, 0.46, 'o'), (1.10, 1.55, 0, 0.58, 0.45, 's'),
             (1.20, 1.62, 1, 0.58, 0.45, 'l'), (1.27, 2.10, 6, 0.63, 0.47, 'o'),
             (1.36, 2.20, 6, 0.63, 0.47, 'l'), (1.42, 1.60, 2, 0.58, 0.45, 'o'),
             (1.55, 1.12, -3, 0.55, 0.43, 's'), (1.75, 1.10, -2, 0.55, 0.43, 'l'),
             (1.883, 1.30, 5, 0.57, 0.44, 'i')]),
    # 6 · 7.60-9.50 de frente: golpes de zoom al faro encendido, entra y sale dos veces
    dict(clip='m01', t0=0.35, sp=[(0, 0.88), (5, 0.88)],
         kf=[(0.00, 1.00, -6, 0.48, 0.54), (0.35, 1.05, -4, 0.48, 0.53, 'l'),
             (0.45, 1.50, 2, 0.48, 0.50, 'o'), (0.68, 1.60, 3, 0.48, 0.50, 'l'),
             (0.76, 2.70, 5, 0.47, 0.48, 'o'), (0.95, 2.85, 5, 0.47, 0.48, 'l'),
             (1.02, 1.90, 2, 0.48, 0.50, 'o'), (1.17, 1.65, 0, 0.48, 0.51, 's'),
             (1.26, 2.50, 4, 0.47, 0.48, 'o'), (1.40, 2.60, 4, 0.47, 0.48, 'l'),
             (1.48, 1.30, -2, 0.48, 0.52, 'o'), (1.65, 1.02, -4, 0.48, 0.54, 's'),
             (1.80, 1.04, -4, 0.48, 0.54, 'l'), (1.90, 1.30, 2, 0.48, 0.53, 'i')]),
    # 7 · 9.50-11.38 de costado hacia el motor (clip al reves), golpes de zoom con giro
    dict(clip='m12', t0=1.70, rev=True, sp=[(0, 0.85), (5, 0.85)],
         kf=[(0.00, 1.00, 0, 0.45, 0.52), (0.35, 1.08, 1, 0.45, 0.52, 'l'),
             (0.47, 1.50, 7, 0.42, 0.55, 'o'), (0.68, 1.60, 8, 0.42, 0.55, 'l'),
             (0.78, 2.20, 13, 0.38, 0.57, 'o'), (0.90, 2.30, 13, 0.38, 0.57, 'l'),
             (0.97, 1.80, 7, 0.40, 0.56, 'o'), (1.17, 1.65, 4, 0.41, 0.56, 's'),
             (1.28, 2.05, 9, 0.38, 0.57, 'o'), (1.36, 2.10, 9, 0.38, 0.57, 'l'),
             (1.43, 1.60, 4, 0.40, 0.56, 'o'), (1.62, 1.45, 2, 0.41, 0.56, 's'),
             (1.883, 1.70, 6, 0.40, 0.56, 'i')]),
    # 8 · 11.38-11.83 rueda delantera con el disco
    dict(clip='m07', t0=0.0, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.10, 2, 0.45, 0.62), (0.45, 1.12, 2, 0.45, 0.62, 'l')]),
    # 9 · 11.83-12.32 rueda trasera y basculante
    dict(clip='m05', t0=6.00, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.06, 0, 0.5, 0.55), (0.483, 1.04, 0, 0.5, 0.55, 'l')]),
    # 10 · 12.32-12.92 grafica roja del costado
    dict(clip='m04', t0=0.0, sp=[(0, 1.0), (5, 1.0)],
         kf=[(0, 1.12, 0, 0.5, 0.45), (0.60, 1.06, 4, 0.5, 0.45, 's')]),
    # 11 · 12.92-13.72 cierre: moto entera de costado con arboles y cielo
    dict(clip='m07', t0=4.95, sp=[(0, 0.85), (5, 0.85)],
         kf=[(0, 1.06, 0, 0.5, 0.45), (0.80, 1.10, 1, 0.5, 0.45, 'l')]),
]
