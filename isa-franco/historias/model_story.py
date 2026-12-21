# Historias "KELLER / <MODELO>" para consultas por DM (Nahuel 19-12 y 21-12): solo el modelo, sin precio ni detalles.
# Foto = un cuadro del clip 4K bajado a 1080x1920, sin vineta ni blur (regla de portadas Isa Franco); KELLER blanco espaciado + modelo en rojo arriba.
#   Exotic 150: clip Exotic 152016 (ex07), cuadro 188 a 60 fps (el de la captura de Nahuel) -> exotic
#   Sygnus 150: clip Sygnus 145522 (02), cuadro 61 a 60 fps (3/4 de frente con el local atras, como la Exotic) -> sygnus
# Uso: python3 model_story.py SRC_DIR OUT_DIR exotic|sygnus
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen.py')).read().split("\nEF='ex_far.jpg'")[0]
exec(src)
M = {'exotic': ('ex07_f188.png', 'EXOTIC 150', 'isafranco-historia-keller-exotic-150.jpg', False),
     'sygnus': ('cy02_f61.png', 'SYGNUS 150', 'isafranco-historia-keller-sygnus-150.jpg', True)}   # Sygnus: KELLER cae sobre el cartel blanco -> sombra mas marcada
photo, title, name, strong = M[sys.argv[3]]

def bg_clean(name):
    im = Image.open(os.path.join(SRC, name)).convert('RGB').resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    return grade(im).convert('RGBA')

def kel(img, y, size=84, strong=False):
    f = F('Bold', size); m = mask_new(); d = ImageDraw.Draw(m); tr = 18
    w = spaced_w(d, 'KELLER', f, tr); spaced(d, (W / 2 - w / 2, y), 'KELLER', f, 255, tr)
    bb = m.getbbox(); composite(img, m, (255, 255, 255), shadow=1.0 if strong else 0.85, blur=9 if strong else 14, off=3 if strong else 5, outline=0.8 if strong else 0.45)
    return bb[3] + 12

img = bg_clean(photo)
y = kel(img, 210, strong=strong)
headline(img, y, title, size=190, maxw=900)
os.makedirs(OUT, exist_ok=True)
img.convert('RGB').save(f'{OUT}/{name}', quality=96, subsampling=0)
print(name)
