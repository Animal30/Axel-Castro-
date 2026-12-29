# Keller Crono Classic 110 (reel de Keller que mando Nahuel el 29/12, 720x1280 30 fps, 375 cuadros):
# mismo cierre que la Stratus 150 (keller-stratus-150/tail.py). Hasta el cuadro 319 el reel queda igual; en el 320 (10.667 s)
# se congela, justo antes de que aparezca el emblema de Keller (cuadro 321) que termina en el logo de Keller sobre negro.
# Sobre la foto fija entra el sticker de Isa Franco (mientras en el original aparecia el emblema), la foto funde a negro
# (como el original desde 11.1 s) y el sticker queda sobre negro hasta el final. Audio original sin tocar.
# Uso: python3 cierre.py IN.mp4 OUT.mp4
import sys, os, subprocess, tempfile, numpy as np
from PIL import Image, ImageFilter
IN, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, FZ = 1080, 1920, 30, 320
STK = Image.open('/mnt/project-files/isa-franco/brand/isafranco-sticker-portadas.png').convert('RGBA'); STK = STK.crop(STK.getbbox())
tmp = tempfile.mkdtemp(dir=os.environ.get('TMPDIR'))
UP = f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5:5:5:0'
n = int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', IN]).decode().strip())
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', IN, '-vf', f"select='eq(n,{FZ})',{UP}", '-vsync', '0', '-frames:v', '1', f'{tmp}/fz.png'], check=True)
fr = np.asarray(Image.open(f'{tmp}/fz.png').convert('RGB')).astype(np.float32)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
T0 = FZ / FPS
os.makedirs(f'{tmp}/tail')
for i in range(n - FZ):
    t = T0 + i / FPS
    b = 1.0 if t < 11.10 else max(0.0, 1 - (t - 11.10) / 0.50)          # fundido a negro como el original (11.1 -> 11.6 s)
    img = Image.fromarray((fr * b).astype(np.uint8)).convert('RGBA')
    p = ease((t - 10.75) / 0.45)                                             # el sticker entra cuando en el original aparece el emblema
    if p > 0:
        wid = int(620 * (0.82 + 0.18 * p)); s = STK.resize((wid, int(wid * STK.height / STK.width)), Image.LANCZOS)
        a = np.asarray(s).copy(); a[..., 3] = (a[..., 3] * p).astype(np.uint8); s = Image.fromarray(a)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m = s.split()[3].point(lambda v: int(v * 0.35)).filter(ImageFilter.GaussianBlur(14))
        x = (W - s.width) // 2; y = 960 - s.height // 2
        sh.paste(Image.merge('RGBA', [Image.new('L', s.size, 0)] * 3 + [m]), (x, y + 10)); img.alpha_composite(sh); img.alpha_composite(s, (x, y))
    img.convert('RGB').save(f'{tmp}/tail/{i:04d}.png', compress_level=1)
fc = (f"[0:v]select='lt(n,{FZ})',{UP},setpts=N/{FPS}/TB,setsar=1[a];"
      f"[1:v]setsar=1[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', IN, '-framerate', str(FPS), '-i', f'{tmp}/tail/%04d.png',
                '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-r', str(FPS),
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', OUT], check=True)
print(OUT, n, 'cuadros; congela en', FZ)
