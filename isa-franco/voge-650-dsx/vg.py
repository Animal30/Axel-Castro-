# Voge 650 DSX (Isa Franco, Nahuel 15-12): libreria comun de presentacion y showcase.
# Piezas con cantidad EXACTA de cuadros (30 fps) para que audio y video no se corran, y transiciones
# (whip con desenfoque de movimiento, zoom a traves, fundido) hechas cuadro a cuadro con numpy/cv2.
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image
RAW = '/home/user/mt/raw'
FPS = 30; W, H = 1080, 1920
VF = "hqdn3d=1.5:1.5:3:3,unsharp=5:5:0.8:3:3:0,eq=contrast=1.04:saturation=1.05"
LOGO = '/home/user/cy/logo/isafranco-logo-color.png'
def src(k): return f'{RAW}/{k}.mp4'
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(c[:400]); print(r.stderr[-2000:]); sys.exit(1)
    return r.stdout
def dur(p): return float(sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 {p}'))

def render(p, out):
    """p: dict kind talk|broll|still|end, n cuadros principales, pre/post = cuadros extra para transiciones."""
    n = p['n']; pre = p.get('pre', 0); post = p.get('post', 0); tot = pre + n + post
    enc = f'-an -frames:v {tot} -c:v libx264 -crf 10 -preset fast -pix_fmt yuv420p {out}'
    if p['kind'] == 'talk':
        sh(f'ffmpeg -v error -y -ss {p["t"]:.4f} -i {src(p["k"])} -vf "scale={W}:{H}:flags=lanczos,fps={FPS},{VF}" {enc}')
    elif p['kind'] == 'broll':
        sp = p.get('sp', 1.0); t0 = p['t'] - pre / FPS * sp; clone = 0
        if t0 < 0: clone = int(round(-t0 / sp * FPS)); t0 = 0.0
        z = p.get('z', 0.0006); crop = p.get('crop', '')
        vf = (f"setpts=(PTS-STARTPTS)/{sp},{crop}scale=1296:2304:flags=lanczos,fps=60,"
              f"zoompan=z='1.0+{z}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=60,fps={FPS},"
              f"unsharp=5:5:0.7:3:3:0,eq=contrast=1.04:saturation=1.06,tpad=start={clone}:start_mode=clone:stop=60:stop_mode=clone")
        sh(f'ffmpeg -v error -y -ss {t0:.4f} -i {src(p["k"])} -vf "{vf}" {enc}')
    elif p['kind'] == 'still':
        sh(f'ffmpeg -v error -y -loop 1 -framerate {FPS} -i {p["png"]} -vf "format=yuv420p" {enc}')
    elif p['kind'] == 'end':
        lg = Image.open(LOGO).convert('RGB').crop((23, 711, 921, 902)); w = 860
        lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
        bg = Image.new('RGB', (W, H), (255, 255, 255)); bg.paste(lg, ((W - w) // 2, (H - lg.height) // 2)); bg.save(out + '.png')
        # el logo crece apenas despues de los cuadros de transicion (pre)
        sh(f'ffmpeg -v error -y -loop 1 -framerate {FPS} -i {out}.png -vf "zoompan=z=\'1.0+0.015*max(on-{pre},0)/30\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d=1:s={W}x{H}:fps={FPS}" {enc}')
    return out

def frames(path, count):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    sz = W * H * 3
    for _ in range(count):
        b = pr.stdout.read(sz)
        if len(b) < sz: raise RuntimeError(f'{path}: faltan cuadros')
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.stdout.close(); pr.wait()

# ---------- transiciones (k = 0..N-1 dentro de la ventana centrada en el corte) ----------
def ease(p): return p * p * (3 - 2 * p)
def whip(A, B, k, N, d='left'):
    p = (k + 0.5) / N; e = ease(p); v = 6 * p * (1 - p)
    if d in ('left', 'right'):
        L = W; s = int(round(e * L))
        if d == 'left': fr = np.concatenate([A, B], axis=1)[:, s:s + L]
        else: fr = np.concatenate([B, A], axis=1)[:, L - s:2 * L - s]
        K = int(v * L / N * 0.9) | 1
        return cv2.blur(fr, (K, 1)) if K > 2 else fr
    L = H; s = int(round(e * L))
    if d == 'up': fr = np.concatenate([A, B], axis=0)[s:s + L]
    else: fr = np.concatenate([B, A], axis=0)[L - s:2 * L - s]
    K = int(v * L / N * 0.9) | 1
    return cv2.blur(fr, (1, K)) if K > 2 else fr
def scale_c(img, s):
    M = np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * H / 2]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def radial(img, s, amt, m=7):
    acc = np.zeros(img.shape, np.float32)
    for j in range(m): acc += scale_c(img, s * (1 + amt * j / (m - 1)))
    return acc / m
def zoom(A, B, k, N, Z=0.45, flash=0.0):
    p = (k + 0.5) / N
    if p < 0.5: q = p / 0.5; out = radial(A, 1 + Z * q * q, 0.10 * q)
    else: q = (1 - p) / 0.5; out = radial(B, 1 + Z * q * q, 0.10 * q)
    if flash: f = flash * max(0.0, 1 - abs(p - 0.5) / 0.5) ** 2; out = out * (1 - f) + 255 * f
    return np.clip(out, 0, 255).astype(np.uint8)
def dissolve(A, B, k, N):
    a = ease((k + 0.5) / N); return (A.astype(np.float32) * (1 - a) + B.astype(np.float32) * a).astype(np.uint8)
def trans(kind, A, B, k, N):
    if kind.startswith('whip'): return whip(A, B, k, N, kind.split('-')[1] if '-' in kind else 'left')
    if kind == 'zoom': return zoom(A, B, k, N)
    if kind == 'zoomflash': return zoom(A, B, k, N, flash=0.35)
    if kind == 'dissolve': return dissolve(A, B, k, N)
    raise ValueError(kind)

def build_video(pieces, tr, tmp, out):
    """pieces: lista de dict (ver render); tr[i] = (tipo, N) para el corte entre la pieza i y la i+1, o None (corte seco).
    La ventana de N cuadros queda centrada en el corte: N/2 cuadros de cada lado; las piezas se renderizan con N/2 cuadros extra."""
    os.makedirs(tmp, exist_ok=True)
    for i, p in enumerate(pieces):
        p['pre'] = tr[i - 1][1] // 2 if i > 0 and tr[i - 1] else 0
        p['post'] = tr[i][1] // 2 if i < len(tr) and tr[i] else 0
        if os.environ.get('REUSE') and os.path.exists(f'{tmp}/p{i}.mp4'): continue
        render(p, f'{tmp}/p{i}.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '11', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    tail = None; total = 0
    for i, p in enumerate(pieces):
        g = frames(f'{tmp}/p{i}.mp4', p['pre'] + p['n'] + p['post'])
        pre = [next(g) for _ in range(p['pre'])]
        main_start = 0
        if p['pre']:
            h = p['pre']; kind, N = tr[i - 1]
            head = [next(g) for _ in range(h)]
            Bw = pre + head
            for k in range(N): enc.stdin.write(trans(kind, tail[k], Bw[k], k, N).tobytes())
            total += N; main_start = h
        keep = p['n'] - main_start - p['post']
        for _ in range(keep): enc.stdin.write(next(g).tobytes())
        total += keep
        if p['post']:
            tail = [next(g) for _ in range(2 * p['post'])]
        for _ in g: pass
    enc.stdin.close(); enc.wait()
    exp = sum(p['n'] for p in pieces)
    print('cuadros', total, 'esperados', exp)
    assert total == exp
    return total

def frames_from_times(times):
    """lista de duraciones en s -> cuadros enteros sin acumular error"""
    out = []; acc = 0.0; prev = 0
    for d in times:
        acc += d; f = int(round(acc * FPS)); out.append(f - prev); prev = f
    return out
