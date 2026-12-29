"""Ford Ranger 2023: borra las rodillas de quien filma debajo del volante (clip r03) para el showcase v2.

r03 es el volante: arranca en el logo Ford y la camara se aleja hasta ver el volante entero (cuadro 168 = 7.0 s, el aro toca
los bordes del cuadro). Desde el cuadro 79 (3.3 s) entran abajo las rodillas (jean azul) de quien filma, sentado al volante:
primero en la esquina de abajo a la derecha y al final ocupan todo el borde de abajo, pegadas al aro.

Como el aro del volante toca los bordes, no hay recorte 9:16 que deje el volante entero sin las rodillas. Este script pinta
de oscuro (el color del fondo bajo el tablero, con grano) todo lo que queda por FUERA del borde de abajo del aro:
- el borde exterior de abajo del aro se mide en el cuadro de referencia 168 (perfil de luminancia a lo largo de las normales de
  la elipse que se ajusto al borde de arriba del aro, contra el parabrisas);
- en cada cuadro se lleva ese borde con una afin que sale de SIFT sobre la parte de abajo del volante (rayos, rayo de abajo y
  el aro; sin el airbag, que sobresale del plano del volante), a 1080x1920;
- la zona de afuera del aro (con un margen) se rellena con el color del fondo y grano fijo, con borde suave.
Los cuadros antes del 76 (el aro de abajo todavia esta fuera del cuadro) quedan como estan. Arma r03c.mp4 (180 cuadros).

  RAW=<carpeta con r03.mp4> python3 rg23_r03_clean.py [debug_dir]
"""
import os, subprocess, sys
import cv2
import numpy as np

RAW = os.environ.get('RAW', '.')
W4, H4 = 2160, 3840
N_ALL, REF, N_FIX = 180, 168, 76
# elipse ajustada al borde exterior de arriba del aro en el cuadro 168 (escalones radiales contra el parabrisas), en 2160x3840
ELL = ((1053.40, 2088.01), (2224.46, 2284.31), 64.85)
MARGIN = float(os.environ.get('MARGIN', 14))     # px (4K, en la escala del cuadro 168) por fuera del borde medido
FEATHER = float(os.environ.get('FEATHER', 7))    # sigma del borde suave, px 4K


def frames_gray(n0, n1, w=1080, h=1920):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/r03.mp4', '-vf', f'select=between(n\\,{n0}\\,{n1}),scale={w}:{h}',
                          '-fps_mode', 'passthrough', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def frame_rgb(n):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/r03.mp4', '-vf',
                          f'select=eq(n\\,{n}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-fps_mode', 'passthrough',
                          '-frames:v', '1', '-f', 'rawvideo', '-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H4, W4, 3)


def track():
    """afin (cuadro 168 -> cuadro n) en coordenadas 1080x1920, para n >= N_FIX"""
    fr = frames_gray(N_FIX, N_ALL - 1)
    clahe = cv2.createCLAHE(4.0, (8, 8)); fr = np.array([clahe.apply(f) for f in fr])
    sift = cv2.SIFT_create(6000, contrastThreshold=0.02)
    m = np.zeros((1920, 1080), np.uint8)
    cv2.ellipse(m, (527, 1044), (560, 575), 0, 0, 360, 255, -1)    # el volante
    cv2.ellipse(m, (540, 1000), (250, 230), 0, 0, 360, 0, -1)      # sin el airbag
    m[:930] = 0; m[1592:] = 0                                      # la mitad de abajo, nada debajo del aro
    kr, dr = sift.detectAndCompute(fr[REF - N_FIX], m)
    bf = cv2.BFMatcher(cv2.NORM_L2); out = {}
    for i, f in enumerate(fr):
        k, d = sift.detectAndCompute(f, None)
        good = [a for a, b in bf.knnMatch(dr, d, k=2) if a.distance < 0.8 * b.distance]
        src = np.float32([kr[a.queryIdx].pt for a in good]); dst = np.float32([k[a.trainIdx].pt for a in good])
        A, inl = cv2.estimateAffine2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.5, maxIters=5000, confidence=0.999)
        out[N_FIX + i] = A
    # suavizado temporal (la camara se mueve parejo): promedio movil de 5 cuadros de cada coeficiente
    ns = sorted(out); M = np.array([out[n] for n in ns])
    k = np.ones(5) / 5; pad = np.pad(M, ((2, 2), (0, 0), (0, 0)), mode='edge')
    Ms = np.zeros_like(M)
    for r in range(2):
        for c in range(3): Ms[:, r, c] = np.convolve(pad[:, r, c], k, mode='valid')
    return {n: Ms[i] for i, n in enumerate(ns)}, {n: out[n] for n in ns}


def ref_contour():
    """borde exterior de abajo del aro en el cuadro 168: por cada punto de la elipse (mitad de abajo), donde la luminancia
    suavizada cruza la mitad entre el aro y el fondo, a lo largo de la normal; devuelve puntos 4K de izquierda a derecha"""
    img = frame_rgb(REF).astype(np.float32)
    L = cv2.GaussianBlur(0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2], (0, 0), 4)
    (cx, cy), (w, h), ang = ELL; a, b = w / 2, h / 2; t = np.radians(ang); c, s = np.cos(t), np.sin(t)
    def pt(phi, r):
        u, v = r * a * np.cos(phi), r * b * np.sin(phi)
        return cx + u * c - v * s, cy + u * s + v * c
    pts = []
    for th in np.arange(-60, 130, 1.0):                     # de la derecha (sobre el borde) a la izquierda, por abajo
        phi = np.radians(th); rr = np.arange(0.90, 1.10, 0.0015)
        xs, ys = pt(phi, rr)
        if ys[0] < cy + 250: continue
        prof = cv2.remap(L, xs.astype(np.float32)[None], ys.astype(np.float32)[None], cv2.INTER_LINEAR, borderValue=-1)[0]
        ok = prof >= 0
        if ((rr < 0.94) & ok).sum() < 5 or ((rr > 0.97) & ok).sum() < 5:
            pts.append((th, np.nan)); continue                # el borde cae fuera del cuadro: se completa con el vecino
        # el borde de afuera del aro es oscuro (se curva lejos de la luz): el corte va cerca del fondo, no a la mitad
        rim = np.median(prof[(rr >= 0.93) & (rr < 0.97) & ok]); bg = np.percentile(prof[(rr > 0.97) & ok], 10)
        thr = bg + 0.3 * (rim - bg)
        i0 = np.argmax(rr >= 0.95)
        cross = np.nonzero((prof[i0:] < thr) & ok[i0:])[0]
        r_e = rr[i0 + cross[0]] if len(cross) else np.nan
        pts.append((th, r_e))
    th = np.array([p[0] for p in pts]); re = np.array([p[1] for p in pts])
    good = ~np.isnan(re); re = np.interp(np.arange(len(re)), np.nonzero(good)[0], re[good])
    re = np.maximum(re, 0.97)                                                # nunca adentro del aro
    # suave a lo largo del aro (mediana + promedio) para no seguir el ruido
    re = np.array([np.median(re[max(0, i - 4):i + 5]) for i in range(len(re))])
    re = np.convolve(np.pad(re, 6, mode='edge'), np.ones(13) / 13, mode='valid')
    P = np.array([pt(np.radians(t_), r_) for t_, r_ in zip(th, re)])          # en el borde
    N = np.array([pt(np.radians(t_), r_ + 0.01) for t_, r_ in zip(th, re)]) - P
    N /= np.linalg.norm(N, axis=1, keepdims=True)                              # normal hacia afuera
    P = P + MARGIN * N
    return P[::-1] if P[0, 0] > P[-1, 0] else P                               # de izquierda a derecha


def region_mask(P, A1080):
    """mascara suave (0..1, 4K) de lo que queda por fuera del borde de abajo del aro en el cuadro con la afin A (1080)"""
    A = A1080.copy(); A[:, 2] *= 2
    Q = P @ A[:, :2].T + A[:, 2]
    poly = np.vstack([[Q[0, 0] - 4000, Q[0, 1]], Q, [Q[-1, 0] + 4000, Q[-1, 1]], [Q[-1, 0] + 4000, 9000], [Q[0, 0] - 4000, 9000]])
    m = np.zeros((H4 // 2, W4 // 2), np.uint8)
    cv2.fillPoly(m, [np.round(poly / 2 * 8).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=3)
    m = cv2.resize(m, (W4, H4), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), FEATHER), Q


def main():
    dbg = sys.argv[1] if len(sys.argv) > 1 else None
    if dbg: os.makedirs(dbg, exist_ok=True)
    Ms, Mraw = track()
    P = ref_contour()
    # la afin de cada cuadro es la medida (residuo < 1 px); si se aparta del promedio movil (> 6 px en el borde), va el promedio
    use = {}
    for n in Ms:
        A = Mraw[n] if Mraw[n] is not None else Ms[n]
        dev = np.abs((P / 2) @ (A[:, :2] - Ms[n][:, :2]).T + (A[:, 2] - Ms[n][:, 2])).max() * 2
        use[n] = A if dev <= 6 else Ms[n]
        if dev > 6: print('cuadro', n, 'afin fuera de linea (%.1f px): uso el promedio' % dev)
    rng = np.random.default_rng(3)
    only = [int(x) for x in os.environ.get('ONLY', '').split(',') if x]
    if only:
        for n in only:
            img = frame_rgb(n); a, Q = region_mask(P, use[n]); f = img.astype(np.float32)
            out = np.clip(f * (1 - a[..., None]) + np.array([5.0, 5.0, 6.0]) * a[..., None], 0, 255).astype(np.uint8)
            ov = (np.clip(255 * (f / 255) ** 0.45, 0, 255)).astype(np.uint8).copy()
            cv2.polylines(ov, [np.round(Q).astype(np.int32)], False, (255, 0, 0), 3)
            lift = (np.clip(255 * (out.astype(np.float32) / 255) ** 0.45, 0, 255)).astype(np.uint8)
            cv2.imwrite(f'{dbg}/q{n:03d}.jpg', cv2.cvtColor(np.hstack([ov, lift])[::2, ::2], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
        return
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{RAW}/r03.mp4', '-vf',
                            'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W4}x{H4}', '-r', '24', '-i', '-',
                            '-vf', 'scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '8',
                            '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                            f'{RAW}/r03c.mp4'], stdin=subprocess.PIPE)
    fill_hist = []
    for n in range(N_ALL):
        buf = dec.stdout.read(W4 * H4 * 3)
        if len(buf) < W4 * H4 * 3: break
        img = np.frombuffer(buf, np.uint8).reshape(H4, W4, 3)
        if n >= N_FIX:
            a, Q = region_mask(P, use[n])
            f = img.astype(np.float32)
            # color del fondo: mediana de lo oscuro y neutro dentro de la zona (sin el jean), suavizado en el tiempo
            sel = (a > 0.9) & (f.max(2) < 16) & (f[..., 2] - f[..., 0] < 4)
            col = np.median(f[sel], axis=0) if sel.sum() > 2000 else np.array([5.0, 5.0, 6.0])
            fill_hist.append(col); col = np.mean(fill_hist[-8:], axis=0)
            fill = col + rng.normal(0, 1.1, (H4 // 4, W4 // 4, 1)).repeat(4, 0).repeat(4, 1).astype(np.float32) * 0.6 \
                + rng.normal(0, 0.9, (H4, W4, 1)).astype(np.float32)
            out = np.clip(f * (1 - a[..., None]) + fill * a[..., None], 0, 255).astype(np.uint8)
            if dbg and (n % 8 == 0 or n in (79, 172)):
                ov = (np.clip(255 * (img.astype(np.float32) / 255) ** 0.45, 0, 255)).astype(np.uint8).copy()
                cv2.polylines(ov, [np.round(Q).astype(np.int32)], False, (255, 0, 0), 3)
                lift = (np.clip(255 * (out.astype(np.float32) / 255) ** 0.45, 0, 255)).astype(np.uint8)
                cv2.imwrite(f'{dbg}/n{n:03d}.jpg', cv2.cvtColor(np.hstack([ov, lift])[::2, ::2], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
            img = out
        enc.stdin.write(img.tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    print('r03c.mp4 listo:', N_ALL, 'cuadros (rodillas borradas desde el cuadro', N_FIX, ')')


if __name__ == '__main__':
    main()
