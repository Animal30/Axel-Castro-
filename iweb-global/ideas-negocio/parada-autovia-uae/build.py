# Genera el informe "Parada de autovía en Dubái o Sharjah" (HTML -> PDF con Chromium).
# Uso: python3 build.py
import pathlib, subprocess, base64

HERE = pathlib.Path(__file__).parent
OUT = HERE / "iWeb-Global_Parada-de-autovia_Dubai-Sharjah.pdf"
LOGO = base64.b64encode((HERE.parent.parent / "regalo-navidad" / "logo.png").read_bytes()).decode()

def table(head, rows, cls=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

LAND = table(["Zona", "AED por pie² al año", "Terreno de 50.000 pies²", "En USD"], [
    ["Sharjah, Al Sajaa, contrato largo (15-20 años)", "5-7", "250.000-350.000", "68.000-95.000"],
    ["Sharjah, Al Sajaa, patio abierto", "11-20", "550.000-1.000.000", "150.000-272.000"],
    ["Dubái, Dubai Industrial City", "~18", "900.000", "245.000"],
    ["Dubái, Jebel Ali Industrial", "35-40", "1.750.000-2.000.000", "477.000-545.000"],
])
CAPEX = table(["Rubro", "Costo en AED", "Qué tan firme es"], [
    ["6 cargadores de 120 kW (solo equipos)", "1.260.000-2.300.000", "Precio de lista de Schneider en Arabia Saudita"],
    ["Obra civil, transformador y conexión eléctrica", "400.000-1.400.000", "Estimación propia (30-60% del equipo); sin cifra local"],
    ["Diner, acondicionamiento (1.000 pies²)", "450.000-750.000", "Blogs de contratistas de Dubái"],
    ["Pavimento de adoquín (4.650 m²)", "180.000-400.000", "Proveedores"],
    ["4 módulos prefabricados para duchas y oficina", "60.000-155.000", "Proveedor; sin plomería"],
    ["5 máquinas expendedoras", "50.000-90.000", "Guías y anuncios"],
    ["Licencia comercial, primer año", "15.000-44.000", "Consultoras; Sharjah arranca cerca de 17.000"],
    ["Visa de inversor", "3.000-9.000", "Consultoras"],
    ["Taquillas, estructura del cartel, bloque sanitario", "Sin cifra", "No se encontró precio confiable"],
    ["<b>Puesta en marcha, sin terreno</b>", "<b>2.400.000-5.200.000</b>", "<b>USD 650.000-1.400.000</b>"],
    ["Terreno de 50.000 pies² en Dubái, primer año", "900.000-2.000.000", "Anuncios de inmobiliarias"],
    ["Terreno de 50.000 pies² en Sharjah, primer año", "250.000-1.000.000", "Anuncios de inmobiliarias"],
    ["<b>Total en Dubái</b>", "<b>3.300.000-7.200.000</b>", "<b>USD 900.000-2.000.000</b>"],
    ["<b>Total en Sharjah</b>", "<b>2.650.000-6.200.000</b>", "<b>USD 700.000-1.700.000</b>"],
], "capex")
OPT2 = table(["Rubro", "Costo en AED", "Qué tan firme es"], [
    ["Cafetería chica en lugar de diner", "100.000-200.000", "Blogs de contratistas de Dubái"],
    ["Módulos prefabricados para duchas y oficina", "60.000-155.000", "Proveedor; sin plomería"],
    ["Pavimento solo en la zona de clientes", "50.000-150.000", "Estimación propia sobre precios de proveedores"],
    ["5 máquinas expendedoras", "50.000-90.000", "Guías y anuncios"],
    ["Licencia comercial y visa de inversor", "20.000-55.000", "Consultoras"],
    ["<b>Puesta en marcha, sin terreno</b>", "<b>280.000-650.000</b>", "<b>USD 75.000-175.000</b>"],
    ["Terreno de 20.000 pies² en Dubái, primer año", "360.000-800.000", "AED 18-40 por pie², anuncios"],
    ["Terreno de 20.000 pies² en Sharjah, primer año", "220.000-400.000", "AED 11-20 por pie², anuncios"],
    ["<b>Total en Dubái</b>", "<b>640.000-1.450.000</b>", "<b>USD 175.000-395.000</b>"],
    ["<b>Total en Sharjah</b>", "<b>500.000-1.050.000</b>", "<b>USD 135.000-285.000</b>"],
], "capex")
LINES = table(["Línea de ingreso", "Situación en Emiratos", "Estado"], [
    ["Carga rápida de autos eléctricos", "Requiere licencia de operador. Precio fijado por ley: AED 1,20 por kWh. Margen cercano a AED 0,75 por kWh (cálculo propio).", "Regulada"],
    ["Parking nocturno de camiones", "Dubái ya tiene 14 áreas de descanso con ADNOC y tres más grandes en marcha. Sin datos de cuánto pagan los choferes.", "Competencia estatal"],
    ["Cartel publicitario", "En Dubái los permisos pasan por la concesión de Mada Media. No están garantizados aunque el terreno sea propio.", "Concesionada"],
    ["Terreno con frente a la autovía", "Las áreas de descanso son asignaciones del gobierno o concesiones. No se encontró vía de alquiler directo.", "A confirmar"],
    ["Diner o cafetería", "Licencia comercial más permiso de alimentos de la municipalidad.", "Viable"],
    ["Duchas", "Sin regulación especial encontrada.", "Viable"],
    ["Máquinas expendedoras y taquillas", "Sin regulación especial encontrada.", "Viable"],
], "lines")
SOURCES = [
    ("Marco de DEWA para infraestructura de carga", "https://www.dewa.gov.ae/en/builder/useful-tools/regulatory-framework-for-ev-charging-infrastructure"),
    ("Tarifa federal de carga (Gulf News)", "https://gulfnews.com/uae/transport/new-fee-for-electric-vehicle-charging-in-the-uae-1.103722196"),
    ("Ley de carga de Sharjah 2026 (Gulf News)", "https://gulfnews.com/uae/transport/sharjah-ev-charging-law-2026-new-fees-fines-up-to-dh10000-announced-1.500498640"),
    ("Áreas de descanso para camiones de RTA", "https://www.mediaoffice.ae/en/news/2026/april/05-04/rta"),
    ("Concesión de cartelería de Dubái (Khaleej Times)", "https://www.khaleejtimes.com/business/dubai-awards-dh15-billion-in-out-of-home-advertising-contracts-in-h1-2026"),
    ("Terreno en Dubai Industrial City (Cushman & Wakefield)", "https://www.cushwake.ae/properties/L-140183"),
    ("Terreno en Al Sajaa (Dubizzle)", "https://uae.dubizzle.com/property-for-rent/commercial/industrial/2026/2/1/land-for-rent-in-al-sajaa-industrial-ar-12-165664/"),
    ("Precios de cargadores (Schneider Electric)", "https://eshop.se.com/sa/ev-chargers/evlink-pro-dc.html"),
    ("Costos de acondicionamiento en Dubái (Westgate)", "https://westgatedubai.com/commercial-fit%e2%80%91out-costs-in-dubai-office-retail-fb-and-warehouse-benchmarks/"),
    ("Mercado de autos eléctricos (The National)", "https://thenationalnews.com/lifestyle/motoring/2026/04/26/is-the-electric-car-surge-losing-momentum-in-the-uae/"),
    ("Operador con modelo sin inversión, ForEVo (Gulf News)", "https://gulfnews.com/uae/dubai-ev-charging-in-20-minutes-new-firm-to-roll-out-200-stations-in-2-years-in-uae-1.500263353"),
    ("Reel de la idea original", "https://www.instagram.com/reel/DhYDJ82qrwa/"),
]
SRC = "".join(f'<li>{t}<br><a href="{u}">{u}</a></li>' for t, u in SOURCES)

HTML = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0}}
body{{font-family:Inter,sans-serif;color:#101B2D;font-size:10.4pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.cover{{height:297mm;background:#0B1728;color:#fff;padding:26mm 22mm;display:flex;flex-direction:column;page-break-after:always}}
.cover img{{width:42mm}}
.cover .k{{margin-top:auto;font-size:8.5pt;letter-spacing:.3em;text-transform:uppercase;color:#D2B27C}}
.cover h1{{font-family:'Cormorant Garamond',serif;font-weight:500;font-size:44pt;line-height:1.04;margin-top:6mm}}
.cover p{{font-size:12pt;color:rgba(255,255,255,.78);max-width:125mm;margin-top:8mm}}
.cover .meta{{margin-top:20mm;padding-top:6mm;border-top:1px solid rgba(184,147,90,.5);font-size:9pt;color:rgba(255,255,255,.65);display:flex;justify-content:space-between}}
section{{padding:20mm 22mm 0}}
.pb{{page-break-before:always}}
.lab{{font-size:7.8pt;letter-spacing:.26em;text-transform:uppercase;color:#7F6030;font-weight:600}}
h2{{font-family:'Cormorant Garamond',serif;font-weight:600;font-size:23pt;line-height:1.12;margin:2.5mm 0 5mm}}
h3{{font-family:'Cormorant Garamond',serif;font-weight:600;font-size:14.5pt;margin:7mm 0 2.5mm}}
p{{margin-bottom:3mm}} .mut{{color:#5B6676;font-size:9.2pt}}
.big{{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin:5mm 0 6mm}}
.big div{{border-top:2px solid #B8935A;padding-top:3.5mm}}
.big b{{display:block;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:21pt;line-height:1.1}}
.big span{{font-size:9.2pt;color:#5B6676;display:block;margin-bottom:2.5mm}}
.big .opt{{font-size:7.6pt;letter-spacing:.16em;text-transform:uppercase;color:#7F6030;font-weight:600;margin-bottom:3mm}}
table{{width:100%;border-collapse:collapse;font-size:9.1pt;margin:2mm 0 3mm}}
th{{text-align:left;font-size:7.4pt;letter-spacing:.14em;text-transform:uppercase;color:#5B6676;font-weight:600;padding:2.2mm 2.5mm 2.2mm 0;border-bottom:1px solid #101B2D}}
td{{padding:2.4mm 2.5mm 2.4mm 0;border-bottom:1px solid rgba(16,27,45,.13);vertical-align:top}}
tr{{page-break-inside:avoid}}
.capex td{{padding-top:1.55mm;padding-bottom:1.55mm}}
.o1 .box{{padding:4.5mm 6mm;margin:3mm 0 0}} .o1 .box p{{margin-bottom:2mm}} .o1{{padding-top:16mm}}
.capex td:nth-child(2),.capex th:nth-child(2){{white-space:nowrap}}
.lines td:first-child{{font-weight:600;width:30%}} .lines td:last-child{{white-space:nowrap;color:#7F6030;font-weight:600}}
ul,ol{{padding-left:5mm;margin-bottom:3mm}} li{{margin-bottom:1.8mm}}
.box{{background:#F6F2EA;padding:6mm 7mm;margin:5mm 0;page-break-inside:avoid}}
.box h3{{margin-top:0}}
.src li{{font-size:8.3pt;margin-bottom:2.2mm}} .src a{{color:#5B6676;word-break:break-all;text-decoration:none}}
.note{{border-left:2px solid #B8935A;padding-left:4mm;color:#5B6676;font-size:9.2pt;margin:4mm 0}}
</style></head><body>

<div class="cover"><img src="data:image/png;base64,{LOGO}">
<div class="k">Análisis de idea de negocio</div>
<h1>Parada de autovía<br>en Dubái o Sharjah</h1>
<p>Cuánto cuesta montarla, qué permite la regulación de Emiratos y cómo la adaptaríamos para que sea viable.</p>
<div class="meta"><span>Preparado para Ignacio Magni</span><span>Diciembre de 2026 · Cifras estimadas</span></div></div>

<section>
<div class="lab">01 — Resumen</div>
<h2>Dos formas de hacerlo: completa o chica.</h2>
<p>La idea viene de un reel: alquilar un terreno junto a la autovía y cobrar por siete cosas a la vez. Carga rápida de autos eléctricos, diner, parking nocturno de camiones, duchas, máquinas expendedoras, taquillas de paquetes y un cartel publicitario. El argumento es que el negocio no es la luz, es la espera.</p>
<div class="big">
<div><span class="opt">Opción 1 · Completa, con cargadores propios</span><b>USD 900 mil-2 millones</b><span>en Dubái</span><b>USD 700 mil-1,7 millones</b><span>en Sharjah</span></div>
<div><span class="opt">Opción 2 · Chica, sin cargadores propios</span><b>USD 175-395 mil</b><span>en Dubái</span><b>USD 135-285 mil</b><span>en Sharjah</span></div>
</div>
<p class="mut">Los totales incluyen la puesta en marcha y el primer año de alquiler del terreno.</p>
<p>En Emiratos el modelo no se puede copiar tal cual. Cuatro de las siete líneas están reguladas, concesionadas o compiten con el Estado: la carga eléctrica, el parking de camiones, el cartel y el propio terreno con frente a la autovía.</p>
<p class="note">Supuestos. Opción 1: terreno de 50.000 pies² (unos 4.650 m²), 6 cargadores de 120 kW y un diner de 1.000 pies². Opción 2: terreno de 20.000 pies² (unos 1.860 m²), cafetería chica y cargadores a cargo de un operador externo. Tipo de cambio: AED 3,67 por dólar.</p>

<h3>Alquiler del terreno, por año</h3>
{LAND}
<p class="mut">Son precios de anuncios de inmobiliarias, no operaciones cerradas. Son lotes dentro de zonas industriales, no con frente directo a la autovía. La opción 2 usa un terreno de 20.000 pies², que cuesta el 40% de estos valores.</p>
</section>

<section class="pb o1">
<div class="lab">02 — Opción 1</div>
<h2>Completa, con cargadores propios.</h2>
<p>Es la versión del reel: las siete líneas de ingreso, con seis cargadores rápidos comprados e instalados por nosotros. Más de la mitad de la inversión son los cargadores.</p>
{CAPEX}
<p class="mut">Los totales no incluyen los tres rubros sin cifra. La tercera columna indica de dónde sale cada número; ninguno es un presupuesto de obra.</p>
<div class="box"><h3>Por qué la carga eléctrica no paga la inversión</h3>
<p>El precio de venta está fijado por ley en AED 1,20 por kWh. Descontando la electricidad quedan unos AED 0,75 por kWh.</p>
<p><b>Ejemplo ilustrativo:</b> un cargador que venda 200 kWh por día deja unos AED 55.000 al año. El equipo solo cuesta entre AED 210.000 y 385.000, sin instalación.</p>
<p style="margin:0">El mercado todavía es chico: los eléctricos fueron cerca del 3,4% de los autos nuevos vendidos en 2025. Ya compiten ADNOC, UAEV, DEWA y Tesla, con redes propias sobre las mismas rutas.</p></div>
</section>

<section class="pb">
<div class="lab">03 — Opción 2</div>
<h2>Chica, sin cargadores propios.</h2>
<p>Una versión para probar el modelo con menos capital. Los cargadores los instala y opera un tercero: hay operadores que lo hacen sin costo si se aporta el terreno y la potencia eléctrica. Nosotros hacemos cafetería, duchas y máquinas expendedoras, en un terreno más chico.</p>
{OPT2}
<p class="mut">Los valores de esta opción son una estimación propia armada con las mismas fuentes que la opción 1. Ninguno es un presupuesto de obra.</p>
<div class="box"><h3>Qué se resigna frente a la opción 1</h3>
<ul style="margin:0">
<li><b>El ingreso de la carga eléctrica.</b> Queda para el operador externo; a nosotros nos trae clientes que esperan.</li>
<li><b>El parking de camiones.</b> En un terreno de 20.000 pies² entran pocos, así que deja de ser un ingreso fuerte.</li>
<li><b>El cartel publicitario.</b> No está incluido; depende de un permiso que no está garantizado.</li>
</ul></div>
</section>

<section class="pb">
<div class="lab">04 — Regulación</div>
<h2>Qué se puede hacer y qué depende de un permiso.</h2>
{LINES}
<h3>Diferencias entre Dubái y Sharjah</h3>
<ul>
<li><b>Dubái:</b> la licencia de operador de carga la otorga DEWA y es obligatoria desde marzo de 2025. La cartelería está concesionada. Entrar con camión a una vía restringida tiene multa de AED 1.000.</li>
<li><b>Sharjah:</b> el régimen de carga es de abril de 2026 y exige aprobación previa. La multa por operar sin licencia llega a AED 10.000. No se pudo confirmar si un operador independiente consigue la licencia en la práctica.</li>
<li><b>En ambos:</b> una sociedad de responsabilidad limitada puede ser 100% de propiedad extranjera en la mayoría de las actividades comerciales. Hay que confirmarlo para cada actividad.</li>
</ul>
</section>

<section class="pb">
<div class="lab">05 — Recomendación</div>
<h2>Cómo lo haríamos.</h2>
<ol>
<li><b>Empezar por la opción 2 en Sharjah, zona de Al Sajaa.</b> Es la entrada más barata (USD 135.000-285.000) y usa solo las líneas sin trabas regulatorias.</li>
<li><b>No comprar los cargadores al inicio.</b> Con un operador externo se evita invertir entre AED 1,7 y 3,7 millones en un mercado de autos eléctricos todavía chico.</li>
<li><b>Pasar a la opción 1 solo con datos propios.</b> Si el lugar funciona y la carga tiene demanda, se amplía el terreno y se evalúan cargadores propios.</li>
<li><b>Tratar el cartel como un extra.</b> No contar con ese ingreso hasta tener el permiso.</li>
</ol>
<h3>Lo que falta averiguar antes de invertir</h3>
<ul>
<li>Si se puede alquilar un terreno con acceso directo desde la autovía, y con qué autoridad.</li>
<li>El costo de conexión eléctrica de SEWA y DEWA para esa potencia.</li>
<li>Cuánto cobran hoy los patios privados de camiones por noche o por mes.</li>
<li>Sueldos completos con visa, vivienda y seguro. El básico de un mozo o un guardia va de AED 1.500 a 4.000 al mes.</li>
<li>Precio de las taquillas, de la estructura del cartel y del bloque sanitario.</li>
<li>Presupuestos reales de obra: todas las cifras de este informe son precios de lista, anuncios o estimaciones.</li>
</ul>
<p class="note">Este documento es un análisis preliminar con información pública de 2025 y 2026. No es asesoramiento de inversiones, impositivo, contable ni legal. Impuestos a considerar: IVA del 5% e impuesto corporativo del 9% sobre ganancias superiores a AED 375.000.</p>
</section>

<section class="pb">
<div class="lab">06 — Fuentes</div>
<h2>De dónde salen las cifras.</h2>
<ol class="src">{SRC}</ol>
</section>
</body></html>"""

(HERE / "informe.html").write_text(HTML, encoding="utf-8")
JS = """
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.argv[1],{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:process.argv[2],format:'A4',printBackground:true,margin:{top:'0',bottom:'0',left:'0',right:'0'}});await b.close();})();
"""
subprocess.run(["node", "-e", JS, "--", str(HERE / "informe.html"), str(OUT)], check=True)
print(OUT)
