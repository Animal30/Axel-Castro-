# PDF corto: perfiles, calendario de 11 posteos (Instagram, TikTok y LinkedIn) y guiones de los reels.
# Uso: python3 build_pdf.py
import html, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from contenido import PERFIL, PILARES, FIJADOS, CALENDARIO, FERIADOS, REELS, CARRUSELES, IMAGENES, DISCLAIMER, IA

OUT = HERE / "iWeb-Global_Consultoria_Contenido.pdf"
e = lambda s: html.escape(str(s), quote=False)
br = lambda s: "<br>".join(e(x) for x in str(s).split("\n"))

CSS = """@page{size:A4;margin:13mm}*{box-sizing:border-box}
body{font-family:'Inter',Arial,sans-serif;font-size:9.3pt;line-height:1.38;color:#17171a}
h1{font-size:21pt;margin:2px 0}h2{font-size:12.5pt;margin:13px 0 5px;border-bottom:2px solid #1d5ba4;padding-bottom:3px}
.k{font-size:8pt;letter-spacing:.2em;color:#1d5ba4;font-weight:700}.sub{color:#55555d}
table{width:100%;border-collapse:collapse;margin:4px 0}tr{page-break-inside:avoid}
th{background:#0a1b33;color:#fff;text-align:left;padding:4px 7px;font-size:8.4pt}td{border:1px solid #dbe3ee;padding:4px 7px;vertical-align:top}
tr.r td{background:#f6f8fb}
.guion{border:1px solid #dbe3ee;border-radius:6px;padding:9px 12px;margin:0 0 10px;page-break-inside:avoid}
.top{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px}.tit{font-size:11.5pt;font-weight:800}
.tag{font-size:8pt;color:#fff;background:#0a1b33;padding:2px 7px;border-radius:3px;white-space:nowrap}
.hook{background:#0a1b33;color:#fff;border-radius:5px;padding:8px 11px;margin:4px 0 5px}.hook b{color:#7db2f0;font-size:7.6pt;letter-spacing:.14em;display:block}
.hook span{font-size:12.5pt;font-weight:700;line-height:1.25}.alt{font-size:8.8pt;color:#444;margin:1px 0}
.line{margin:3px 0;padding-left:9px;border-left:3px solid #1d5ba4}.cta{background:#f6f8fb;border-radius:4px;padding:5px 9px;margin-top:6px}
.kw{background:#7db2f0;color:#0a1b33;font-weight:800;padding:0 4px;border-radius:3px}
.box{background:#f6f8fb;border-left:4px solid #1d5ba4;padding:8px 11px;margin:8px 0}.warn{background:#fff4f2;border:1px solid #f0c9c2;padding:7px 10px;margin:8px 0;border-radius:4px;font-size:8.8pt}
"""


def perfiles():
    p = PERFIL
    filas = [
        ("Instagram", f"Nombre: {p['ig_nombre']}\nBio:\n{p['ig_bio']}\nLink: {p['link']}\nCategoría: {p['ig_categoria']}"),
        ("TikTok", f"Nombre: {p['tt_nombre']}\nBio: {p['tt_bio']}\nLink: {p['link']}"),
        ("LinkedIn (página de empresa)", f"Nombre: {p['li_nombre']}\nEslogan: {p['li_tagline']}\nEspecialidades: {p['li_especialidades']}\nAcerca de:\n{p['li_acerca']}\n{p['li_nota']}"),
    ]
    return ("<h2>Perfiles</h2><p class='sub'>Usuario: " + e(p["usuario"]) + "</p><table><tr><th>Red</th><th>Texto</th></tr>"
            + "".join(f"<tr><td><b>{e(a)}</b></td><td>{br(b)}</td></tr>" for a, b in filas) + "</table>")


def fijados():
    return ("<h2>Los 3 posteos fijados</h2><table><tr><th>#</th><th>Posteo</th><th>Cuándo</th><th>Formato</th></tr>"
            + "".join(f"<tr><td>{a}</td><td>{e(b)}</td><td>{e(c)}</td><td>{e(d)}</td></tr>" for a, b, c, d in FIJADOS)
            + "</table><p class='sub'>El tercero queda así hasta tener un caso real autorizado. No se inventan testimonios.</p>")


def calendario():
    def donde(fmt):
        if fmt == "Carrusel":
            return "IG carrusel · TikTok fotos · LinkedIn documento PDF"
        if fmt == "Imagen":
            return "IG, TikTok y LinkedIn: imagen"
        return "IG Reels · TikTok · LinkedIn video"
    filas = "".join(
        f"<tr class='{'r' if fmt != 'Reel' else ''}'><td>{pid}</td><td>{e(fecha[5:])} {e(dia)} {e(hora)}</td><td><b>{e(fmt)}</b></td><td>{e(tema)}</td><td>{e(pilar)}</td><td>{e(donde(fmt))}</td></tr>"
        for pid, fecha, dia, hora, fmt, pilar, tema in CALENDARIO)
    pil = " · ".join(f"<b>{e(a)}</b> ({e(b)})" for a, b in PILARES)
    return (f"<h2>Calendario: 11 posteos</h2><p class='sub'>{e(FERIADOS)} Todo en español, sin caras. Los mismos 11 van a las tres redes.</p>"
            f"<table><tr><th>#</th><th>Fecha</th><th>Formato</th><th>Tema</th><th>Pilar</th><th>Dónde</th></tr>{filas}</table>"
            f"<p class='sub'>Pilares: {pil}</p>")


def reel(pid, r):
    fecha = next(c for c in CALENDARIO if c[0] == pid)
    voz = "".join(f"<div class='line'>{e(l)}</div>" for l in r["voz"])
    alts = "".join(f"<div class='alt'>Alternativa {i}: {e(a)}</div>" for i, a in enumerate(r["hooks"][1:], start=1))
    canal, kw, texto = r["cta"]
    t = e(texto).replace(e(kw), f"<span class='kw'>{e(kw)}</span>", 1) if kw in texto else e(texto)
    fij = f" · <b>{e(r['fijado'])}</b>" if r["fijado"] else ""
    return (f"<div class='guion'><div class='top'><span class='tit'>#{pid} · {e(r['titulo'])}</span><span class='tag'>VOZ EN OFF + TEXTO ANIMADO</span></div>"
            f"<div class='sub'>{e(fecha[1])} {e(fecha[2])} {e(fecha[3])}{fij}</div>"
            f"<div class='hook'><b>GANCHO</b><span>{e(r['hooks'][0])}</span></div>{alts}"
            f"<div class='line'>{e(r['hooks'][0])}</div>{voz}"
            f"<div class='alt'><b>Texto en pantalla:</b> {e(' · '.join(r['pantalla']))}</div>"
            f"<div class='cta'><b>CTA ({e(canal)}):</b> {t}</div></div>")


def otras():
    filas = []
    for pid, c in CARRUSELES.items():
        filas.append(f"<tr><td>{pid}</td><td>Carrusel</td><td><b>{e(c['slides'][0]['title'].replace('[[','').replace(']]',''))}</b></td><td>{len(c['slides'])} imágenes + captions + texto alternativo + PDF para LinkedIn</td></tr>")
    for pid, i in IMAGENES.items():
        filas.append(f"<tr><td>{pid}</td><td>Imagen</td><td><b>{e(i['title'].replace('[[','').replace(']]',''))}</b></td><td>1 imagen + captions + texto alternativo</td></tr>")
    filas.sort(key=lambda x: int(x.split("<td>")[1].split("</td>")[0]))
    return ("<h2>Las otras piezas: ya hechas</h2><table><tr><th>#</th><th>Tipo</th><th>Portada</th><th>Listo</th></tr>" + "".join(filas) + "</table>")


reels_html = "".join(reel(pid, r) for pid, r in sorted(REELS.items()))
body = ("<div class='k'>iWEB GLOBAL · CONSULTORÍA FINANCIERA Y EMPRESARIAL</div><h1>Contenido para Instagram, TikTok y LinkedIn</h1>"
        "<p class='sub'>11 posteos en español, hechos con IA y sin caras. Listos para revisar.</p>"
        f"<div class='warn'><b>Etiqueta de IA:</b> los reels usan voz generada con IA. Activá la etiqueta de contenido con IA en cada red. {e(DISCLAIMER)}</div>"
        + perfiles() + fijados() + calendario()
        + "<h2 style='page-break-before:always'>Guiones de los 4 reels</h2>" + reels_html + otras())
doc = f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "c.html").write_text(doc, encoding="utf-8")
(tmp / "r.cjs").write_text(f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{tmp}/c.html');await p.pdf({{path:'{OUT}',format:'A4',printBackground:true,margin:{{top:'13mm',bottom:'13mm',left:'13mm',right:'13mm'}}}});await b.close();}})();""")
subprocess.run(["node", str(tmp / "r.cjs")], check=True)
print("OK", OUT)
