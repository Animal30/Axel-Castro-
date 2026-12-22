"""Spin presentando v3 (2026-12-22, pedido de Nahuel): sin el precio (Gonza no quiere precios en los videos) y portada nueva.
Se trabaja sobre el video YA ENTREGADO (no hay que re-renderizar todo; el 505 no esta guardado):
- portada = cuadro 166 del video entregado (Marcos al lado de la Spin, con el subtitulo "AÑO 2016" abajo) + refined_title CHEVROLET / SPIN en y0=500
  (entre el cartel de CarMax y la cabeza de Marcos, sin tapar el parabrisas).
- se sacan los cuadros 875..988 (unidad del precio "Y esto es lo mejor de todo, el precio: 14 millones de pesos y es tuya" + 2 cuadros del CTA que
  arrastraban "Y ES TUYA") y se insertan 7 cuadros del plano del CTA (u05 desde 1.433 s, mismo piece_full) para dejar ~0.24 s de pausa antes de "Por privado".
- audio: un solo empalme en la pausa despues de "asientos" (29.19 s), cruce de 30 ms; se quitan 107 cuadros = 3.5667 s.
Los cuadros se copian en YUV (sin conversion de color) y se codifica una sola vez (crf 17 slow, como final()).
uso: WORK=<dir> python3 spin_v3_patch.py <video_entregado.mp4> <salida.mp4> <portada.png>"""
import os, subprocess, sys, numpy as np, soundfile as sf
from PIL import Image
import kit, car_show
from common import GRADE
W, H = 1080, 1920; FS = W * H * 3 // 2
U05_DRIVE = '1TPHkvnizI1Kvc3dGcD4_AviBHnrOdZ8-'   # u05 en la carpeta de Drive 14b1VmjCMAra32j_yzOAACkv4TUZ1s2_4 (u11 = 1LvdzsfHGRfjSmnFw4gz0UWnMfsAur_o2, dura 2.9 s)
COVER_FRAME, COVER_Y0 = 166, 500
CUT_A, CUT_B, N_INS = 875, 989, 7
REMOVED = (CUT_B - CUT_A) - N_INS
def run(cmd, **kw): return subprocess.run(cmd, check=True, **kw)
def to_rgb(y):
    return run(['ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-i', '-', '-vf',
        'scale=in_color_matrix=bt601:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], input=y, capture_output=True).stdout
def to_yuv(rgb):
    return run(['ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-i', '-', '-vf',
        'scale=out_color_matrix=bt601:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], input=rgb, capture_output=True).stdout
def main(V, out, cover_png):
    wk = os.environ.get('WORK', '.'); os.makedirs(f'{wk}/raw', exist_ok=True)
    u05 = f'{wk}/raw/u05.mp4'
    if not os.path.exists(u05):
        run(['curl', '-sL', '-o', u05, f'https://drive.usercontent.google.com/download?id={U05_DRIVE}&export=download&confirm=t'])
    # portada
    y = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', V, '-vf', f'select=eq(n\\,{COVER_FRAME})', '-vsync', '0', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'])
    img = Image.frombytes('RGB', (W, H), to_rgb(y)).convert('RGBA'); car_show.refined_title(img, 'CHEVROLET', 'SPIN', COVER_Y0)
    img.convert('RGB').save(cover_png); cover = to_yuv(img.convert('RGB').tobytes())
    # cuadros del CTA: 5 antes de 1.6 s (zoom quieto) + 987/988 limpios
    ins_mp4 = f'{wk}/ins_piece.mp4'
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', u05, '-map', '0:v:0', '-vf',
         f"trim=1.43333:4.9,setpts=(PTS-STARTPTS)/1.0,fps=30,scale=1080:1920:flags=lanczos,scale=w='trunc(1080*(1+0.02*min(max(t-0.166667\\,0)/3.0\\,1))/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1920,{GRADE},format=yuv420p",
         '-an', '-frames:v', '12', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', '30', ins_mp4])
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', ins_mp4, '-frames:v', str(N_INS), '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'])
    ins = []
    for i in range(N_INS):
        a = np.frombuffer(raw[i * FS:(i + 1) * FS], np.uint8).copy(); a[:W * H] = np.clip(a[:W * H].astype(int) - 1, 0, 255).astype(np.uint8); ins.append(a.tobytes())
    grp = [[[28.34, 28.52, 'fila'], [28.56, 28.66, 'de'], [28.70, 29.16, 'asientos.']]]   # el subtitulo sigue 0.12 s, como en el original
    for i in range(3):
        im = Image.frombytes('RGB', (W, H), to_rgb(ins[i])).convert('RGBA'); kit.draw_caption(im, grp, 29.17 + i / 30); ins[i] = to_yuv(im.convert('RGB').tobytes())
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', V, '-map', '0:v:0', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
        '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{wk}/v3_video.mp4'], stdin=subprocess.PIPE)
    n = 0
    while True:
        f = dec.stdout.read(FS)
        if len(f) < FS: break
        if n < 15: enc.stdin.write(cover)
        elif n < CUT_A: enc.stdin.write(f)
        elif n == CUT_A:
            for x in ins: enc.stdin.write(x)
        elif n >= CUT_B: enc.stdin.write(f)
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', V, '-map', '0:a:0', '-c:a', 'pcm_f32le', f'{wk}/a_orig.wav'])
    a, sr = sf.read(f'{wk}/a_orig.wav', dtype='float64')
    shift = int(round(REMOVED / 30 * sr)); L = int(0.030 * sr); n1 = int(round((29.19 - 0.015) * sr))
    x = a[n1:n1 + L] * np.cos(np.linspace(0, np.pi / 2, L))[:, None] + a[n1 + shift:n1 + shift + L] * np.sin(np.linspace(0, np.pi / 2, L))[:, None]
    sf.write(f'{wk}/a_v3.wav', np.concatenate([a[:n1], x, a[n1 + shift + L:]]), sr, subtype='FLOAT')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{wk}/v3_video.mp4', '-i', f'{wk}/a_v3.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
         '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out])
if __name__ == '__main__': main(*sys.argv[1:4])
