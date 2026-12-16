"""Cambia solo una toma de la presentacion Hilux SR 2020 ya entregada, sin rehacer el resto (Nahuel 16/12: en "comandos al volante"
se veia solo el logo de Toyota, no los botones). Los transcriptos y el cut.mov del 11/12 ya no existen, asi que en vez de reconstruir todo:
  1. se renderiza la toma nueva con piece_full de amk_talk (mismo grade y empuje; recorte de CROP),
  2. se le dibuja el mismo subtitulo "COMANDOS AL VOLANTE" con kit.draw_caption y los tiempos medidos en el video entregado
     (aparece en el cuadro 594 con pop-in, "AL" naranja desde 606, "VOLANTE" desde 610, ultimo cuadro 628),
  3. se pasa por la misma conversion que render() (rgb24 -> x264 yuv420p) y se pegan esos 39 cuadros sobre los del video entregado
     (cuadros 592-630 del final = cuadros 577-615 del cuerpo, la portada dura 15), audio copiado tal cual.
Clips: aNN de amk_talk = archivo NN+6 de la carpeta de Drive ordenada por hora (a06 = dji_export_20261210_172904...).
python3 amk_splice.py fit [G0 ...]  -> compara el subtitulo redibujado sobre la toma vieja contra el entregado (debe dar ruido de codec)
python3 amk_splice.py make out.mp4  -> video final con la toma nueva
python3 amk_splice.py cover out.mp4 -> cambia solo la portada (0.5 s) por el cuadro CK de la toma del gancho con el titulo en CY
env: RAW (aNN.mp4), WORK (carpeta de trabajo), SRC (video entregado), G0"""
import os, subprocess, sys
import numpy as np
from PIL import Image
import amk_talk as T
from kit import draw_caption
W, H, FPS = T.W, T.H, T.FPS
SRC = os.environ.get('SRC', '/mnt/project-files/carmax/toyota-hilux-sr-2020/carmax-toyota-hilux-sr-presentando-con-musica.mp4')
WORK = os.environ.get('WORK', '/tmp/claude-0/sp/hsr/work')
B0 = 577; N = 39; COV = 15             # primer cuadro de la toma en el cuerpo, cuadros de la toma, cuadros de portada
OLD = ('a06', 0.3, 1.30, 1.0, 0.02); NEW = ('a06', 3.36, 1.30, 0.69, 0.02)
FS = W * H * 3 // 2

def group(g0):
    # tiempos del cuerpo (s); solo importan g0 (pop-in), el cuadro en que cambia la palabra naranja y el final del grupo
    return [[g0, 19.70, 'Comandos'], [19.71, 19.83, 'al'], [19.85, 20.33, 'volante']]
G0 = float(os.environ.get('G0', 19.32))   # medido con fit: 19.318-19.320 da error de codec puro

def yuv_frames(path, n0=0, n=None):
    """cuadros yuv420p decodificados sin conversion de color (n0..n0+n)"""
    vf = ['-vf', f'select=between(n\\,{n0}\\,{n0 + n - 1})', '-vsync', '0'] if n else []
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', path] + vf + ['-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, FS)

def piece(spec, name):
    out = f'{WORK}/{name}.mp4'
    if not os.path.exists(out): T.piece_full(out, *spec)
    return out

def body_segment(src, out, g0):
    """igual que render(): decodifica a rgb24, dibuja el subtitulo con el tiempo del cuerpo y codifica crf 14"""
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(N):
        raw = dec.stdout.read(W * H * 3); assert len(raw) == W * H * 3, f'faltan cuadros en {src}: {i}'
        img = Image.frombytes('RGB', (W, H), raw).convert('RGBA'); draw_caption(img, [group(g0)], (B0 + i) / FPS)
        enc.stdin.write(img.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()

def fit(g0s):
    """subtitulo redibujado sobre la toma vieja vs entregado: error medio por cuadro en la franja del subtitulo (luma)"""
    src = piece(OLD, 'a06_old'); dlv = yuv_frames(SRC, B0 + COV, N); assert len(dlv) == N
    ys = slice(1150 * W, 1460 * W)
    for g0 in g0s:
        body_segment(src, f'{WORK}/seg_fit.mp4', g0); mine = yuv_frames(f'{WORK}/seg_fit.mp4')
        err = [float(np.abs(mine[i][ys].astype(int) - dlv[i][ys].astype(int)).mean()) for i in range(N)]
        full = np.mean([np.abs(mine[i][:W * H].astype(int) - dlv[i][:W * H].astype(int)).mean() for i in range(N)])
        print(f'G0 {g0:.3f}  franja media {np.mean(err):.2f} max {max(err):.2f} (cuadro {int(np.argmax(err))})  cuadro entero {full:.2f}')
        print('   ' + ' '.join('%.1f' % e for e in err))

def splice(out, n0, seg):
    """decodifica el entregado, cambia los cuadros n0..n0+len(seg)-1 por seg (yuv420p) y codifica crf 16; audio copiado tal cual"""
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', out],
                           stdin=subprocess.PIPE)
    k = 0
    while True:
        raw = dec.stdout.read(FS)
        if len(raw) < FS: break
        enc.stdin.write(seg[k - n0].tobytes() if n0 <= k < n0 + len(seg) else raw); k += 1
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()
    print('cuadros', k)

def make(out):
    body_segment(piece(NEW, 'a06_new'), f'{WORK}/seg_new.mp4', G0)
    seg = yuv_frames(f'{WORK}/seg_new.mp4'); assert len(seg) == N
    splice(out, B0 + COV, seg)

# portada (Nahuel 16/12, "exactamente este momento, ni un microsegundo mas ni menos"): su captura del reproductor en 0:01 es el cuadro 44 del
# entregado (correlacion de cara, boca y mitad de arriba: 0.994 / 0.985 / 0.997, los vecinos dan menos) = cuadro 29 del cuerpo = cuadro 29 de la
# toma del gancho a16. La portada vieja era el cuadro 107 de esa toma con CHS=100 CY=500 (redibujada da diferencia 0). Misma frase gancho;
# CY 400 porque en este cuadro el pelo empieza en y 652 (con 500 el titulo le tapaba la cabeza).
HOOK = ('a16', 0.20, 3.68, 1.0, 0.03); HOOK_LINES = ['VENÍS BUSCANDO UNA', 'CAMIONETA HACE MESES']
def cover_swap(out, k=29, y0=400):
    os.environ.setdefault('CHS', '100')
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', piece(HOOK, 'a16_hook'), '-vf', f'select=eq(n\\,{k})', '-vsync', '0',
                                   '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    img = Image.frombytes('RGB', (W, H), raw); img.save(f'{WORK}/cover_clean.png'); img = img.convert('RGBA')
    T.hook_title(img, HOOK_LINES, y0); img.convert('RGB').save(f'{WORK}/cover.png')
    # igual que cover(): png -> 0.5 s x264 crf 14
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', f'{WORK}/cover.png', '-t', '0.5', '-r', str(FPS), '-c:v', 'libx264',
                    '-crf', '14', '-pix_fmt', 'yuv420p', f'{WORK}/cover.mp4'], check=True)
    seg = yuv_frames(f'{WORK}/cover.mp4'); assert len(seg) == COV, len(seg)
    splice(out, 0, seg)

if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    if sys.argv[1] == 'fit': fit([float(x) for x in sys.argv[2:]] or [G0])
    elif sys.argv[1] == 'make': make(sys.argv[2])
    elif sys.argv[1] == 'cover': cover_swap(sys.argv[2], int(os.environ.get('CK', 29)), int(os.environ.get('CY', 400)))
