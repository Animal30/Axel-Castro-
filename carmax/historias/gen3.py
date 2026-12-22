# Dos historias simples de CarMax, solo con autos: consignación y parte de pago (1080x1920), una encuesta en cada una.
# Uso: python3 gen3.py FONDOS_DIR OUT_DIR
#   FONDOS_DIR = carmax/historias/consignacion-y-parte-de-pago/fuentes (c2 = Nivus en consignación, p2 = Amarok;
#   de dónde sale cada fondo: FONDOS en gen2.py). Reusa los helpers de gen2.py y gen.py.
# La encuesta de Instagram se pone al subir la historia, en la zona libre de ENCUESTA (sin pregunta: "¡Sí! 🙋" / "Más adelante").
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen2 as S2

G = S2.G; F = G.F; W, H = G.W, G.H

def badge(img, y, text, size=44, tr=3):
    """cartel naranja degradado lleno; devuelve el borde de abajo"""
    f = F('Black', size); d = ImageDraw.Draw(img); tw = G.spaced_w(d, text, f, tr)
    pw, ph = tw + 64, size + 34; x0 = W / 2 - pw / 2
    m = G.mask_new(); ImageDraw.Draw(m).rounded_rectangle((x0, y, x0 + pw, y + ph), 20, fill=255)
    sh = m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.55))
    z = Image.new('L', (W, H), 0); img.alpha_composite(Image.merge('RGBA', [z, z, z, sh]), (0, 8))
    g = np.clip((np.arange(H) - y) / ph, 0, 1)[:, None, None]
    col = np.broadcast_to(G.ORA1 * (1 - g) + G.ORA2 * g, (H, W, 3))
    img.alpha_composite(Image.fromarray(np.dstack([col, np.asarray(m, np.float32)[..., None]]).astype(np.uint8), 'RGBA'))
    bb = f.getbbox(text)
    G.spaced(ImageDraw.Draw(img), (x0 + 32, y + ph / 2 - (bb[1] + bb[3]) / 2), text, f, (255, 255, 255, 255), tr)
    return y + ph

def consignacion():   # Nivus en consignación: cielo libre hasta y 950 (letras del cartel desde x 880, y 391-643), auto desde 979
    img = S2.bg('c2'); y = S2.chip(img, 285, 'CONSIGNACIÓN')
    y = S2.chica(img, y + 12, '¿QUERÉS VENDER', 68)
    y = S2.big(img, y + 16, 'TU AUTO?', 150, maxw=560)
    y = S2.lineas(img, y + 18, 'Lo traés o nos mandás las fotos', size=46)
    badge(img, y + 20, '¡NOS ENCARGAMOS DE TODO!')
    return img

def parte_de_pago():  # Amarok bajo el cartel: cartel hasta y 410, techo desde 641, piso libre 1250-1600
    img = S2.bg('p2'); y = S2.chica(img, 428, '¿QUERÉS CAMBIAR', 60)
    S2.big(img, y + 14, 'TU AUTO?', 120)
    y = S2.lineas(img, 1266, 'Recibimos tu usado como parte de pago', size=48)
    badge(img, y + 18, '¡Y FINANCIAMOS!')
    return img

HISTORIAS = {'consignacion': (consignacion, 'c2'), 'parte-de-pago': (parte_de_pago, 'p2')}
ENCUESTA = {'consignacion': (200, 750, 880, 950), 'parte-de-pago': (200, 1428, 880, 1580)}  # zona libre (x0, y0, x1, y1)

if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for k, (fn, _) in HISTORIAS.items():
        fn().convert('RGB').save(f'{out}/carmax-historia-{k}.jpg', quality=95, subsampling=0); print(k)
