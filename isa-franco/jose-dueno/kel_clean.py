# Quita el logo IsaFranco quemado abajo en los videos de estudio (Crono Full, Miracle): mascara por desvio temporal
# bajo (el logo no cambia entre tomas distintas) + inpaint cuadro a cuadro. Uso: python3 kel_clean.py in.mp4 out.mp4 t1,t2,...
import sys, subprocess, numpy as np, cv2
src, out, ts = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(',')]
W, H = 720, 1280
def grab(t):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{t}', '-i', src, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'])
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)
st = np.stack([cv2.cvtColor(grab(t), cv2.COLOR_BGR2GRAY).astype(np.float32) for t in ts])
sd = st.std(0)
m = np.zeros((H, W), np.uint8); band = (slice(1030, 1190), slice(90, 640))
mean = st.mean(0)
m[band] = ((sd[band] < 7) & ((np.abs(mean[band] - np.median(mean[band])) > 18) | (len(sys.argv) > 4))).astype(np.uint8) * 255
# solo componentes grandes (el logo), no pixeles sueltos
n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if stats[i, cv2.CC_STAT_AREA] > 30: keep[lab == i] = 255
x, y, w, h = cv2.boundingRect(keep)
print('logo bbox', x, y, w, h, 'px', int((keep > 0).sum()))
keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
keep = cv2.dilate(keep, np.ones((11, 11), np.uint8))
cv2.imwrite(out + '.mask.png', keep)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-crf', '10', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
y0, y1 = max(0, y - 40), min(H, y + h + 40); sub = keep[y0:y1]
k = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    f[y0:y1] = cv2.inpaint(f[y0:y1], sub, 9, cv2.INPAINT_TELEA)
    enc.stdin.write(f.tobytes()); k += 1
enc.stdin.close(); enc.wait(); print('frames', k)
