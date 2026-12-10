# Guiones de iWeb Global, formato corto (como con los demás clientes): calendario, guiones de los videos y otras piezas.
# Uso: python3 build_scripts_pdf.py
import html, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from contenido import PIEZAS

OUT = HERE.parent / "iWeb-Global_Scripts.pdf"
NOMBRES = {"N": "NAHUEL", "A": "AXEL"}
e = lambda s: html.escape(str(s), quote=False)

CSS = """
@page { size: A4; margin: 13mm 14mm 14mm 14mm; }
* { box-sizing: border-box; }
body { font-family: 'Helvetica Neue', Arial, sans-serif; color: #17171a; font-size: 9.6pt; line-height: 1.36; }
.eyebrow { font-size: 8pt; letter-spacing: .22em; color: #9a7b1c; font-weight: 700; }
h1 { font-size: 22pt; margin: 4px 0 2px; }
h2 { font-size: 13pt; margin: 14px 0 6px; padding-bottom: 3px; border-bottom: 2px solid #d4af37; }
.sub { color: #55555d; margin: 2px 0 8px; }
table { width: 100%; border-collapse: collapse; font-size: 9pt; margin: 4px 0; }
th { background: #111114; color: #d4af37; text-align: left; padding: 4px 6px; font-size: 8.4pt; }
td { border: 1px solid #ddd; padding: 4px 6px; vertical-align: top; }
tr.talk td { background: #f6f1e3; }
.guion { border: 1px solid #ddd; border-radius: 6px; padding: 9px 12px; margin: 0 0 10px 0; page-break-inside: avoid; }
.top { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4px; }
.tit { font-size: 12pt; font-weight: 800; }
.tag { font-size: 8pt; color: #fff; background: #111114; padding: 2px 7px; border-radius: 3px; letter-spacing: .05em; white-space: nowrap; }
.meta { font-size: 8.6pt; color: #55555d; margin-bottom: 5px; }
.hook { background: #111114; color: #fff; border-radius: 5px; padding: 8px 11px; margin: 4px 0 5px; }
.hook b { color: #d4af37; font-size: 7.6pt; letter-spacing: .14em; display: block; }
.hook span { font-size: 12.5pt; font-weight: 700; line-height: 1.25; }
.alt { font-size: 8.8pt; color: #444; margin: 1px 0; }
.line { margin: 3px 0; padding-left: 9px; border-left: 3px solid #d4af37; }
.who { font-size: 7.6pt; font-weight: 800; letter-spacing: .12em; color: #9a7b1c; margin-right: 6px; }
.cta { background: #f6f1e3; border-radius: 4px; padding: 5px 9px; margin-top: 6px; }
.kw { background: #d4af37; color: #111114; font-weight: 800; padding: 0 4px; border-radius: 3px; }
.ojo { font-size: 8.6pt; color: #8a2a1c; margin-top: 4px; }
"""


def etiqueta_quien(p):
    q = p["quien"]
    if "+" in q:
        return "NAHUEL + AXEL"
    return q.replace(" (voz)", "").upper()


def hablado(p):
    return p["formato"] != "Carrusel"


def cta_html(p):
    canal, kw, texto = p["cta"]
    t = e(texto)
    if kw in texto:
        t = t.replace(e(kw), f'<span class="kw">{e(kw)}</span>', 1)
    return f'<div class="cta"><b>CTA ({e(canal)}):</b> {t}</div>'


def guion(p):
    voz = "VOZ EN OFF" if "voz" in p["quien"] else "A CÁMARA"
    quien_hook = "NAHUEL" if "+" in p["quien"] else p["quien"].split(" ")[0].upper()
    s = [f'<div class="guion"><div class="top"><span class="tit">#{p["id"]} · {e(p["titulo"])}</span><span class="tag">{etiqueta_quien(p)} · {voz}</span></div>',
         f'<div class="meta">{e(p["fecha"])} {e(p["dia"])} {e(p["hora"])} · {e(p["estructura"])}'
         + (f' · <b>{e(p["pin"])}</b>' if p["pin"] else "") + '</div>',
         f'<div class="hook"><b>GANCHO</b><span>{e(p["hooks"][0])}</span></div>']
    for i, a in enumerate(p["hooks"][1:], start=1):
        s.append(f'<div class="alt">Alternativa {i}: {e(a)}</div>')
    s.append(f'<div class="line"><span class="who">{quien_hook}</span>{e(p["hooks"][0])}</div>')
    for who, line in p["core"]:
        s.append(f'<div class="line"><span class="who">{NOMBRES[who]}</span>{e(line)}</div>')
    s.append(cta_html(p))
    if p["aviso"]:
        s.append(f'<div class="ojo">Antes de publicar: {e(p["aviso"])}</div>')
    s.append("</div>")
    return "".join(s)


def calendario():
    filas = []
    for p in PIEZAS:
        cls = ' class="talk"' if hablado(p) else ""
        tipo = "Video" if hablado(p) else "Carrusel"
        pin = f" ({e(p['pin'])})" if p["pin"] else ""
        filas.append(f'<tr{cls}><td>{p["id"]}</td><td>{e(p["fecha"][5:])} {e(p["dia"])} {e(p["hora"])}</td><td>{tipo}</td>'
                     f'<td>{e(etiqueta_quien(p)) if hablado(p) else "-"}</td><td>{e(p["titulo"])}{pin}</td></tr>')
    return ('<h2>Calendario: 14 de diciembre al 10 de enero</h2>'
            '<p class="sub">Instagram y TikTok. En beige, los videos de este documento. Los carruseles van abajo.</p>'
            '<table><tr><th>#</th><th>Fecha</th><th>Pieza</th><th>Quién</th><th>Tema</th></tr>' + "".join(filas) + '</table>')


def otras_piezas():
    carr = [p for p in PIEZAS if not hablado(p)]
    filas = "".join(
        f'<tr><td>{p["id"]}</td><td>{e(p["fecha"][5:])} {e(p["dia"])}</td><td><b>{e(p["hooks"][0])}</b><br>{e(p["titulo"])}</td>'
        f'<td>{e(p["cta"][1])}</td></tr>' for p in carr)
    return ('<div style="page-break-inside:avoid"><h2>Las otras piezas: 6 carruseles</h2>'
            '<table><tr><th>#</th><th>Fecha</th><th>Portada y tema</th><th>CTA</th></tr>' + filas + '</table>'
            '<p class="sub">Los textos de cada slide están en la planilla del calendario.</p></div>')


videos = [p for p in PIEZAS if hablado(p)]
body = [
    '<div class="eyebrow">iWEB GLOBAL IMPORTACIONES</div><h1>Scripts de video</h1>',
    '<p class="sub">Nahuel y Axel · Instagram y TikTok · 10 videos y 6 carruseles</p>',
    calendario(),
    '<h2 style="page-break-before:always">Scripts de los videos</h2>',
] + [guion(p) for p in videos] + [otras_piezas()]
doc = f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(body)}</body></html>"

tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "s.html").write_text(doc, encoding="utf-8")
(tmp / "r.cjs").write_text(f"""
const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{tmp}/s.html'); await p.pdf({{ path: '{OUT}', format: 'A4', printBackground: true,
  margin: {{top:'13mm',bottom:'14mm',left:'14mm',right:'14mm'}} }}); await b.close(); }})();
""")
subprocess.run(["node", str(tmp / "r.cjs")], check=True)
print("OK", OUT)
