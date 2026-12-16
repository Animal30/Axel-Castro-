# Textos de la web de iWeb Global (consultoría financiera y empresarial), español e inglés. Genera un PDF para revisar.
# Uso: python3 build_web.py
import html, pathlib, subprocess, tempfile

HERE = pathlib.Path(__file__).parent
OUT = HERE / "iWeb-Global_Web-textos.pdf"
e = lambda s: html.escape(s, quote=False)

SERVICIOS = [
 ("Diagnóstico financiero y empresarial", "Financial and business diagnosis",
  "Revisamos los números y la organización de tu negocio para mostrarte dónde estás parado y qué conviene priorizar.",
  "We review your numbers and how your business is organized to show you where you stand and what to prioritize.",
  "Informe con prioridades", "Report with priorities"),
 ("Costos, precios y rentabilidad", "Costs, pricing and profitability",
  "Armamos tu estructura de costos, calculamos el margen de cada producto o servicio y te ayudamos a definir precios con criterio.",
  "We build your cost structure, calculate the margin of each product or service and help you set prices with a clear method.",
  "Planilla de costos y recomendación de precios", "Cost spreadsheet and pricing recommendation"),
 ("Flujo de caja y capital de trabajo", "Cash flow and working capital",
  "Proyectamos tus cobros y pagos para anticipar los momentos de tensión y planificar mejor tus decisiones.",
  "We project your collections and payments to anticipate tight moments and plan your decisions better.",
  "Proyección de caja y calendario de cobros y pagos", "Cash projection and collections and payments calendar"),
 ("Presupuesto y proyecciones", "Budget and forecasts",
  "Construimos un presupuesto y escenarios a futuro para que decidas con información y no a ojo.",
  "We build a budget and future scenarios so you decide with information instead of guesswork.",
  "Presupuesto anual y escenarios", "Annual budget and scenarios"),
 ("Estrategia y plan de negocios", "Strategy and business plan",
  "Ordenamos tu modelo de negocio, tus objetivos y un plan de acción a 12 meses.",
  "We organize your business model, your goals and a 12-month action plan.",
  "Plan de negocios a 12 meses", "12-month business plan"),
 ("Gestión y tablero de control", "Management and dashboard",
  "Definimos indicadores, procesos y reportes mensuales para que sigas tu negocio con datos.",
  "We define indicators, processes and monthly reports so you can follow your business with data.",
  "Tablero de indicadores y rutina de seguimiento", "Indicator dashboard and follow-up routine"),
]

SECCIONES = [
 ("Título y descripción de la página (SEO)",
  "iWeb Global | Consultoría financiera y empresarial\nConsultoría financiera y empresarial para pymes y emprendedores de Argentina y Latinoamérica: costos, precios, flujo de caja, presupuesto y planificación.",
  "iWeb Global | Financial and business consulting\nFinancial and business consulting for small businesses and entrepreneurs in Argentina and Latin America: costs, pricing, cash flow, budgeting and planning."),
 ("Pantalla principal",
  "CONSULTORÍA FINANCIERA Y EMPRESARIAL\nNúmeros claros para decidir mejor\nAyudamos a pymes y emprendedores de Argentina y Latinoamérica a entender sus costos, ordenar su caja y planificar el crecimiento de su negocio.\nBotones: Agendá tu diagnóstico · Ver servicios",
  "FINANCIAL AND BUSINESS CONSULTING\nClear numbers for better decisions\nWe help small businesses and entrepreneurs in Argentina and Latin America understand their costs, organize their cash flow and plan their growth.\nButtons: Book your diagnosis · See services"),
 ("Cinta de servicios (banda que se desplaza)",
  "Diagnóstico financiero · Costos y precios · Flujo de caja · Presupuesto · Estrategia · Tablero de control · Atención a distancia",
  "Financial diagnosis · Costs and pricing · Cash flow · Budget · Strategy · Dashboard · Remote service"),
 ("Datos destacados (sin números inventados)",
  "6 servicios de consultoría · 3 formas de trabajo · Atención a distancia · En español",
  "6 consulting services · 3 ways to work together · Remote service · In Spanish"),
 ("Sobre iWeb Global (reemplaza a \"Nosotros\")",
  "Una consultoría para ordenar los números\niWeb Global es una consultoría financiera y empresarial para pymes y emprendedores de Latinoamérica. Trabajamos a distancia y atendemos en español. Nuestro enfoque es simple: ordenar los números para que puedas decidir mejor.",
  "A consultancy to put your numbers in order\niWeb Global is a financial and business consultancy for small businesses and entrepreneurs in Latin America. We work remotely and serve clients in Spanish. Our approach is simple: put your numbers in order so you can decide better."),
 ("Para quién es",
  "Emprendedores que están empezando · Pymes que crecieron sin orden · Negocios que quieren fijar precios con criterio · Dueños que quieren dejar de decidir a ojo",
  "Entrepreneurs who are just starting · Small businesses that grew without structure · Businesses that want to set prices with a clear method · Owners who want to stop guessing"),
 ("Cómo trabajamos (4 pasos)",
  "1. Llamada inicial: conocemos tu negocio y tus objetivos.\n2. Diagnóstico: revisamos tus números y te presentamos prioridades.\n3. Plan: definimos acciones y entregables.\n4. Seguimiento: te acompañamos en la implementación si lo necesitás.",
  "1. Intro call: we get to know your business and your goals.\n2. Diagnosis: we review your numbers and present priorities.\n3. Plan: we define actions and deliverables.\n4. Follow-up: we support you during implementation if you need it."),
 ("Formas de contratar",
  "Diagnóstico inicial · Plan de 90 días · Acompañamiento mensual\nLas condiciones se acuerdan en la llamada inicial.",
  "Initial diagnosis · 90-day plan · Monthly support\nTerms are agreed on the intro call."),
 ("Lo que no hacemos",
  "No brindamos asesoramiento de inversiones, impositivo, contable ni legal. Trabajamos en coordinación con tu contador y tu abogado.",
  "We do not provide investment, tax, accounting or legal advice. We work in coordination with your accountant and your lawyer."),
 ("Preguntas frecuentes",
  "¿Para qué tipo de negocios trabajan? Para pymes y emprendedores de Argentina y Latinoamérica, de cualquier rubro.\n¿Cómo empiezo? Agendá una llamada inicial. Conocemos tu negocio y te contamos cómo podemos ayudarte.\n¿Qué necesito para el diagnóstico? Información básica de tu negocio: ventas, costos y gastos de los últimos meses. Te indicamos exactamente qué enviar.\n¿Reemplazan a mi contador? No. Trabajamos en gestión y planificación financiera. No presentamos impuestos ni hacemos contabilidad.\n¿Dan asesoramiento de inversiones? No. No recomendamos inversiones ni productos financieros.\n¿Cuánto tiempo lleva? Depende del servicio. Lo acordamos al comenzar.\n¿Cómo trabajan a distancia? Por videollamada y con herramientas compartidas, en español.",
  "What kind of businesses do you work with? Small businesses and entrepreneurs in Argentina and Latin America, in any industry.\nHow do I start? Book an intro call. We get to know your business and explain how we can help.\nWhat do I need for the diagnosis? Basic information about your business: sales, costs and expenses of recent months. We tell you exactly what to send.\nDo you replace my accountant? No. We work on financial management and planning. We do not file taxes or do bookkeeping.\nDo you give investment advice? No. We do not recommend investments or financial products.\nHow long does it take? It depends on the service. We agree on it at the start.\nHow do you work remotely? By video call and with shared tools, in Spanish."),
 ("Contacto",
  "Contanos sobre tu negocio\nAgendá tu diagnóstico por el chat, por WhatsApp o por email.\nMensaje de WhatsApp: Hola iWeb Global, quiero agendar un diagnóstico para mi negocio.",
  "Tell us about your business\nBook your diagnosis through the chat, WhatsApp or email.\nWhatsApp message: Hola iWeb Global, quiero agendar un diagnóstico para mi negocio."),
 ("Aviso legal (pie de página y páginas legales)",
  "Los contenidos de este sitio son generales y educativos. No constituyen asesoramiento de inversiones, impositivo, contable ni legal. Los resultados dependen de cada negocio.\nNombre legal: iWeb Global LLC (confirmar con el documento de constitución). Estado de constitución: a completar.",
  "The content of this site is general and educational. It is not investment, tax, accounting or legal advice. Results depend on each business.\nLegal name: iWeb Global LLC (confirm with the formation document). State of formation: to be completed."),
]

CSS = """@page{size:A4;margin:13mm}*{box-sizing:border-box}body{font-family:'Inter',Arial,sans-serif;font-size:9.4pt;line-height:1.4;color:#17171a}
h1{font-size:21pt;margin:2px 0}h2{font-size:12.5pt;margin:14px 0 5px;border-bottom:2px solid #1d5ba4;padding-bottom:3px}
.k{font-size:8pt;letter-spacing:.2em;color:#1d5ba4;font-weight:700}.sub{color:#55555d}
table{width:100%;border-collapse:collapse;margin:4px 0;page-break-inside:auto}tr{page-break-inside:avoid}
th{background:#0a1b33;color:#fff;text-align:left;padding:4px 7px;font-size:8.4pt}td{border:1px solid #dbe3ee;padding:5px 7px;vertical-align:top}
.box{background:#f6f8fb;border-left:4px solid #1d5ba4;padding:8px 11px;margin:8px 0}.warn{background:#fff4f2;border:1px solid #f0c9c2;padding:7px 10px;margin:8px 0;border-radius:4px}
"""


def tabla_servicios():
    filas = "".join(f"<tr><td><b>{e(a)}</b><br>{e(c)}<br><i>Entregable: {e(g)}</i></td><td><b>{e(b)}</b><br>{e(d)}<br><i>Deliverable: {e(h)}</i></td></tr>"
                    for a, b, c, d, g, h in SERVICIOS)
    return f"<h2>Servicios (6)</h2><table><tr><th>Español</th><th>English</th></tr>{filas}</table>"


def tabla_secciones():
    out = []
    for t, es, en in SECCIONES:
        f = lambda s: "<br>".join(e(x) for x in s.split("\n"))
        out.append(f"<h2>{e(t)}</h2><table><tr><th>Español</th><th>English</th></tr><tr><td>{f(es)}</td><td>{f(en)}</td></tr></table>")
    return "".join(out)


body = (
    '<div class="k">iWEB GLOBAL · BORRADOR DE LA WEB</div><h1>Consultoría financiera y empresarial</h1>'
    '<p class="sub">Textos en español e inglés para revisar. Todavía no se aplicó nada en el sitio.</p>'
    '<div class="box"><b>Decisiones tomadas:</b> el sitio se ofrece en español e inglés; el contenido de redes sale solo en español. '
    'Por ahora nadie da la cara, así que no hay nombres, fotos ni credenciales del equipo. El mercado es Argentina y Latinoamérica. '
    'Se mantiene el diseño actual y todo lo de importaciones y marketing sale.</div>'
    '<div class="warn"><b>A confirmar:</b> nombre legal exacto (se usó "iWeb Global LLC") y estado de constitución; si la llamada inicial es gratis; '
    'precios (no se publican); y si agregan nombres del equipo más adelante.</div>'
    + tabla_servicios() + tabla_secciones()
)
doc = f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "w.html").write_text(doc, encoding="utf-8")
(tmp / "r.cjs").write_text(f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{tmp}/w.html');await p.pdf({{path:'{OUT}',format:'A4',printBackground:true,margin:{{top:'13mm',bottom:'13mm',left:'13mm',right:'13mm'}}}});await b.close();}})();""")
subprocess.run(["node", str(tmp / "r.cjs")], check=True)
print("OK", OUT)
