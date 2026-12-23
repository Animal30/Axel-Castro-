# Historia "BUEN MIÉRCOLES / Estamos atendiendo hasta las 19 hs" (1080x1920), mismo estilo que la portada de buen finde.
# Uso: python3 miercoles.py SRC_DIR OUT_DIR
# Foto: sal_f.jpg = cuadro 13.8 s del clip del salon dji_export_20261201_164048 (Drive 1tvMO6jAYQN4M-uor7IAaTMlrFYKaIHer),
# Keller roja al frente, ventanal con jacaranda. Antes de guardarla se borraron (cv2.inpaint) dos personas lejanas
# en la calle: una moto detras del taxi (x1375-1422 y1105-1168) y una figura junto al poste (x1305-1345 y1080-1145).
# Aca se endereza la camara 5 grados para que las columnas del ventanal queden verticales.
import sys, os, math
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen.py')).read().split("\nEF='ex_far.jpg'")[0]
exec(src)

def bg_level(name, angle=-5.0, zoom=1.0, cx=0.5, cy=0.5):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    w, h = im.size; t = math.radians(abs(angle))
    z = max((w * math.cos(t) + h * math.sin(t)) / w, (w * math.sin(t) + h * math.cos(t)) / h) * zoom
    im = im.rotate(angle, resample=Image.BICUBIC)
    cw, ch = w / z, h / z
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    return vignette(grade(im)).convert('RGBA')

def miercoles():
    img = bg_level('sal_f.jpg')
    y = small_head(img, 300, 'BUEN', size=100)
    y = headline(img, y - 6, 'MIÉRCOLES', size=200)
    info_pill(img, y + 6, 'Estamos atendiendo hasta las 19 hs', icon='clock', size=42)
    return img

os.makedirs(OUT, exist_ok=True)
miercoles().convert('RGB').save(f'{OUT}/isafranco-historia-buen-miercoles-hasta-las-19.jpg', quality=95, subsampling=0)
print('ok')
