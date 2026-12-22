# Historias interactivas de CarMax: consignación (día 1) y parte de pago (día 2), 1080x1920.
# Uso: python3 gen2.py FONDOS_DIR OUT_DIR [guia]
#   FONDOS_DIR tiene los fondos 1080x1920 sin texto (c1..c4, p1..p3, x .jpg); de dónde sale cada uno en FONDOS.
#   Con "guia" arma también guia-de-stickers.jpg: dónde va cada sticker y su texto exacto.
# Usa los helpers de gen.py (Barlow Condensed, naranja CarMax, cápsulas de vidrio).
# Los stickers de Instagram (encuesta, quiz, slider, caja de preguntas) se ponen al subir la historia:
# cada imagen deja libre la zona marcada en STICKERS.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen as G

W, H = G.W, G.H
ORANGE = G.ORANGE
F = G.F
BGD, OUT = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('.', '.')
GUIA = 'guia' in sys.argv[3:]

# De dónde sale cada fondo (para rehacerlos). Videos: Drive de CarMax, clips ordenados por nombre.
FONDOS = {
    'c1': 'video VW Up de Marcos (Drive 1YbqekQLvyD6XYoUsTLg5J5iUFIclcMKi), clip u14 @5.2 s, 4K entero',
    'c2': 'foto Nivus 1oCj2S_03638c80 (Drive 1O8DAH-BkCtxsefJdlrsP264S9vXOWhXo) centrada: fondo extendido con '
          'outpaint de Higgsfield (job 9bbaccd2, 3:4) y la foto real pegada encima (escala 1.31, ventana desde x 108)',
    'c3': 'video Hilux 2008 en consignación, clip e02 @3.1 s, 4K entero',
    'c4': 'video VW Up, clip u16 @29.0 s, 4K con zoom 1.14 desde x 263, y 0 (Marcos centrado)',
    'p1': 'video VW Up, clip u16 @30.2 s, 4K con zoom 1.11 desde x 207, y 0 (Marcos centrado)',
    'p2': 'foto amarok_IMG_3580 subida 230 px; abajo, el piso espejado (queda debajo de la barra de mensaje)',
    'p3': 'video VW Up, clip u14 @6.1 s, 4K entero',
    'x':  'foto trailb_8013119a (Trailblazer en consignación)',
}

def bg(key):
    im = Image.open(os.path.join(BGD, key + '.jpg')).convert('RGB')
    im = im.filter(ImageFilter.UnsharpMask(1.6, 50, 2))
    return G.vignette(G.grade(im), 0.22).convert('RGBA')

# ---------- texto (cada bloque se ubica por el borde de arriba de la tinta) ----------
def chip(img, y, text, size=36, tr=7):
    """Etiqueta naranja de la campaña (CONSIGNACIÓN / PARTE DE PAGO); devuelve el borde de abajo."""
    f = F('Bold', size); d = ImageDraw.Draw(img)
    tw = G.spaced_w(d, text, f, tr); pw, ph = tw + 56, size + 28; x0 = W / 2 - pw / 2
    sm = G.mask_new(); ImageDraw.Draw(sm).rounded_rectangle((x0, y, x0 + pw, y + ph), ph / 2, fill=255)
    sm = sm.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.5))
    z = Image.new('L', (W, H), 0); img.alpha_composite(Image.merge('RGBA', [z, z, z, sm]), (0, 6))
    d = ImageDraw.Draw(img); d.rounded_rectangle((x0, y, x0 + pw, y + ph), ph / 2, fill=ORANGE + (255,))
    bb = f.getbbox(text)
    G.spaced(d, (x0 + 28, y + ph / 2 - (bb[1] + bb[3]) / 2), text, f, (255, 255, 255, 255), tr)
    return y + ph

def big(img, top, text, size, maxw=960):
    """titular naranja degradado; devuelve el borde de abajo de la tinta"""
    d = ImageDraw.Draw(img); f = F('Black', size)
    while G.spaced_w(d, text, f, 4) > maxw: size -= 6; f = F('Black', size)
    return G.headline(img, top - f.getbbox(text)[1], text, size=size, maxw=maxw) - 18

def chica(img, top, text, size):
    """línea blanca espaciada, arriba del titular"""
    return G.small_head(img, top - F('Bold', size).getbbox(text)[1], text, size=size) - 10

def lineas(img, top, text, size=56, weight='SemiBold', color=(255, 255, 255)):
    f = F(weight, size); d = ImageDraw.Draw(img)
    while d.textlength(text, font=f) > 960: size -= 2; f = F(weight, size)
    return G.sub(img, top - f.getbbox(text)[1], text, size=size, weight=weight, color=color) - 22

# ---------- piezas ----------
def _aa(size, draw_fn, k=4):
    """dibuja un icono a 4x y lo achica (bordes suaves); devuelve RGBA"""
    im = Image.new('RGBA', (size * k, size * k), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), size * k)
    return im.resize((size, size), Image.LANCZOS)

def ic_local(d, s):
    c = ORANGE + (255,); w = int(s * 0.07)
    d.polygon([(s * .08, s * .42), (s * .5, s * .12), (s * .92, s * .42)], outline=c, width=w)
    d.line([(s * .18, s * .40), (s * .18, s * .88), (s * .82, s * .88), (s * .82, s * .40)], fill=c, width=w, joint='curve')
    d.rectangle((s * .36, s * .56, s * .64, s * .88), outline=c, width=w)
    for k in range(3): d.line([(s * .40, s * (.63 + k * .075)), (s * .60, s * (.63 + k * .075))], fill=c, width=int(w * .6))

def ic_camara(d, s):
    c = ORANGE + (255,); w = int(s * 0.07)
    d.rounded_rectangle((s * .08, s * .28, s * .92, s * .84), s * .1, outline=c, width=w)
    d.rounded_rectangle((s * .34, s * .16, s * .62, s * .30), s * .04, fill=c)
    d.ellipse((s * .32, s * .38, s * .68, s * .74), outline=c, width=w)
    d.ellipse((s * .76, s * .36, s * .84, s * .44), fill=c)

def pill2(img, box, icon, text, size=46):
    """cápsula de vidrio con icono naranja y una línea blanca"""
    x0, y0, x1, y1 = box; G.glass(img, box, (y1 - y0) / 2)
    s = 70; img.alpha_composite(_aa(s, icon), (int(x0 + 30), int((y0 + y1) / 2 - s / 2)))
    d = ImageDraw.Draw(img); tx = x0 + 30 + s + 18; f = F('Bold', size)
    while d.textlength(text, font=f) > x1 - tx - 26: size -= 2; f = F('Bold', size)
    d.text((tx, (y0 + y1) / 2 + 2), text, font=f, fill=(255, 255, 255, 255), anchor='lm')

def pasos(img, y, filas, x0=110, x1=970, fila=84, pie=None):
    """panel de vidrio con pasos numerados (círculo naranja + texto) y un pie naranja opcional"""
    hp = 78 if pie else 0
    h = len(filas) * fila + 20 + hp; G.glass(img, (x0, y, x1, y + h), 32); d = ImageDraw.Draw(img)
    for i, t in enumerate(filas):
        cy = y + 10 + i * fila + fila / 2; r = 31; cx = x0 + 30 + r
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ORANGE + (255,))
        d.text((cx, cy + 2), str(i + 1), font=F('Black', 46), fill=(255, 255, 255, 255), anchor='mm')
        d.text((cx + r + 24, cy + 2), t, font=F('Bold', 52), fill=(255, 255, 255, 255), anchor='lm')
        if i: d.line((cx + r + 24, cy - fila / 2, x1 - 30, cy - fila / 2), fill=(255, 255, 255, 55), width=2)
    if pie:
        # pie naranja degradado con las esquinas de abajo redondeadas, dentro del panel
        py0, py1 = y + h - hp, y + h
        m = G.mask_new(); md = ImageDraw.Draw(m)
        md.rounded_rectangle((x0, py0 - 40, x1, py1), 32, fill=255); md.rectangle((x0, py0 - 40, x1, py0 - 1), fill=0)
        g = np.clip((np.arange(H) - py0) / hp, 0, 1)[:, None, None]
        col = np.broadcast_to(G.ORA1 * (1 - g) + G.ORA2 * g, (H, W, 3))
        img.alpha_composite(Image.fromarray(np.dstack([col, np.asarray(m, np.float32)[..., None]]).astype(np.uint8), 'RGBA'))
        f = F('Black', 50); d = ImageDraw.Draw(img); tw = G.spaced_w(d, pie, f, 4); bb = f.getbbox(pie)
        G.spaced(d, (W / 2 - tw / 2, py0 + hp / 2 - (bb[1] + bb[3]) / 2), pie, f, (255, 255, 255, 255), 4)
    return y + h

def flechas(img, y, n=3, s=34, gap=30):
    """chevrones hacia abajo: señalan la barra 'Enviar mensaje' de la historia"""
    m = G.mask_new(); d = ImageDraw.Draw(m)
    for i in range(n):
        yy = y + i * gap
        d.line([(W / 2 - s, yy), (W / 2, yy + s * 0.75), (W / 2 + s, yy)], fill=int(255 * (0.45 + 0.55 * (i + 1) / n)), width=9, joint='curve')
    G.composite(img, m, (255, 255, 255), shadow=0.8, blur=10, off=3, outline=0.3)

def zona(img, box, label):
    """guía punteada del sticker (solo en la hoja guía)"""
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img); c = (255, 255, 255, 235)
    for x in range(int(x0), int(x1), 30):
        d.line((x, y0, min(x + 16, x1), y0), fill=c, width=5); d.line((x, y1, min(x + 16, x1), y1), fill=c, width=5)
    for y in range(int(y0), int(y1), 30):
        d.line((x0, y, x0, min(y + 16, y1)), fill=c, width=5); d.line((x1, y, x1, min(y + 16, y1)), fill=c, width=5)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), label, font=F('Bold', 54), fill=c, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 200))

ADDR = G.ADDR
HORARIO = 'Lunes a viernes de 9 a 18 hs'

# ---------- historias ----------
# El texto va entre el cartel y la cabeza de Marcos o el techo del auto; los stickers, sobre el torso de Marcos
# o arriba del auto. Medidas de cada fondo en los comentarios (y en px de 1920).
def c1():   # Día 1 · 1: gancho + ENCUESTA (Marcos bajo el cartel; cartel hasta y 525, cabeza desde 935)
    img = bg('c1'); y = chip(img, 556, 'CONSIGNACIÓN')
    y = chica(img, y + 10, '¿QUERÉS VENDER', 74)
    big(img, y + 18, 'TU AUTO?', 160)
    return img

def c2():   # Día 1 · 2: QUIZ (Nivus en consignación; letras del cartel desde x 880, auto desde y 979)
    img = bg('c2'); y = lineas(img, 285, 'PARA DEJARLO EN CONSIGNACIÓN', size=44, weight='Bold')
    y = big(img, y + 20, '¿HAY QUE', 140, maxw=540); big(img, y + 12, 'TRAERLO?', 140, maxw=540)
    return img

def c3():   # Día 1 · 3: la respuesta del quiz (Hilux en consignación; cartel hasta y 356, techo en 620)
    img = bg('c3'); y = lineas(img, 404, 'LA CONSIGNACIÓN PUEDE SER', size=46, weight='Bold')
    big(img, y + 18, 'FÍSICA O VIRTUAL', 112)
    pill2(img, (60, 1418, 530, 1526), ic_local, 'Nos traés tu auto')
    pill2(img, (550, 1418, 1020, 1526), ic_camara, 'Nos mandás fotos')
    lineas(img, 1546, 'Y en las dos nos encargamos de todo', size=46)
    return img

def c4():   # Día 1 · 4: CAJA DE PREGUNTAS (Marcos en el salón; cabeza desde 763)
    img = bg('c4'); y = chica(img, 318, 'CONTANOS QUÉ AUTO', 80)
    y = big(img, y + 16, 'QUERÉS VENDER', 166, maxw=900)
    lineas(img, y + 18, 'y te asesoramos', size=58)
    return img

def p1():   # Día 2 · 1: gancho + SLIDER (Marcos con el pulgar arriba; cabeza desde 747)
    img = bg('p1'); y = chip(img, 290, 'PARTE DE PAGO')
    y = chica(img, y + 10, '¿PENSÁS CAMBIAR', 74)
    y = big(img, y + 18, 'EL AUTO?', 160)
    lineas(img, y + 18, 'Recibimos tu usado y financiamos', size=48)
    return img

def p2():   # Día 2 · 2: pasos (Amarok bajo el cartel; cartel hasta y 410, techo desde 641)
    img = bg('p2'); y = lineas(img, 428, 'TU USADO COMO PARTE DE PAGO', size=42, weight='Bold')
    big(img, y + 16, 'ASÍ DE FÁCIL', 126)
    pasos(img, 1246, ['Lo traés a CarMax', 'Te lo cotizamos', 'Elegís tu próximo auto'], fila=80, pie='¡Y FINANCIAMOS!')
    return img

def p3():   # Día 2 · 3: CAJA DE PREGUNTAS (Marcos bajo el cartel; cartel hasta y 622 a la izquierda, cabeza desde 975)
    img = bg('p3'); y = chica(img, 640, 'CONTANOS QUÉ AUTO', 68)
    big(img, y + 16, 'TENÉS HOY', 168)
    return img

def x():    # cierre de los dos días (Trailblazer en consignación; letras del cartel desde y 630, auto desde 1053)
    img = bg('x'); y = lineas(img, 268, '¿TE QUEDÓ ALGUNA DUDA?', size=52, weight='Bold')
    y = big(img, y + 18, 'ESCRIBINOS', 156)
    y = G.info_pill(img, y + 22, HORARIO, icon='clock', size=36); G.info_pill(img, y - 6, ADDR, size=36)
    flechas(img, 1556)
    return img

S = {
    'consignacion-1-queres-vender': c1, 'consignacion-2-quiz': c2, 'consignacion-3-fisica-o-virtual': c3,
    'consignacion-4-contanos': c4, 'parte-de-pago-1-pensas-cambiar': p1, 'parte-de-pago-2-asi-de-facil': p2,
    'parte-de-pago-3-que-auto-tenes': p3, 'cierre-escribinos': x,
}
FONDO_DE = dict(zip(S, ['c1', 'c2', 'c3', 'c4', 'p1', 'p2', 'p3', 'x']))

# zona libre de cada sticker (x0, y0, x1, y1), tipo, textos exactos y qué hacer con las respuestas
STICKERS = {
    'consignacion-1-queres-vender': ((170, 1330, 910, 1560), 'ENCUESTA', [
        'Sin pregunta (ya está en la imagen)', 'Opción 1: ¡Sí, ya!', 'Opción 2: Más adelante'],
        'A los que votan "¡Sí, ya!" escribiles por DM: "¡Hola! Vi que querés vender tu auto. '
        '¿Qué auto es? Contanos marca, modelo, año y km y te asesoramos."'),
    'consignacion-2-quiz': ((200, 625, 880, 960), 'QUIZ', [
        'Pregunta: ¿Vos qué decís?', 'A: Sí, sí o sí', 'B: No, alcanza con mandar fotos', 'Marcá la B como correcta'],
        'La historia que sigue es la respuesta.'),
    'consignacion-3-fisica-o-virtual': (None, '', ['Sin sticker'], 'Es la respuesta del quiz.'),
    'consignacion-4-contanos': ((190, 1200, 890, 1540), 'CAJA DE PREGUNTAS', ['Texto: Marca, modelo, año y km 👇'],
        'Contestá cada respuesta por DM: "¡Gracias por escribirnos! ¿Preferís traer el auto o mandarnos las fotos? '
        'En las dos nos encargamos de todo."'),
    'parte-de-pago-1-pensas-cambiar': ((190, 1300, 890, 1520), 'SLIDER', ['Emoji: 😍', 'Texto: ¿Cuántas ganas tenés?'],
        'A los que lo suben mucho: "¡Hola! Vi que tenés ganas de cambiar el auto 😍 ¿Qué tenés hoy? '
        'Recibimos tu usado y financiamos."'),
    'parte-de-pago-2-asi-de-facil': (None, '', ['Sin sticker'], ''),
    'parte-de-pago-3-que-auto-tenes': ((190, 1220, 890, 1560), 'CAJA DE PREGUNTAS', ['Texto: Marca, modelo, año y km 👇'],
        'Contestá por DM: "¡Gracias! Traelo a Octavio Pinto 2585 y te lo cotizamos. '
        'Atendemos de lunes a viernes de 9 a 18 hs. ¿Qué día te queda cómodo?"'),
    'cierre-escribinos': (None, '', ['Sin sticker'], 'Va al final de los dos días. Las flechas llevan a "Enviar mensaje".'),
}
DIAS = [('DÍA 1 · CONSIGNACIÓN', ['consignacion-1-queres-vender', 'consignacion-2-quiz',
                                  'consignacion-3-fisica-o-virtual', 'consignacion-4-contanos']),
        ('DÍA 2 · PARTE DE PAGO', ['parte-de-pago-1-pensas-cambiar', 'parte-de-pago-2-asi-de-facil',
                                   'parte-de-pago-3-que-auto-tenes']),
        ('CIERRE DE LOS DOS DÍAS', ['cierre-escribinos'])]

# ---------- hoja guía ----------
EMOJI_FONT = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def _es_emoji(c): return ord(c) >= 0x2190 and c not in '·–—“”‘’…'

def texto_rico(img, xy, text, f, size, fill):
    """texto con emojis a color (Noto) intercalados"""
    x, y = xy; d = ImageDraw.Draw(img); run = ''
    def flush(run, x):
        if run: d.text((x, y), run, font=f, fill=fill); x += d.textlength(run, font=f)
        return x
    for c in text:
        if c == '\ufe0f': continue
        if _es_emoji(c):
            x = flush(run, x); run = ''
            e = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
            ImageDraw.Draw(e).text((8, 8), c, font=ImageFont.truetype(EMOJI_FONT, 109), embedded_color=True)
            e = e.crop(e.getbbox()); s = int(size * 0.95); e = e.resize((s, int(s * e.height / e.width)), Image.LANCZOS)
            img.alpha_composite(e, (int(x + 4), int(y + size * 0.12))); x += s + 10
        else:
            run += c
    flush(run, x)

def envolver(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]

def hoja(imgs, path):
    TW, TH = 342, 608; SW = 1200; x_t = 430; maxw = SW - x_t - 40
    filas = sum(len(k) for _, k in DIAS)
    alto = 250 + len(DIAS) * 110 + filas * (TH + 50) + 20
    sh = Image.new('RGBA', (SW, alto), (17, 17, 19, 255)); d = ImageDraw.Draw(sh)
    G.spaced(d, (40, 50), 'GUÍA DE STICKERS', F('Black', 96), ORANGE + (255,), 4)
    d.text((40, 160), 'Historias CarMax: consignación y parte de pago. La línea punteada marca dónde va el sticker.',
           font=F('Medium', 34), fill=(220, 220, 220, 255))
    y = 250
    for titulo, keys in DIAS:
        d.rounded_rectangle((40, y, SW - 40, y + 70), 16, fill=(38, 38, 42, 255))
        G.spaced(d, (64, y + 12), titulo, F('Bold', 44), (255, 255, 255, 255), 5); y += 110
        for i, k in enumerate(keys):
            box, tipo, lineas_, despues = STICKERS[k]; g = imgs[k].copy()
            if box: zona(g, box, tipo)
            t = g.convert('RGB').resize((TW, TH), Image.LANCZOS)
            m = Image.new('L', (TW, TH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, TW - 1, TH - 1), 22, fill=255)
            sh.paste(t, (40, y), m); d = ImageDraw.Draw(sh)
            ty = y + 6
            num = f'HISTORIA {i + 1}' if titulo.startswith('DÍA') else 'ÚLTIMA HISTORIA'
            G.spaced(d, (x_t, ty), num, F('Bold', 34), (170, 170, 170, 255), 4); ty += 52
            G.spaced(d, (x_t, ty), tipo or 'SIN STICKER', F('Black', 66), ORANGE + (255,) if tipo else (255, 255, 255, 255), 2); ty += 92
            for l in lineas_ if tipo else []:
                texto_rico(sh, (x_t, ty), l, F('SemiBold', 42), 42, (255, 255, 255, 255)); ty += 58
            if despues:
                ty += 18; f = F('Medium', 36)
                if tipo: G.spaced(d, (x_t, ty), 'DESPUÉS', F('Bold', 30), ORANGE + (255,), 4); ty += 44
                for l in envolver(d, despues, f, maxw):
                    texto_rico(sh, (x_t, ty), l, f, 36, (215, 215, 215, 255)); ty += 48
            y += TH + 50
    sh.convert('RGB').save(path, quality=90)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    imgs = {}
    for k, fn in S.items():
        imgs[k] = img = fn(); img.convert('RGB').save(f'{OUT}/carmax-{k}.jpg', quality=95, subsampling=0)
        print(k)
    if GUIA: hoja(imgs, f'{OUT}/guia-de-stickers.jpg')
