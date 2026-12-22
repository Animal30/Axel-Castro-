# Audio = la musica del reel de referencia tal cual (ya se desvanece sola hacia 15 s) + silencio hasta el final del logo.
import numpy as np, subprocess
SR = 48000; TOT = 486 / 30
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/home/user/ref_bn/ref.mp4', '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, stdin=subprocess.DEVNULL).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2)
n = int(round(TOT * SR)); y = np.zeros((n, 2), np.float32); m = min(n, len(x)); y[:m] = x[:m]
f0 = int(14.9 * SR); y[f0:m] *= np.linspace(1, 0, m - f0, dtype=np.float32)[:, None] ** 2   # cola limpia, sin corte
y.tofile('/home/user/rp/out/bn_mus.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/home/user/rp/out/bn_mus.f32',
                '-c:a', 'pcm_s16le', '/home/user/rp/out/bn_mus.wav'], check=True, stdin=subprocess.DEVNULL)
print('ok', n / SR)
