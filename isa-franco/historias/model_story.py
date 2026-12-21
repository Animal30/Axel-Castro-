# Historias "KELLER / <MODELO>" para consultas por DM (Nahuel 19-12 y 21-12): solo el modelo, sin precio ni detalles.
# Foto = un cuadro del clip 4K bajado a 1080x1920, sin vineta ni blur (regla de portadas Isa Franco); KELLER blanco espaciado + modelo en rojo arriba.
#   Exotic 150: clip Exotic 152016 (ex07), cuadro 188 a 60 fps (el de la captura de Nahuel) -> exotic
#   Sygnus 150: clip Sygnus 145522 (02), cuadro 0 a 60 fps (3/4 de frente, moto ENTERA) con el fondo agrandado por sygnus_ext.py
#               para que la moto quede centrada y con aire (Nahuel 21-12: lo principal siempre centrado y sin cortar; el cuadro 61 cortaba la cola) -> sygnus
# Uso: python3 model_story.py SRC_DIR OUT_DIR exotic|sygnus
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen.py')).read().split("\nEF='ex_far.jpg'")[0]
exec(src)
# (foto, titulo, archivo, sombra fuerte en KELLER, recorte (zoom, x0, y0) en pixeles del 4K o None)
# (..., y de KELLER, tamano del modelo)
M = {'exotic': ('ex07_f188.png', 'EXOTIC 150', 'isafranco-historia-keller-exotic-150.jpg', False, None, 210, 190),
     'sygnus': ('cy02_f0_ext.png', 'SYGNUS 150', 'isafranco-historia-keller-sygnus-150.jpg', True, None, 190, 172)}   # fondo de sygnus_ext.py; titulo por encima del parabrisas
photo, title, name, strong, crop, ky, hs = M[sys.argv[3]]

def bg_clean(name, crop=None):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    if crop:
        z, x0, y0 = crop; cw, ch = im.width / z, im.height / z
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    im = im.resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    return grade(im).convert('RGBA')

def kel(img, y, size=84, strong=False):
    f = F('Bold', size); m = mask_new(); d = ImageDraw.Draw(m); tr = 18
    w = spaced_w(d, 'KELLER', f, tr); spaced(d, (W / 2 - w / 2, y), 'KELLER', f, 255, tr)
    bb = m.getbbox(); composite(img, m, (255, 255, 255), shadow=1.0 if strong else 0.85, blur=9 if strong else 14, off=3 if strong else 5, outline=0.8 if strong else 0.45)
    return bb[3] + 12

img = bg_clean(photo, crop)
y = kel(img, ky, strong=strong)
headline(img, y, title, size=hs, maxw=900)
os.makedirs(OUT, exist_ok=True)
img.convert('RGB').save(f'{OUT}/{name}', quality=96, subsampling=0)
print(name)
