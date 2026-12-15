"""Portadas de la Voge 650 DSX (Isa Franco Motos), 1080x1920.

Presentacion v2 (Nahuel 15-12 19:17, su captura): m16 cuadro 8 (0.1333 s @60), recorte 4K con zoom 1.28 anclado arriba
(x0 396, entra su zapatilla y el espejo derecho) para que 'VOGE 650 DSX' (120 px) quede arriba de su cabeza, sin sticker.
(v1 era m14 en 0.0 s con el titulo de 150 px.)
Showcase: cuadro m11 en 2.5 s (3/4 frente bajo, con cielo), 'VOGE' chico + '650 DSX' grande arriba, sin sticker.
Todo el texto queda dentro del recorte 3:4 de la grilla (y 240..1680).

Depende de cov5.py (isa-franco/benelli-cruiser-502/cov5.py) y de ex8.py (builder de la Keller Exotic,
no versionado; su cover_img se usa con el titulo grande fijo en S1=190, TY=410).
Uso: python3 cov.py <carpeta raw con m11.mp4 y m16.mp4> <carpeta de salida> <ruta ex8.py> <carpeta sin sticker>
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
# Presentacion (v2): cuadro exacto de la captura de Nahuel
sh(f'ffmpeg -v error -y -i {RAW}/m16.mp4 -vf "select=eq(n\\,8)" -frames:v 1 {OUT}/m16_f8_4k.png')
from PIL import Image
def base2(src, out, s, x0):
    im = Image.open(src); W, H = im.size
    cw, ch = round(W / s / 2) * 2, round(H / s / 2) * 2; x0 = max(0, min(W - cw, x0))
    im.crop((x0, 0, x0 + cw, ch)).save(out + '.crop.png')
    sh(f'ffmpeg -v error -y -i {out}.crop.png -vf "scale=1080:1920:flags=lanczos,{cov5.GRADE}" {out}')
base2(f'{OUT}/m16_f8_4k.png', f'{OUT}/m16_f8_base.png', 1.28, 396)
print(cov5.title(f'{OUT}/m16_f8_base.png', f'{OUT}/portada-presentacion.png', text='VOGE 650 DSX', size=120, bottom=382, cx=560))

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
