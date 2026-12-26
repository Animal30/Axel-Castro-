"""Remove small distractions from a photo (a car cut at the edge, litter on the road) with LaMa, at full resolution.
Each box is filled from a 512x512 tile around it; only the box (feathered 6 px) is pasted back.

  python3 limpiar.py in.jpg out.png x0,y0,x1,y1 [x0,y0,x1,y1 ...]"""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foto import lama


def clean(arr, box):
    x0, y0, x1, y1 = box
    h, w = arr.shape[:2]
    tx = int(np.clip((x0 + x1) / 2 - 256, 0, w - 512)); ty = int(np.clip((y0 + y1) / 2 - 256, 0, h - 512))
    tile = arr[ty:ty + 512, tx:tx + 512].copy()
    hole = np.zeros((512, 512), bool); hole[y0 - ty:y1 - ty, x0 - tx:x1 - tx] = True
    out = lama(tile, hole)
    a = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)
    a = np.maximum(a, hole.astype(np.float32) * 0)                       # feather stays inside the known border
    a = np.clip(cv2.dilate(hole.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32) * a * 1.6, 0, 1)
    arr[ty:ty + 512, tx:tx + 512] = (tile * (1 - a[..., None]) + out * a[..., None]).astype(np.uint8)


if __name__ == '__main__':
    im = np.array(ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'))
    for b in sys.argv[3:]:
        clean(im, tuple(int(v) for v in b.split(',')))
    Image.fromarray(im).save(sys.argv[2]); print('ok', sys.argv[2])
