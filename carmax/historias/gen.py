# Historias de Instagram para CarMax Automotores (1080x1920).
# Uso: python3 gen.py SRC_DIR OUT_DIR [filtro...]
# Fotos reales del stock + tipografia Barlow Condensed (la aprobada para CarMax), naranja de marca.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, '..', '..', 'golden-motors', 'fonts') + '/'
W, H = 1080, 1920
ORA1, ORA2 = np.array([255, 150, 52], np.float32), np.array([226, 98, 6], np.float32)
ORANGE = (238, 120, 14)
SRC, OUT = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('.', '.')
ONLY = sys.argv[3:]

def F(w, s): return ImageFont.truetype(f'{FD}BarlowCondensed-{w}.ttf', s)

# ---------- foto ----------
def grade(im):
    """Look comercial limpio: un poco mas de contraste y presencia, cielo apenas mas denso, sin bandas."""
    a = np.asarray(im).astype(np.float32) / 255
    # curva S suave
    a = a + 0.10 * (a - 0.5) * (1 - np.abs(2 * a - 1))
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    # saturacion leve (sin tocar grises neutros: chapa y autos plata siguen plata)
    a = lum[..., None] + (a - lum[..., None]) * 1.08
    # bajar luces altas (cielo/nubes) para que el texto se lea, efecto filtro ND
    hl = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None]
    a = a * (1 - 0.16 * hl)
    a = np.clip(a, 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8))
    return im

def vignette(img, k=0.28):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
    m = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.6 * k
    a = np.asarray(img).astype(np.float32) * (1 - m[..., None])
    return Image.fromarray(a.astype(np.uint8))

def bg(name, zoom=1.0, cx=0.5, cy=0.5):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    w, h = im.size
    # recorte 9:16 con zoom y centro
    ch = h / zoom; cw = ch * 9 / 16
    if cw > w: cw = w; ch = cw * 16 / 9
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    im = vignette(grade(im))
    return im.convert('RGBA')

# ---------- texto ----------
def spaced_w(d, t, f, tr): return sum(d.textlength(c, font=f) for c in t) + tr * (len(t) - 1)
def spaced(d, xy, t, f, fill, tr):
    x, y = xy
    for c in t: d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + tr

def mask_new(): return Image.new('L', (W, H), 0)

def composite(img, mask, color, shadow=0.75, blur=16, off=6, outline=0.5):
    """Sombra difusa + contorno fino + relleno (color o 'orange' degradado)."""
    m = np.asarray(mask)
    sh = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(blur))
    sh = (np.asarray(sh).astype(np.float32) * shadow).astype(np.uint8)
    z = Image.new('L', (W, H), 0)
    img.alpha_composite(Image.merge('RGBA', [z, z, z, Image.fromarray(sh)]), (0, off))
    if outline:
        ol = mask.filter(ImageFilter.MaxFilter(3))
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 14)] * 3 + [Image.fromarray((np.asarray(ol) * outline).astype(np.uint8))]))
    if color == 'orange':
        bb = mask.getbbox(); top, bot = bb[1], bb[3]
        g = np.clip((np.arange(H) - top) / max(1, bot - top), 0, 1)[:, None, None]
        col = ORA1 * (1 - g) + ORA2 * g
        col = np.broadcast_to(col, (H, W, 3))
        img.alpha_composite(Image.fromarray(np.dstack([col, m[..., None].astype(np.float32)]).astype(np.uint8), 'RGBA'))
    else:
        img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), c) for c in color] + [mask]))

def brand_line(img, y, text='CARMAX  AUTOMOTORES', size=40, tr=11):
    f = F('SemiBold', size); m = mask_new(); d = ImageDraw.Draw(m)
    w = spaced_w(d, text, f, tr); x = W / 2 - w / 2
    spaced(d, (x, y), text, f, 255, tr)
    ly = y + int(size * 0.62); gap, lx = 24, 70
    d.line([(x - gap - lx, ly), (x - gap, ly)], fill=255, width=3)
    d.line([(x + w + gap, ly), (x + w + gap + lx, ly)], fill=255, width=3)
    composite(img, m, (255, 255, 255), shadow=0.8, blur=10, off=3, outline=0.35)
    return y + size + 16

def headline(img, y, text, size=230, maxw=980, color='orange'):
    f = F('Black', size); d0 = ImageDraw.Draw(img); tr = 4
    while spaced_w(d0, text, f, tr) > maxw: size -= 6; f = F('Black', size)
    w = spaced_w(d0, text, f, tr); m = mask_new()
    spaced(ImageDraw.Draw(m), (W / 2 - w / 2, y), text, f, 255, tr)
    bb = m.getbbox()
    composite(img, m, color, shadow=0.85, blur=20, off=8, outline=0.55)
    return bb[3] + 18

def small_head(img, y, text, size=96):
    """Linea blanca grande sobre el titular naranja (ej: 'BUEN')."""
    f = F('Bold', size); m = mask_new(); d = ImageDraw.Draw(m); tr = 10
    w = spaced_w(d, text, f, tr); spaced(d, (W / 2 - w / 2, y), text, f, 255, tr)
    bb = m.getbbox(); composite(img, m, (255, 255, 255), shadow=0.85, blur=14, off=5, outline=0.45)
    return bb[3] + 10

def sub(img, y, text, size=64, weight='SemiBold', color=(255, 255, 255)):
    f = F(weight, size); d0 = ImageDraw.Draw(img)
    while d0.textlength(text, font=f) > 960: size -= 2; f = F(weight, size)
    m = mask_new(); d = ImageDraw.Draw(m); w = d.textlength(text, font=f)
    d.text((W / 2 - w / 2, y), text, font=f, fill=255)
    bb = m.getbbox(); composite(img, m, color, shadow=0.9, blur=12, off=4, outline=0.5)
    return bb[3] + 22

def glass(img, box, r):
    """Capsula de vidrio esmerilado: desenfoca lo que hay atras + tinte oscuro + borde fino."""
    x0, y0, x1, y1 = [int(v) for v in box]
    region = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(22))
    region = ImageEnhance.Brightness(region).enhance(0.55)
    m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), r, fill=255)
    # sombra
    sm = mask_new(); ImageDraw.Draw(sm).rounded_rectangle(box, r, fill=255)
    sm = sm.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.45))
    z = Image.new('L', (W, H), 0); img.alpha_composite(Image.merge('RGBA', [z, z, z, sm]), (0, 8))
    img.paste(region, (x0, y0), m)
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, r, outline=(255, 255, 255, 70), width=2)

def pin(d, cx, cy, s, fill):
    d.ellipse((cx - s, cy - s * 1.25, cx + s, cy + s * 0.75), fill=fill)
    d.polygon([(cx - s * 0.82, cy - s * 0.05), (cx + s * 0.82, cy - s * 0.05), (cx, cy + s * 1.35)], fill=fill)
    d.ellipse((cx - s * 0.38, cy - s * 0.63, cx + s * 0.38, cy + 0.13 * s), fill=(20, 20, 20, 255))

def clock(d, cx, cy, s, fill):
    d.ellipse((cx - s, cy - s, cx + s, cy + s), outline=fill, width=4)
    d.line((cx, cy, cx, cy - s * 0.6), fill=fill, width=4); d.line((cx, cy, cx + s * 0.45, cy), fill=fill, width=4)

def info_pill(img, y, text, icon='pin', size=40):
    f = F('SemiBold', size); d = ImageDraw.Draw(img); tw = d.textlength(text, font=f)
    ic = 44; pw = tw + ic + 74; ph = size + 34; x0 = W / 2 - pw / 2
    glass(img, (x0, y, x0 + pw, y + ph), ph / 2)
    d = ImageDraw.Draw(img)
    if icon == 'pin': pin(d, x0 + 44, y + ph / 2 - 2, 13, ORANGE + (255,))
    else: clock(d, x0 + 44, y + ph / 2, 14, ORANGE + (255,))
    d.text((x0 + 44 + ic - 6, y + ph / 2 + 1), text, font=f, fill=(255, 255, 255, 255), anchor='lm')
    return y + ph + 16

def stock_tag(img, y, model, detail):
    """Etiqueta de unidad: EN STOCK (naranja) | MODELO  detalle. Vende sin gritar precio."""
    f1, f2, f3 = F('Bold', 30), F('Bold', 44), F('Medium', 38)
    d = ImageDraw.Draw(img)
    t1 = 'EN STOCK'; w1 = spaced_w(d, t1, f1, 5)
    w2 = d.textlength(model, font=f2); w3 = d.textlength(detail, font=f3) if detail else -16
    ph = 76; pw = 22 + w1 + 22 + 26 + w2 + 16 + w3 + 30; x0 = W / 2 - pw / 2
    glass(img, (x0, y, x0 + pw, y + ph), 18)
    d = ImageDraw.Draw(img)
    bx1 = x0 + 22 + w1 + 22
    d.rounded_rectangle((x0 + 8, y + 8, bx1 - 4, y + ph - 8), 12, fill=ORANGE + (255,))
    spaced(d, (x0 + 22, y + ph / 2 - 17), t1, f1, (255, 255, 255, 255), 5)
    x = bx1 + 22
    d.text((x, y + ph / 2 + 1), model, font=f2, fill=(255, 255, 255, 255), anchor='lm'); x += w2 + 16
    d.text((x, y + ph / 2 + 2), detail, font=f3, fill=(255, 205, 160, 255), anchor='lm')
    return y + ph + 16

DAYS = ['L', 'M', 'M', 'J', 'V', 'S']
def week_dots(img, y, active):
    """Mini calendario de la semana con el dia de hoy encendido: sensacion de cuenta activa todos los dias."""
    d = ImageDraw.Draw(img); f = F('Bold', 34); s = 58; gap = 16
    tot = len(DAYS) * s + (len(DAYS) - 1) * gap; x = W / 2 - tot / 2
    for i, c in enumerate(DAYS):
        box = (x, y, x + s, y + s)
        if i == active:
            sm = mask_new(); ImageDraw.Draw(sm).ellipse(box, fill=255)
            glow = sm.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.9))
            img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), v) for v in ORANGE] + [glow]))
            d = ImageDraw.Draw(img); d.ellipse(box, fill=ORANGE + (255,))
            d.text((x + s / 2, y + s / 2 + 1), c, font=f, fill=(255, 255, 255, 255), anchor='mm')
        else:
            glass(img, box, s / 2); d = ImageDraw.Draw(img)
            d.text((x + s / 2, y + s / 2 + 1), c, font=f, fill=(255, 255, 255, 170), anchor='mm')
        x += s + gap
    return y + s + 20

def sticker_zone(img, y, h, label):
    """Guia punteada de donde va el sticker nativo de IG (encuesta/pregunta/slider). Se entrega version con y sin guia."""
    d = ImageDraw.Draw(img); x0, x1 = 150, W - 150
    for x in range(x0, x1, 28): d.line((x, y, x + 14, y), fill=(255, 255, 255, 150), width=3); d.line((x, y + h, x + 14, y + h), fill=(255, 255, 255, 150), width=3)
    for yy in range(int(y), int(y + h), 28): d.line((x0, yy, x0, yy + 14), fill=(255, 255, 255, 150), width=3); d.line((x1, yy, x1, yy + 14), fill=(255, 255, 255, 150), width=3)
    d.text((W / 2, y + h / 2), label, font=F('SemiBold', 40), fill=(255, 255, 255, 200), anchor='mm')

ADDR = 'Octavio Pinto 2585 · Córdoba'

# ---------- historias ----------
# Cada historia: foto, recorte, bloque de arriba (sobre cielo o fachada oscura, nunca sobre el cartel ni el auto)
# y bloque de abajo (sobre el piso libre, por encima de la barra de respuesta de IG).
def story(photo, crop=(1.0, .5, .5), y=260, small=None, big=None, big2=None, line=None, hs=220, ss=92, ls=62,
          dots=None, dots_at='top', bottom=(), by=1545, zone=None, zone_y=None, zone_h=230, brand=False, line_at='top'):
    def build(guide):
        img = bg(photo, *crop)
        yy = y
        if brand: yy = brand_line(img, yy)
        if small: yy = small_head(img, yy, small, size=ss)
        if big: yy = headline(img, yy - 6, big, size=hs)
        if big2: yy = headline(img, yy - 14, big2, size=hs)
        if line and line_at == 'top': yy = sub(img, yy + 2, line, size=ls)
        if dots is not None and dots_at == 'top': yy = week_dots(img, yy + 6, dots)
        b = by
        if line and line_at == 'bottom': b = sub(img, b, line, size=ls)
        if dots is not None and dots_at == 'bottom': b = week_dots(img, b, dots)
        for kind, *a in bottom:
            if kind == 'stock': b = stock_tag(img, b, *a)
            elif kind == 'addr': b = info_pill(img, b, ADDR)
            elif kind == 'clock': b = info_pill(img, b, a[0], icon='clock')
            elif kind == 'pin': b = info_pill(img, b, a[0])
        if guide and zone: sticker_zone(img, zone_y, zone_h, zone)
        return img
    return build

def two_cars(a, b, q):
    """Encuesta A/B: dos unidades en stock, una arriba y otra abajo, pregunta arriba y sticker en la union."""
    def build(guide):
        img = Image.new('RGBA', (W, H), (10, 10, 11, 255)); ha = H // 2
        for (ph, y0, label), oy in ((a, 0), (b, ha)):
            P = bg(ph); band = P.crop((0, int(H * y0), W, int(H * y0) + ha)); img.paste(band, (0, oy))
        d = ImageDraw.Draw(img); d.rectangle((0, ha - 3, W, ha + 3), fill=ORANGE + (255,))
        # etiqueta de cada unidad, sobre el piso libre debajo de cada auto
        for (ph, y0, label), yy, tag in ((a, ha - 200, 'A'), (b, H - 350, 'B')):
            f1, f2 = F('Black', 44), F('Bold', 44); dd = ImageDraw.Draw(img)
            w = dd.textlength(label, font=f2); pw = 76 + 18 + w + 30; ph_ = 76; x0 = W / 2 - pw / 2
            glass(img, (x0, yy, x0 + pw, yy + ph_), 18); dd = ImageDraw.Draw(img)
            dd.rounded_rectangle((x0 + 8, yy + 8, x0 + 76, yy + ph_ - 8), 12, fill=ORANGE + (255,))
            dd.text((x0 + 42, yy + ph_ / 2), tag, font=f1, fill=(255, 255, 255, 255), anchor='mm')
            dd.text((x0 + 94, yy + ph_ / 2 + 1), label, font=f2, fill=(255, 255, 255, 255), anchor='lm')
        # pregunta sobre la union, en barra de vidrio
        f = F('Black', 118); dm = ImageDraw.Draw(img); w = spaced_w(dm, q, f, 3)
        glass(img, (W / 2 - w / 2 - 44, ha - 86, W / 2 + w / 2 + 44, ha + 86), 30)
        headline(img, ha - 74, q, size=118)
        return img
    return build

R = 'r0202_6.jpg'; R5 = 'r0202_5.jpg'
TB = 'trailb_IMG_3534.jpg'; TB2 = 'trailb_IMG_3535.jpg'
HX = 'hilux_a090c417-0b79-41ef-8ba2-fe4938251643.jpg'
NV = '1oCj2S_ca4a631b-dc54-4f3b-b098-9316965c877b.jpg'; NV2 = '1oCj2S_01b9c05a-a577-4127-beda-9f474ebf0606.jpg'
AM = 'amarok_IMG_3579.jpg'; AM3 = 'amarok_IMG_3586.jpg'
C4 = '11530q_d2bda94c-a8cd-468c-bb4c-7cafa0bc9bd2.jpg'; C4b = '11530q_7813dbe2-58e4-470c-8562-e5dc1cb88405.jpg'
CO = 'ck16_6.jpg'; SV = 'saveir_IMG_3567.jpg'
# tanda 2 (14/12): saludos de la semana con el horario de lunes a viernes 9 a 18 hs
NV3 = '1oCj2S_7025d7c2-a139-4a83-91d8-75dad56a4440.jpg'; NV4 = '1oCj2S_f4cf29fd-253e-4e8d-b278-8ecd97b2bbae.jpg'
C4c = '11530q_100d2f30-4a47-44ed-b5b2-6bb3c5c81edd.jpg'; AM4 = 'amarok_IMG_3584.jpg'; TB3 = 'trailb_3fb01a64-8d31-43fd-be5d-6ec7f706e11d.jpg'
HOR = ('clock', 'Lunes a viernes de 9 a 18 hs')

S = {
 '01-buen-lunes':      story(R, y=570, small='BUEN', big='LUNES', line='Arrancamos la semana con todo', hs=175, ss=78, ls=56,
                             dots=0, dots_at='bottom', by=1510, bottom=[('stock', 'FORD RANGER BLACK', '2026 · 4x4')]),
 '02-buen-martes':     story(TB, y=250, small='BUEN', big='MARTES', line='Vení a conocer el auto que buscás', dots=1,
                             bottom=[('stock', 'CHEVROLET TRAILBLAZER', '2022'), ('addr',)]),
 '03-feliz-miercoles': story(HX, y=245, small='FELIZ', big='MIÉRCOLES', line='Mitad de semana, ideal para venir', dots=2,
                             by=1590, bottom=[('stock', 'TOYOTA HILUX', '')]),
 '04-buen-jueves':     story(NV, y=385, small='BUEN', big='JUEVES', line='Hoy te esperamos hasta las 18 hs', dots=3,
                             bottom=[('stock', 'VOLKSWAGEN NIVUS', '2020'), ('addr',)]),
 '05-buen-viernes':    story(AM, y=245, small='BUEN', big='VIERNES', line='Cerrá la semana con el auto que querés', dots=4,
                             by=1590, bottom=[('stock', 'VOLKSWAGEN AMAROK', '2016')]),
 '06-buen-sabado':     story(C4, y=270, small='BUEN', big='SÁBADO', line='Hoy abrimos de 9.30 a 13 hs', dots=5,
                             bottom=[('stock', 'CITROËN C4 CACTUS', '2019'), ('addr',)]),
 '07-buen-dia':        story(CO, y=300, small='¡BUEN', big='DÍA!', line='Ya estamos abiertos para vos', hs=200,
                             by=1450, bottom=[('stock', 'TOYOTA COROLLA', 'XEi 2016'), ('addr',)]),
 '08-te-esperamos':    story(AM3, y=230, small='VENÍ A VERNOS', big='TE ESPERAMOS', hs=180, ss=76,
                             by=1440, bottom=[('clock', 'Lunes a viernes de 9 a 18 hs'), ('clock', 'Sábados 9.30 a 13 hs'), ('addr',)]),
 '09-tu-usado':        story(SV, y=250, small='¿TENÉS UN', big='USADO?', line='Te lo cotizamos sin compromiso', ss=84,
                             by=1560, bottom=[('pin', 'Traelo a Octavio Pinto 2585')]),
 '10-consignacion':    story(NV2, y=205, small='VENDÉ TU AUTO', big='SIN VUELTAS', ss=68, hs=150,
                             line='Dejalo en consignación y lo vendemos por vos', line_at='bottom', by=1500, bottom=[('addr',)]),
 '11-cual-te-llevas':  two_cars((R, .36, 'FORD RANGER BLACK 2026'), (TB2, .45, 'CHEVROLET TRAILBLAZER 2022'), '¿CUÁL TE LLEVÁS?'),
 '12-que-auto-buscas': story(TB2, y=240, small='¿QUÉ AUTO', big='ESTÁS BUSCANDO?', line='Contanos y te avisamos cuando entre', ss=84, hs=170,
                             zone='acá va la PREGUNTA de IG', zone_y=1470, zone_h=230),
 '13-del-1-al-10':     story(R5, y=565, small='DEL 1 AL 10', big='¿CUÁNTO LE PONÉS?', line='Ford Ranger Black 2026 · en stock', ss=74, hs=140, ls=54,
                             zone='acá va el SLIDER de IG', zone_y=1490, zone_h=200),
 '15-buen-inicio-de-semana': story(NV3, y=280, small='BUEN INICIO DE', big='SEMANA', line='Te esperamos de 9 a 18 hs', dots=0,
                             ss=80, hs=200, by=1530, bottom=[('addr',)]),
 '16-buen-martes-2':   story(C4c, y=280, small='BUEN', big='MARTES', line='Vení a conocer tu próximo auto', dots=1,
                             by=1460, bottom=[HOR, ('addr',)]),
 '17-lindo-miercoles': story(AM4, y=250, small='LINDO', big='MIÉRCOLES', line='Para cortar la semana y visitarnos', dots=2,
                             by=1460, bottom=[HOR, ('addr',)]),
 '18-buen-jueves-2':   story(TB3, y=250, small='BUEN', big='JUEVES', line='Hoy te esperamos de 9 a 18 hs', dots=3, hs=200,
                             by=1500, bottom=[('addr',)]),
 '19-feliz-viernes':   story(NV4, y=280, small='FELIZ', big='VIERNES', line='Cerrá la semana con el auto que querés', dots=4,
                             by=1460, bottom=[HOR, ('addr',)]),
 '14-buen-finde':      story(C4b, y=225, small='¡BUEN', big='FINDE!', line='El lunes te esperamos desde las 9 hs', hs=165, ss=78, ls=56),
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k, build in S.items():
        if ONLY and not any(o in k for o in ONLY): continue
        build(False).convert('RGB').save(f'{OUT}/carmax-historia-{k}.jpg', quality=95, subsampling=0)
        if k in ('12-que-auto-buscas', '13-del-1-al-10'):
            build(True).convert('RGB').save(f'{OUT}/guia-sticker-{k}.jpg', quality=90)
        print(k)
