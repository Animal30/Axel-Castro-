"""Diego Diaz Motos reel engine: segment extraction, compositor, subtitles, labels, audio mix."""
import json, os, re, subprocess, hashlib, math
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = '/root/ddm'
FPS = 24000 / 1001
SPF = 2002  # audio samples per frame at 48 kHz
W, H = 1080, 1920
BLUE = (56, 151, 241)
NAVY = (23, 61, 108)
FONT_SUB = f'{ROOT}/fonts/Barlow-Black.ttf'
FONT_LAB = f'{ROOT}/fonts/Montserrat-Italic-VF.ttf'
ROT = {'0009': True}

_tx = {}
def words(clip):
    if clip not in _tx:
        d = json.load(open(f'{ROOT}/tx/c{clip}.json'))
        _tx[clip] = [w for w in d['words'] if w['type'] == 'word']
    return _tx[clip]

def fidx(t):
    return int(round(t * FPS))

# ---------------- segment extraction ----------------
VF_BASE = "scale=1080:1920:flags=lanczos,hqdn3d=1.2:1.2:3:3,unsharp=7:7:0.9:5:5:0,eq=contrast=1.04:saturation=1.07,format=yuv420p"

def seg_file(clip, f0, n):
    os.makedirs(f'{ROOT}/seg', exist_ok=True)
    out = f'{ROOT}/seg/c{clip}_{f0}_{n}.mp4'
    if os.path.exists(out):
        return out
    vf = ('transpose=2,' if ROT.get(clip) else '') + VF_BASE
    t0 = f0 / FPS
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.4f}', '-i', f'{ROOT}/raw/c{clip}.mp4', '-map', '0:v:0',
           '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-g', '1', '-an', out + '.tmp.mp4']
    subprocess.run(cmd, check=True)
    os.rename(out + '.tmp.mp4', out)
    return out

def read_frames(path, n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    got = 0; last = None
    while got < n:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        got += 1
        yield last
    p.stdout.close(); p.wait()
    while got < n:  # pad if short
        got += 1
        yield last

def still(clip, t):
    vf = ('transpose=2,' if ROT.get(clip) else '') + VF_BASE.replace(',format=yuv420p', '')
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', f'{ROOT}/raw/c{clip}.mp4', '-frames:v', '1', '-vf', vf,
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()

# ---------------- image helpers ----------------
def zoom(fr, z, ax=0.5, ay=0.4):
    if abs(z - 1) < 1e-3:
        return fr
    cw, ch = W / z, H / z
    x0 = min(max(ax * W - cw / 2, 0), W - cw); y0 = min(max(ay * H - ch / 2, 0), H - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def zoom_blur(fr, amount):
    """radial zoom blur, amount 0..1, computed at quarter size"""
    if amount <= 0.02:
        return fr
    small = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    acc = np.zeros_like(small); k = 7
    for i in range(k):
        s = 1 + amount * 0.18 * i / (k - 1)
        M = cv2.getRotationMatrix2D((W / 8, H / 8), 0, s)
        acc += cv2.warpAffine(small, M, (W // 4, H // 4), borderMode=cv2.BORDER_REFLECT)
    acc /= k
    big = cv2.resize(acc, (W, H), interpolation=cv2.INTER_LINEAR)
    a = min(1.0, amount * 1.4)
    return (fr.astype(np.float32) * (1 - a) + big * a).astype(np.uint8)

def blend(fr, rgba, x, y, alpha=1.0):
    """alpha-blend RGBA numpy image at x,y (clipped)"""
    h, w = rgba.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return fr
    sub = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sub[..., 3:4].astype(np.float32) / 255 * alpha
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (reg * (1 - a) + sub[..., :3].astype(np.float32) * a).astype(np.uint8)
    return fr

def ease_out(t):
    return 1 - (1 - t) ** 3

def ease_in(t):
    return t ** 3

# ---------------- text rendering ----------------
_fonts = {}
def font(path, size, var=None):
    k = (path, size, var)
    if k not in _fonts:
        f = ImageFont.truetype(path, size)
        if var:
            f.set_variation_by_name(var)
        _fonts[k] = f
    return _fonts[k]

def shadowed(img, radius=10, opacity=150, offset=(0, 5)):
    """add soft dark shadow under an RGBA image"""
    pad = radius * 3
    big = Image.new('RGBA', (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    a = img.split()[3]
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * opacity // 255))
    big.paste(sh, (pad + offset[0], pad + offset[1]), sh)
    big = big.filter(ImageFilter.GaussianBlur(radius))
    big.alpha_composite(img, (pad, pad))
    return big, pad

def label_img(text, size=64, bg=BLUE, fg=(255, 255, 255), padx=30, pady=16, var='ExtraBold Italic', radius=8, emoji=None):
    """client style: white bold italic uppercase on blue box"""
    f = font(FONT_LAB, size, var)
    text = text.upper()
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + padx * 2, th + pady * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=bg + (255,))
    d.text((padx - bb[0], pady - bb[1]), text, font=f, fill=fg)
    im, pad = shadowed(im, 12, 110, (0, 6))
    return np.array(im), pad

def clean_word(t):
    t = t.replace('--', '').replace('"', '').replace('«', '').replace('»', '')
    t = re.sub(r'[.,;:…]', '', t)
    return t.upper()

def build_captions(wl, maxw=3, maxc=17, repl=None):
    """wl: list of (text, t0, t1, brk[, alt]) in output time. returns list of caps: dict(words=[(txt,t0,t1)], t0, t1, alt)"""
    wl = [w if len(w) == 5 else tuple(w) + (False,) for w in wl]
    alts = {}
    caps = []; cur = []
    for i, (tx, a, b, brk, alt) in enumerate(wl):
        if cur and alt != alts[id(cur)]:
            brk = True
        tx = clean_word(tx)
        if repl:
            tx = repl.get(tx, tx)
        if not tx or tx in ('BUENO', 'EH', 'EHM', 'MMM'):
            continue
        if cur:
            chars = sum(len(w[0]) + 1 for w in cur) + len(tx)
            gap = a - cur[-1][2]
            endp = cur[-1][3]
            if len(cur) >= maxw or chars > maxc or gap > 0.45 or endp or brk:
                caps.append(cur); cur = []
        raw = wl[i][0]
        if not cur:
            alts[id(cur)] = alt
        cur.append((tx, a, b, bool(re.search(r'[.,?!:;]$', raw)), brk, alt))
    if cur:
        caps.append(cur)
    WEAK = {'Y', 'QUE', 'LA', 'EL', 'DE', 'A', 'TE', 'POR', 'PARA', 'UNA', 'UN', 'LO', 'LOS', 'LAS', 'EN', 'CON', 'ME', 'SE', 'MI', 'TU', 'SU', 'DEL', 'AL', 'NO', 'ES', 'LE', 'LES', 'NOS'}
    for i in range(len(caps) - 1):
        if len(caps[i]) > 1 and caps[i][-1][0] in WEAK and len(caps[i + 1]) < 4 and caps[i + 1][0][1] - caps[i][-1][2] < 0.35 and not caps[i + 1][0][4] and caps[i][-1][5] == caps[i + 1][0][5]:
            caps[i + 1].insert(0, caps[i].pop())
    i = 0
    while i < len(caps) - 1:
        if len(caps[i]) == 1 and caps[i][0][0] in WEAK and not caps[i + 1][0][4] and caps[i][0][5] == caps[i + 1][0][5]:
            caps[i + 1] = caps[i] + caps[i + 1]; caps.pop(i)
        else:
            i += 1
    caps = [c for c in caps if c]
    # the same single word twice in a row (feliz feliz) shows as one caption
    i = 0
    while i < len(caps) - 1:
        a_, b_ = caps[i], caps[i + 1]
        same = [w[0] for w in a_] == [w[0] for w in b_] and a_[0][5] == b_[0][5] and b_[0][1] - a_[-1][2] < 0.6
        if same and len(a_) == 1:
            caps[i] = a_ + b_; caps.pop(i + 1); i = max(0, i - 1)
        elif same:
            caps.pop(i + 1); i = max(0, i - 1)  # 'FELIZ FELIZ' twice in a row: keep one on screen
        else:
            i += 1
    out = []
    for i, c in enumerate(caps):
        t0 = c[0][1]
        nxt = caps[i + 1][0][1] if i + 1 < len(caps) else c[-1][2] + 0.4
        t1 = min(nxt, c[-1][2] + 0.6)
        ws = [(w[0], w[1], w[2]) for w in c]
        # fix inverted question marks: keep pair only
        joined = ' '.join(w[0] for w in ws)
        if '¿' in joined and '?' not in joined:
            ws = [(w[0].replace('¿', ''), w[1], w[2]) for w in ws]
        if '?' in joined and '¿' not in joined:
            ws = [(w[0].replace('?', ''), w[1], w[2]) for w in ws]
        if '¡' in joined and '!' not in joined:
            ws = [(w[0].replace('¡', ''), w[1], w[2]) for w in ws]
        if '!' in joined and '¡' not in joined:
            ws = [(w[0].replace('!', ''), w[1], w[2]) for w in ws]
        out.append(dict(words=ws, t0=t0, t1=t1, alt=bool(c[0][5])))
    return out

_capcache = {}
def caption_img(words_, active, size=84, alt=False):
    key = (tuple(w[0] for w in words_), active, size, alt)
    if key in _capcache:
        return _capcache[key]
    f = font(FONT_SUB, size)
    space = int(size * 0.26)
    padx, pady = int(size * 0.16), int(size * 0.07)
    toks = [w[0] for w in words_]
    sizes = [f.getbbox(t) for t in toks]
    widths = [b[2] - b[0] for b in sizes]
    asc, desc = f.getmetrics()
    lh = asc + desc
    maxw = 940
    lines = [[]]; lw = 0
    for i, wdt in enumerate(widths):
        need = wdt + (space if lines[-1] else 0)
        if lines[-1] and lw + need > maxw:
            lines.append([]); lw = 0; need = wdt
        lines[-1].append(i); lw += need
    gap = int(size * 0.12)
    tot_h = len(lines) * lh + (len(lines) - 1) * gap + pady * 2
    im = Image.new('RGBA', (W, tot_h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 10 + pady
    boxes = []
    for ln in lines:
        lwid = sum(widths[i] for i in ln) + space * (len(ln) - 1)
        x = (W - lwid) // 2
        for i in ln:
            if i == active:
                boxes.append((x - padx, y - pady + int(size*0.06), x + widths[i] + padx, y + lh - int(size*0.12)))
            x += widths[i] + space
        y += lh + gap
    # shadow layer of text, then boxes, then text
    txt = Image.new('RGBA', im.size, (0, 0, 0, 0)); dt = ImageDraw.Draw(txt)
    y = 10 + pady
    for ln in lines:
        lwid = sum(widths[i] for i in ln) + space * (len(ln) - 1)
        x = (W - lwid) // 2
        for i in ln:
            col = NAVY + (255,) if (alt and i == active) else (255, 255, 255, 255)
            dt.text((x - sizes[i][0], y), toks[i], font=f, fill=col)
            x += widths[i] + space
        y += lh + gap
    base = Image.new('RGBA', im.size, (0, 0, 0, 0)); db = ImageDraw.Draw(base)
    for bx in boxes:
        db.rounded_rectangle(bx, radius=int(size * 0.12), fill=((255, 255, 255) if alt else BLUE) + (255,))
    comp = Image.alpha_composite(base, txt)
    comp, pad = shadowed(comp, 9, 170, (0, 4))
    arr = np.array(comp)
    _capcache[key] = (arr, pad)
    return arr, pad

# ---------------- audio ----------------
_wav = {}
ENH_AF = ('highpass=f=170,lowpass=f=6800,afftdn=nr=16:nf=-42:tn=1,'
          'equalizer=f=2800:t=q:w=1.2:g=4,equalizer=f=260:t=q:w=1:g=-2,'
          'acompressor=threshold=-32dB:ratio=3:attack=5:release=90:makeup=6')
def wav(clip, enh=False):
    key = (clip, enh)
    if key not in _wav:
        p = f'{ROOT}/mz/c{clip}.wav'
        if not os.path.exists(p):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{ROOT}/raw/c{clip}.mp4', '-map', '0:a:0', '-ac', '2', '-ar', '48000', p], check=True)
        if enh:
            pe = f'{ROOT}/mz/c{clip}_enh.wav'
            if not os.path.exists(pe):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', ENH_AF, '-ar', '48000', '-ac', '2', pe], check=True)
            p = pe
        a, sr = sf.read(p, dtype='float32', always_2d=True)
        _wav[key] = a
    return _wav[key]

def rms_db(x):
    if len(x) == 0:
        return -90
    m = x.mean(1) if x.ndim == 2 else x
    fr = 2400
    n = len(m) // fr
    if n == 0:
        return 20 * np.log10(np.sqrt(np.mean(m ** 2)) + 1e-9)
    e = np.sqrt(np.mean(m[:n * fr].reshape(n, fr) ** 2, axis=1))
    e = np.sort(e)[n // 2:]  # loud half
    return 20 * np.log10(np.sqrt(np.mean(e ** 2)) + 1e-9)

def load_sfx(path, gain_db):
    a, sr = sf.read(path, dtype='float32', always_2d=True)
    if sr != 48000:
        tmp = '/tmp/sfx_rs.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ar', '48000', '-ac', '2', tmp], check=True)
        a, sr = sf.read(tmp, dtype='float32', always_2d=True)
    if a.shape[1] == 1:
        a = np.repeat(a, 2, 1)
    return a * 10 ** (gain_db / 20)

# ---------------- beat snapping ----------------
def snap_cuts(spec, maxd=0.24):
    """Move each picture cut onto the nearest beat of the music (output time) when the audio allows it:
    a contiguous split just slides; a real cut grows/shrinks the tail of the outgoing segment inside its pause."""
    mu = spec.get('music') or {}
    beats = [b - mu.get('offset', 0) for b in spec.get('beats', [])]
    if not beats:
        return
    beats = np.array(beats)
    segs = spec['segs']
    cover = spec.get('cover_frames', 12) / FPS
    t = cover
    moved = []
    for i in range(len(segs) - 1):
        s, n = segs[i], segs[i + 1]
        t_cut = t + (s['b'] - s['a'])
        if s.get('nosnap') or n.get('nosnap'):
            t = t_cut; continue
        bt = beats[np.argmin(np.abs(beats - t_cut))]
        if n.get('drop') is not None:
            # this cut must land exactly on the song's drop (bed time); the outgoing segment's pause absorbs the drift
            bt = n['drop'] - mu.get('offset', 0)
        d = float(bt - t_cut)
        ok = False
        if n.get('drop') is not None:
            spec['_drop_t'] = t_cut
            ws = [w for w in words(s['c']) if s['a'] <= w['start'] < s['b'] and not w['text'].startswith('[')]
            lend = max([w['end'] for w in ws], default=s['a'])
            if s['b'] + d >= lend + 0.03:
                s['b'] += d; ok = True
            print('drop cut at', round(bt, 3), 'moved', round(d, 3) if ok else 'NO')
        elif abs(d) < 0.02 or abs(d) > maxd:
            ok = abs(d) < 0.02
        elif n['c'] == s['c'] and abs(n['a'] - s['b']) < 1e-6 and not s.get('mute'):
            # continuous audio: slide the cut point, but never across the start of a word
            lo, hi = min(s['b'], s['b'] + d) - 0.03, max(s['b'], s['b'] + d) + 0.03
            if not [w for w in words(s['c']) if lo <= w['start'] <= hi and not w['text'].startswith('[')]:
                s['b'] += d; n['a'] += d; ok = True
        elif not s.get('mute'):
            ws = [w for w in words(s['c']) if not w['text'].startswith('[')]
            if d > 0:
                clash = [w for w in ws if s['b'] - 0.02 <= w['start'] < s['b'] + d + 0.06]
                if not clash:
                    s['b'] += d; ok = True
            else:
                last = [w for w in ws if s['a'] <= w['start'] < s['b']]
                lend = max([w['end'] for w in last], default=s['a'])
                if lend <= s['b'] + d - 0.03:
                    s['b'] += d; ok = True
        elif s.get('mute'):
            s['b'] += d; ok = True
        moved.append((round(t_cut, 2), round(d, 3) if ok else None))
        t = t + (s['b'] - s['a'])
    print('snap', ' '.join(f"{c}:{'x' if d is None else d}" for c, d in moved))

def nominal_start(spec, idx):
    """output time (s) where segment idx starts, before any beat snapping"""
    t = spec.get('cover_frames', 12)
    for s in spec['segs'][:idx]:
        t += fidx(s['b']) - fidx(s['a'])
    return t / FPS

# ---------------- main render ----------------
def render(spec, out_path, preview=None):
    """spec: dict(cover=dict(clip,t,label,label_y), segs=[...], music=dict(path, offset, db), overlays=[...], repl={})
    seg: dict(c, a, b, v=(clip,t) optional, z=1.0 or (z0,z1), ax, ay, tr=None|'whip'|'flash', sub=True)
    """
    if spec.get('beats') and not spec.get('_snapped'):
        snap_cuts(spec); spec['_snapped'] = True
    segs = spec['segs']
    tag = os.path.splitext(os.path.basename(out_path))[0]
    TV, TM = f'{ROOT}/tmp_{tag}_v.mp4', f'{ROOT}/tmp_{tag}_m.wav'
    cover_n = spec.get('cover_frames', 12)
    # timeline
    t = cover_n
    for s in segs:
        f0 = fidx(s['a']); f1 = fidx(s['b'])
        s['n'] = f1 - f0; s['af0'] = f0
        vc, vt = s.get('v', (s['c'], None))
        s['vc'] = vc
        s['vf0'] = f0 if vt is None else fidx(vt)
        s['o0'] = t; t += s['n']
    total = t
    print('total frames', total, 'sec', round(total / FPS, 2))
    # captions in output time
    wl = []
    for s in segs:
        if not s.get('sub', True) or s.get('mute'):
            continue
        a, b = s['af0'] / FPS, (s['af0'] + s['n']) / FPS
        first = True
        for w in words(s['c']):
            if (s['c'], round(w['start'], 2)) in spec.get('skip', set()):
                continue
            if w['start'] >= a - 0.02 and w['start'] < b - 0.04 and w['end'] <= b + 0.12 and not w['text'].startswith('['):
                o = s['o0'] / FPS + (w['start'] - a)
                o1 = s['o0'] / FPS + (min(w['end'], b) - a)
                txt = spec.get('fix', {}).get((s['c'], round(w['start'], 2)), w['text'])
                alt = (s['c'], w.get('speaker_id')) in spec.get('alt_spk', set())
                wl.append((txt, max(o, s['o0'] / FPS), o1, first and bool(s.get('tr') or s.get('brk')), alt))
                first = False
    caps = build_captions(wl, repl=spec.get('repl'), maxw=spec.get('maxw', 3), maxc=spec.get('maxc', 17))
    # a caption never hangs over a silent shot (end card): cut it where the mute segment starts
    mute_starts = [s['o0'] / FPS for s in segs if s.get('mute')]
    for c in caps:
        for ms in mute_starts:
            if c['t0'] < ms < c['t1']:
                c['t1'] = ms
    for c in caps:
        print(f"{c['t0']:6.2f}-{c['t1']:6.2f} {'J' if c.get('alt') else ' '} " + ' '.join(w[0] for w in c['words']))
    if preview == 'caps':
        return caps
    # render video
    if not (preview == 'audio' and os.path.exists(TV)):  # 'audio': remix the sound over the last render's picture
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24000/1001', '-i', '-',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', TV], stdin=subprocess.PIPE)
        sub_y = spec.get('sub_y', 1290)
        # cover
        cv = spec['cover']
        cfr = still(cv['clip'], cv['t'])
        if cv.get('z', 1) != 1:
            cfr = zoom(cfr, cv['z'], cv.get('ax', 0.5), cv.get('ay', 0.4))
        cfr = cfr.copy()
        for (txt, y, size) in cv['labels']:
            im, pad = label_img(txt, size)
            blend(cfr, im, (W - im.shape[1]) // 2, y - pad)
        first_seg_frame = None
        for i in range(cover_n):
            enc.stdin.write(cfr.tobytes())
        overlays = spec.get('overlays', [])
        ov_imgs = []
        for ov in overlays:
            im, pad = label_img(ov['text'], ov.get('size', 54))
            ov_imgs.append((im, pad))
        fo = cover_n
        prev_tail = None
        for si, s in enumerate(segs):
            path = seg_file(s['vc'], s['vf0'], s['n'])
            z = s.get('z', 1.0)
            if spec.get('autox') and s.get('ax') is None and not s.get('mute'):
                fx = face_x(path, s['n'])
                if fx is not None:
                    s['ax'] = min(0.8, max(0.2, fx))
                    print('autox', s['c'], s['a'], round(fx, 2))
            z0, z1 = (z if isinstance(z, tuple) else (z, z))
            nxt = segs[si + 1] if si + 1 < len(segs) else None
            tr_out = nxt.get('tr') if nxt else None
            for k, fr in enumerate(read_frames(path, s['n'])):
                if s['vc'] == '0009' and 139.5 * FPS <= s['vf0'] + k <= 151 * FPS:
                    fr = redact(fr)
                p = k / max(1, s['n'] - 1)
                zz = z0 + (z1 - z0) * p
                extra_blur = 0
                # incoming transition
                if s.get('tr') == 'whip' and k < 6:
                    q = 1 - ease_out((k + 1) / 6)
                    zz *= 1 + 0.22 * q; extra_blur = q
                if tr_out == 'whip' and k >= s['n'] - 4:
                    q = ease_in((k - (s['n'] - 4) + 1) / 4)
                    zz *= 1 + 0.22 * q; extra_blur = max(extra_blur, q)
                img = zoom(fr, zz, s.get('ax', 0.5), s.get('ay', 0.4))
                if extra_blur:
                    img = zoom_blur(img, extra_blur)
                else:
                    img = img.copy()
                if s.get('tr') == 'flash' and k < 4:
                    a = 0.55 * (1 - k / 4)
                    img = (img.astype(np.float32) * (1 - a) + 255 * a).astype(np.uint8)
                if 'grade' in s:
                    img = s['grade'](img)
                tsec = fo / FPS
                # overlays (labels)
                for ov, (im, pad) in zip(overlays, ov_imgs):
                    if ov['t0'] <= tsec < ov['t1']:
                        a_in = min(1, (tsec - ov['t0']) / 0.18); a_out = min(1, (ov['t1'] - tsec) / 0.18)
                        al = min(a_in, a_out)
                        dy = int((1 - ease_out(min(1, a_in))) * 30)
                        x = ov.get('x', (W - im.shape[1]) // 2 + pad) - pad
                        if ov.get('x') is None:
                            x = (W - im.shape[1]) // 2
                        blend(img, im, x, ov['y'] - pad + dy, al)
                # per-segment labels (client style), fade/slide in
                for li, (ltxt, ly, lsz) in enumerate(s.get('labels', [])):
                    key = ('lab', ltxt, lsz)
                    if key not in _capcache:
                        _capcache[key] = label_img(ltxt, lsz)
                    im, pad = _capcache[key]
                    age = (k - li * 4) / FPS
                    if age < 0:
                        continue
                    a_in = min(1, age / 0.2)
                    dy = int((1 - ease_out(a_in)) * 40)
                    blend(img, im, (W - im.shape[1]) // 2, ly - pad + dy, a_in)
                # live clock (real time of day of the footage)
                if 'clk' in s and 'clock' in spec:
                    ck = spec['clock']
                    secs = int(s['clk'] + k / FPS) if not s.get('clk_hold') else int(s['clk'])
                    txt = f"{secs // 3600:02d}:{(secs // 60) % 60:02d}:{secs % 60:02d} HS"
                    key = ('clk', txt)
                    if key not in _capcache:
                        _capcache[key] = label_img(txt, ck.get('size', 50), bg=ck.get('bg', BLUE))
                    im, pad = _capcache[key]
                    blend(img, im, (W - im.shape[1]) // 2, ck['y'] - pad)
                # captions
                for c in caps:
                    if c['t0'] <= tsec < c['t1']:
                        act = 0
                        for j, w in enumerate(c['words']):
                            if tsec >= w[1] - 0.03:
                                act = j
                        arr, pad = caption_img(c['words'], act, alt=c.get('alt', False))
                        age = tsec - c['t0']
                        sc = 0.9 + 0.1 * ease_out(min(1, age / 0.12))
                        if sc < 0.999:
                            hh, ww = arr.shape[:2]
                            arr2 = cv2.resize(arr, (int(ww * sc), int(hh * sc)), interpolation=cv2.INTER_LINEAR)
                            blend(img, arr2, (W - arr2.shape[1]) // 2, sub_y - arr2.shape[0] // 2)
                        else:
                            blend(img, arr, (W - arr.shape[1]) // 2, sub_y - arr.shape[0] // 2)
                        break
                enc.stdin.write(img.tobytes())
                fo += 1
        enc.stdin.close(); enc.wait()
    # ---------------- audio ----------------
    N = total * SPF
    voice = np.zeros((N, 2), np.float32)
    target = spec.get('voice_rms', -19.0)
    for s in segs:
        if s.get('mute'):
            continue
        a = wav(s['c'], s.get('enh', False))[s['af0'] * SPF:(s['af0'] + s['n']) * SPF].copy()
        if len(a) < s['n'] * SPF:
            a = np.pad(a, ((0, s['n'] * SPF - len(a)), (0, 0)))
        g = target - rms_db(a) + s.get('gain', 0)
        g = max(-6, min(s.get('gmax', 12), g))
        a *= 10 ** (g / 20)
        fl = 240
        ramp = np.linspace(0, 1, fl, dtype=np.float32)[:, None]
        a[:fl] *= ramp; a[-fl:] *= ramp[::-1]
        o = s['o0'] * SPF
        voice[o:o + len(a)] += a
    mix = voice.copy()
    # music with ducking
    mu = spec.get('music')
    if mu:
        m, sr = sf.read(mu['path'], dtype='float32', always_2d=True)
        st = int(mu['offset'] * 48000)
        m = m[st:st + N]
        if len(m) < N:
            m = np.pad(m, ((0, N - len(m)), (0, 0)))
        if mu.get('norm') is not None:
            m *= 10 ** ((mu['norm'] - rms_db(m)) / 20)
        env = np.sqrt(np.convolve((voice.mean(1)) ** 2, np.ones(4800) / 4800, mode='same'))
        talk = (env > 10 ** (-38 / 20)).astype(np.float32)
        talk = np.convolve(talk, np.ones(9600) / 9600, mode='same')  # smooth 200 ms
        if mu.get('carve'):
            # scoop the song's vocal band while someone talks, so the words stay clear
            tmp_in, tmp_out = f'{ROOT}/tmp_{tag}_mc_in.wav', f'{ROOT}/tmp_{tag}_mc_out.wav'
            sf.write(tmp_in, m, 48000, subtype='FLOAT')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp_in, '-af',
                            'equalizer=f=2200:t=o:w=1.6:g=-7,equalizer=f=500:t=o:w=1:g=-3', '-c:a', 'pcm_f32le', tmp_out], check=True)
            mc, _ = sf.read(tmp_out, dtype='float32', always_2d=True)
            mc = mc[:N] if len(mc) >= N else np.pad(mc, ((0, N - len(mc)), (0, 0)))
            if mu['carve'] == 'always':
                m = mc  # same EQ all the time: the music never changes when someone stops talking
            else:
                m = m * (1 - talk)[:, None] + mc * talk[:, None]
        gdb = mu['db'] + (1 - talk) * mu.get('lift', 6)
        for (t0, t1, extra) in mu.get('boost', []):
            # music swells (drop / hit) in chosen moments, only where nobody talks
            i0, i1 = int(t0 * 48000), int(t1 * 48000)
            gdb[i0:i1] += extra * (1 - talk[i0:i1])
        m *= (10 ** (gdb / 20))[:, None]
        fade = int(0.6 * 48000)
        m[-fade:] *= np.linspace(1, 0, fade)[:, None]
        fin = int(0.15 * 48000); m[:fin] *= np.linspace(0, 1, fin)[:, None]
        mix += m
    for s in segs:
        ts = spec.get('tr_sfx', {}).get(s.get('tr'))
        if ts:
            spec.setdefault('sfx', []).append(dict(path=ts[0], t=max(0, s['o0'] / FPS - ts[2]), db=ts[1]))
    for sx in spec.get('sfx', []):
        a = load_sfx(sx['path'], sx.get('db', -14))
        o = int(sx['t'] * 48000)
        e = min(N, o + len(a))
        if o < N:
            mix[o:e] += a[:e - o]
    sf.write(TM, mix, 48000, subtype='FLOAT')
    # loudness normalize (2 pass) and mux
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', TM, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rfind('{'):meas.rfind('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', TV, '-i', TM,
                    '-map', '0:v', '-map', '1:a', '-af', ln + ',aresample=48000',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', str(spec.get('crf', 21)), '-maxrate', '7M', '-bufsize', '14M',
                    '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{total / FPS:.4f}', out_path], check=True)
    print('wrote', out_path)
    return caps

# ---------------- privacy: blur winner's phone line on the laptop screen ----------------
_red = {}
def _stretch(fr):
    g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY).astype(np.float32)
    return np.clip((g - 10) * 6, 0, 255).astype(np.uint8)

def redact(fr):
    if 'tpl' not in _red:
        ref = next(read_frames(seg_file('0009', 3419, 1), 1))
        _red['tpl'] = _stretch(ref)[580:760, 480:760].copy()
        _red['last'] = (0, 0)
    g = _stretch(fr)
    sy0, sx0 = 380, 250
    res = cv2.matchTemplate(g[sy0:1000, sx0:1040], _red['tpl'], cv2.TM_CCOEFF_NORMED)
    _, mv, _, ml = cv2.minMaxLoc(res)
    if mv > 0.35:
        _red['last'] = (ml[0] + sx0 - 480, ml[1] + sy0 - 580)
    dx, dy = _red['last']
    x0, x1 = max(0, 440 + dx), min(W, 1000 + dx)
    y0, y1 = max(0, 868 + dy), min(H, 1110 + dy)
    if x1 > x0 and y1 > y0:
        reg = fr[y0:y1, x0:x1]
        small = cv2.resize(reg, (max(1, (x1 - x0) // 16), max(1, (y1 - y0) // 16)), interpolation=cv2.INTER_AREA)
        blur = cv2.GaussianBlur(cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR), (0, 0), 9)
        # feather edges
        m = np.zeros((y1 - y0, x1 - x0), np.float32); m[12:-12, 12:-12] = 1
        m = cv2.GaussianBlur(m, (0, 0), 8)[..., None]
        fr = fr.copy()
        fr[y0:y1, x0:x1] = (reg * (1 - m) + blur * m).astype(np.uint8)
    _red['mv'] = mv
    return fr

# ---------------- auto-centre on the face ----------------
_face = None
def face_x(path, n):
    global _face
    if _face is None:
        _face = (cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'),
                 cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml'))
    xs = []
    for idx in sorted(set([n // 5, n // 2, (4 * n) // 5])):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'select=eq(n\\,{idx}),scale=540:960', '-vsync', '0', '-frames:v', '1',
                            '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        if len(b) < 540 * 960:
            continue
        g = np.frombuffer(b, np.uint8).reshape(960, 540)
        best = None
        for cc, flip in [(_face[0], False), (_face[1], False), (_face[1], True)]:
            gg = g[:, ::-1] if flip else g
            fs = cc.detectMultiScale(gg, 1.1, 5, minSize=(40, 40))
            for (x, y, w, h) in fs:
                if y > 700:
                    continue
                cx = x + w / 2
                if flip:
                    cx = 540 - cx
                if best is None or w * h > best[1]:
                    best = (cx / 540, w * h)
        if best:
            xs.append(best[0])
    return float(np.median(xs)) if xs else None
