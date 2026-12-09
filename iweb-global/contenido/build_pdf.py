# Genera "Guiones y calendario" de iWeb Global (HTML -> PDF con Chromium).
# Uso: python3 build_pdf.py   (correr analizar.py antes si se cambian ganchos o guiones)
import html, json, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from contenido import (PIEZAS, TESTIMONIO, CTA_REGLAS, PALABRAS_CLAVE, REGLAS_RETENCION, AVISO_NORMATIVA)

ANALISIS = json.loads((HERE / "analisis.json").read_text()) if (HERE / "analisis.json").exists() else {}
OUT = HERE.parent / "iWeb-Global_Guiones-y-calendario.pdf"
NOMBRES = {"N": "NAHUEL", "A": "AXEL"}
e = lambda s: html.escape(str(s), quote=False)

CSS = """
@page { size: A4; margin: 14mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body { font-family: 'Helvetica Neue', Arial, sans-serif; color: #17171a; font-size: 9.5pt; line-height: 1.34; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
.eyebrow { font-size: 8pt; letter-spacing: .22em; color: #9a7b1c; font-weight: 700; }
h1 { font-size: 24pt; margin: 6px 0 4px; letter-spacing: -.01em; }
h2 { font-size: 13pt; margin: 12px 0 5px; padding-bottom: 4px; border-bottom: 2px solid #d4af37; }
h3 { font-size: 11pt; margin: 12px 0 4px; }
p { margin: 4px 0; }
.sub { color: #55555d; }
ul { margin: 4px 0 4px 18px; padding: 0; } li { margin: 2px 0; }
table { width: 100%; border-collapse: collapse; margin: 6px 0; font-size: 9.4pt; }
th { background: #111114; color: #d4af37; text-align: left; padding: 5px 7px; font-size: 8.6pt; }
td { border: 1px solid #ddd; padding: 5px 7px; vertical-align: top; }
.badge { display: inline-block; background: #111114; color: #d4af37; padding: 2px 8px; border-radius: 3px; font-size: 8pt; font-weight: 700; letter-spacing: .06em; margin-right: 5px; }
.badge.pin { background: #d4af37; color: #111114; }
.meta { color: #55555d; font-size: 9pt; margin: 3px 0 8px; }
.hook { background: #111114; color: #fff; border-radius: 6px; padding: 12px 14px; margin: 8px 0; }
.hook .lbl { color: #d4af37; font-size: 8pt; letter-spacing: .16em; font-weight: 700; }
.hook .txt { font-size: 13.5pt; font-weight: 700; line-height: 1.25; margin-top: 3px; }
.alts { font-size: 9.2pt; color: #333; margin: 4px 0 8px; }
.alts div { margin: 2px 0; }
.sc { font-size: 8.4pt; color: #777; }
.line { margin: 3px 0; padding-left: 10px; border-left: 3px solid #d4af37; }
.who { font-size: 8pt; font-weight: 800; letter-spacing: .12em; color: #9a7b1c; display: block; }
.slide { border: 1px solid #ddd; border-radius: 5px; padding: 7px 10px; margin: 5px 0; }
.slide b { font-size: 10.6pt; } .slide span { color: #55555d; display: block; }
.box { background: #f6f1e3; border-radius: 5px; padding: 8px 11px; margin: 6px 0; }
.warn { background: #fff4f2; border: 1px solid #f0c9c2; border-radius: 5px; padding: 7px 10px; margin: 6px 0; font-size: 9.4pt; }
.kw { background: #d4af37; color: #111114; font-weight: 800; padding: 0 5px; border-radius: 3px; }
.cols { display: flex; gap: 14px; } .cols > div { flex: 1; }
"""


def pagina_guia():
    s = ['<section class="page">',
         '<div class="eyebrow">iWEB GLOBAL IMPORTACIONES</div>',
         '<h1>Guiones y calendario de contenido</h1>',
         '<p class="sub">14 de diciembre de 2026 al 10 de enero de 2027 · Instagram y TikTok · Con las caras de Nahuel y Axel</p>',
         '<h2>Cómo usar este documento</h2>',
         '<p>Cada publicación tiene una página: gancho (con dos alternativas), guion, texto en pantalla, planos, llamado a la acción, caption y avisos. Las fechas y los textos de cada publicación están también en la planilla de calendario.</p>',
         '<h2>Los tres posteos fijados</h2>',
         '<table><tr><th>Posición</th><th>Contenido</th><th>Cuándo</th></tr>',
         '<tr><td>1</td><td>Quiénes somos (Nahuel y Axel)</td><td>Lunes 14/12, primera publicación</td></tr>',
         '<tr><td>2</td><td>Cómo podemos ayudarte (carrusel)</td><td>Martes 15/12</td></tr>',
         '<tr><td>3</td><td>Caso de testimonio</td><td>Cuando exista un cliente real. Hasta entonces, ocupa ese lugar el reel "Cómo trabajamos un pedido de principio a fin" (3/1).</td></tr></table>',
         '<p class="sub">Instagram y TikTok permiten fijar hasta tres. Se fijan en ese orden.</p>',
         '<h2>Reglas para retener más allá de los 3 segundos</h2><ul>' + "".join(f"<li>{e(r)}</li>" for r in REGLAS_RETENCION) + '</ul>',
         '<div class="warn"><b>Sobre la viralización.</b> Nada garantiza que un video se viralice. Lo que sí se puede hacer es publicar con constancia, medir qué ángulo retiene mejor y repetir lo que funciona. Mirá en cada video el porcentaje que sigue después del segundo 3 y el tiempo promedio de visualización.</div>',
         '</section>']
    return "".join(s)


def pagina_variedad():
    filas = "".join(
        f"<tr><td>{p['id']}</td><td>{e(p['fecha'][5:])} {e(p['dia'])}</td><td>{e(p['formato'])}</td><td>{e(p['quien'])}</td><td>{e(p['estructura'])}</td></tr>"
        for p in PIEZAS)
    s = ['<section class="page"><h2>Qué cambia de una pieza a otra</h2>',
         '<p>Ningún guion repite la forma del anterior. Cambian la estructura, quién habla, el tipo de gancho y el llamado a la acción.</p>',
         f'<table><tr><th>#</th><th>Fecha</th><th>Formato</th><th>Quién</th><th>Estructura del guion</th></tr>{filas}</table>',
         '<h2>Llamados a la acción: cuál usar y por qué</h2>',
         '<table><tr><th>Situación</th><th>Mejor CTA</th><th>Por qué</th></tr>' +
         "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in CTA_REGLAS) + '</table>',
         '<h2>Palabras clave</h2>',
         '<p>Cada palabra clave se asocia a un tema. Si no se usa una herramienta de respuesta automática, alguien de iWeb Global responde a mano, así que conviene empezar con pocas.</p>',
         '<table><tr><th>Palabra</th><th>Qué hacemos cuando la reciben</th></tr>' +
         "".join(f"<tr><td><span class='kw'>{e(a)}</span></td><td>{e(b)}</td></tr>" for a, b in PALABRAS_CLAVE) + '</table>',
         '</section>']
    return "".join(s)


def pagina_testimonio():
    t = TESTIMONIO
    li = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    return ('<section class="page"><div class="eyebrow">PIN 3</div><h1>Caso de testimonio</h1>'
            f'<div class="warn"><b>Por qué todavía no hay uno.</b> {e(t["por_que_falta"])}</div>'
            f'<h2>Cuándo pedirlo</h2><p>{e(t["cuando"])}</p>'
            f'<h2>Permiso</h2>{li(t["permiso"])}'
            f'<h2>Preguntas para la entrevista</h2>{li(t["preguntas"])}'
            f'<h2>Reel</h2><p>{e(t["formato_reel"])}</p>'
            f'<h2>Carrusel</h2><p>{e(t["formato_carrusel"])}</p>'
            f'<h2>Reglas</h2>{li(t["reglas"])}</section>')


def pagina_pieza(p):
    an = ANALISIS.get(str(p["id"]), {})
    pin = f'<span class="badge pin">{e(p["pin"])}</span>' if p["pin"] else ""
    s = ['<section class="page">',
         f'<div><span class="badge">#{p["id"]}</span><span class="badge">{e(p["formato"])}</span>{pin}</div>',
         f'<h1 style="font-size:19pt">{e(p["titulo"])}</h1>',
         f'<div class="meta">{e(p["fecha"])} · {e(p["dia"])} {e(p["hora"])} (hora Argentina) · Quién: {e(p["quien"])} · Tipo: {e(p["tipo"])}<br>Estructura: {e(p["estructura"])} · Público: {e(p["publico"])}</div>']
    es_carr = p["formato"] == "Carrusel"
    h = p["hooks"][0]
    s.append(f'<div class="hook"><div class="lbl">{"PORTADA" if es_carr else "GANCHO (primeros 2 o 3 segundos)"}</div><div class="txt">{e(h)}</div></div>')
    alts = []
    for i, a in enumerate(p["hooks"][1:], start=1):
        sc = ""
        hs = an.get("hooks", [])
        if len(hs) > i and "largo" in hs[i]:
            sc = f' <span class="sc">(largo {int(hs[i]["largo"])}, concreción {int(hs[i]["concrecion"])})</span>'
        alts.append(f"<div>Alternativa {i}: {e(a)}{sc}</div>")
    s.append(f'<div class="alts">{"".join(alts)}</div>')
    if es_carr:
        s.append("<h3>Slides</h3>")
        for i, (t, b) in enumerate(p["slides"], start=1):
            s.append(f'<div class="slide"><b>{i}. {e(t)}</b><span>{e(b)}</span></div>')
    else:
        t = an.get("tiempo", {}).get("total_s")
        extra = f" · tiempo hablado estimado: {t:.0f} s (el video final con pausas y cortes queda entre 25 y 35 s)" if t else ""
        s.append(f"<h3>Guion{e(extra)}</h3>")
        s.append(f'<div class="line"><span class="who">{e(p["quien"].split(" ")[0].upper() if "+" not in p["quien"] else "NAHUEL")}</span>{e(h)}</div>')
        for who, line in p["core"]:
            s.append(f'<div class="line"><span class="who">{NOMBRES[who]}</span>{e(line)}</div>')
        s.append("<h3>Texto en pantalla</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in p["onscreen"]) + "</ul>")
    s.append("<h3>Planos y material</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in p["broll"]) + "</ul>")
    canal, kw, texto = p["cta"]
    s.append(f'<div class="box"><b>Llamado a la acción ({e(canal)}):</b> {e(texto)}</div>')
    s.append(f"<h3>Caption</h3><p>{e(p['caption'])}</p>")
    if p["aviso"]:
        s.append(f'<div class="warn"><b>Avisos:</b> {e(p["aviso"])}</div>')
    if p["recurso"]:
        s.append(f'<div class="box"><b>Recurso a crear:</b> {e(p["recurso"])}</div>')
    s.append("</section>")
    return "".join(s)


def pagina_notas():
    return ('<section class="page"><h2>Notas sobre las herramientas y los datos</h2><ul>'
            '<li>Los ganchos se revisaron con la herramienta de puntaje del proyecto. Esa herramienta busca marcadores en inglés, así que en español solo se tomaron en cuenta el largo (ideal de 5 a 12 palabras) y la concreción (números y nombres). El resto lo decidió el criterio editorial.</li>'
            '<li>Los tiempos son una estimación a 185 palabras por minuto. Se confirman al grabar.</li>'
            '<li>El Año Nuevo Chino de 2027 cae a principios de febrero. La fecha exacta salió de una sola fuente y hay que confirmarla.</li>'
            '<li>Los límites del courier cambian y las fuentes no coinciden, por eso ningún guion cita cifras.</li>'
            '<li>Ningún texto usa la palabra "licencia". Hasta que un despachante confirme cómo explicar el régimen con el que importan para terceros, se usa "importamos por vos" y "gestionamos tu importación".</li>'
            f'<li>Aviso general para contenidos de costos e impuestos: {e(AVISO_NORMATIVA)}</li>'
            '</ul></section>')


body = "".join([pagina_guia(), pagina_variedad(), pagina_testimonio()] + [pagina_pieza(p) for p in PIEZAS] + [pagina_notas()])
doc = f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
tmp = pathlib.Path(tempfile.mkdtemp()) / "guiones.html"
tmp.write_text(doc, encoding="utf-8")
js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{tmp}'); await p.pdf({{ path: '{OUT}', format: 'A4', printBackground: true, margin: {{top:'14mm',bottom:'16mm',left:'14mm',right:'14mm'}} }});
  await b.close();
}})();
"""
(tmp.parent / "r.cjs").write_text(js)
subprocess.run(["node", str(tmp.parent / "r.cjs")], check=True)
print("OK", OUT)
