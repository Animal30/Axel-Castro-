# Audio = la musica del reel tal cual (13.7 s) + 2.4 s de cola para el logo: repite el compas
# de 8 tiempos anterior (3.780 s, medido por correlacion) y se desvanece.
import numpy as np, subprocess, sys
SR = 48000; TOT = 967 / 60
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/home/user/ref_dc/ref.wav', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, stdin=subprocess.DEVNULL).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2)
n = int(round(TOT * SR)); lag = int(round(3.780 * SR)); j = int(round(13.60 * SR)); xf = int(0.03 * SR)
y = np.zeros((n, 2), np.float32)
y[:j] = x[:j]
tail = x[j - lag: j - lag + (n - j)]
y[j:j + len(tail)] = tail
# fundido cruzado en la union
w = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
y[j:j + xf] = x[j:j + xf] * (1 - w) + tail[:xf] * w
# desvanecer el final (desde 14.4 s)
f0 = int(14.4 * SR); fade = np.linspace(1, 0, n - f0, dtype=np.float32) ** 1.6
y[f0:] *= fade[:, None]
y.astype(np.float32).tofile('/home/user/rp/out/mus.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/home/user/rp/out/mus.f32',
                '-c:a', 'pcm_s16le', '/home/user/rp/out/mus.wav'], check=True, stdin=subprocess.DEVNULL)
print('ok', n / SR)
