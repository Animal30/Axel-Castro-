# Portada presentacion Benelli v5 (Nahuel 15-12 16:03): cuadro exacto de su captura (c09 frame 374 @60fps = 6.2333 s,
# salida v4 8.033 s), titulo "BENELLI CRUISER" en una linea ARRIBA de su cabeza, sin sticker, sin 502.
# zoom s anclado arriba (recorte del 4K, sin perder nitidez) para bajar un poco la cabeza y que el titulo entre en la grilla 3:4.
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = os.path.expanduser('~/.fonts/')
GRADE = 'hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8:3:3:0,eq=contrast=1.04:saturation=1.05'
def base(src4k, out, s=1.0):
    im = Image.open(src4k); W, H = im.size
    cw, ch = round(W / s / 2) * 2, round(H / s / 2) * 2; x0 = (W - cw) // 2
    tmp = out + '.crop.png'; im.crop((x0, 0, x0 + cw, ch)).save(tmp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-vf', f'scale=1080:1920:flags=lanczos,{GRADE}', out], check=True)
    os.remove(tmp)
def title(src, out, text='BENELLI CRUISER', size=90, bottom=303, cx=540, edge=5, sp=4, shadow=0.35, guides=False):
    im = Image.open(src).convert('RGBA'); W, H = im.size
    fb = ImageFont.truetype(FD + 'barlow-condensed-Black.ttf', size)
    def draw_mask(y):
        m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
        tw = sum(fb.getlength(c) + sp for c in text) - sp; x = cx - tw / 2
        for c in text: d.text((x, y), c, font=fb, fill=255); x += fb.getlength(c) + sp
        return m
    m = draw_mask(0); bb = m.getbbox(); m = draw_mask(bottom - bb[3]); bb = m.getbbox(); h = bb[3] - bb[1]
    # sombra suave (sin banda oscura)
    sh = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(7))
    sh = Image.new('L', im.size, 0).point(lambda v: 0)
    shm = m.transform(im.size, Image.AFFINE, (1, 0, -3, 0, 1, -5)).filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * shadow))
    im = Image.composite(Image.new('RGBA', im.size, (0, 0, 0, 255)), im, shm)
    e = m.filter(ImageFilter.MaxFilter(edge)); im = Image.composite(Image.new('RGBA', im.size, (255, 255, 255, 255)), im, e)
    grad = Image.new('RGBA', im.size); gd = ImageDraw.Draw(grad); top = (255, 96, 78); bot = (190, 18, 26)
    for y in range(bb[1], bb[3] + 1):
        t = (y - bb[1]) / max(h, 1); gd.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    im.paste(grad, (0, 0), m)
    if guides:
        d = ImageDraw.Draw(im)
        for gy, col in ((240, (0, 200, 255, 255)), (285, (255, 220, 0, 255))): d.line([(0, gy), (W, gy)], fill=col, width=3)
    im.convert('RGB').save(out); return bb
if __name__ == '__main__':
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split('='); kw[k] = v if k == 'text' else (v == '1' if k == 'guides' else float(v) if '.' in v else int(v))
    print(title(sys.argv[1], sys.argv[2], **kw))
