# Render de los 3 videos de José: python3 run.py v1 v2 v3
import sys, os
sys.path.insert(0, '/home/user/jf'); import jf, edl
M = '/home/user/jf/mus/'
GR = {
 'v1': ['franco hace', 'tantos años', 'que está', 'vendiendo', 'motocicletas', 'pasando por', 'honda', 'kawasaki', 'suzuki', 'kymco',
        'son todas marcas', 'extraordinarias', 'y ahora', 'no tenemos', 'poca cosa', 'porque la gente', 'de keller', 'ha hecho productos',
        'excepcionales', 'no todas', 'las fábricas', 'tienen la inquietud', 'de hacer cosas', 'acabadas', 'importantes', 'trascendentes',
        'y esto', 'lo están haciendo', 'nosotros tenemos', 'mucha experiencia', 'en el tema', 'de motos', 'vale la pena', 'que la gente',
        'venga', 'y que vea', 'los distintos', 'productos de keller'],
 'v2': ['hoy día', 'se habla mucho', 'de keller', 'realmente', 'y keller', 'es un producto', 'que honra', 'a córdoba', 'en materia',
        'de calidad', 'industrial', 'honra', 'porque tiene', 'cosas fantásticas', 'realmente estamos', 'muy conformes', 'y muy contentos',
        'con la gama', 'de productos', 'que nos está', 'proponiendo', 'la gente de keller', 'que son personas', 'entusiastas', 'que tienen',
        'mucho oficio', 'para nosotros', 'es un distingo', 'poder representar', 'la marca keller'],
 'v3': ['esto es', 'una recomendación', 'de fondo', 'es mi invitación', 'a que vengan', 'a sagrada familia', 'van a encontrar',
        'las motos', 'que están buscando', 'van a encontrar', 'el oficio', 'van a encontrar', 'la sabiduría', 'los conocimientos', 'de antaño',
        'que vienen', 'de muy lejos', 'y eso', 'para nosotros', 'es un gusto', 'y compromiso serio', 'así que vengan', 'a ver', 'y a sentir',
        'la experiencia', 'de la moto']}
def t_out(PH, pi):
    res, _ = jf.timeline(PH); return next(t for p, k, s, e, t in res if p == pi)
for v in sys.argv[1:]:
    PH = getattr(edl, v.upper()); cov = f'/home/user/jf/cov/portada-{v}.png'
    if v == 'v1':   # Innerbloom: el bombo entra (63.35 s de la cancion, medido) justo con la primera moto (Nahuel 17-12: motos solo en la frase 3)
        jf.build(v, PH, cov, M + 'innerbloom.wav', 63.35 - t_out(PH, 3), musl=-23, fix={'estaba': 'está'}, sub_groups=GR[v])
    elif v == 'v2':  # Sweet Dreams (upload 72e8139d) desde el inicio
        jf.build(v, PH, cov, '/home/user/bn/mus/sweetdreams.wav', 0.0, musl=-24, sub_groups=GR[v])
    else:            # Nahuel 16-12: nada de electro con bajos, algo suave tipo 505 muy bajito -> intro de Innerbloom (solo pads, sin beat ni bajo, 0-60 s)
        jf.build(v, PH, cov, M + 'innerbloom.wav', 0.0, musl=-26, sub_groups=GR[v], fix={'antaño': 'de antaño'})
