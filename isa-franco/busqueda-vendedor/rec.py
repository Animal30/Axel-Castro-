# Reel 5 s "Buscamos vendedor/a" Isa Franco (Trial Reels). Uso: python3 rec.py LOC_DIR OUT.mp4
import sys, os, subprocess, numpy as np
sys.argv = [sys.argv[0], '.', '.'] + sys.argv[1:]
src = open('/home/user/hist/gen.py').read().split("ADDR = ")[0]
exec(src)
from PIL import Image, ImageDraw, ImageFilter
LOC, OUTF = sys.argv[3], sys.argv[4]
FPS, DUR = 30, 5.0
MUS = '/mnt/project-files/uploads/hearth/ea66fe5b-dbfb-4626-b006-504a099de555'
STK = '/mnt/project-files/isa-franco/brand/isafranco-sticker-portadas.png'
# tomas del local: (clip, inicio, duracion)
SHOTS = [('c01', 5.4, 1.25), ('c02', 0.3, 1.2), ('c08', 0.8, 1.2), ('c14', 3.3, 1.35)]

def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def pill(y, text, size=46):
    L = layer(); d = ImageDraw.Draw(L); f = F('SemiBold', size)
    tw = d.textlength(text, font=f); ph = size + 36; pw = tw + 64 + 56; x0 = W / 2 - pw / 2
    sm = Image.new('L', (W, H), 0); ImageDraw.Draw(sm).rounded_rectangle((x0, y, x0 + pw, y + ph), ph / 2, fill=255)
    sm = sm.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .5))
    L.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [sm]), (0, 8)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x0, y, x0 + pw, y + ph), ph / 2, fill=(14, 10, 10, 200), outline=(255, 255, 255, 60), width=2)
    cx, cy = x0 + 42, y + ph / 2
    d.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), fill=ORANGE + (255,))
    d.line([(cx - 9, cy + 1), (cx - 2, cy + 8), (cx + 10, cy - 7)], fill=(255, 255, 255, 255), width=5)
    d.text((x0 + 80, cy + 1), text, font=f, fill=(255, 255, 255, 255), anchor='lm')
    return L, y + ph + 18

def build_layers():
    Ls = []  # (layer, t_in)
    T = layer(); y = small_head(T, 250, 'SE BUSCA', size=86); y = headline(T, y - 4, 'VENDEDOR/A', size=200)
    y = sub(T, y - 4, 'para nuestro concesionario de motos', size=54)
    Ls.append((T, 0.0))
    y += 22
    for i, t in enumerate(['Presencial en Córdoba', 'Lunes a viernes de 9 a 19 hs', 'Sábados de 9 a 13 hs',
                           'Con experiencia en ventas', 'Formal y predispuesto/a']):
        L, y = pill(y, t); Ls.append((L, 0.55 + i * 0.32))
    y += 18
    B = layer(); yb = small_head(B, y, 'SUMATE A UNA EMPRESA CON', size=50)
    yb = headline(B, yb - 6, '+40 AÑOS DE TRAYECTORIA', size=96, maxw=940)
    Ls.append((B, 2.35))
    C = layer(); s = Image.open(STK).convert('RGBA'); s = s.crop(s.getbbox()); s = s.resize((300, int(300 * s.height / s.width)), Image.LANCZOS)
    yc = yb + 10
    yc = headline(C, yc, 'ESCRIBINOS', size=110, color=(255, 255, 255))
    d = ImageDraw.Draw(C); C.alpha_composite(s, (W // 2 - 150, min(yc, 1560 - s.height)))
    Ls.append((C, 3.05))
    print('bottom of layout', yc + s.height)
    return Ls

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def main():
    tmp = 'tmp'; os.makedirs(tmp, exist_ok=True)
    # fondo: tomas con empuje suave, 1080x1920
    parts = []
    for i, (c, ss, du) in enumerate(SHOTS):
        o = f'{tmp}/s{i}.mp4'; n = int(round(du * FPS))
        vf = (f"scale=2160:3840,zoompan=z='1.0+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},"
              "eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.8")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', f'{LOC}/{c}.mp4', '-frames:v', str(n), '-vf', vf, '-an',
                        '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', o], check=True); parts.append(o)
    open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', f'{tmp}/bg.mp4'], check=True)
    Ls = build_layers()
    os.makedirs(f'{tmp}/ov', exist_ok=True)
    N = int(DUR * FPS); A = [np.asarray(L).astype(np.float32) for L, _ in Ls]
    for k in range(N):
        t = k / FPS; out = np.zeros((H, W, 4), np.float32)
        for (L, ti), a in zip(Ls, A):
            p = ease((t - ti) / 0.22)
            if p <= 0: continue
            dy = int(round((1 - p) * 40)); src_ = np.roll(a, dy, axis=0) if dy else a
            al = src_[..., 3:4] / 255 * p
            out[..., :3] = src_[..., :3] * al + out[..., :3] * (1 - al); out[..., 3:4] = al + out[..., 3:4] * (1 - al)
        rgb = np.where(out[..., 3:4] > 0, out[..., :3], 0)
        Image.fromarray(np.dstack([rgb, out[..., 3:4] * 255]).astype(np.uint8), 'RGBA').save(f'{tmp}/ov/{k:04d}.png', compress_level=1)
    fc = ("[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v];"
          f"[2:a]atrim=start=64.111:duration={DUR},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={DUR-0.35}:d=0.35,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/bg.mp4', '-framerate', str(FPS), '-i', f'{tmp}/ov/%04d.png', '-i', MUS,
                    '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', str(DUR), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUTF], check=True)
main()
