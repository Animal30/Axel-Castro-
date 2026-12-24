"""Shared helpers for the Audi Q3 crema vs blanca reels (Golden Motors, 2026-12-14).
Footage (not in the repo, re-download from Drive with drive.usercontent.google.com if missing):
  raw/<HHMMSS>.mp4   Drive folder 1AFwLqsNrGV4WVmQGGJry9oKI9spYdjRH (2026-12-10, DJI 4K 60 fps, talks + crema b-roll)
  rawb/<HHMMSS>.mp4  Drive folder 1f7HIONzMK9AnJ5goqyol-ANWUJ-BfZfZ (2026-12-03, 4K 30 fps, blanca b-roll), used as clip 'w<HHMMSS>'
Which car is which: crema = caja manual, patente MWF 473, calco azul arriba a la izquierda del parabrisas, cuero + Alcántara,
techo de vidrio; blanca tiza = automática S tronic, patente MJM 602, calco blanco, tela, sin techo."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
GOLD = (242, 184, 36); WHITE = (255, 255, 255)
GOLD_TOP, GOLD_BOT = (255, 211, 78), (217, 154, 16)
FONTS = os.path.join(HERE, '..', 'fonts')
GRADE = 'eq=contrast=1.07:saturation=1.08:gamma=1.04,colorbalance=rs=0.01:bs=-0.01:rh=0.02:bh=-0.02,vignette=PI/8'

def src(clip):
    return f'{HERE}/rawb/{clip[1:]}.mp4' if clip.startswith('w') else f'{HERE}/raw/{clip}.mp4'

def src_fps(clip): return 30 if clip.startswith('w') else 60

def BF(w, z): return ImageFont.truetype(os.path.join(FONTS, f'BarlowCondensed-{w}.ttf'), z)

def _spaced(d, y, text, font, fill, tr):
    ws = [d.textlength(ch, font=font) for ch in text]; tot = sum(ws) + tr * (len(text) - 1); x = W / 2 - tot / 2
    for ch, w in zip(text, ws): d.text((x, y), ch, font=font, fill=fill); x += w + tr
    return tot

def _fit_spaced(d, text, font_name, size, tr, max_w):
    f = BF(font_name, size)
    while sum(d.textlength(ch, font=f) for ch in text) + tr * (len(text) - 1) > max_w and size > 20: size -= 2; f = BF(font_name, size)
    return f

def gold_text(lay, text, y, size, max_w=900, alpha=1.0):
    """Barlow Condensed Black with the vertical gold gradient + soft shadow (same look as title_style.title_layer)."""
    d = ImageDraw.Draw(lay); fm = BF('Black', size)
    while d.textlength(text, font=fm) > max_w: size -= 4; fm = BF('Black', size)
    mw = d.textlength(text, font=fm); mx = W / 2 - mw / 2
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).text((mx, y), text, font=fm, fill=255); bb = mask.getbbox()
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.putalpha(mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.6 * alpha)))
    lay.alpha_composite(sh, (0, 10))
    ol = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ol).text((mx, y), text, font=fm, fill=(40, 26, 0, int(150 * alpha)), stroke_width=3, stroke_fill=(40, 26, 0, int(150 * alpha)))
    lay.alpha_composite(ol)
    grad = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(grad); y0, y1 = bb[1], bb[3]
    for yy in range(y0, y1 + 1):
        k = (yy - y0) / max(1, y1 - y0); gd.line((0, yy, W, yy), fill=tuple(int(GOLD_TOP[i] + (GOLD_BOT[i] - GOLD_TOP[i]) * k) for i in range(3)) + (255,))
    grad.putalpha(mask.point(lambda v: int(v * alpha))); lay.alpha_composite(grad)
    return bb

def white_line(lay, text, y, size, tr=10, font='Bold', max_w=960, alpha=1.0, lines=False):
    """Tracked white line with a soft shadow (no box, no dark band). lines=True adds the thin side lines of the title style."""
    d = ImageDraw.Draw(lay); f = _fit_spaced(d, text, font, size, tr, max_w - (300 if lines else 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    ws = [sd.textlength(ch, font=f) for ch in text]; tot = sum(ws) + tr * (len(text) - 1); x = W / 2 - tot / 2
    for ch, w in zip(text, ws): sd.text((x, y), ch, font=f, fill=(0, 0, 0, int(190 * alpha)), stroke_width=4, stroke_fill=(0, 0, 0, int(190 * alpha))); x += w + tr
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    tot = _spaced(d, y, text, f, (255, 255, 255, int(255 * alpha)), tr)
    if lines:
        ly = y + int(f.size * 0.62); gap, ln = 26, 110
        d.line((W / 2 - tot / 2 - gap - ln, ly, W / 2 - tot / 2 - gap, ly), fill=(255, 255, 255, int(215 * alpha)), width=3)
        d.line((W / 2 + tot / 2 + gap, ly, W / 2 + tot / 2 + gap + ln, ly), fill=(255, 255, 255, int(215 * alpha)), width=3)
    return y + f.size

def hook_title(top, big, sub=None, y=330, big_size=200, top_size=62, sub_size=50, alpha=1.0, lines=False):
    """Cover hook: small tracked white line, huge gold model/hook line, optional small white line under it."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    yy = y
    if top: yy = white_line(lay, top, y, top_size, tr=8 if len(top) > 14 else 16, alpha=alpha, lines=lines) + int(top_size * 0.25)
    bb = gold_text(lay, big, yy, big_size, alpha=alpha)
    bot = bb[3]
    if sub: bot = white_line(lay, sub, bot + 26, sub_size, tr=14, font='SemiBold', alpha=alpha)
    return lay, bot
