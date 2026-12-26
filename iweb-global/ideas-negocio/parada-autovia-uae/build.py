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
    ["<b>Total con cargadores propios</b>", "<b>2.400.000-5.200.000</b>", "<b>USD 650.000-1.400.000</b>"],
    ["<b>Total sin cargadores</b>", "<b>750.000-1.450.000</b>", "<b>USD 205.000-395.000</b>"],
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
.big span{{font-size:9.2pt;color:#5B6676}}
table{{width:100%;border-collapse:collapse;font-size:9.1pt;margin:2mm 0 3mm}}
th{{text-align:left;font-size:7.4pt;letter-spacing:.14em;text-transform:uppercase;color:#5B6676;font-weight:600;padding:2.2mm 2.5mm 2.2mm 0;border-bottom:1px solid #101B2D}}
td{{padding:2.4mm 2.5mm 2.4mm 0;border-bottom:1px solid rgba(16,27,45,.13);vertical-align:top}}
tr{{page-break-inside:avoid}}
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
<h2>La idea funciona mejor en Sharjah, sin comprar los cargadores.</h2>
<p>La idea viene de un reel: alquilar un terreno junto a la autovía y cobrar por siete cosas a la vez. Carga rápida de autos eléctricos, diner, parking nocturno de camiones, duchas, máquinas expendedoras, taquillas de paquetes y un cartel publicitario. El argumento es que el negocio no es la luz, es la espera.</p>
<div class="big">
<div><b>AED 2,4-5,2 millones</b><span>Puesta en marcha completa con 6 cargadores propios (USD 650.000-1.400.000), más el alquiler del terreno.</span></div>
<div><b>USD 270.000-490.000</b><span>Versión recomendada en Sharjah: sin cargadores propios, incluido el primer año de alquiler.</span></div>
</div>
<p>En Emiratos el modelo no se puede copiar tal cual. Cuatro de las siete líneas están reguladas, concesionadas o compiten con el Estado: la carga eléctrica, el parking de camiones, el cartel y el propio terreno con frente a la autovía.</p>
<p class="note">Supuestos del cálculo: terreno de 50.000 pies² (unos 4.650 m²), 6 cargadores de 120 kW y un diner de 1.000 pies². Tipo de cambio: AED 3,67 por dólar.</p>

<h3>Alquiler del terreno, por año</h3>
{LAND}
<p class="mut">Son precios de anuncios de inmobiliarias, no operaciones cerradas. Son lotes dentro de zonas industriales, no con frente directo a la autovía.</p>
</section>

<section class="pb">
<div class="lab">02 — Inversión inicial</div>
<h2>Más de la mitad de la inversión son los cargadores.</h2>
{CAPEX}
<p class="mut">Los totales no incluyen el terreno ni los tres rubros sin cifra. La tercera columna indica de dónde sale cada número; ninguno es un presupuesto de obra.</p>
<div class="box"><h3>Por qué la carga eléctrica no paga la inversión</h3>
<p>El precio de venta está fijado por ley en AED 1,20 por kWh. Descontando la electricidad quedan unos AED 0,75 por kWh.</p>
<p><b>Ejemplo ilustrativo:</b> un cargador que venda 200 kWh por día deja unos AED 55.000 al año. El equipo solo cuesta entre AED 210.000 y 385.000, sin instalación.</p>
<p style="margin:0">El mercado todavía es chico: los eléctricos fueron cerca del 3,4% de los autos nuevos vendidos en 2025. Ya compiten ADNOC, UAEV, DEWA y Tesla, con redes propias sobre las mismas rutas.</p></div>
</section>

<section class="pb">
<div class="lab">03 — Regulación</div>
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
<div class="lab">04 — Recomendación</div>
<h2>Cómo lo haríamos.</h2>
<ol>
<li><b>Ubicarlo en Sharjah, zona de Al Sajaa.</b> El terreno cuesta entre un tercio y la mitad que en Dubái.</li>
<li><b>No comprar los cargadores.</b> Hay operadores que los instalan sin costo si se aporta el terreno y la potencia eléctrica. Ahorra entre AED 1,7 y 3,7 millones.</li>
<li><b>Hacer del servicio a camiones el negocio principal.</b> Comida, duchas, parking y expendedoras son las líneas sin trabas regulatorias.</li>
<li><b>Tratar el cartel como un extra.</b> No contar con ese ingreso hasta tener el permiso.</li>
</ol>
<div class="big">
<div><b>AED 750.000-1.450.000</b><span>Puesta en marcha de la versión recomendada, sin terreno.</span></div>
<div><b>AED 250.000-350.000</b><span>Primer año de alquiler en Al Sajaa con contrato largo.</span></div>
</div>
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
<div class="lab">05 — Fuentes</div>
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
