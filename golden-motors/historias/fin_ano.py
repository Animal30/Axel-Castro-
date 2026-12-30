"""Golden Motors year-end story (Nahuel 2026-12-28): "¿Se termina el año y todavía no tenés tu auto?", no "escribinos".
Background: a real frame of the white Audi Q3 driving out of the shop, front on, whole and centred (DJI 4K clip 153350 at
3.4 s, Drive 1AFwLqsNrGV4WVmQGGJry9oKI9spYdjRH). The windshield is tinted so the driver is hidden. Text on the dark facade
above the car, nothing over it; no dark bands or vignette.

  python3 fin_ano.py <153350.mp4> <out.png> [--t 3.4] [--sub "..."]"""
import argparse, os, subprocess, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import gold, white, W, H

PLATE_BEHIND = (118, 1054, 156, 1072)   # partly readable plate of the car parked inside the shop: painted out
WINDSHIELD = [(292, 916), (450, 904), (595, 906), (640, 940), (700, 992), (500, 1008), (280, 1032), (278, 970)]   # at 3.4 s


def tint(img, poly, k=0.36):
    """Dark tinted glass inside the polygon (blurred and darkened, feathered edge), same as the Q3 showcase cover."""
    a = img.astype(np.float32); m = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(poly, np.int32)], 255)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), 2.0)[..., None]
    return (a * (1 - m) + cv2.GaussianBlur(a, (0, 0), 20) * k * m).clip(0, 255).astype(np.uint8)


def background(clip, t=3.4):
    """The clean frame (no text): graded, windshield tinted, the plate inside the shop painted out."""
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', clip, '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.06,unsharp=5:5:0.6',
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = tint(np.frombuffer(raw, np.uint8).reshape(H, W, 3), WINDSHIELD, k=0.45)
    x0, y0, x1, y1 = PLATE_BEHIND
    hole = np.zeros(img.shape[:2], np.uint8); hole[y0:y1, x0:x1] = 255
    img = cv2.inpaint(img, hole, 6, cv2.INPAINT_TELEA)
    return img


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('clip'); ap.add_argument('out')
    ap.add_argument('--t', type=float, default=3.4); ap.add_argument('--sub', default='')   # 2026-12-28 Nahuel: no "Estás a tiempo"
    a = ap.parse_args()
    img = background(a.clip, a.t)
    base = Image.fromarray(img).convert('RGBA')
    y = white(base, 'SE TERMINA EL AÑO', 330, size=92)     # Nahuel: no opening ¿, block moved down towards the car
    y = gold(base, 'Y TODAVÍA NO', y + 4, size=160, maxw=900)
    y = gold(base, 'TENÉS TU AUTO?', y - 8, size=160, maxw=900)
    if a.sub:
        y = white(base, a.sub, y + 10, size=64, weight='SemiBold')
    print('text ends', y)
    base.convert('RGB').save(a.out)


if __name__ == '__main__':
    main()
