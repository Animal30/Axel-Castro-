# Placas para TikTok/Instagram de iWeb Global en el estilo del feed (fondo claro, azul marino, portadas oscuras).
# 1080x1350. Cada serie genera: slide-01.png..., caption-tiktok.txt, caption-instagram.txt, texto-alternativo.txt
# Uso: python3 build_azul.py
# Marcado: [[texto]] resalta en azul. Sin la palabra 'licencia', sin promesas, sin cifras inventadas.
import base64, html, io, pathlib, re, subprocess, tempfile
from PIL import Image

HERE = pathlib.Path(__file__).parent
OUT = HERE / "tiktok-azul"

# --- logo: blanco (portadas oscuras) y azul (fondos claros), recoloreado desde el logo con fondo transparente
src = Image.open(HERE / "assets/logo.png").convert("RGBA")
azul = src.copy()
px = azul.load()
for y in range(azul.height):
    for x in range(azul.width):
        r, g, b, a = px[x, y]
        if a > 0 and r > 190 and g > 190 and b > 190:   # blanco -> azul de marca
            px[x, y] = (0x1d, 0x5b, 0xa4, a)
def b64(im):
    buf = io.BytesIO(); im.save(buf, "PNG"); return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
LOGO_AZUL, LOGO_BLANCO = b64(azul), b64(src)

AVISO = "La normativa de importación cambia con frecuencia; confirmamos los requisitos vigentes antes de cada operación."

SERIES = {
 "01-lcl-fcl": dict(
   tema="LCL o FCL: ¿cuál te conviene?",
   caption_tiktok="LCL o FCL: ¿cuál te conviene? 👇 LCL es carga compartida. FCL es contenedor completo. La mejor opción depende de tu carga. 💾 Guardalo para cuando armes tu pedido.\n\n" + AVISO + "\n\n#importaciones #importardechina #logistica #argentina",
   caption_ig="LCL o FCL: ¿cuál te conviene?\n\nLCL: tu carga comparte contenedor con la de otros clientes.\nFCL: el contenedor completo es para tu carga.\n\nNo hay una mejor para todos: depende de cuánto mandás y de cómo querés que viaje.\n\nContanos tu producto y la cantidad, y comparamos las opciones. Escribinos por WhatsApp (link en la bio).\n\n💾 Guardá este carrusel para cuando armes tu pedido.\n\n" + AVISO + "\n\n#importacionesargentina #importardechina #logistica",
   slides=[
    dict(t="portada", kicker="CARGA MARÍTIMA", title="LCL o FCL: [[¿cuál te conviene?]]", sub="Dos formas de mandar tu carga por barco"),
    dict(t="problema", kicker="EL PROBLEMA", title="No toda la carga [[llena un contenedor]].", sub="Y esa diferencia cambia cómo se manda y cómo viaja tu mercadería."),
    dict(t="dato", kicker="DATO 1", n="1", title="LCL: [[carga compartida]]", sub="Tu mercadería viaja en un contenedor junto con la de otros clientes. Pagás por el espacio que ocupa."),
    dict(t="dato", kicker="DATO 2", n="2", title="FCL: [[contenedor completo]]", sub="Todo el contenedor es para tu carga. Se cierra en origen y se abre en destino."),
    dict(t="dato", kicker="DATO 3", n="3", title="Cuándo suele convenir [[LCL]]", sub="Cuando tu carga no alcanza a llenar un contenedor y podés esperar a que se arme el envío."),
    dict(t="dato", kicker="DATO 4", n="4", title="Cuándo suele convenir [[FCL]]", sub="Cuando tu carga llena, o casi, un contenedor, o querés que viaje cerrada y sin mezclarse con otras."),
    dict(t="dato", kicker="DATO 5", n="5", title="Lo que cambia [[en el medio]]", sub="La carga compartida pasa por depósitos para armarse y desarmarse, y eso suma pasos y tiempo. Es orientativo: depende de cada carga."),
    dict(t="cta", kicker="IWEB GLOBAL", title="¿No sabés [[cuál te conviene]]?", sub="Mandanos tu producto y la cantidad, y comparamos las opciones. Escribinos por WhatsApp, link en la bio."),
   ]),
 "02-muestra": dict(
   tema="Cómo pedir una muestra antes de comprar en cantidad",
   caption_tiktok="Cómo pedir una muestra antes de comprar en cantidad 👇 1. Definí qué querés comprobar. 2. Pedila igual al producto final. 3. Preguntá costo y plazo. 4. Probala de verdad. 5. Guardala como referencia. 💾 Guardalo para tu próximo pedido.\n\n" + AVISO + "\n\n#importaciones #importardechina #muestras #emprendedores",
   caption_ig="Cómo pedir una muestra antes de comprar en cantidad:\n\n1. Definí qué querés comprobar.\n2. Pedila igual al producto que vas a recibir.\n3. Preguntá costo y plazo.\n4. Probala de verdad.\n5. Guardala como referencia para comparar el lote.\n\nSi querés ayuda para pedir la tuya, escribinos por WhatsApp (link en la bio).\n\n💾 Guardá este carrusel para tu próximo pedido.\n\n" + AVISO + "\n\n#importacionesargentina #importardechina #muestras",
   slides=[
    dict(t="portada", kicker="ANTES DE PAGAR UN PEDIDO GRANDE", title="Cómo pedir una [[muestra]] antes de comprar en cantidad", sub="5 pasos para no comprar a ciegas"),
    dict(t="problema", kicker="EL PROBLEMA", title="Una foto [[no es el producto]].", sub="Para saber si te sirve, hay que tenerlo en la mano."),
    dict(t="dato", kicker="PASO 1", n="1", title="Definí [[qué querés comprobar]]", sub="Medidas, materiales, funcionamiento y empaque. Anotalo antes de pedir."),
    dict(t="dato", kicker="PASO 2", n="2", title="Pedila [[igual al producto final]]", sub="Aclará con el proveedor que la muestra sea igual a lo que vas a recibir, no una parecida."),
    dict(t="dato", kicker="PASO 3", n="3", title="Preguntá [[costo y plazo]]", sub="Las muestras suelen tener un costo y un tiempo propios. Conviene saberlo antes."),
    dict(t="dato", kicker="PASO 4", n="4", title="Probala [[de verdad]]", sub="Usala, medila y compará con lo que pediste. Anotá cada diferencia."),
    dict(t="dato", kicker="PASO 5", n="5", title="Guardala [[como referencia]]", sub="Cuando llegue el pedido, esa muestra es la vara para comparar el lote."),
    dict(t="cta", kicker="IWEB GLOBAL", title="¿Querés [[pedir una]]?", sub="Contanos tu producto y te contamos cómo arrancar. Escribinos por WhatsApp, link en la bio."),
   ]),
 "03-glosario": dict(
   tema="Glosario del importador",
   caption_tiktok="Glosario del importador 👇 MOQ, FOB, EXW, NCM, consolidación y despachante: 6 palabras que vas a escuchar antes de tu primer pedido grande. 💾 Guardalo para cuando las necesites.\n\n" + AVISO + "\n\n#importaciones #importardechina #glosario #comercioexterior",
   caption_ig="Glosario del importador: 6 palabras que vas a escuchar antes de tu primer pedido grande.\n\nMOQ, FOB, EXW, NCM, consolidación y despachante.\n\nSi alguna te genera dudas con tu pedido, escribinos por WhatsApp (link en la bio).\n\n💾 Guardá este carrusel para cuando las necesites.\n\n" + AVISO + "\n\n#importacionesargentina #importardechina #comercioexterior",
   slides=[
    dict(t="portada", kicker="GLOSARIO", title="Glosario del [[importador]]", sub="6 palabras que vas a escuchar antes de tu primer pedido grande"),
    dict(t="dato", kicker="TÉRMINO 1", n="1", title="[[MOQ]]", sub="Cantidad mínima que el proveedor acepta producir o vender. Si necesitás menos, el precio puede cambiar o no te lo hacen."),
    dict(t="dato", kicker="TÉRMINO 2", n="2", title="[[FOB]]", sub="El proveedor te entrega la mercadería arriba del barco, en el puerto de origen. Desde ahí, el flete, el seguro y el riesgo corren por tu cuenta."),
    dict(t="dato", kicker="TÉRMINO 3", n="3", title="[[EXW]]", sub="Vos retirás la mercadería en la fábrica o en el depósito del proveedor. Casi todo el trayecto y sus costos quedan de tu lado."),
    dict(t="dato", kicker="TÉRMINO 4", n="4", title="[[NCM]]", sub="El código que clasifica tu producto ante la Aduana. De esa clasificación salen los derechos de importación que se pagan."),
    dict(t="dato", kicker="TÉRMINO 5", n="5", title="[[Consolidación]]", sub="Juntar mercadería de varios proveedores en un solo envío, para ordenar la carga y comparar mejor el flete."),
    dict(t="dato", kicker="TÉRMINO 6", n="6", title="[[Despachante]]", sub="El profesional habilitado que hace los trámites ante la Aduana en nombre de terceros."),
    dict(t="cta", kicker="IWEB GLOBAL", title="¿Alguna te [[genera dudas]]?", sub="Contanos tu pedido y te explicamos cómo aplica a tu caso. Escribinos por WhatsApp, link en la bio."),
   ]),
}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:'Inter','Inter Display',Arial,sans-serif;background:#f6f8fb;color:#0a1b33}
body.dark{background:#0c1627;color:#fff}
.logo{position:absolute;top:78px;left:80px;height:74px}
.wrap{position:absolute;left:80px;right:80px;top:250px;height:850px;display:flex;flex-direction:column;justify-content:center}
.kicker{font-size:27px;letter-spacing:.2em;font-weight:700;color:#1d5ba4;margin-bottom:26px}
.dark .kicker{color:#7db2f0}
.title{font-weight:800;line-height:1.06;letter-spacing:-.015em;font-size:86px}
.title.xl{font-size:100px}
.title.term{font-size:128px}
.title em{font-style:normal;color:#1d5ba4}
.dark .title em{color:#7db2f0}
.sub{font-size:40px;line-height:1.38;color:#3b4a60;margin-top:34px;font-weight:400;max-width:900px}
.dark .sub{color:rgba(255,255,255,.86)}
.num{position:absolute;top:150px;right:80px;font-size:300px;font-weight:800;line-height:1;color:#dfe7f2}
.rule{position:absolute;left:80px;right:80px;top:1218px;height:2px;background:#dbe3ee}
.dark .rule{background:rgba(255,255,255,.22)}
.foot{position:absolute;left:80px;top:1250px;font-size:27px;font-weight:600;color:#1d5ba4}
.dark .foot{color:#fff}
.btn{display:inline-block;margin-top:44px;background:#7db2f0;color:#0c1627;font-weight:800;font-size:42px;padding:24px 44px;border-radius:12px}
"""


def fmt(s):
    return re.sub(r"\[\[(.+?)\]\]", r"<em>\1</em>", html.escape(s, quote=False))


def render(s):
    dark = s["t"] in ("portada", "cta")
    logo = LOGO_BLANCO if dark else LOGO_AZUL
    cls = "title xl" if s["t"] == "portada" else ("title term" if len(re.sub(r"\[\[|\]\]", "", s["title"])) <= 12 and s["t"] == "dato" else "title")
    num = f'<div class="num">{s["n"]}</div>' if s.get("n") and s["t"] == "dato" else ""
    btn = '<div><span class="btn">iwebglobal.com.ar</span></div>' if s["t"] == "cta" else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{"dark" if dark else ""}">'
            f'<img class="logo" src="{logo}">{num}'
            f'<div class="wrap"><div class="kicker">{html.escape(s["kicker"])}</div><div class="{cls}">{fmt(s["title"])}</div>'
            f'<div class="sub">{html.escape(s["sub"])}</div>{btn}</div><div class="rule"></div><div class="foot">iWeb Global</div></body></html>')


tmp = pathlib.Path(tempfile.mkdtemp())
jobs = []
for carpeta, serie in SERIES.items():
    d = OUT / carpeta
    d.mkdir(parents=True, exist_ok=True)
    n = len(serie["slides"])
    alt = []
    for i, s in enumerate(serie["slides"], start=1):
        f = tmp / f"{carpeta}-{i:02d}.html"
        f.write_text(render(s), encoding="utf-8")
        jobs.append([str(f), str(d / f"slide-{i:02d}.png")])
        plain = lambda x: re.sub(r"\[\[|\]\]", "", x)
        alt.append(f"Slide {i} de {n}: {plain(s['title'])}. {s['sub']}")
    (d / "caption-tiktok.txt").write_text(serie["caption_tiktok"] + "\n", encoding="utf-8")
    (d / "caption-instagram.txt").write_text(serie["caption_ig"] + "\n", encoding="utf-8")
    (d / "texto-alternativo.txt").write_text("\n".join(alt) + "\n", encoding="utf-8")

import json
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
      "const pg=await b.newPage({viewport:{width:1080,height:1350}});"
      f"for(const [h,o] of {json.dumps(jobs)}){{await pg.goto('file://'+h);await pg.waitForTimeout(150);await pg.screenshot({{path:o}});}}await b.close();}})();")
(tmp / "r.cjs").write_text(js)
subprocess.run(["node", str(tmp / "r.cjs")], check=True)
print("OK", len(jobs), "slides en", OUT)
