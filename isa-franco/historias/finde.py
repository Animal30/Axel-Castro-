# Portada/historia de fin de semana (Nahuel 19-12): misma foto y tipografia que la historia 07 (salon, Barlow Condensed rojo).
# Uso: python3 finde.py SRC_DIR OUT_DIR
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen.py')).read().split("\nEF='ex_far.jpg'")[0]
exec(src)

def white_line(img, y, text, size, tr=8, maxw=960):
    f = F('Bold', size); d0 = ImageDraw.Draw(img)
    while spaced_w(d0, text, f, tr) > maxw: size -= 2; f = F('Bold', size)
    m = mask_new(); d = ImageDraw.Draw(m); w = spaced_w(d, text, f, tr)
    spaced(d, (W / 2 - w / 2, y), text, f, 255, tr)
    bb = m.getbbox(); composite(img, m, (255, 255, 255), shadow=0.85, blur=14, off=5, outline=0.45)
    return bb[3] + 14

def finde():
    img = bg('sal_c.jpg')
    y = 300                                              # todo el texto dentro del recorte del feed (y 285-1635)
    y = white_line(img, y, 'LES DESEAMOS A TODA LA FAMILIA', 66)
    y = white_line(img, y, 'DE ISA FRANCO QUE TENGAN UN', 66)
    y = headline(img, y + 4, 'BUEN FIN', size=170)
    y = headline(img, y - 14, 'DE SEMANA', size=170)
    info_pill(img, 1520, 'Los esperamos el lunes a partir de las 9', icon='clock', size=42)
    return img

os.makedirs(OUT, exist_ok=True)
finde().convert('RGB').save(f'{OUT}/isafranco-portada-buen-fin-de-semana.jpg', quality=95, subsampling=0)
print('ok')
