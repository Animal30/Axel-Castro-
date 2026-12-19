"""Golden Motors weekend story (1080x1920) from Nahuel's facade photo with the silver BMW in front (2026-12-19).
The 3:4 photo keeps its full width (the BMW is never cut); foto.extend() adds sky above and street below.
Greeting on the sky above the sign, the message on the street below the BMW. No address pill (the sign and the account already say it).

  python3 finde.py <photo> <out.png> [--top 170] [--cache fill.npy] [--grade 1]"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageOps, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2
from foto import extend, grade, lama_rows, W, H
from gen import gold, white

try:
    import pillow_heif
    pillow_heif.register_heif_opener()       # iPhone photos arrive as HEIC
except ImportError:
    pass


def sky_top(can, T):
    """LaMa makes the far sky speckled and darker. Over the sky columns, fade the added rows into a clean sky: the
    photo's own clear blue, a little deeper towards the top like a real sky, with fine noise so it does not band.
    The tree columns keep LaMa (leaves continue upwards)."""
    f = can[T:T + 120].astype(np.float32)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    L = 0.2126 * R + 0.7152 * G + 0.0722 * B
    blue = (B > R + 30) & (L > 110) & (L < 225)
    cloud = (L > 185) & (f.max(-1) - f.min(-1) < 40)
    m = ((blue | cloud)[:30].mean(0) > 0.6).astype(np.float32)          # sky columns along the photo's top
    m = cv2.GaussianBlur(m[None, :], (0, 0), 20)[0]
    ref = np.median(f[blue], axis=0)                                     # the photo's clear blue
    top = ref * np.array([0.84, 0.89, 0.97], np.float32)
    r = np.arange(T, dtype=np.float32)[:, None, None]
    synth = top + (ref - top) * (r / T)
    synth = cv2.GaussianBlur(synth + np.random.default_rng(7).normal(0, 1.6, synth.shape).astype(np.float32), (0, 0), 0.6)
    w = np.clip((T - 25 - r) / 85, 0, 1); w = w * w * (3 - 2 * w)       # 0 near the photo, 1 from 110 rows up
    a = m[None, :, None] * w
    can[:T] = np.clip(can[:T] * (1 - a) + synth * a, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('photo'); ap.add_argument('out')
    ap.add_argument('--top', type=int, default=170)
    ap.add_argument('--band', type=int, default=70, help='street rows under the photo that LaMa repaints over the mirror seam')
    ap.add_argument('--cache')
    ap.add_argument('--title', default='¡BUEN FINDE!')
    ap.add_argument('--lines', nargs='*', default=['Le deseamos a toda la familia', 'de Golden un buen descanso'])
    ap.add_argument('--bottom', default='Los esperamos el lunes desde las 9 hs')
    ap.add_argument('--title-y', type=int, default=262); ap.add_argument('--title-size', type=int, default=180)
    ap.add_argument('--lines-y', type=int, default=1440); ap.add_argument('--bottom-y', type=int, default=1600)
    ap.add_argument('--grade', type=float, default=1.0); ap.add_argument('--vib', type=float, default=0.15)
    a = ap.parse_args()

    im = ImageOps.exif_transpose(Image.open(a.photo)).convert('RGB')
    ph = round(im.height * W / im.width)
    im = im.resize((W, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.0, 40, 2))
    B = H - a.top - ph
    can = extend(np.array(im), a.top, band=a.band, cache=a.cache, floor_base='raw', donor=150)  # asphalt: real texture
    if a.top:
        sky_top(can, a.top)
    if a.grade < 1:
        can = grade(can, hi=a.grade, knee=0.5, detail=1.15, vib=a.vib, expo=1.0)
    base = Image.fromarray(can).convert('RGBA')
    tb = gold(base, a.title, a.title_y, size=a.title_size, maxw=900)
    y = a.lines_y
    for ln in a.lines:
        y = white(base, ln, y, size=60, weight='SemiBold') - 6
    if a.bottom:
        yb = white(base, a.bottom, a.bottom_y, size=60, weight='Bold')
    print(f'photo rows {a.top}-{a.top + ph}, sign at ~{a.top + 401}-{a.top + 473}, title {a.title_y}-{tb}, '
          f'BMW tyres ~{a.top + 1234}, lines {a.lines_y}-{y}, bottom line {a.bottom_y}-{yb}')
    base.convert('RGB').save(a.out)


if __name__ == '__main__':
    main()
