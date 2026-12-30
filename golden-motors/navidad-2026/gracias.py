"""Golden Motors second Christmas story (Nahuel 2026-12-24): a thank-you to the clients, emotional, no sales.
Goes right after the "llevate tu auto" Amarok story, so it keeps its look: light grey studio, felt gnomes,
kraft paper, red bow, the same white + gold titles and the Golden lockup at the bottom.

    python3 gracias.py scene.png out.png

scene.png = Canva image (generate-image with escena/canva-escena-regalo.png as style reference, prompt in PROMPT),
exported at 1080x1920 (copy of the old full-bleed story page with its photo swapped, then export png).
The scene is scaled down and set lower so the text fits on top; the grey wall around it is a smooth surface fitted
to the scene's own background, so there is no seam."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
from regalo import text_mask, place, lockup, W, H
from title_style import _f

PROMPT = ("Photorealistic studio photo, vertical 9:16, in exactly the same style, light and colours as the reference: the same "
          "light grey seamless studio background, the same small felt Christmas gnomes with tall red pointy hats with little white "
          "snowflakes, long white beards and red suits, the same brown kraft paper and shiny red satin ribbon. Remove the pickup "
          "truck completely. In the centre stands one small gift box wrapped in brown kraft paper with a red satin bow, and a "
          "silver car key on a ring hangs from the bow. A family of five felt gnomes is gathered close around the gift: a tall "
          "grandfather, a mother, a father and two small children, two of them hugging. A thin string of warm golden fairy lights "
          "curls on the floor around the group. Top 48% empty wall, bottom 18% empty floor. No text, no logos, no people.")

KICK = 'EN ESTA NAVIDAD'
BIG = 'GRACIAS'
SUB = 'POR SER PARTE DE LA FAMILIA GOLDEN'
BODY = ['Les deseamos lo mejor a ustedes y a sus familias', 'Que no falten la paz, la salud y los abrazos']
LOGO_Y, LOGO_H = 1566, 96
SCENE_BOTTOM = 1530          # lowest scene content (floor scraps, fairy lights) may reach this row


def content_box(a):
    g = a.mean(2); ref = g[:, :30].mean(1, keepdims=True)
    m = np.abs(g - ref) > 18
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max(), ys.max(), m


def bg_surface(a, m, cx_map, cy_map):
    """Quadratic surface per channel fitted to the scene's empty wall/floor, evaluated at scene coords (cx_map, cy_map)."""
    keep = ~np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(41))).astype(bool)
    ys, xs = np.nonzero(keep[::6, ::6]); ys, xs = ys * 6, xs * 6
    u, v = xs / W * 2 - 1, ys / H * 2 - 1
    A = np.stack([np.ones_like(u), u, v, u * u, v * v, u * v], 1)
    U, V = cx_map / W * 2 - 1, cy_map / H * 2 - 1
    B = np.stack([np.ones_like(U), U, V, U * U, V * V, U * V], -1)
    out = np.zeros(cx_map.shape + (3,), np.float32)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, a[ys, xs, c], rcond=None)
        out[..., c] = B @ coef
    return np.clip(out, 180, 230)


def build(scene_png, out):
    sc = Image.open(scene_png).convert('RGB').resize((W, H), Image.LANCZOS)
    a = np.asarray(sc).astype(np.float32)
    x0, y0, x1, y1, m = content_box(a)
    print('scene content', x0, y0, x1, y1)

    img = Image.new('RGBA', (W, H))
    # titles first, on a transparent layer, to know where the text ends
    txt = Image.new('RGBA', (W, H)); SH = 0.18
    y = place(txt, text_mask(KICK, _f('Bold', 72), tr=10, shear=SH), W / 2, 250, (255, 255, 255), shadow=0.55, blur=10, off=(0, 4))
    y = place(txt, text_mask(BIG, _f('Black', 236), tr=4, shear=SH), W / 2, y + 18, 'gold', outline=4, shadow=0.35, blur=16)
    size = 64
    while True:
        sm = text_mask(SUB, _f('Bold', size), tr=4, shear=SH)
        if sm.width <= 930: break
        size -= 2
    y = place(txt, sm, W / 2, y + 22, (255, 255, 255), shadow=0.6, blur=9, off=(0, 3))
    d = ImageDraw.Draw(txt); fb = _f('Medium', 42); y += 26
    for line in BODY:
        w = d.textlength(line, font=fb)
        d.text((W / 2 - w / 2, y), line, font=fb, fill=(58, 48, 44, 255)); y += 54
    text_end = y
    print('text ends', text_end, 'sub size', size)

    # scale the scene so its content sits between the text and SCENE_BOTTOM, centred
    top = text_end + 34
    s = (SCENE_BOTTOM - top) / (y1 - y0)
    s = min(s, 0.86)
    sw, sh = round(W * s), round(H * s)
    ox = round(W / 2 - sw / 2); oy = round(top - y0 * s)
    print('scale', round(s, 3), 'offset', ox, oy)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = bg_surface(a, m, (xx - ox) / s, (yy - oy) / s)
    rng = np.random.default_rng(7); base += rng.normal(0, 1.0, base.shape)
    small = sc.resize((sw, sh), Image.LANCZOS)
    fm = Image.new('L', (sw, sh), 0); ImageDraw.Draw(fm).rectangle((40, 40, sw - 41, sh - 41), fill=255)
    fm = fm.filter(ImageFilter.GaussianBlur(22))
    canvas = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    canvas.paste(small, (ox, oy), fm)
    canvas.alpha_composite(txt)
    lockup(canvas, LOGO_Y, LOGO_H)
    canvas.convert('RGB').save(out); print('ok', out)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
