# Fondo extendido para la historia Sygnus (Nahuel 21-12: moto entera y centrada).
# El clip 145522 cuadro 0 tiene la moto entera pero corrida a la izquierda y llenando el alto. Se recorto el 4K a x 0-1874, y 0-3560
# (moto al medio) y Higgsfield outpaint_image (job c1859274, 9:16) agrando el FONDO. Aca se vuelve a pegar el cuadro 4K REAL completo
# encima (la moto y el local quedan reales) y se recorta una ventana 9:16 con la moto centrada: a los costados y abajo solo queda
# relleno de vereda/vidriera, a la derecha todo es real (el outpaint invento "MONDIAL" ahi; queda fuera de la ventana).
# Uso: python3 sygnus_ext.py SRC_DIR  (lee cy02_f0.png y cy02_f0_outpaint.png, escribe cy02_f0_ext.png 1080x1920)
import sys, os, numpy as np, cv2
S = sys.argv[1]
real = cv2.imread(os.path.join(S, 'cy02_f0.png')); ai = cv2.imread(os.path.join(S, 'cy02_f0_outpaint.png'))
# ubicar el recorte real dentro del outpaint (SIFT + afin parcial)
crop = cv2.resize(cv2.cvtColor(real[:3560, :1874], cv2.COLOR_BGR2GRAY), (937, 1780), interpolation=cv2.INTER_AREA)
sift = cv2.SIFT_create(6000)
k1, d1 = sift.detectAndCompute(crop, None); k2, d2 = sift.detectAndCompute(cv2.cvtColor(ai, cv2.COLOR_BGR2GRAY), None)
good = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance]
p1 = np.float32([k1[g.queryIdx].pt for g in good]) * 2; p2 = np.float32([k2[g.trainIdx].pt for g in good])
A, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3)
a = float(np.hypot(A[0, 0], A[1, 0])); ox, oy = A[0, 2] / a, A[1, 2] / a
print('escala', round(a, 4), 'offset 4K', round(ox, 1), round(oy, 1), 'inliers', int(inl.sum()))
# lienzo en pixeles del 4K: outpaint agrandado + cuadro real pegado con borde suave (izq/arriba/abajo)
Hc, Wc = int(round(ai.shape[0] / a)), int(round(ai.shape[1] / a))
canvas = cv2.resize(ai, (Wc, Hc), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
X, Y = int(round(ox)), int(round(oy)); F = 70
m = np.ones((3840, 2160), np.float32)
ramp = np.linspace(0, 1, F, dtype=np.float32)
m[:, :F] *= ramp[None, :]; m[:F, :] *= ramp[:, None]; m[-F:, :] *= ramp[::-1][:, None]
reg = canvas[Y:Y + 3840, X:X + 2160]
canvas[Y:Y + 3840, X:X + 2160] = reg * (1 - m[..., None]) + real.astype(np.float32) * m[..., None]
# ventana 9:16: abajo hasta el borde del lienzo, a la derecha hasta el borde real, moto (x 200-1675 del 4K) al medio
y1 = Hc; x1 = X + 2160
h = y1 - (Y - 100); w = h * 9 / 16
cx = X + (200 + 1675) / 2; x0 = cx - w / 2
if x0 + w > x1: w = (x1 - cx) * 2; h = w * 16 / 9; x0 = cx - w / 2
y0 = y1 - h
win = canvas[int(round(y0)):int(round(y0 + h)), int(round(x0)):int(round(x0 + w))]
print('ventana', int(x0), int(y0), int(w), int(h), 'moto: izq', round((X + 200 - x0) / w, 3), 'der', round((x0 + w - X - 1675) / w, 3),
      'arriba', round((Y + 350 - y0) / h, 3), 'abajo', round((y0 + h - Y - 3450) / h, 3))
out = cv2.resize(np.clip(win, 0, 255).astype(np.uint8), (1080, 1920), interpolation=cv2.INTER_AREA)
# arriba del cuadro real (primeros ~60 px) el outpaint invento otro cartel: se tapa con la franja oscura real espejada
out[:60] = out[60:120][::-1]
cv2.imwrite(os.path.join(S, 'cy02_f0_ext.png'), out)
