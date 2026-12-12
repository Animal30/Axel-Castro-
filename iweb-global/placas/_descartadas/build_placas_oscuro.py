# Genera placas para TikTok (modo fotos) de iWeb Global: PNG 1080x1920 con la marca (carbón y dorado).
# Uso: python3 build_placas.py   ->  carpetas tiktok-glosario/ y tiktok-mitos/
# Para agregar una serie: sumar un dict a SERIES con sus placas. Ningún texto usa 'licencia' ni promete resultados.
import base64, html, pathlib, subprocess, tempfile

HERE = pathlib.Path(__file__).parent
LOGO = "data:image/png;base64," + base64.b64encode((HERE / "assets/logo.png").read_bytes()).decode()
e = lambda s: html.escape(s, quote=False)

SERIES = {
 "tiktok-glosario": dict(nombre="GLOSARIO DEL IMPORTADOR", placas=[
   dict(tipo="portada", titulo="GLOSARIO DEL IMPORTADOR", sub="6 palabras que tenés que entender antes de hacer tu primer pedido grande"),
   dict(tipo="termino", termino="MOQ", def_="Cantidad mínima que el proveedor acepta producir o vender. Si necesitás menos, el precio puede cambiar o directamente no te lo hacen."),
   dict(tipo="termino", termino="FOB", def_="El proveedor te entrega la mercadería arriba del barco, en el puerto de origen. Desde ahí, el flete, el seguro y el riesgo corren por tu cuenta."),
   dict(tipo="termino", termino="EXW", def_="Vos retirás la mercadería en la fábrica o en el depósito del proveedor. Casi todo el trayecto y sus costos quedan de tu lado."),
   dict(tipo="termino", termino="NCM", def_="El código que clasifica tu producto ante la Aduana. De esa clasificación salen los derechos de importación que se pagan."),
   dict(tipo="termino", termino="CONSOLIDACIÓN", def_="Juntar mercadería de varios proveedores en un solo envío, para ordenar la carga y comparar mejor el flete."),
   dict(tipo="termino", termino="DESPACHANTE", def_="El profesional habilitado que hace los trámites ante la Aduana en nombre de terceros."),
   dict(tipo="cta", titulo="GUARDALO", sub="Para cuando lo necesites. ¿Dudas con tu pedido? Escribinos por WhatsApp, link en la bio."),
 ]),
 "tiktok-mitos": dict(nombre="MITOS Y REALIDAD", placas=[
   dict(tipo="portada", titulo="5 MITOS DE IMPORTAR DESDE CHINA", sub="Y lo que pasa en la realidad"),
   dict(tipo="mito", mito="Todo lo que viene de China es de mala calidad.", real="La calidad depende del proveedor y de lo que se acuerda y se controla antes del envío."),
   dict(tipo="mito", mito="Importar es solo para empresas grandes.", real="Pymes y monotributistas también importan. Lo que cambia es planificar el pedido, la caja y el control."),
   dict(tipo="mito", mito="El precio de fábrica es lo que vas a pagar.", real="A ese precio se suman flete, seguro, impuestos, despacho y entrega."),
   dict(tipo="mito", mito="El courier sirve para cualquier pedido.", real="En pedidos comerciales de volumen cambia el régimen y conviene comparar las vías."),
   dict(tipo="mito", mito="Si el precio es bueno, el proveedor ya está elegido.", real="La muestra, los plazos y las condiciones por escrito pesan tanto como el precio."),
   dict(tipo="cta", titulo="¿TENÉS UN PEDIDO EN MENTE?", sub="Comentá COTIZAR y te escribimos. También en iwebglobal.com.ar"),
 ]),
}

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;font-family:'Inter','Inter Display',Arial,sans-serif;color:#fff;
 background:radial-gradient(900px 700px at 90% 8%,rgba(212,175,55,.22),transparent 60%),
            linear-gradient(165deg,#18181d 0%,#0b0b0e 70%);position:relative;overflow:hidden}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:90px 90px}
.logo{position:absolute;top:130px;left:90px;height:96px}
.num{position:absolute;top:158px;right:90px;font-size:34px;letter-spacing:.2em;color:#d4af37;font-weight:700}
.wrap{position:absolute;left:90px;right:90px;top:300px;height:1100px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start}
.kicker{font-size:34px;letter-spacing:.28em;color:#d4af37;font-weight:700;margin-bottom:34px}
.rule{width:140px;height:8px;background:#d4af37;margin:0 0 44px}
.big{font-weight:900;line-height:.98;letter-spacing:-.02em}
.term{font-size:176px}
.term.long{font-size:98px}
.def{font-size:60px;line-height:1.3;color:#ececf0;font-weight:500;margin-top:8px}
.sub{font-size:58px;line-height:1.3;color:#d8d8de;font-weight:500;margin-top:40px}
.tag{display:inline-block;font-size:32px;letter-spacing:.24em;font-weight:800;padding:10px 22px;border-radius:6px;margin-bottom:26px}
.tag.mito{background:#3a1d1d;color:#ff8a7a}
.tag.real{background:#d4af37;color:#111114}
.mito-t{font-size:72px;line-height:1.2;font-weight:800;color:#b9b9c2;text-decoration:line-through;text-decoration-thickness:6px;text-decoration-color:#ff8a7a}
.real-t{font-size:64px;line-height:1.3;font-weight:700;color:#fff}
.sep{height:70px}
.foot{position:absolute;left:90px;right:90px;top:1440px;font-size:38px;letter-spacing:.12em;color:#9a9aa6;font-weight:600;display:flex;justify-content:space-between}
.foot b{color:#d4af37}
.swipe{font-size:40px;color:#d4af37;font-weight:800;letter-spacing:.12em;margin-top:56px}
.btn{display:inline-block;background:#d4af37;color:#111114;font-weight:900;font-size:60px;padding:30px 54px;border-radius:12px;margin-top:50px}
"""


def slide(serie, i, n, p):
    t = p["tipo"]
    if t == "portada":
        body = (f'<div class="kicker">{e(serie["nombre"])}</div><div class="rule"></div>'
                f'<div class="big" style="font-size:132px">{e(p["titulo"])}</div><div class="sub">{e(p["sub"])}</div>'
                f'<div class="swipe">DESLIZÁ →</div>')
    elif t == "termino":
        cls = "term long" if len(p["termino"]) > 6 else "term"
        body = (f'<div class="kicker">{e(serie["nombre"])}</div><div class="rule"></div>'
                f'<div class="big {cls}" style="color:#d4af37">{e(p["termino"])}</div>'
                f'<div class="sep"></div><div class="def">{e(p["def_"])}</div>')
    elif t == "mito":
        body = (f'<span class="tag mito">MITO</span><div class="mito-t">{e(p["mito"])}</div><div class="sep"></div>'
                f'<span class="tag real">REALIDAD</span><div class="real-t">{e(p["real"])}</div>')
    else:  # cta
        body = (f'<div class="kicker">iWEB GLOBAL</div><div class="rule"></div>'
                f'<div class="big" style="font-size:124px">{e(p["titulo"])}</div><div class="sub">{e(p["sub"])}</div>'
                f'<div><span class="btn">iwebglobal.com.ar</span></div>')
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="grid"></div><img class="logo" src="{LOGO}"><div class="num">{i}/{n}</div>'
            f'<div class="wrap">{body}</div>'
            f'<div class="foot"><span>Importamos por vos</span><b>iwebglobal.com.ar</b></div></body></html>')


tmp = pathlib.Path(tempfile.mkdtemp())
jobs = []
for carpeta, serie in SERIES.items():
    out = HERE / carpeta
    out.mkdir(exist_ok=True)
    n = len(serie["placas"])
    for i, p in enumerate(serie["placas"], start=1):
        f = tmp / f"{carpeta}-{i:02d}.html"
        f.write_text(slide(serie, i, n, p), encoding="utf-8")
        jobs.append((str(f), str(out / f"{i:02d}.png")))

js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});" \
     "for(const [h,o] of " + str(jobs).replace("(", "[").replace(")", "]") + "){await pg.goto('file://'+h);await pg.waitForTimeout(150);await pg.screenshot({path:o});}await b.close();})();"
(tmp / "r.cjs").write_text(js)
subprocess.run(["node", str(tmp / "r.cjs")], check=True)
print("OK", len(jobs), "placas")
