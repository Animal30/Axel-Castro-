# Historia "KELLER EXOTIC 150" (Nahuel 19-12): el cuadro exacto de su captura = clip Exotic 152016 (ex07), cuadro 188 a 60 fps (3.133 s),
# 4K bajado a 1080x1920 sin vineta ni blur (regla de portadas Isa Franco); solo el modelo, misma tipografia que las historias.
# Uso: python3 exotic_story.py SRC_DIR OUT_DIR [top|bottom]
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen.py')).read().split("\nEF='ex_far.jpg'")[0]
exec(src)
POS = sys.argv[3] if len(sys.argv) > 3 else 'top'

def bg_clean(name):
    im = Image.open(os.path.join(SRC, name)).convert('RGB').resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    return grade(im).convert('RGBA')

def kel(img, y, size=84):
    f = F('Bold', size); m = mask_new(); d = ImageDraw.Draw(m); tr = 18
    w = spaced_w(d, 'KELLER', f, tr); spaced(d, (W / 2 - w / 2, y), 'KELLER', f, 255, tr)
    bb = m.getbbox(); composite(img, m, (255, 255, 255), shadow=0.85, blur=14, off=5, outline=0.45)
    return bb[3] + 12

img = bg_clean('ex07_f188.png')
y = 210 if POS == 'top' else 1400
y = kel(img, y)
headline(img, y, 'EXOTIC 150', size=190, maxw=900)
os.makedirs(OUT, exist_ok=True)
img.convert('RGB').save(f'{OUT}/isafranco-historia-keller-exotic-150{"" if POS == "top" else "-abajo"}.jpg', quality=96, subsampling=0)
print('ok')
