"""Portadas de la Voge 650 DSX (Isa Franco Motos), 1080x1920.

Presentacion v3 (Nahuel 15-12 19:37, 'exactamente este momento'): m14 cuadro 487 (8.1167 s @60, el que sale en 0:12.200
del video), entero, con 'VOGE 650 DSX' 150 px justo arriba de su cabeza. (v1: m14 en 0.0 s; v2: m16 cuadro 8 con zoom 1.28.)
Showcase: cuadro m11 en 2.5 s (3/4 frente bajo, con cielo), 'VOGE' chico + '650 DSX' grande arriba, sin sticker.
Todo el texto queda dentro del recorte 3:4 de la grilla (y 240..1680).

Depende de cov5.py (isa-franco/benelli-cruiser-502/cov5.py) y de ex8.py (builder de la Keller Exotic,
no versionado; su cover_img se usa con el titulo grande fijo en S1=190, TY=410).
Uso: python3 cov.py <carpeta raw con m11.mp4 y m14.mp4> <carpeta de salida> <ruta ex8.py> <carpeta sin sticker>
"""
import importlib.util, inspect, os, subprocess, sys

RAW, OUT, EX8, NOST = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'benelli-cruiser-502'))
import cov5  # noqa: E402

VF = 'scale=1080:1920:flags=lanczos,hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8:3:3:0,eq=contrast=1.04:saturation=1.05'


def sh(c):
    subprocess.run(c, shell=True, check=True)


os.makedirs(OUT, exist_ok=True)
# Presentacion (v3, Nahuel 15-12 19:37): el momento exacto de su captura del video (0:12.200 = m14 cuadro 487 @60),
# cuadro entero sin zoom, 'VOGE 650 DSX' 150 px (la tipografia de antes) justo arriba de su cabeza (pelo en y 560).
sh(f'ffmpeg -v error -y -i {RAW}/m14.mp4 -vf "select=eq(n\\,487)" -vsync 0 -frames:v 1 {OUT}/m14_f487_4k.png')
cov5.base(f'{OUT}/m14_f487_4k.png', f'{OUT}/m14_f487_base.png', 1.0)
print(cov5.title(f'{OUT}/m14_f487_base.png', f'{OUT}/portada-presentacion.png', text='VOGE 650 DSX', size=150, bottom=535, cx=583))

# Showcase
sh(f'ffmpeg -v error -y -ss 2.5 -i {RAW}/m11.mp4 -frames:v 1 {OUT}/m11_25_4k.png')
sh(f'ffmpeg -v error -y -i {OUT}/m11_25_4k.png -vf "{VF}" {OUT}/m11_25.png')
sys.argv = [sys.argv[0]]
sp = importlib.util.spec_from_file_location('ex8', EX8)
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
m.W = NOST  # carpeta sin sticker
src = inspect.getsource(m.cover_img)
src = src.replace("    s1=140\n    while ImageFont.truetype(FD+'barlow-condensed-Black.ttf',s1).getlength(big)>800: s1-=4\n", "    s1=S1\n")
ns = dict(m.__dict__)
exec(src.replace('def cover_img(path,cy,small,big):', 'def cover_img2(path,cy,small,big,S1):'), ns)
ns['cover_img2'](f'{OUT}/m11_25.png', 410, 'VOGE', '650 DSX', 190).save(f'{OUT}/portada-showcase.png')
