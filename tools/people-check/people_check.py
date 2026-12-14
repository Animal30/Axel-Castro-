"""People check for car showcases: finds people (pedestrians, someone in a doorway, a hand or a knee at the frame edge)
in a rendered vertical video, so no shot with a person reaches the client (Golden Motors rule: no people in car shots).

Model: YOLOX-S from the OpenCV model zoo (35 MB, COCO class 0 = person), run with onnxruntime on the CPU.
It downloads itself the first time into ~/.cache/people-check/.

usage: python3 people_check.py video.mp4 [start] [end] [step]      (defaults: whole video, every 0.2 s)
prints one line per time with a hit: time  [(score, x, y, w, h), ...]  in 1080x1920 pixels.

Each frame is checked whole and in three overlapping 1080x1080 tiles, so small people far in the back are found too.
Known false hits (score 0.35-0.65): seat backs, headrests seen through a window, a gear lever. Look at every hit by eye.
Hits it found on 2026-12-14 that contact sheets missed: a pedestrian behind the Golden sign, fingers under a steering
wheel, two people standing in a showroom doorway."""
import os, subprocess, sys, urllib.request
import numpy as np, cv2, onnxruntime as ort

URL = 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/object_detection_yolox/object_detection_yolox_2022nov.onnx'
MODEL = os.path.expanduser('~/.cache/people-check/yolox_s.onnx')
if not os.path.exists(MODEL) or os.path.getsize(MODEL) < 30_000_000:
    os.makedirs(os.path.dirname(MODEL), exist_ok=True); urllib.request.urlretrieve(URL, MODEL)
SESS = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider']); INAME = SESS.get_inputs()[0].name

def _grids():
    g, s = [], []
    for st in (8, 16, 32):
        n = 640 // st; yv, xv = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
        g.append(np.stack((xv, yv), 2).reshape(-1, 2)); s.append(np.full((n * n, 1), st))
    return np.concatenate(g).astype(np.float32), np.concatenate(s).astype(np.float32)
G, ST = _grids()

def detect(bgr, thr=0.35):
    """people in one BGR image: [(score, x, y, w, h)] in that image's pixels"""
    h, w = bgr.shape[:2]; r = min(640 / h, 640 / w)
    rs = cv2.resize(bgr, (int(w * r), int(h * r)))
    pad = np.full((640, 640, 3), 114, np.uint8); pad[:rs.shape[0], :rs.shape[1]] = rs
    out = SESS.run(None, {INAME: pad.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    out[:, :2] = (out[:, :2] + G) * ST; out[:, 2:4] = np.exp(out[:, 2:4]) * ST
    sc = out[:, 4] * out[:, 5]; k = sc > thr
    res = sorted(((float(s), (cx - bw / 2) / r, (cy - bh / 2) / r, bw / r, bh / r) for (cx, cy, bw, bh), s in zip(out[k, :4], sc[k])), reverse=True)
    keep = []
    for d in res:
        if all(abs(d[1] - e[1]) > 0.5 * d[3] or abs(d[2] - e[2]) > 0.5 * d[4] for e in keep): keep.append(d)
    return keep

def frames(path, t0, t1, step, W=1080, H=1920):
    t = t0
    while t < t1:
        raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1',
                                       '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'])
        if len(raw) < W * H * 3: break
        yield t, np.frombuffer(raw, np.uint8).reshape(H, W, 3); t += step

def scan(path, t0=0.0, t1=1e9, step=0.2, thr=0.35):
    hits = []
    for t, f in frames(path, t0, t1, step):
        ds = [(round(s, 2), int(x), int(y + y0), int(w), int(h)) for y0 in (0, 420, 840) for s, x, y, w, h in detect(f[y0:y0 + 1080], thr)]
        ds += [(round(s, 2), int(x), int(y), int(w), int(h)) for s, x, y, w, h in detect(f, thr)]
        if ds:
            ds = sorted(ds, reverse=True)[:3]; hits.append((round(t, 2), ds)); print(round(t, 2), ds, flush=True)
    return hits

if __name__ == '__main__':
    a = sys.argv[1:]
    hits = scan(a[0], float(a[1]) if len(a) > 1 else 0.0, float(a[2]) if len(a) > 2 else 1e9, float(a[3]) if len(a) > 3 else 0.2)
    print(f'{len(hits)} frames with a possible person')
