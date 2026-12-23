# Benelli Cruiser 502 de Isa Franco con el estilo del reel del Lamborghini (concesionaria "RA", 15.2 s, 25 fps).
# Mismos cortes (redondeados a 30 fps), misma musica, entradas de toma con movimiento rapido que frena
# (rampa de velocidad + empuje digital), color calido/teal de alto contraste, logo color al final.
# Uso: python3 bn_rp.py [preview [tomas...]]  -> out/bn_body.mp4 (o out/bn_prev.mp4 a 270x480)
import os, sys, math, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade3 import grade2 as grade
from bn_shots import SHOTS, CUTS

PREV = len(sys.argv) > 1 and sys.argv[1] == 'preview'
ONLY = [int(a) for a in sys.argv[2:]] if len(sys.argv) > 2 else None
FPS = 30
W, H = (270, 480) if PREV else (1080, 1920)
SW, SH = (540, 960) if PREV else (2160, 3840)        # fuente decodificada
RAW = '/home/user/bn'
LOGO = '/home/user/cy/logo/isafranco-logo-color.png'
OUT = '/home/user/rp/out'; os.makedirs(OUT, exist_ok=True)

EASE = {
    'l': lambda p: p,
    's': lambda p: p * p * (3 - 2 * p),
    'o': lambda p: 1 - (1 - p) ** 3,
    'e': lambda p: 1 - 2 ** (-10 * p) if p < 1 else 1.0,
    'i': lambda p: p ** 3,
}
def kf_at(kf, t):
    if t <= kf[0][0]: return kf[0][1:5]
    for a, b in zip(kf[:-1], kf[1:]):
        if t <= b[0]:
            p = (t - a[0]) / max(b[0] - a[0], 1e-6); e = EASE[b[5] if len(b) > 5 else 's'](p)
            return tuple(a[i] + (b[i] - a[i]) * e for i in range(1, 5))
    return kf[-1][1:5]

def speed_table(sp, n):
    dt = 1 / (FPS * 16); T = n / FPS + 2 / FPS
    ts = np.arange(0, T + dt, dt)
    vs = np.interp(ts, [a for a, _ in sp], [v for _, v in sp])
    u = np.concatenate([[0], np.cumsum((vs[1:] + vs[:-1]) / 2 * dt)])
    return ts, u

def zmin(r):
    c, s = abs(math.cos(math.radians(r))), abs(math.sin(math.radians(r)))
    return max((W / 2 * c + H / 2 * s) / (W / 2), (W / 2 * s + H / 2 * c) / (H / 2)) * 1.004

def matrix(z, r, cx, cy):
    za = z * zmin(r)
    s = za * W / SW
    c, sn = math.cos(math.radians(r)), math.sin(math.radians(r))
    ex = (W / 2 * c + H / 2 * abs(sn)) / s; ey = (W / 2 * abs(sn) + H / 2 * c) / s
    px = min(max(cx * SW, ex), SW - ex); py = min(max(cy * SH, ey), SH - ey)
    A = np.array([[c * s, -sn * s], [sn * s, c * s]])
    b = np.array([W / 2, H / 2]) - A @ np.array([px, py])
    return np.hstack([A, b[:, None]]), za

class Src:
    def __init__(self, clip, t0, t1, rev):
        vf = f'scale={SW}:{SH}:flags=' + ('area' if PREV else 'bicubic')
        if rev: vf += ',reverse'
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-to', f'{t1:.4f}', '-i', f'{RAW}/{clip}.mp4',
               '-vf', vf + ',format=rgb24', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
        self.buf = {}; self.n = 0; self.last = None
    def get(self, i):
        i = max(0, i)
        while self.n <= i:
            b = self.p.stdout.read(SW * SH * 3)
            if len(b) < SW * SH * 3: break
            self.last = np.frombuffer(b, np.uint8).reshape(SH, SW, 3); self.buf[self.n] = self.last; self.n += 1
            for k in [k for k in self.buf if k < self.n - 14]: del self.buf[k]
        return self.buf.get(i, self.last)
    def close(self):
        self.p.stdout.close(); self.p.kill(); self.p.wait()

_rc = {}
def prescaled(img, idx, p):
    key = (idx, round(p, 2))
    if key not in _rc:
        if len(_rc) > 24: _rc.clear()
        _rc[key] = img if p >= 0.999 else cv2.resize(img, (int(SW * p), int(SH * p)), interpolation=cv2.INTER_AREA)
    return _rc[key]

# interpolacion por flujo optico para camara lenta con fuentes de 30 fps (evita el "fantasma" de mezclar cuadros)
_dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
_fc = {}
def flows(i0, a0, a1):
    key = (i0, a0.shape)
    if key not in _fc:
        if len(_fc) > 6: _fc.clear()
        fs = 0.5 if a0.shape[1] > 700 else 1.0
        g0 = cv2.cvtColor(cv2.resize(a0, None, fx=fs, fy=fs, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        g1 = cv2.cvtColor(cv2.resize(a1, None, fx=fs, fy=fs, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        f01 = _dis.calc(g0, g1, None); f10 = _dis.calc(g1, g0, None)
        if fs != 1.0:
            sz = (a0.shape[1], a0.shape[0])
            f01 = cv2.resize(f01, sz) / fs; f10 = cv2.resize(f10, sz) / fs
        _fc[key] = (f01, f10)
    return _fc[key]

def interp_frame(a0, a1, i0, a):
    f01, f10 = flows(i0, a0, a1)
    h, w = a0.shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    m0x = gx - a * f01[..., 0]; m0y = gy - a * f01[..., 1]
    m1x = gx - (1 - a) * f10[..., 0]; m1y = gy - (1 - a) * f10[..., 1]
    w0 = cv2.remap(a0, m0x, m0y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    w1 = cv2.remap(a1, m1x, m1y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return np.clip(w0 * (1 - a) + w1 * a, 0, 255).astype(np.uint8)

def shot_span(sh, n):
    ts, u = speed_table(sh['sp'], n)
    return float(np.interp(n / FPS, ts, u))

def render_shot(sh, n, enc):
    _rc.clear(); _fc.clear()   # los caches van por indice de cuadro: limpiarlos en cada toma
    ts, u = speed_table(sh['sp'], n)
    U = lambda t: float(np.interp(t, ts, u))
    SF = sh.get('sfps', 30)
    umax = U(n / FPS) + 0.15
    rev = sh.get('rev', False)
    if rev: src = Src(sh['clip'], max(0, sh['t0'] - umax), sh['t0'], True)
    else: src = Src(sh['clip'], sh['t0'], sh['t0'] + umax, False)
    shutter = sh.get('shutter', 0.5)
    for f in range(n):
        t = f / FPS
        t_a = t - shutter / FPS
        M0, _ = matrix(*kf_at(sh['kf'], t)); M1, _ = matrix(*kf_at(sh['kf'], max(t_a, 0)))
        corners = np.array([[0, 0, 1], [SW, 0, 1], [0, SH, 1], [SW, SH, 1], [SW / 2, SH / 2, 1]], float).T
        disp = np.abs(M0 @ corners - M1 @ corners).max() * (1080 / W)
        dsrc = (U(t) - U(max(t_a, 0))) * SF
        K = int(min(9, max(1, math.ceil(disp / 7), math.ceil(dsrc * 0.9)))) if f > 0 or t_a >= 0 else 1
        acc = np.zeros((H, W, 3), np.float32)
        zs = [kf_at(sh['kf'], t - shutter / FPS * k / K) for k in range(K)]
        zmax = max(z * zmin(r) for z, r, _, _ in zs)
        p = round(min(1.0, max(0.25, zmax * W / SW * 1.15)), 2)
        for k in range(K):
            tk = max(0.0, t - shutter / FPS * k / K)
            z, r, cx, cy = zs[k]
            fu = U(tk) * SF
            M, za = matrix(z, r, cx, cy)
            Mp = M.copy(); Mp[:, :2] /= p
            interp = cv2.INTER_CUBIC if za * W / SW / p > 1.05 else cv2.INTER_LINEAR
            i0 = int(math.floor(fu)); a = fu - i0
            if K == 1 and 0.08 < a < 0.92:      # camara lenta: cuadro intermedio por flujo optico
                a0 = prescaled(src.get(i0), i0, p); a1 = prescaled(src.get(i0 + 1), i0 + 1, p)
                img = interp_frame(a0, a1, (i0, round(p, 2)), a)
            else:
                idx = int(round(fu))
                img = prescaled(src.get(idx), idx, p)
            acc += cv2.warpAffine(img, Mp, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
        fr = np.clip(acc / K, 0, 255).astype(np.uint8)
        if zmax * W / SW > 1.2 and not PREV:
            bl = cv2.GaussianBlur(fr, (0, 0), 1.2); fr = cv2.addWeighted(fr, 1.45, bl, -0.45, 0)
        fr = grade(fr)
        enc.stdin.write(fr.tobytes())
        if f == n - 1: sh['_last'] = fr
    src.close()

def logo_frame(scale):
    if not hasattr(logo_frame, 'img'):
        from PIL import Image
        lg = Image.open(LOGO).convert('RGB').crop((23, 711, 921, 902)); w = int(W * 860 / 1080)
        logo_frame.img = np.array(lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS))
    lg = logo_frame.img
    w = int(lg.shape[1] * scale); h = int(lg.shape[0] * scale)
    l2 = cv2.resize(lg, (w, h), interpolation=cv2.INTER_AREA)
    bg = np.full((H, W, 3), 255, np.uint8); y = (H - h) // 2; x = (W - w) // 2
    bg[y:y + h, x:x + w] = l2
    return bg

NL, ND = 72, 6      # 2.4 s de logo, fundido de 0.2 s

def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'span':
        for i, sh in enumerate(SHOTS):
            n = CUTS[i + 1] - CUTS[i]; s = shot_span(sh, n)
            a, b = (sh['t0'] - s, sh['t0']) if sh.get('rev') else (sh['t0'], sh['t0'] + s)
            print(f'{i:2d} {sh["clip"]:5s} {n:3d} cuadros  fuente {a:6.2f} - {b:6.2f}')
        return
    name = 'bn_prev.mp4' if PREV else 'bn_body.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-crf', '20' if PREV else '10', '-preset', 'veryfast' if PREV else 'medium',
                            '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            f'{OUT}/{name}'], stdin=subprocess.PIPE)
    for i, sh in enumerate(SHOTS):
        n = CUTS[i + 1] - CUTS[i]
        if ONLY and i not in ONLY:
            enc.stdin.write(np.zeros((H, W, 3), np.uint8).tobytes() * n); continue
        print(f'toma {i} {sh["clip"]} {n} cuadros', flush=True)
        render_shot(sh, n, enc)
    last = SHOTS[-1].get('_last')
    for f in range(NL):
        lf = logo_frame(1.0 + 0.03 * f / NL).astype(np.float32)
        if f < ND and last is not None:
            a = (f + 1) / (ND + 1); a = a * a * (3 - 2 * a)
            lf = last.astype(np.float32) * (1 - a) + lf * a
        enc.stdin.write(lf.astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    main()
