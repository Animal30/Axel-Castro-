# Borra con LaMa la figura gris que se refleja en la vidriera (a la izquierda de la camioneta blanca) en los cuadros
# de 0595 que usa build.py. En el cuadro final (s_051, 5.5 s, queda congelado 8 s) esta en x 36-100, y 405-525;
# en los cuadros anteriores se sigue con template matching hacia atras (la camara se mueve ~15 px por cuadro).
# Uso: python3 limpiar.py SRC_DIR OUT_DIR LAMA.onnx
import sys, os, shutil, numpy as np, cv2, onnxruntime as ort
SRC, OUT, MODEL = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
sess = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
def rd(k): return cv2.imread(f'{SRC}/s_{k:03d}.png')
BOX = np.array([36, 405, 100, 525])          # figura en s_051
TPL = np.array([10, 360, 190, 580])          # contexto para seguirla
K_FIRST, K_LAST = 32, 54
boxes = {51: BOX.copy()}
for rng_ in (range(50, K_FIRST - 1, -1), range(52, K_LAST + 1)):
    prev = 51; off = np.zeros(2)
    for k in rng_:
        a = rd(prev); b = rd(k)
        x0, y0, x1, y1 = (TPL + np.r_[off, off]).astype(int)
        x0c, y0c = max(0, x0), max(0, y0)
        t = a[y0c:y1, x0c:x1]
        sx0, sy0 = max(0, x0c - 60), max(0, y0c - 60)
        s = b[sy0:y1 + 60, sx0:x1 + 60]
        r = cv2.matchTemplate(s, t, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(r)
        d = np.array([sx0 + loc[0] - x0c, sy0 + loc[1] - y0c], float)
        off = off + d; boxes[k] = BOX + np.r_[off, off]; prev = k
        print(k, 'desplaz', d.round(1), 'score', round(sc, 3), 'caja', boxes[k].astype(int))
for k in range(1, 55):
    src = f'{SRC}/s_{k:03d}.png'; dst = f'{OUT}/s_{k:03d}.png'
    if k not in boxes or boxes[k][2] <= 2:
        shutil.copy(src, dst); continue
    im = cv2.cvtColor(rd(k), cv2.COLOR_BGR2RGB).astype(np.float32); H, W = im.shape[:2]
    x0, y0, x1, y1 = boxes[k].astype(int); x0 = max(0, x0 - 4)
    x1 += 8 + 3 * max(0, 48 - k)   # el reflejo tiene otro paralaje que la vidriera: en los cuadros de antes se corre a la derecha de la caja
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1
    wx = int(np.clip((x0 + x1) // 2 - 256, 0, W - 512)); wy = int(np.clip((y0 + y1) // 2 - 256, 0, H - 512))
    crop = im[wy:wy + 512, wx:wx + 512]; mm = m[wy:wy + 512, wx:wx + 512]
    x = (crop * (1 - mm[..., None])).transpose(2, 0, 1)[None] / 255
    out = sess.run(None, {'image': x.astype(np.float32), 'mask': mm[None, None]})[0][0].transpose(1, 2, 0)
    a = np.maximum(cv2.GaussianBlur(cv2.dilate(mm, np.ones((5, 5), np.uint8)), (0, 0), 2), mm)[..., None]
    im[wy:wy + 512, wx:wx + 512] = crop * (1 - a) + np.clip(out, 0, 255) * a
    cv2.imwrite(dst, cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print('listo', OUT)
