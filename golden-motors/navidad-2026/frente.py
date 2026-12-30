"""Golden Motors Christmas thank-you story, final mix (Nahuel 2026-12-24): the real storefront as the background of the
whole story (photo IMG_4476 extended with sky and street, the same base as historias/finde.py) under a deep green veil,
with the green card's typography and gold frame (opciones.py option 1). Text sits on the sky, on the dark entrance and
on the street, so the GOLDEN MOTORS sign and the cars stay clear.

  python3 frente.py base.npy out.png        base.npy = finde.py's LaMa canvas cache (--top 170 --band 70, donor 150)"""
import os, sys, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'historias'))
from finde import sky_top
from opciones import text_layer, put, lines_centered, ornament, serif, script, GOLD_TXT, CREAM, W, H

VEIL, GREEN = 0.36, np.array([8, 62, 44.])
T = 170


def build(base_npy, out):
    can = np.load(base_npy).copy(); sky_top(can, T)
    a = can.astype(np.float32)
    a = a * (1 - VEIL) + GREEN * VEIL                                 # even green veil, no bands
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img)
    for inset, wdt in [(52, 2), (64, 1)]:
        d.rectangle((inset, 180 + inset - 52, W - inset, H - 180 - inset + 52), outline=GOLD_TXT + (190,), width=wdt)
    # sky: Gracias (sign at ~571-643 stays clear)
    y = put(img, text_layer('Gracias', script(220)), W / 2, 288, 'foil', shadow=0.9, blur=10, off=(0, 6))
    print('sky text ends', y)
    # dark entrance: ornament + message
    y = 690; ornament(img, y); y += 40
    y = lines_centered(img, ['por elegirnos, por confiar en nosotros', 'y por ser parte de la familia Golden'], serif(54, 600), y, CREAM, shadow=0.85)
    print('message ends', y)
    # street, below the BMW: wishes
    y = lines_centered(img, ['Les deseamos una Navidad llena de paz,', 'salud y abrazos con los que más quieren'], serif(46, 600, italic=True), 1452, CREAM, shadow=0.9)
    y = put(img, text_layer('FELICES FIESTAS', serif(40, 700), tracking=14), W / 2, y + 18, (240, 206, 128), shadow=0.9, blur=6)
    print('street text ends', y)
    img.convert('RGB').save(out); print('ok', out)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
