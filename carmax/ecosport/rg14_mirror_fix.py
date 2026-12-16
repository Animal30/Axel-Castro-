"""Ranger 2014: borra la cabeza que se refleja en el espejo retrovisor de f12 (tablero), 0.45-1.85 s.
Sigue el espejo con template matching y rellena (inpaint) la zona de la cabeza, solo dentro del vidrio (mezcla suave).
python3 rg14_mirror_fix.py RAW/f12.mp4 RAW/f12r.mp4 [probe]"""
import cv2, numpy as np, subprocess, sys
src, out = sys.argv[1], sys.argv[2]; probe = len(sys.argv) > 3
W, H, FPS = 2160, 3840, 60
T0, T1, RAMP = 0.45, 1.85, 0.10          # tramo con la cabeza visible, rampa de entrada/salida
REF_T = 1.1                               # cuadro de referencia
HOUSING = (1060, 580, 1910, 950)          # carcasa del espejo en REF_T (x0, y0, x1, y1), 4K
# centro de la cabeza relativo a la carcasa (se corre a la derecha por paralaje) y semiejes de la mascara
KT = [0.45, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.85]
KX = [240, 250, 260, 305, 380, 465, 570, 690]
KY = [302, 300, 298, 295, 285, 283, 262, 250]
AX, AY = 70, 36
S = 4                                     # escala para buscar el espejo
def frames():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
allf = list(frames()); n = len(allf); print('frames', n)
ref = allf[round(REF_T * FPS)]
x0, y0, x1, y1 = HOUSING
tpl = cv2.cvtColor(cv2.resize(ref[y0:y1, x0:x1], ((x1 - x0) // S, (y1 - y0) // S)), cv2.COLOR_BGR2GRAY)
pos = {}
for i in range(n):
    t = i / FPS
    if t < T0 - 0.05 or t > T1 + 0.05: continue
    g = cv2.cvtColor(cv2.resize(allf[i][:1800], (W // S, 1800 // S)), cv2.COLOR_BGR2GRAY)
    r = cv2.matchTemplate(g, tpl, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(r)
    hx, hy = loc[0] * S, loc[1] * S; pos[i] = (hx, hy, sc)
    if probe and i % 6 == 0: print(f'{t:.2f} housing at {hx},{hy} score {sc:.2f}')
    a = min(1.0, max(0.0, (t - T0) / RAMP), max(0.0, (T1 - t) / RAMP))
    if a <= 0: continue
    cx, cy = hx + int(np.interp(t, KT, KX)), hy + int(np.interp(t, KT, KY))
    X0, Y0 = cx - 160, cy - 110; crop = allf[i][Y0:Y0 + 220, X0:X0 + 320].copy()
    m = np.zeros(crop.shape[:2], np.uint8); cv2.ellipse(m, (160, 110), (AX, AY), 0, 0, 360, 255, -1)
    # solo dentro del vidrio: en cada columna se corta donde empieza el marco negro del espejo (6 filas seguidas oscuras)
    dk = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY) < 40
    run = np.ones_like(dk)
    for k in range(6): run[:220 - k] &= dk[k:]
    run[:70] = False                      # el marco de abajo nunca esta en la parte de arriba del recorte
    cut = np.where(run.any(0), run.argmax(0), 220)
    m[np.arange(220)[:, None] >= cut[None, :]] = 0
    fill = cv2.GaussianBlur(cv2.inpaint(crop, m, 12, cv2.INPAINT_NS), (0, 0), 4)   # relleno suave (queda como un apoyacabezas desenfocado)
    al = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 5)[..., None] * a
    allf[i][Y0:Y0 + 220, X0:X0 + 320] = (fill * al + crop * (1 - al)).clip(0, 255).astype(np.uint8)
if probe:
    tiles = []
    for t in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8):
        i = round(t * FPS); hx, hy, _ = pos[i]; c = allf[i][hy + 150:hy + 380, hx + 60:hx + 760].copy()
        cv2.putText(c, f'{t}', (5, 22), 0, 0.8, (0, 255, 255), 2); tiles.append(c)
    cv2.imwrite(out + '_probe.jpg', np.vstack([np.hstack(tiles[k:k + 2]) for k in range(0, 14, 2)]))
    sys.exit()
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '10', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'copy', out], stdin=subprocess.PIPE)
for fr in allf: enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); print('ok', out)
