"""Shared helpers for the VW Tiguan Allspace 2018 videos (Golden Motors, Renzo, 2026-12-29). Copied from ford-focus/fkit.py.
Footage: Drive folder 1ygZOrOFUvC9QY1UBbBb6RH7_xJ_wrzcj (30 DJI clips 2160x3840 24 fps + 5 photos), ids in ids.txt.
Talking takes (Renzo): 160558 (hook "la señora te dice que está cansada de viajar incómoda"), 160704 (hook "tu señora te manda videos de
vacaciones" + Tiguan 1.4 turbo DSG6 2018 7 asientos), 160920 (2018, 1.4 turbo nafta, DSG de 6, climatizador, crucero, computadora a bordo),
161040 (121 mil km, único dueño, service, tanque lleno, 29 millones, recibimos menor, financiar, closing).
--- old Focus notes below ---
Footage: Drive folder 1uuRUR7bu7bruUeKpU7aVmgpy7N1sPgHK (25 DJI clips 2160x3840 24 fps + 9 photos), ids in ids.txt.
Download: curl -sL "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t" -o $RAW/v<HHMMSS>.mp4
Talking takes (Alejandro): 163254 (ano nuevo + equipamiento + Volvo), 163406 (Vento/Cruze + motor a cadena), 163530 (triple B + equipamiento),
163610 (tu amigo te lo caretea), 163718 (precio 19 millones y medio), 163740 (2017, segunda mano, 102.000 km + cierre).
People in the car clips (tools/people-check): every outdoor clip (161904, 161918, 162234, 162308, 162342) has the driver or
pedestrians; 162718 3-4 s people through the window; 163030 0-0.7 s a hand; 162650 a man behind the car near the Golden banner."""
import json, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('RAW', '/root/g7/raw'); AUD = os.environ.get('AUD', '/root/g7/aud48')
W, H, FPS = 1080, 1920, 24
GOLD = (242, 184, 36); WHITE = (255, 255, 255)
FONTS = os.path.join(HERE, '..', 'fonts')
def BF(w, z): return ImageFont.truetype(os.path.join(FONTS, f'BarlowCondensed-{w}.ttf'), z)
OUTRO = '/mnt/project-files/golden-motors/outro-logo/golden-motors-outro-girando-con-sonido.mp4'
INTERIOR = {'155524', '155532', '155552', '155620', '155654', '155726', '155748', '160010', '160056', '160128'}
BASE = 'eq=contrast=1.06:saturation=1.08:gamma=1.03,colorbalance=rs=0.01:bs=-0.01:rh=0.02:bh=-0.02,unsharp=5:5:0.45'
def grade(clip):
    g = BASE
    if clip in INTERIOR: g += ',eq=gamma=1.30:contrast=1.02:saturation=1.06'      # black interior, lift the shadows
    return g
FOTO = os.environ.get('FOTO', '/root/g7/foto')
def is_photo(clip): return clip.startswith('f')            # photos f<HHMMSS>.jpg (same 2160x3840 frame as the clips)
def src(clip): return f'{FOTO}/{clip}.jpg' if is_photo(clip) else f'{RAW}/v{clip}.mp4'
def still(clip, t=0.0):
    """one graded 1080x1920 frame of a clip (or the photo) as a PIL image."""
    pre = [] if is_photo(clip) else ['-ss', str(t)]
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', *pre, '-i', src(clip), '-frames:v', '1',
                                   '-vf', f'scale={W}:{H}:flags=lanczos,{grade(clip)}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return Image.frombytes('RGB', (W, H), raw)
def photo_piece(out, clip, d, z1=1.04, crf=13):
    """slow push-in on a photo (the cover photo keeps moving after the cover): zoom 1 -> z1, eased, centre fixed."""
    import cv2
    im = cv2.cvtColor(cv2.imread(src(clip)), cv2.COLOR_BGR2RGB); h0, w0 = im.shape[:2]; n = nfr(d)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-vf', f'{grade(clip)},format=yuv420p', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'fast', out], stdin=subprocess.PIPE)
    for k in range(n):
        x = k / max(1, n - 1); e = x * x * (3 - 2 * x) * 0.6 + x * 0.4          # gentle start, no stop
        z = 1 + (z1 - 1) * e; s = W / w0 * z
        M = np.array([[s, 0, W / 2 - s * w0 / 2], [0, s, H / 2 - s * h0 / 2]], np.float32)
        enc.stdin.write(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 0.6 else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).tobytes())
    enc.stdin.close(); enc.wait()
def nfr(d): return round(d * FPS)

def piece(out, clip, st, d, sp=1.0, z=1.0, rev=False, zy=0.42, crf=13):
    """one shot: d output seconds from clip at st (rev: plays st -> st-d*sp backwards)."""
    if is_photo(clip): return photo_piece(out, clip, d, crf=crf)
    n = nfr(d); s0 = st - d * sp if rev else st
    dur = d * sp + (1.0 / FPS if rev else 0.25)          # reversed: trim exactly, the first output frame must be st
    zoom = '' if z == 1.0 else f",crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{zy},scale={W}:{H}:flags=lanczos"
    slow = f',minterpolate=fps={FPS / sp}:mi_mode=mci:mc_mode=aobmc:vsbmc=1' if sp < 0.97 else ''
    vf = f"scale={W}:{H}:flags=lanczos{slow},setpts=(PTS-STARTPTS)/{sp},fps={FPS}{zoom},{grade(clip)}" + (',reverse' if rev else '') + ',format=yuv420p'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{max(0, s0):.3f}', '-t', f'{dur:.3f}', '-i', src(clip), '-an', '-vf', vf,
                    '-frames:v', str(n), '-c:v', 'libx264', '-crf', str(crf), '-preset', 'fast', out], check=True)

# ---------- captions ----------
F_CAP = BF('ExtraBold', 104)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x):
    x = min(max(x, 0), 1); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

TX = json.load(open(os.path.join(HERE, 'tx.json')))
PUNCT = '¿?¡!.,:;"'
def seg_words(clip, a, b, repl=(), drop=('bueno', 'eh', 'digamos')):
    """whisper words of clip inside [a, b] (by midpoint) as [start, end, text, phrase_break], with sequence replacements."""
    # whisper word times drift by ~0.1 s: keep a word when at least a quarter of it falls inside [a, b]
    ws = [[w[0], w[1], w[2].strip()] for w in TX['v' + clip]['words'] if min(w[1], b) - max(w[0], a) >= 0.25 * (w[1] - w[0]) and w[0] < b and w[1] > a]
    for pat, rep in repl:
        i = 0
        while i <= len(ws) - len(pat):
            if [x[2].strip(PUNCT).lower() for x in ws[i:i + len(pat)]] == [p.lower() for p in pat]:
                s, e = ws[i][0], ws[i + len(pat) - 1][1]; tail = ws[i + len(pat) - 1][2][len(ws[i + len(pat) - 1][2].rstrip(PUNCT)):]
                k = len(rep); new = [[s + (e - s) * j / k, s + (e - s) * (j + 1) / k, r] for j, r in enumerate(rep)]
                new[-1][2] += tail; ws[i:i + len(pat)] = new; i += k
            else: i += 1
    out = []
    for s, e, t in ws:
        if t.strip(PUNCT).lower() in drop:
            if out and t[-1:] in '.?!,': out[-1][3] = True
            continue
        out.append([max(s, a), min(e, b), t, t[-1:] in '.?!,:'])
    if out: out[-1][3] = True
    return out

FUNC = {'un', 'una', 'la', 'las', 'el', 'los', 'de', 'del', 'y', 'a', 'con', 'en', 'que', 'te', 'tu', 'esta', 'este', 'por',
        'para', 'no', 'me', 'se', 'lo', 'al', 'su', 'sus', 'o'}
SOFT = {'tiene', 'tenemos', 'hay', 'es', 'son', 'tenés'}
COH = set()
def _gcost(g, last, nxt=None):
    n = len(g); chars = sum(len(clean(w[2])) for w in g) + n - 1
    c = 0.0
    if n > 5 or chars > 21: c += 100
    if nxt is not None and (g[-1][2].strip(PUNCT).lower(), nxt[2].strip(PUNCT).lower()) in COH: c += 15
    end = g[-1][2].strip(PUNCT).lower()
    if not last and end in FUNC: c += 10
    if not last and end in SOFT: c += 3
    if n == 1 and len(g[0][2]) < 6 and not last: c += 4
    if n == 1: c += 2
    return c + 0.3 * (chars - 14) ** 2 / 12
def schunk(ws):
    phrases, cur = [], []
    for w in ws:
        cur.append(w[:3])
        if w[3]: phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    gs = []
    for p in phrases:
        n = len(p); best = [0.0] + [1e9] * n; bk = [0] * (n + 1)
        for j in range(1, n + 1):
            for i in range(max(0, j - 4), j):
                c = best[i] + _gcost(p[i:j], j == n, p[j] if j < n else None)
                if c < best[j]: best[j], bk[j] = c, i
        cuts, j = [], n
        while j > 0: cuts.append((bk[j], j)); j = bk[j]
        gs += [p[i:j] for i, j in reversed(cuts)]
    return gs
def clean(t):
    t = t.replace(',', '').replace(';', '').replace(':', '').replace('"', '')
    return re.sub(r'(?<!\d)\.|\.(?!\d)', '', t)

CAP_Y = 1290
def draw_caption(img, groups, t, cap_y=CAP_Y):
    g = next((g for g in groups if g[0][0] - 0.05 <= t <= g[-1][1] + 0.12), None)
    if g is None: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    words = [clean(w[2]).upper() for w in g]
    sp = 22; widths = [d.textlength(w, font=F_CAP) for w in words]
    lines, cur_ln, cur_w = [], [], 0
    for i, wd in enumerate(widths):
        add = wd + (sp if cur_ln else 0)
        if cur_ln and cur_w + add > 940: lines.append(cur_ln); cur_ln, cur_w = [i], wd
        else: cur_ln.append(i); cur_w += add
    if cur_ln: lines.append(cur_ln)
    pop = back((t - g[0][0] + 0.05) / 0.18)
    cur = max([i for i in range(len(g)) if g[i][0] - 0.03 <= t] or [-1])
    y = cap_y - (len(lines) - 1) * 45
    for ln in lines:
        lw = sum(widths[i] for i in ln) + sp * (len(ln) - 1); x = W / 2 - lw / 2
        for i in ln:
            d.text((x, y), words[i], font=F_CAP, fill=(GOLD if i == cur else WHITE) + (255,), stroke_width=7, stroke_fill=(0, 0, 0, 255))
            x += widths[i] + sp
        y += 100
    sh = lay.filter(ImageFilter.GaussianBlur(10)); sa = np.array(sh)[..., 3] * 0.55
    s = 0.85 + 0.15 * pop
    if s != 1:
        lay = lay.resize((int(W * s), int(H * s)), Image.BICUBIC)
        nl = Image.new('RGBA', (W, H)); nl.paste(lay, (int(W / 2 - W * s / 2), int(cap_y + 40 - (cap_y + 40) * s))); lay = nl
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(Image.fromarray(sa.astype(np.uint8)))
    img.alpha_composite(shadow); img.alpha_composite(lay)

# ---------- cards ----------
F_CARD = BF('Bold', 76); F_CARD_S = BF('Medium', 44)
def icon_pin(d, x, y):
    d.ellipse((x - 15, y - 24, x + 15, y + 6), fill=(12, 12, 12)); d.polygon([(x - 13, y - 2), (x + 13, y - 2), (x, y + 24)], fill=(12, 12, 12))
    d.ellipse((x - 6, y - 15, x + 6, y - 3), fill=GOLD)
def glass_card(img, cx, cy, title, sub, icon, t, t0, t1, accent_title=True):
    if t < t0 or t > t1 + 0.3: return
    p_in = ease((t - t0) / 0.35); p_out = ease((t - t1) / 0.3)
    alpha = p_in * (1 - p_out); dy = (1 - p_in) * 40 - p_out * 20
    d0 = ImageDraw.Draw(img)
    tw = max(d0.textlength(title, font=F_CARD), d0.textlength(sub, font=F_CARD_S) if sub else 0)
    bw, bh = int(tw + 210), 186 if sub else 130
    card = Image.new('RGBA', (bw + 60, bh + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((30, 30, 30 + bw, 30 + bh), 36, fill=(12, 12, 12, 215), outline=GOLD + (230,), width=3)
    ix, iy = 30 + 30 + 40, 30 + bh // 2
    d.ellipse((ix - 40, iy - 40, ix + 40, iy + 40), fill=GOLD + (255,)); icon(d, ix, iy)
    tx = ix + 66
    d.text((tx, 30 + 32), title, font=F_CARD, fill=(GOLD if accent_title else WHITE) + (255,))
    if sub: d.text((tx, 30 + 114), sub, font=F_CARD_S, fill=(215, 205, 185, 255))
    sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + bw, 40 + bh), 36, fill=(0, 0, 0, 160))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(card); card = sh
    a = np.array(card); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); card = Image.fromarray(a)
    s = 0.9 + 0.1 * back((t - t0) / 0.35)
    card = card.resize((max(1, int(card.width * s)), max(1, int(card.height * s))), Image.BICUBIC)
    img.alpha_composite(card, (int(cx - card.width / 2), int(cy - card.height / 2 + dy)))

# ---------- loudness ----------
def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1]); return i, tp

