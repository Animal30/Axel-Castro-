"""Golden Motors story (1080x1920) from a vertical phone photo of a car that is wider than 9:16 allows.
The photo is kept whole at full width (the car is never cropped, Nahuel's cover rule). The missing height is split
between a strip of ceiling on top (mostly under Instagram's top bar) and a strip of floor at the bottom.
--fill lama (default): LaMa inpainting (CPU, ONNX, ~210 MB downloaded once to ~/.cache/lama/) continues the ceiling
upwards (truss, lamp pole, wall); the floor is a perspective-stretched mirror of the photo's floor, smoothed, with LaMa
repainting a wide band under the photo so there is no seam, then colour-matched and given the photo's own fine grain.
LaMa alone fails on the floor (grey flat band), so the floor needs the mirror underneath.
--fill mirror: the older photo-only method (mirrored strips, visible symmetry on close look).
Then a grade takes the white down (walls to light grey, richer floor and red) without any band or vignette.
Never blurred bands (Nahuel's rule). Title in the Golden style (title_style.py) with a dark edge on the brand line so it
reads on the white wall, then the version line (gen.py helpers). No address pill: the account already says it.

  python3 foto.py <photo> <out.png> [--top 240] [--fill lama|mirror] [--check]
2026-12-19: red Sandero Intens 2023 (WhatsApp photo 959x1280, Drive 16kv4IlOcZYOJiuggjJZ2V6OA7jhIuu4e)."""
import argparse, os, sys
import numpy as np, cv2
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from title_style import title_layer
from gen import white, pill, ADDR

W, H = 1080, 1920
# Sandero photo, in the photo scaled to 1080 wide: lamp hanging from the ceiling, and where to borrow plain ceiling from
LAMP = (128, 282, 8, 184)        # x0, x1, y0, y1
LAMP_DX = 168                    # copy ceiling from this many px to the right


def defocus(band, sigma, w):
    """Blend band with a blurred copy; w is a per-row weight (0 sharp .. 1 fully blurred)."""
    bl = cv2.GaussianBlur(band.astype(np.float32), (0, 0), sigma)
    return (band * (1 - w) + bl * w).clip(0, 255).astype(np.uint8)


def grade(rgb, hi=0.82, knee=0.45, detail=1.15, vib=0.12, expo=1.0):
    """Less white without bands: the brightest areas (white walls, light floor) come down towards hi with a soft shoulder
    above the knee, applied to a smoothed luminance so wall and floor texture stays (and gets a bit more local contrast),
    plus a little colour (vibrance) so the red car keeps its punch. Nahuel 2026-12-19: 'se ve bastante blanca'."""
    f = rgb.astype(np.float32) / 255.
    L = f @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    base = cv2.ximgproc.guidedFilter(L, L, 16, 1e-3)
    c = 1 - (hi - knee) / (1 - knee)
    t = np.clip(base - knee, 0, None) / (1 - knee)
    nb = np.where(base > knee, knee + (1 - knee) * t * (1 - c * t), base)
    L2 = (nb + (L - base) * detail) * expo
    out = f * (L2 / np.maximum(L, 1e-4))[..., None]
    sat = out.max(-1) - out.min(-1)
    Lo = out @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    out = Lo[..., None] + (out - Lo[..., None]) * (1 + vib * (1 - np.clip(sat, 0, 1)))[..., None]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


LAMA_URL = 'https://huggingface.co/Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx'
LAMA_PATH = os.path.expanduser('~/.cache/lama/lama_fp32.onnx')
_sess = None


def lama(img, hole):
    """LaMa on one 512x512 tile: img uint8 RGB, hole bool (True = fill). Returns the filled tile."""
    global _sess
    if _sess is None:
        import onnxruntime as ort
        if not os.path.exists(LAMA_PATH):
            import urllib.request
            os.makedirs(os.path.dirname(LAMA_PATH), exist_ok=True)
            urllib.request.urlretrieve(LAMA_URL, LAMA_PATH + '.part'); os.replace(LAMA_PATH + '.part', LAMA_PATH)
        _sess = ort.InferenceSession(LAMA_PATH, providers=['CPUExecutionProvider'])
    m = hole.astype(np.float32)
    x = img.astype(np.float32) / 255. * (1 - m[..., None])
    out = _sess.run(None, {'image': x.transpose(2, 0, 1)[None], 'mask': m[None, None]})[0][0].transpose(1, 2, 0)
    return np.clip(out, 0, 255).astype(np.uint8)


def lama_rows(can, known, r0, xs=(0, 284, 568)):
    """Fill the unknown pixels of rows r0..r0+512 in overlapping tiles, left to right, each tile seeing the earlier fills."""
    for x0 in xs:
        crop = can[r0:r0 + 512, x0:x0 + 512]
        hole = ~known[r0:r0 + 512, x0:x0 + 512]
        if hole.any():
            res = lama(crop, hole)
            crop[hole] = res[hole]
            known[r0:r0 + 512, x0:x0 + 512] = True


def match_colour(can, r0, r1, ref, amount=0.8):
    """Shift the mean colour of rows r0..r1 towards the reference rows (LaMa drifts to a cooler grey on the floor)."""
    reg = can[r0:r1].astype(np.float32)
    gain = 1 + amount * (ref.reshape(-1, 3).mean(0) / (reg.reshape(-1, 3).mean(0) + 1e-6) - 1)
    can[r0:r1] = np.clip(reg * gain, 0, 255).astype(np.uint8)


def grain(can, r0, r1, donor_r0, target=8.0, sig=1.6, donor_r1=None):
    """Give rows r0..r1 the fine texture of real photo rows (donor, flipped left-right) up to the target level.
    With donor_r1 the donor is only rows donor_r0..donor_r1 (pure floor, no car), tiled with alternating flips."""
    reg = can[r0:r1].astype(np.float32)
    n = r1 - r0
    if donor_r1 is None:
        don = can[donor_r0:donor_r0 + n].astype(np.float32)[:, ::-1]
    else:
        d = can[donor_r0:donor_r1].astype(np.float32)[:, ::-1]
        reps = [d if i % 2 == 0 else d[::-1, ::-1] for i in range(n // len(d) + 1)]
        don = np.concatenate(reps)[:n]
    dhf = don - cv2.GaussianBlur(don, (0, 0), sig)
    have = reg - cv2.GaussianBlur(reg, (0, 0), sig)
    hs = np.sqrt((have ** 2).mean(axis=(1, 2)))
    k = np.sqrt(np.clip(target ** 2 - hs ** 2, 0, None)) / (np.sqrt((dhf ** 2).mean()) + 1e-6)
    can[r0:r1] = np.clip(reg + dhf * k[:, None, None], 0, 255).astype(np.uint8)


def ceiling_strip(ph_arr, T):
    band = ph_arr[:T][::-1].copy()                       # band row T-1 = photo row 0 (seamless join)
    x0, x1, y0, y1 = LAMP
    r0, r1 = max(0, T - 1 - y1), T - 1 - y0               # band rows where the mirrored lamp would show
    if r1 > 0:
        blk = band[r0:r1, x0 + LAMP_DX:x1 + LAMP_DX].astype(np.float32)
        old = band[r0:r1, x0:x1].astype(np.float32)
        a = np.ones(x1 - x0, np.float32); f = 14
        a[:f] = np.linspace(0, 1, f); a[-f:] = np.linspace(1, 0, f)
        band[r0:r1, x0:x1] = (blk * a[None, :, None] + old * (1 - a[None, :, None])).astype(np.uint8)
    w = ((1 - np.arange(T) / T) ** 1.2)[:, None, None]    # 1 at the top edge, 0 at the photo
    return defocus(band, 3.5, w * 0.85)


def floor_strip(ph_arr, B, r=2.6, fade=34):
    ph = ph_arr.shape[0]
    src_rows = int(np.ceil(B / (r - 1) * np.log(r))) + 4
    src = ph_arr[ph - src_rows:].copy()
    # dark tyre mark: darker than the local floor tone, in the middle-right of the floor
    g = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY).astype(np.float32)
    tone = cv2.GaussianBlur(g, (0, 0), 35)
    mark = ((g < tone - 14) & (np.arange(W)[None, :] > 560) & (np.arange(W)[None, :] < 940)).astype(np.uint8) * 255
    mark = cv2.dilate(cv2.morphologyEx(mark, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((9, 9), np.uint8))
    clean = cv2.inpaint(src, mark, 9, cv2.INPAINT_TELEA)
    clean = cv2.GaussianBlur(clean, (0, 0), 0.8)
    # mirror + perspective stretch: band row u reads source distance v(u) above the photo's bottom edge
    u = np.arange(B, dtype=np.float32)
    v = B / (r - 1) * np.log1p((r - 1) * u / B)
    rows = (src_rows - 1 - v).astype(np.float32)
    mapy = np.repeat(rows[:, None], W, 1); mapx = np.repeat(np.arange(W, dtype=np.float32)[None, :], B, 0)
    a = cv2.remap(src, mapx, mapy, cv2.INTER_LINEAR)
    b = cv2.remap(clean, mapx, mapy, cv2.INTER_LINEAR)
    wc = np.clip(u / fade, 0, 1)[:, None, None]           # tyre mark fades out just below the photo
    band = (a * (1 - wc) + b * wc).astype(np.uint8)
    wb = (u / B)[:, None, None] * 0.9
    return defocus(band, 2.2, wb)


def extend(ph_arr, T, fill='lama', band=200, cache=None, floor_base='smooth', donor=None):
    """Canvas 1080x1920 with the photo (already 1080 wide) at row T and the missing rows filled above and below."""
    ph = ph_arr.shape[0]; B = H - T - ph
    assert B > 0, 'photo already taller than the story'
    if fill == 'lama' and cache and os.path.exists(cache):
        return np.load(cache)                                          # same photo/top/band: reuse the LaMa fill
    can = np.zeros((H, W, 3), np.uint8)
    can[T:T + ph] = ph_arr
    y = T + ph
    if fill == 'mirror':
        if T: can[:T] = ceiling_strip(ph_arr, T)
        can[y:] = floor_strip(ph_arr, B)
        return can
    known = np.zeros((H, W), bool); known[T:y] = True
    if T:
        lama_rows(can, known, 0)                                       # ceiling or sky, wall, trees continue upwards
    fl = floor_strip(ph_arr, B).astype(np.float32)
    if floor_base == 'smooth':
        can[y:] = cv2.GaussianBlur(fl, (0, 0), 30).astype(np.uint8)    # smooth floor tone, no mirrored stains
    else:                                                              # 'raw': even textures (asphalt) keep the mirror
        can[y:] = fl.astype(np.uint8)
    known = np.ones((H, W), bool); known[y - 6:y + min(band, B)] = False
    lama_rows(can, known, H - 512)                                     # LaMa joins photo and floor, no seam
    match_colour(can, y - 6, H, can[y - 60:y - 6])
    if donor:                                                          # only the floor rows right above (no car)
        grain(can, y - 6, H, y - 6 - donor, donor_r1=y - 6)
    else:
        grain(can, y - 6, H, y - 6 - (H - y + 6))                     # texture of the floor right above
    if cache:
        np.save(cache, can)
    return can


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('photo'); ap.add_argument('out')
    ap.add_argument('--brand', default='RENAULT'); ap.add_argument('--model', default='SANDERO')
    ap.add_argument('--sub', default='1.6 16V · 2023'); ap.add_argument('--sub-size', type=int, default=64)
    ap.add_argument('--pill', default='', help="e.g. 'Golden Motors · ' + ADDR (Nahuel 2026-12-19: no address, the account says it)")
    # grade delivered 2026-12-19 v2 (Nahuel: 'se ve bastante blanca'): white walls to light grey, richer floor and red
    ap.add_argument('--grade', type=float, default=0.74, help='where pure white ends up (1 = no grade)')
    ap.add_argument('--knee', type=float, default=0.35); ap.add_argument('--detail', type=float, default=1.3)
    ap.add_argument('--vib', type=float, default=0.22); ap.add_argument('--expo', type=float, default=0.92)
    ap.add_argument('--brand-shadow', type=float, default=0.85)
    ap.add_argument('--top', type=int, default=240)
    ap.add_argument('--fill', choices=['lama', 'mirror'], default='lama')
    ap.add_argument('--band', type=int, default=200, help='floor rows under the photo that LaMa repaints')
    ap.add_argument('--title-y', type=int, default=None); ap.add_argument('--size', type=int, default=185)
    ap.add_argument('--brand-size', type=int, default=60)
    ap.add_argument('--sub-y', type=int, default=None); ap.add_argument('--pill-y', type=int, default=None)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--cache', help='.npy of the filled canvas (LaMa is slow; reuse it while only text or grade change)')
    a = ap.parse_args()

    im = Image.open(a.photo).convert('RGB')
    ph = round(im.height * W / im.width)
    im = im.resize((W, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    ph_arr = np.array(im)
    T = a.top
    can = extend(ph_arr, T, a.fill, a.band, a.cache)
    y = T + ph

    if a.grade < 1:
        can = grade(can, hi=a.grade, knee=a.knee, detail=a.detail, vib=a.vib, expo=a.expo)
    base = Image.fromarray(can).convert('RGBA')
    ty = a.title_y if a.title_y is not None else T + LAMP[3] + 4          # brand line just under the lamp
    lay, bot = title_layer(W, H, a.brand, a.model, y=ty, size=a.size, brand_size=a.brand_size, brand_shadow=a.brand_shadow)
    base.alpha_composite(lay)
    sub_y = a.sub_y if a.sub_y is not None else T + 1200                    # under the car's shadow
    pill_y = a.pill_y if a.pill_y is not None else sub_y + 92
    if a.sub: white(base, a.sub, sub_y, size=a.sub_size, weight='SemiBold')
    if a.pill: pill(base, a.pill, pill_y, size=44)
    print(f'photo rows {T}-{T + ph}, title {ty}-{bot}, roof at ~{T + 470}, sub {sub_y}, pill {pill_y}')
    base.convert('RGB').save(a.out)
    if a.check:
        stem = os.path.splitext(a.out)[0]
        Image.fromarray(can[max(0, T - 40):T + 260]).save(stem + '-top.png')
        Image.fromarray(can[T + ph - 200:]).save(stem + '-bottom.png')


if __name__ == '__main__':
    main()
