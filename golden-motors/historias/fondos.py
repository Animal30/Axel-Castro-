"""Clean 9:16 car images (no text, no people) for Nahuel to add his own text in stories (2026-12-28).
Each car whole and centred. Sources: Nahuel's photos (extended to 9:16 like the story photos), raw DJI 4K clips,
and text-free moments of the delivered showcases (frames chosen where no title or end card is on screen).

  python3 fondos.py <out_dir> [name ...]"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageOps, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from foto import extend, grade, W, H
from finde import sky_top
import fin_ano

UP = '/root/.claude/uploads/2741e507-593e-54f2-8a6f-0298c66c57c1/'
G = '/mnt/project-files/golden-motors/'
CACHE = os.environ.get('CACHE', '/tmp/fondos-cache')

FONDOS = {
    # name: (kind, source, params)
    'ford-maverick-negra':      ('file',  G + 'historias/golden-maverick-negra-9x16-sin-texto.png', {}),
    'vw-amarok-gris-avenida':   ('calle', UP + '79eb02a9-image.jpg', {'top': 170}),               # Nahuel's photo, same avenue as the Maverick
    'vw-amarok-gris-salon':     ('raw',   '/root/am/raw/a22.mp4', {'t': 6.6,                       # dark grey, headlights on, Golden plate
                                 'tint': [(360, 778), (520, 758), (725, 750), (765, 790), (805, 855), (790, 878), (262, 882), (300, 830)]}),  # driver
    'vw-amarok-blanca-salon':   ('raw',   '/root/am/raw/a14.mp4', {'t': 15.6,                      # white, front, Golden plate
                                 'clean': [(0, 838, 64, 1128)]}),                                  # half a person at the left edge
    'audi-q3-saliendo-del-local': ('q3',  '/root/q3/raw/153350.mp4', {'t': 3.4}),                  # same frame as story 17, driver hidden
    'renault-logan-salon':      ('salon', UP + '622c6f68-image.jpg', {'top': 240}),               # Nahuel's photo
    'renault-sandero-frente-local': ('frame', G + 'renault-sandero/sandero-showcase-v3.mp4', {'t': 17.2}),
    # Yaris: left out. Its only wide shot (showcase 24.5-24.7, in front of the shop) has the rear cut at the right edge.
    'ford-ka-salon':            ('frame', G + 'ford-ka/ka-showcase.mp4', {'t': 13.35}),
    'mini-cooper-s-salon':      ('frame', G + 'mini-cooper-2/mini-cooper-showcase-grave.mp4', {'t': 25.9,
                                 'tint': [(303, 744), (450, 738), (630, 758), (700, 830), (726, 888), (290, 890), (292, 800)]}),      # driver
}


def frame(src, t, scale=True):
    vf = f'scale={W}:{H}:flags=lanczos' if scale else 'null'
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', vf,
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)


def photo(src, sharpen=(1.0, 40, 2)):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(*sharpen))
    return np.array(im)


def build(name):
    a = _build(name); p = FONDOS[name][2]
    if p.get('tint') or p.get('clean'):
        a = a.copy()
    if p.get('tint'):
        a = fin_ano.tint(a, p['tint'], k=0.45)               # tinted glass hides whoever sits behind the windshield
    for box in p.get('clean', []):
        from limpiar import clean; clean(a, box)               # LaMa over a person at the frame edge
    return a


def _build(name):
    kind, src, p = FONDOS[name]
    os.makedirs(CACHE, exist_ok=True); cache = f'{CACHE}/{name}.npy'
    if kind == 'file':
        return np.array(Image.open(src).convert('RGB'))
    if kind == 'calle':                                       # outdoor photo: sky above, street below (finde.py recipe)
        can = extend(photo(src), p['top'], band=70, cache=cache, floor_base='raw', donor=150)
        can = can.copy(); sky_top(can, p['top']); return can
    if kind == 'salon':                                       # showroom photo: ceiling above, floor below (foto.py recipe)
        can = extend(photo(src, (1.2, 60, 2)), p['top'], 'lama', 200, cache)
        return grade(can, hi=0.82, knee=0.35, detail=1.2, vib=0.18, expo=0.96)
    if kind == 'raw':
        raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(p['t']), '-i', src, '-frames:v', '1',
                                       '-vf', f'scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.06,unsharp=5:5:0.5',
                                       '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        return np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    if kind == 'q3':
        return fin_ano.background(src, p['t'])
    if kind == 'frame':
        return frame(src, p['t'])


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in (sys.argv[2:] or FONDOS):
        a = build(n)
        Image.fromarray(a).save(f'{out}/{n}.png'); print('ok', n, a.shape)
