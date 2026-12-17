# Contenido de iWeb Global (consultoría financiera y empresarial) para Instagram y TikTok. Solo español, sin caras.
# Fuente única: la usan build_pdf.py y build_carruseles.py. Sin promesas de resultados, sin casos inventados.
# Los ejemplos con números son hipotéticos y se marcan como tales.

DISCLAIMER = "Contenido educativo y general. No es asesoramiento de inversiones, impositivo, contable ni legal."
IA = "Contenido con voz e imágenes generadas con IA."

PERFIL = dict(
    ig_nombre="iWeb Global | Consultoría",
    ig_bio="Consultoría financiera y empresarial para pymes y emprendedores 📊\nNúmeros claros para decidir mejor\n📩 Diagnóstico gratuito 👇",
    ig_categoria="Consultor de negocios (o la más parecida que ofrezca Instagram)",
    tt_nombre="iWeb Global Consultoría",
    tt_bio="Consultoría financiera y empresarial para pymes. Diagnóstico gratis 👇",
    link="iwebglobal.com.ar",
    usuario="i.web.global (el mismo en las dos redes)",
)

PILARES = [
    ("Números del negocio", "margen, markup, costos y punto de equilibrio"),
    ("Caja", "flujo de caja, capital de trabajo, cobros y pagos"),
    ("Precios y rentabilidad", "cómo fijar precios y qué descuentos cuestan"),
    ("Presupuesto y planificación", "presupuesto anual, escenarios y plan de negocios"),
    ("Orden y control", "indicadores, tablero y rutina de seguimiento"),
    ("Qué hacemos", "servicios, diagnóstico y cómo trabajamos"),
]

FIJADOS = [
    (1, "Vender mucho no es ganar plata", "Lun 21/12", "Reel"),
    (2, "Los 6 servicios de iWeb Global", "Mar 22/12", "Carrusel"),
    (3, "Cómo es un diagnóstico financiero (llamada gratuita)", "Dom 27/12", "Reel (el tercer fijado queda así hasta tener un caso real autorizado)"),
]

# id, fecha, día, hora, formato, pilar, tema
CALENDARIO = [
    (1, "2026-12-21", "Lun", "08:00", "Reel", "Flujo de caja", "Vender mucho no es ganar plata"),
    (2, "2026-12-22", "Mar", "08:00", "Carrusel", "Qué hacemos", "Los 6 servicios de iWeb Global"),
    (3, "2026-12-23", "Mié", "08:00", "Imagen", "Qué hacemos", "La primera llamada es gratuita"),
    (4, "2026-12-27", "Dom", "19:00", "Reel", "Qué hacemos", "Cómo es un diagnóstico financiero"),
    (5, "2026-12-28", "Lun", "08:00", "Reel", "Números del negocio", "Margen vs. markup"),
    (6, "2026-12-29", "Mar", "08:00", "Carrusel", "Caja", "Por qué un negocio que vende se queda sin plata"),
    (7, "2027-01-03", "Dom", "19:00", "Reel", "Precios y rentabilidad", "El costo que casi nadie cuenta"),
    (8, "2027-01-04", "Lun", "08:00", "Imagen", "Números del negocio", "Punto de equilibrio: cuánto tenés que vender"),
    (9, "2027-01-05", "Mar", "08:00", "Carrusel", "Números del negocio", "Glosario financiero para dueños de pymes"),
    (10, "2027-01-07", "Jue", "08:00", "Imagen", "Orden y control", "4 números para mirar cada semana"),
    (11, "2027-01-08", "Vie", "08:00", "Carrusel", "Precios y rentabilidad", "5 preguntas antes de subir tus precios"),
]
FERIADOS = "Sin publicaciones el 24/12, 25/12, 31/12 y 1/1: solo historias."

# Guiones de reels (voz en off + texto animado). Cada uno: hooks (el primero es el elegido), voz, texto en pantalla, CTA.
REELS = {
 1: dict(titulo="Vender mucho no es ganar plata", fijado="FIJADO 1",
   hooks=["¿Vendés mucho, pero a fin de mes no te queda plata?", "Vender no es lo mismo que ganar.", "Podés vender mucho y quedarte sin caja."],
   voz=["¿Vendés mucho, pero a fin de mes no te queda plata?", "Vender no es lo mismo que ganar.",
        "La ganancia es lo que te queda después de todos los costos. La caja es la plata que tenés disponible hoy.",
        "Puede pasar que vendas mucho y te quedes sin caja: pagás a tus proveedores antes de cobrarle a tus clientes.",
        "Por eso hay que mirar las dos cosas. Anotá cuánto entra, cuánto sale y cuándo.",
        "Eso solo ya te muestra dónde se va la plata.",
        "¿Querés ayuda para ordenarlo? La primera llamada es gratuita. Pedí tu diagnóstico en el link de la bio."],
   pantalla=["VENDER ≠ GANAR", "GANANCIA", "CAJA", "ENTRA · SALE · CUÁNDO", "LLAMADA INICIAL GRATUITA"],
   cta=("Web", "iwebglobal.com.ar", "Pedí tu diagnóstico gratuito en el link de la bio."),
   caption="¿Vendés mucho, pero a fin de mes no te queda plata? Vender no es lo mismo que ganar: la ganancia es lo que queda después de los costos y la caja es la plata disponible hoy. Anotá cuánto entra, cuánto sale y cuándo. Si querés ayuda para ordenarlo, la primera llamada es gratuita: pedí tu diagnóstico en el link de la bio.\n\n#finanzasparapymes #flujodecaja #emprendedores #pymes #consultoriafinanciera"),
 4: dict(titulo="Cómo es un diagnóstico financiero", fijado="FIJADO 3 (temporal)",
   hooks=["Así es un diagnóstico financiero de tu negocio.", "¿Qué pasa en un diagnóstico financiero?", "Esto revisamos en la primera llamada."],
   voz=["Primero, una llamada gratuita. Nos contás cómo funciona tu negocio y qué querés lograr.",
        "Después revisamos tus ventas, tus costos y tus gastos de los últimos meses.",
        "Con eso armamos un informe: dónde estás parado y qué conviene priorizar.",
        "No damos recomendaciones de inversión ni de impuestos. Trabajamos en gestión y planificación.",
        "Si querés avanzar, definimos juntos un plan.",
        "Agendá tu llamada gratuita en iwebglobal.com.ar."],
   pantalla=["DIAGNÓSTICO FINANCIERO", "1. LLAMADA GRATUITA", "2. REVISIÓN DE NÚMEROS", "3. INFORME CON PRIORIDADES", "4. PLAN"],
   cta=("Comentario + web", "DIAGNÓSTICO", "Comentá DIAGNÓSTICO y te escribimos, o agendá en iwebglobal.com.ar."),
   caption="Así es un diagnóstico financiero con iWeb Global: llamada gratuita, revisión de tus números, informe con prioridades y, si querés, un plan. Comentá DIAGNÓSTICO y te escribimos.\n\n#consultoriafinanciera #pymes #emprendedores #diagnostico"),
 5: dict(titulo="Margen vs. markup", fijado="",
   hooks=["Ganás 50% sobre el costo, pero tu margen es 33%.", "¿Markup o margen? Casi todos los confunden.", "Esta confusión te hace fijar mal los precios."],
   voz=["El markup es cuánto le sumás al costo. El margen es cuánto te queda del precio.",
        "Ejemplo ilustrativo: un producto te cuesta 100 y lo vendés a 150.",
        "Le sumaste 50 al costo: es un markup del 50 por ciento.",
        "Pero de esos 150, te quedan 50: es un margen del 33 por ciento.",
        "Si confundís uno con el otro, podés fijar precios que no cubren tus gastos.",
        "Antes de poner un precio, fijate cuál de los dos estás calculando."],
   pantalla=["MARKUP ≠ MARGEN", "COSTO 100 · PRECIO 150", "MARKUP: 50%", "MARGEN: 33%", "(EJEMPLO ILUSTRATIVO)"],
   cta=("Comentario", "MARGEN", "Comentá MARGEN y te mandamos la fórmula."),
   caption="Markup y margen no son lo mismo, y confundirlos puede hacer que tus precios no cubran tus gastos. Ejemplo ilustrativo: costo 100, precio 150, markup 50%, margen 33%. Comentá MARGEN y te mandamos la fórmula.\n\n#margen #markup #finanzasparapymes #precios"),
 7: dict(titulo="El costo que casi nadie cuenta", fijado="",
   hooks=["Tu precio no cubre este costo y no te diste cuenta.", "Este costo se te escapa al fijar un precio.", "Contá todo antes de poner un precio."],
   voz=["Al fijar un precio, mucha gente cuenta solo lo que pagó por el producto o el material.",
        "Pero hay otros costos: las comisiones de cobro, el envío, los impuestos y tu propio tiempo.",
        "Si no los sumás, el margen que creés tener no es el real.",
        "Hacé una lista de todo lo que se gasta para vender una unidad.",
        "Sumalo, y recién ahí fijá el precio."],
   pantalla=["EL COSTO QUE NADIE CUENTA", "COMISIONES", "ENVÍO", "IMPUESTOS", "TU TIEMPO"],
   cta=("Comentario", "COSTOS", "Comentá COSTOS y te mandamos una plantilla para listarlos."),
   caption="Antes de fijar un precio, contá todos los costos: comisiones de cobro, envío, impuestos y tu tiempo. Si no los sumás, tu margen real es menor al que creés. Comentá COSTOS y te mandamos una plantilla.\n\n#costos #precios #finanzasparapymes #emprendedores"),
}

# Carruseles (estilo azul del feed). tipos: portada, problema, dato, cta
CARRUSELES = {
 2: dict(carpeta="02-seis-servicios", fijado="FIJADO 2",
   caption_tiktok="Los 6 servicios de iWeb Global 👇 Diagnóstico, costos y precios, flujo de caja, presupuesto, estrategia y tablero de control. La primera llamada es gratuita. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#consultoriafinanciera #pymes #emprendedores #finanzas",
   caption_ig="Los 6 servicios de iWeb Global:\n\n1. Diagnóstico financiero y empresarial\n2. Costos, precios y rentabilidad\n3. Flujo de caja y capital de trabajo\n4. Presupuesto y proyecciones\n5. Estrategia y plan de negocios\n6. Gestión y tablero de control\n\nLa primera llamada es gratuita. Agendá tu diagnóstico en el link de la bio.\n\n💾 Guardá este carrusel.\n\n" + DISCLAIMER + "\n\n#consultoriafinanciera #pymes #emprendedores",
   slides=[
    dict(t="portada", kicker="iWEB GLOBAL", title="6 servicios para [[ordenar tu negocio]]", sub="Consultoría financiera y empresarial para pymes y emprendedores"),
    dict(t="dato", kicker="SERVICIO 1", n="1", title="Diagnóstico [[financiero y empresarial]]", sub="Revisamos tus números y la organización de tu negocio. Entregable: informe con prioridades."),
    dict(t="dato", kicker="SERVICIO 2", n="2", title="Costos, precios y [[rentabilidad]]", sub="Estructura de costos, margen por producto o servicio y precios con criterio. Entregable: planilla de costos."),
    dict(t="dato", kicker="SERVICIO 3", n="3", title="Flujo de caja y [[capital de trabajo]]", sub="Proyección de cobros y pagos para anticipar los momentos de tensión. Entregable: calendario de caja."),
    dict(t="dato", kicker="SERVICIO 4", n="4", title="Presupuesto y [[proyecciones]]", sub="Presupuesto y escenarios a futuro para decidir con información. Entregable: presupuesto anual."),
    dict(t="dato", kicker="SERVICIO 5", n="5", title="Estrategia y [[plan de negocios]]", sub="Modelo de negocio, objetivos y plan de acción a 12 meses. Entregable: plan a 12 meses."),
    dict(t="dato", kicker="SERVICIO 6", n="6", title="Gestión y [[tablero de control]]", sub="Indicadores, procesos y reportes mensuales para seguir tu negocio con datos."),
    dict(t="cta", kicker="IWEB GLOBAL", title="La primera llamada es [[gratuita]]", sub="Agendá tu diagnóstico en el link de la bio."),
   ]),
 6: dict(carpeta="06-flujo-de-caja", fijado="",
   caption_tiktok="¿Tu negocio vende pero no hay plata? 👇 Vender no es lo mismo que cobrar. Mirá por qué puede pasar. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#flujodecaja #pymes #finanzasparapymes #emprendedores",
   caption_ig="Un negocio que vende puede quedarse sin plata.\n\nVender no es lo mismo que cobrar, y ganar en el papel no es lo mismo que tener caja. Mirá por qué puede pasar y qué podés hacer.\n\nSi querés que revisemos tu flujo de caja, agendá tu diagnóstico gratuito en el link de la bio.\n\n💾 Guardá este carrusel.\n\n" + DISCLAIMER + "\n\n#flujodecaja #pymes #finanzasparapymes",
   slides=[
    dict(t="portada", kicker="FLUJO DE CAJA", title="Por qué un negocio que vende [[se queda sin plata]]", sub="Vender no es lo mismo que cobrar"),
    dict(t="problema", kicker="EL PROBLEMA", title="Ganar en el papel [[no es tener caja]].", sub="La rentabilidad mide lo que ganás. La caja mide la plata que realmente entra y sale."),
    dict(t="dato", kicker="DATO 1", n="1", title="Cobrás [[tarde]]", sub="Si le vendés hoy a un cliente que paga en 60 días, tu negocio financia esos 60 días."),
    dict(t="dato", kicker="DATO 2", n="2", title="Pagás [[temprano]]", sub="Si tus proveedores cobran a los 30 días, hay un tramo en el que pagás antes de cobrar."),
    dict(t="dato", kicker="DATO 3", n="3", title="El [[hueco]] de caja", sub="Ejemplo ilustrativo: cobrás a 60 días y pagás a 30. Hay 30 días en los que la plata sale y todavía no entró."),
    dict(t="dato", kicker="DATO 4", n="4", title="Qué [[podés hacer]]", sub="Proyectá tu caja semana a semana, y mirá cuándo entra y cuándo sale cada plata antes de comprometerte."),
    dict(t="dato", kicker="DATO 5", n="5", title="Revisalo [[seguido]]", sub="La caja cambia rápido. Una proyección que se revisa cada semana permite anticipar los problemas."),
    dict(t="cta", kicker="IWEB GLOBAL", title="¿Querés revisar [[tu caja]]?", sub="Agendá tu diagnóstico gratuito en el link de la bio."),
   ]),
}

CARRUSELES[9] = dict(carpeta="09-glosario-financiero", fijado="",
   caption_tiktok="Glosario financiero para dueños de pymes 👇 Margen, markup, flujo de caja, capital de trabajo, punto de equilibrio y costos fijos y variables. 💾 Guardalo para cuando lo necesites.\n\n" + DISCLAIMER + "\n\n#glosario #finanzasparapymes #pymes #emprendedores",
   caption_ig="Glosario financiero para dueños de pymes: 6 términos que conviene tener claros.\n\nMargen, markup, flujo de caja, capital de trabajo, punto de equilibrio y costos fijos y variables.\n\nSi alguno te genera dudas con tu negocio, agendá tu diagnóstico gratuito en el link de la bio.\n\n💾 Guardá este carrusel.\n\n" + DISCLAIMER + "\n\n#finanzasparapymes #pymes #emprendedores",
   slides=[
    dict(t="portada", kicker="GLOSARIO FINANCIERO", title="Glosario para [[dueños de pymes]]", sub="6 términos que conviene tener claros"),
    dict(t="dato", kicker="TÉRMINO 1", n="1", title="[[Margen]]", sub="El porcentaje del precio de venta que te queda después de descontar los costos. Margen = (precio − costo) ÷ precio."),
    dict(t="dato", kicker="TÉRMINO 2", n="2", title="[[Markup]]", sub="El porcentaje que le sumás al costo para llegar al precio. Markup = (precio − costo) ÷ costo."),
    dict(t="dato", kicker="TÉRMINO 3", n="3", title="Flujo de [[caja]]", sub="El movimiento real de la plata que entra y sale de tu negocio en un período."),
    dict(t="dato", kicker="TÉRMINO 4", n="4", title="Capital de [[trabajo]]", sub="La plata que necesitás para seguir operando mientras esperás cobrar."),
    dict(t="dato", kicker="TÉRMINO 5", n="5", title="Punto de [[equilibrio]]", sub="Lo que tenés que vender para cubrir todos tus costos, sin ganar ni perder."),
    dict(t="dato", kicker="TÉRMINO 6", n="6", title="Costos [[fijos y variables]]", sub="Los fijos no cambian con lo que vendés, como el alquiler. Los variables sí, como los materiales."),
    dict(t="cta", kicker="IWEB GLOBAL", title="¿Alguno te [[genera dudas]]?", sub="Agendá tu diagnóstico gratuito en el link de la bio."),
   ])

CARRUSELES[11] = dict(carpeta="11-antes-de-subir-precios", fijado="",
   caption_tiktok="5 preguntas antes de subir tus precios 👇 No subas a ciegas: mirá tus costos, tu margen y tus ventas. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#precios #finanzasparapymes #pymes #emprendedores",
   caption_ig="5 preguntas para hacerte antes de subir tus precios:\n\n1. ¿Subieron mis costos?\n2. ¿Cuál es mi margen hoy?\n3. ¿Cuánto me cuesta no subir?\n4. ¿Cómo se lo comunico a mis clientes?\n5. ¿Qué pasa con mis ventas si subo?\n\nSi querés revisar tus precios con números, agendá tu diagnóstico gratuito en el link de la bio.\n\n💾 Guardá este carrusel.\n\n" + DISCLAIMER + "\n\n#precios #finanzasparapymes #pymes",
   slides=[
    dict(t="portada", kicker="PRECIOS", title="5 preguntas antes de [[subir tus precios]]", sub="No ajustes a ciegas"),
    dict(t="dato", kicker="PREGUNTA 1", n="1", title="¿Subieron [[mis costos]]?", sub="Revisá cuánto te cuesta hoy cada producto o servicio, con todos los costos incluidos."),
    dict(t="dato", kicker="PREGUNTA 2", n="2", title="¿Cuál es [[mi margen]] hoy?", sub="Calculá cuánto te queda de cada venta después de descontar los costos."),
    dict(t="dato", kicker="PREGUNTA 3", n="3", title="¿Cuánto me cuesta [[no subir]]?", sub="Si tus costos suben y tu precio no, tu margen se achica con cada venta."),
    dict(t="dato", kicker="PREGUNTA 4", n="4", title="¿Cómo se lo [[comunico]]?", sub="Pensá cómo vas a explicar el cambio a tus clientes antes de aplicarlo."),
    dict(t="dato", kicker="PREGUNTA 5", n="5", title="¿Qué pasa con [[mis ventas]]?", sub="Estimá cuánto podrías vender de menos y seguir cubriendo tus costos. Ese es tu límite."),
    dict(t="cta", kicker="IWEB GLOBAL", title="¿Revisamos [[tus precios]]?", sub="Agendá tu diagnóstico gratuito en el link de la bio."),
   ])

# Imágenes sueltas (un solo posteo cada una), estilo azul del feed
IMAGENES = {
 3: dict(carpeta="03-llamada-gratuita", tipo="portada",
   kicker="DIAGNÓSTICO GRATUITO", title="La primera llamada es [[gratuita]]", sub="Conocemos tu negocio y te contamos cómo podemos ayudarte. Agendá en iwebglobal.com.ar",
   caption_tiktok="La primera llamada con iWeb Global es gratuita 📞 Contanos de tu negocio y te contamos cómo podemos ayudarte. Agendá en el link de la bio.\n\n" + DISCLAIMER + "\n\n#consultoriafinanciera #pymes #emprendedores",
   caption_ig="La primera llamada con iWeb Global es gratuita.\n\nContanos cómo funciona tu negocio y qué querés lograr, y te contamos cómo podemos ayudarte con tus costos, tu caja y tu planificación.\n\nAgendá tu diagnóstico en el link de la bio.\n\n" + DISCLAIMER + "\n\n#consultoriafinanciera #pymes #emprendedores"),
 8: dict(carpeta="08-punto-de-equilibrio", tipo="problema",
   kicker="PUNTO DE EQUILIBRIO", title="Cuánto tenés que vender para [[no perder plata]]", sub="Punto de equilibrio = costos fijos ÷ margen por unidad. Ejemplo ilustrativo: con costos fijos de 1.000 y un margen de 5 por unidad, necesitás vender 200 unidades.",
   caption_tiktok="Punto de equilibrio: cuánto tenés que vender para no perder plata 👇 Costos fijos ÷ margen por unidad. Ejemplo ilustrativo en la imagen. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#puntodeequilibrio #finanzasparapymes #pymes",
   caption_ig="Punto de equilibrio: cuánto tenés que vender para cubrir todos tus costos.\n\nPunto de equilibrio = costos fijos ÷ margen por unidad.\n\nEjemplo ilustrativo: con costos fijos de 1.000 y un margen de 5 por unidad, necesitás vender 200 unidades.\n\nSi querés calcularlo con los números de tu negocio, agendá tu diagnóstico gratuito en el link de la bio.\n\n💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#puntodeequilibrio #finanzasparapymes #pymes"),
 10: dict(carpeta="10-cuatro-numeros", tipo="problema",
   kicker="CADA SEMANA", title="4 números para [[mirar cada semana]]", sub="Ventas · Costos · Caja disponible · Margen. Si seguís estos cuatro con regularidad, decidís con datos y no a ojo.",
   caption_tiktok="4 números para mirar cada semana en tu negocio 👇 Ventas, costos, caja disponible y margen. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#finanzasparapymes #pymes #emprendedores #gestion",
   caption_ig="4 números para mirar cada semana en tu negocio:\n\n1. Ventas\n2. Costos\n3. Caja disponible\n4. Margen\n\nSi los seguís con regularidad, decidís con datos y no a ojo. Si querés armar tu tablero, agendá tu diagnóstico gratuito en el link de la bio.\n\n💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#finanzasparapymes #pymes #gestion"),
}

# ------------------------------------------------------------------ LinkedIn (página de empresa "iWeb Global")
PERFIL["li_nombre"] = "iWeb Global"
PERFIL["li_tagline"] = "Consultoría financiera y empresarial para pymes y emprendedores de Latinoamérica"
PERFIL["li_acerca"] = ("iWeb Global es una consultoría financiera y empresarial para pymes y emprendedores de Argentina y Latinoamérica. "
    "Ayudamos a entender costos, ordenar la caja y planificar el crecimiento del negocio, a distancia y en español.\n\n"
    "Servicios: diagnóstico financiero y empresarial, costos, precios y rentabilidad, flujo de caja y capital de trabajo, "
    "presupuesto y proyecciones, estrategia y plan de negocios, y gestión y tablero de control.\n\n"
    "La primera llamada es gratuita. Agendá tu diagnóstico en iwebglobal.com.ar.")
PERFIL["li_especialidades"] = "Consultoría financiera, Consultoría empresarial, Flujo de caja, Costos y precios, Presupuesto, Planificación"
PERFIL["li_nota"] = "Se publica desde la página de empresa. El link a la web va en el primer comentario, no en el texto."

PRIMER_COMENTARIO = "Agendá tu diagnóstico gratuito: https://iwebglobal.com.ar"

LINKEDIN = {
 1: "iWeb Global ahora es una consultoría financiera y empresarial.\n\nAyudamos a pymes y emprendedores de Argentina y Latinoamérica a entender sus costos, ordenar su caja y planificar cómo crecer.\n\nTrabajamos a distancia y en español, con seis servicios: diagnóstico, costos y precios, flujo de caja, presupuesto, estrategia y tablero de control.\n\nLa primera llamada es gratuita. El link para agendar está en el primer comentario.\n\n#consultoriafinanciera #pymes #emprendedores",
 2: "Seis servicios para ordenar un negocio.\n\nEn este documento resumimos qué hacemos y qué entregamos en cada uno: diagnóstico financiero y empresarial, costos y precios, flujo de caja, presupuesto, estrategia y tablero de control.\n\nSi estás evaluando por dónde empezar, el diagnóstico es el punto de partida. La primera llamada es gratuita.\n\n¿Cuál de los seis te haría falta hoy?\n\n" + DISCLAIMER + "\n\n#consultoriafinanciera #pymes #gestion",
 3: "La primera llamada con iWeb Global es gratuita.\n\nNos contás cómo funciona tu negocio y qué querés lograr, y te contamos cómo podemos ayudarte con tus costos, tu caja y tu planificación.\n\nEl link para agendar está en el primer comentario.\n\n" + DISCLAIMER + "\n\n#consultoriafinanciera #pymes #emprendedores",
 4: "¿Cómo es un diagnóstico financiero de un negocio?\n\n1. Una llamada gratuita para conocer tu negocio y tus objetivos.\n2. Revisión de ventas, costos y gastos de los últimos meses.\n3. Un informe con dónde estás parado y qué conviene priorizar.\n4. Si querés avanzar, un plan definido en conjunto.\n\nTrabajamos en gestión y planificación. No damos recomendaciones de inversión ni impositivas.\n\nEl link para agendar está en el primer comentario.\n\n" + IA + " " + DISCLAIMER + "\n\n#consultoriafinanciera #pymes #diagnostico",
 5: "Markup y margen no son lo mismo, y confundirlos puede llevarte a fijar precios que no cubren tus gastos.\n\nEjemplo ilustrativo: un producto cuesta 100 y se vende a 150.\n\nMarkup: se suma 50 al costo, es un 50%.\nMargen: de los 150 quedan 50, es un 33%.\n\nAntes de poner un precio, conviene saber cuál de los dos se está calculando.\n\n¿Vos cuál usás para fijar precios?\n\n" + IA + " " + DISCLAIMER + "\n\n#finanzas #precios #pymes",
 6: "Un negocio que vende puede quedarse sin plata.\n\nVender no es lo mismo que cobrar, y ganar en el papel no es lo mismo que tener caja. Si se cobra a 60 días y se paga a 30, hay un tramo en el que la plata sale y todavía no entró.\n\nEn el documento mostramos por qué pasa y qué se puede hacer: proyectar la caja semana a semana y revisarla seguido.\n\n¿Proyectás tu caja o la mirás cuando ya hay un problema?\n\n" + DISCLAIMER + "\n\n#flujodecaja #pymes #finanzas",
 7: "Al fijar un precio, muchos cuentan solo lo que pagaron por el producto o el material.\n\nPero hay otros costos: las comisiones de cobro, el envío, los impuestos y el propio tiempo. Si no se suman, el margen real es menor al que se cree.\n\nUn ejercicio simple: listar todo lo que se gasta para vender una unidad, sumarlo y recién ahí fijar el precio.\n\n¿Qué costo se te suele olvidar a vos?\n\n" + IA + " " + DISCLAIMER + "\n\n#costos #precios #pymes",
 8: "Punto de equilibrio: cuánto hay que vender para no perder plata.\n\nPunto de equilibrio = costos fijos ÷ margen por unidad.\n\nEjemplo ilustrativo: con costos fijos de 1.000 y un margen de 5 por unidad, hay que vender 200 unidades para cubrir todos los costos.\n\n¿Conocés el punto de equilibrio de tu negocio?\n\n" + DISCLAIMER + "\n\n#puntodeequilibrio #finanzas #pymes",
 9: "Glosario financiero para dueños de pymes.\n\nSeis términos que conviene tener claros: margen, markup, flujo de caja, capital de trabajo, punto de equilibrio, y costos fijos y variables. Está en el documento adjunto, para guardar.\n\n¿Qué término sumarías?\n\n" + DISCLAIMER + "\n\n#finanzas #pymes #gestion",
 10: "Cuatro números para mirar cada semana en un negocio: ventas, costos, caja disponible y margen.\n\nSi se siguen con regularidad, las decisiones se toman con datos y no a ojo.\n\n¿Cuáles seguís vos?\n\n" + DISCLAIMER + "\n\n#gestion #finanzas #pymes",
 11: "Antes de subir los precios, cinco preguntas:\n\n1. ¿Subieron mis costos?\n2. ¿Cuál es mi margen hoy?\n3. ¿Cuánto me cuesta no subir?\n4. ¿Cómo se lo comunico a mis clientes?\n5. ¿Qué pasa con mis ventas si subo?\n\nEstán desarrolladas en el documento adjunto.\n\n" + DISCLAIMER + "\n\n#precios #pymes #finanzas",
}


# ---------------------------------------------------------------------------------------------
# Carruseles 12 a 17: ángulos distintos a los ya publicados (no repiten margen, caja, precios ni glosario)
# ---------------------------------------------------------------------------------------------
_CTA = lambda t, s="Agendá tu diagnóstico gratuito en el link de la bio.": dict(t="cta", kicker="IWEB GLOBAL", title=t, sub=s)
_D = lambda k, n, t, s: dict(t="dato", kicker=f"{k} {n}", n=str(n), title=t, sub=s)

CARRUSELES[12] = dict(carpeta="12-cinco-mitos", fijado="",
   caption_tiktok="5 mitos financieros que frenan a una pyme 👇 ¿Cuál creías vos? 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#mitos #finanzasparapymes #pymes #emprendedores",
   caption_ig="5 mitos financieros que frenan a una pyme:\n\n1. «Si vendo mucho, me va bien»\n2. «Después ordeno los números»\n3. «Mi contador ya se ocupa de todo»\n4. «Crecer es vender más»\n5. «Mi plata y la del negocio son la misma»\n\n¿Cuál creías vos? Contanos en los comentarios.\n\nSi querés ordenar tus números, la primera llamada es gratuita: agendá en el link de la bio.\n\n" + DISCLAIMER + "\n\n#mitos #finanzasparapymes #pymes #emprendedores #consultoriafinanciera",
   slides=[
    dict(t="portada", kicker="MITOS", title="5 mitos financieros que [[frenan a tu pyme]]", sub="¿Cuál creías vos?"),
    _D("MITO", 1, "«Si vendo mucho, [[me va bien]]»", "Vender mucho no asegura ganar. Si los costos o los cobros no cierran, podés tener ventas altas y poca plata."),
    _D("MITO", 2, "«Después [[ordeno]] los números»", "Cuanto más crece el negocio, más cuesta ordenarlo. Empezar con una planilla simple ya ayuda."),
    _D("MITO", 3, "«Mi contador se [[ocupa de todo]]»", "En general, el contador se ocupa de lo contable e impositivo. Los precios, la caja y las decisiones del día a día son tuyos."),
    _D("MITO", 4, "«Crecer es [[vender más]]»", "Vender más con el mismo margen puede ser trabajar más por lo mismo. Crecer bien es mejorar lo que te queda."),
    _D("MITO", 5, "«Mi plata y la del negocio [[son la misma]]»", "Si las mezclás, no sabés cuánto gana el negocio. Separalas, aunque sea con una cuenta aparte."),
    _CTA("¿Querés [[ordenar tus números]]?"),
   ])

CARRUSELES[13] = dict(carpeta="13-pagarte-como-dueno", fijado="",
   caption_tiktok="Cómo pagarte como dueño sin ahogar tu negocio 👇 4 pasos simples. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#emprendedores #pymes #finanzasparapymes #dueños",
   caption_ig="¿Cuánto te llevás del negocio? Si no lo tenés definido, es difícil saber cuánto gana realmente.\n\n4 pasos para pagarte como dueño sin ahogar tu negocio:\n\n1. Abrí una cuenta separada\n2. Definí un monto fijo de retiro\n3. Primero cubrí los costos del negocio\n4. Revisalo todos los meses\n\nSi querés ayuda para armarlo, la primera llamada es gratuita: agendá en el link de la bio.\n\n" + DISCLAIMER + "\n\n#emprendedores #pymes #finanzasparapymes #consultoriafinanciera",
   slides=[
    dict(t="portada", kicker="PARA DUEÑOS", title="Cómo pagarte [[sin ahogar]] tu negocio", sub="4 pasos simples"),
    dict(t="problema", kicker="EL PROBLEMA", title="Si no sabés cuánto te llevás, [[no sabés cuánto gana]] el negocio.", sub="Sacar plata cuando hace falta mezcla tus gastos personales con los del negocio."),
    _D("PASO", 1, "Abrí una [[cuenta separada]]", "Que el negocio tenga su propia cuenta. Es el primer paso para ver sus números reales."),
    _D("PASO", 2, "Definí un [[monto fijo]]", "Elegí cuánto te retirás cada mes, según lo que el negocio puede sostener."),
    _D("PASO", 3, "Primero, [[los costos]]", "Cubrí los costos del negocio y después tu retiro. Si no alcanza, es una señal para revisar precios o gastos."),
    _D("PASO", 4, "Revisalo [[cada mes]]", "Compará lo que entró, lo que gastó el negocio y lo que te retiraste. Ajustá el monto si hace falta."),
    _CTA("¿Armamos [[tu esquema]]?"),
   ])

CARRUSELES[14] = dict(carpeta="14-costo-de-reposicion", fijado="",
   caption_tiktok="Si vendés al precio de lo que te costó, podés estar perdiendo plata 👇 Mirá el costo de reposición. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#precios #inflacion #finanzasparapymes #pymes",
   caption_ig="Cuando los precios suben, vender al valor de lo que pagaste puede hacer que no te alcance para volver a comprar.\n\nEse es el costo de reposición: lo que cuesta reponer hoy lo que vendiste.\n\nEjemplo ilustrativo: comprás a 100, vendés a 130 y, cuando repones, ya cuesta 120. De los 30 que creías ganar, quedan 10.\n\nSi querés revisar tus costos, agendá tu diagnóstico gratuito en el link de la bio.\n\n" + DISCLAIMER + "\n\n#precios #finanzasparapymes #pymes #emprendedores #consultoriafinanciera",
   slides=[
    dict(t="portada", kicker="PRECIOS", title="Vender al precio de lo que te costó [[te hace perder]]", sub="Costo de reposición"),
    dict(t="problema", kicker="EL PROBLEMA", title="Reponer hoy puede costar [[más que lo que pagaste]].", sub="Cuando los costos suben, el precio con el que comprabas ya no es el que pagás cuando volvés a comprar."),
    _D("IDEA", 1, "El [[costo de reposición]]", "Es lo que cuesta volver a comprar hoy lo que vendiste hoy. Es el costo que importa para fijar el precio."),
    _D("IDEA", 2, "Un [[ejemplo]]", "Ejemplo ilustrativo: comprás a 100 y vendés a 130. Al reponer, ya cuesta 120. De los 30 que creías ganar, quedan 10."),
    _D("IDEA", 3, "Actualizá [[tus costos]]", "Revisá con frecuencia lo que pagás a tus proveedores, y no el costo de la última compra."),
    _D("IDEA", 4, "Que tu precio [[incluya reponer]]", "Un buen precio cubre los costos de hoy, tus gastos y deja margen para volver a comprar."),
    _CTA("¿Revisamos [[tus costos]]?"),
   ])

CARRUSELES[15] = dict(carpeta="15-clientes-que-cuestan", fijado="",
   caption_tiktok="No todos tus clientes te dejan ganancia 👇 5 señales para revisarlo. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#rentabilidad #clientes #pymes #finanzasparapymes",
   caption_ig="Vender a un cliente no siempre es ganar con ese cliente.\n\n4 señales de un cliente que puede costarte más de lo que parece:\n\n1. Pide descuentos todo el tiempo\n2. Paga tarde\n3. Pide muchos ajustes\n4. Compra poco para el tiempo que lleva\n\nMirá la ganancia por cliente, no solo cuánto compra.\n\nSi querés revisarlo con tus números, agendá tu diagnóstico gratuito en el link de la bio.\n\n" + DISCLAIMER + "\n\n#rentabilidad #clientes #pymes #finanzasparapymes #consultoriafinanciera",
   slides=[
    dict(t="portada", kicker="RENTABILIDAD", title="No todos tus clientes [[te dejan ganancia]]", sub="4 señales para revisarlo"),
    dict(t="problema", kicker="EL PROBLEMA", title="Vender a un cliente no es lo mismo que [[ganar con ese cliente]].", sub="Lo que importa es lo que queda después de los costos y del tiempo que llevó atenderlo."),
    _D("SEÑAL", 1, "Pide [[descuentos]] siempre", "Cada descuento baja tu margen. Si se repite, el precio que le cobrás ya no es el que calculaste."),
    _D("SEÑAL", 2, "Paga [[tarde]]", "Mientras esperás cobrar, vos financiás la operación. Eso también tiene un costo."),
    _D("SEÑAL", 3, "Pide [[muchos ajustes]]", "Tu tiempo es un costo. Si cada trabajo lleva el doble de lo previsto, la ganancia se achica."),
    _D("SEÑAL", 4, "Compra poco, [[lleva mucho]]", "Comparalo con tus mejores clientes. A veces el que más tiempo lleva es el que menos deja."),
    dict(t="problema", kicker="QUÉ HACER", title="Mirá la ganancia [[por cliente]].", sub="Después decidí: ajustar el precio, cambiar las condiciones de cobro o dejar de ofrecer ese servicio."),
    _CTA("¿Revisamos [[tu rentabilidad]]?"),
   ])

CARRUSELES[16] = dict(carpeta="16-antes-de-pedir-plata", fijado="",
   caption_tiktok="5 preguntas antes de pedir plata prestada para tu negocio 👇 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#financiamiento #pymes #emprendedores #finanzasparapymes",
   caption_ig="5 preguntas para hacerte antes de pedir plata prestada para tu negocio:\n\n1. ¿Para qué la necesito, exactamente?\n2. ¿Con qué ingresos la voy a devolver?\n3. ¿Cuánto me cuesta en total, y no solo la cuota?\n4. ¿Qué pasa si vendo menos de lo previsto?\n5. ¿Hay otra alternativa?\n\nSi querés pensarlo con tus números, la primera llamada es gratuita: agendá en el link de la bio.\n\n" + DISCLAIMER + "\n\n#financiamiento #pymes #emprendedores #finanzasparapymes #consultoriafinanciera",
   slides=[
    dict(t="portada", kicker="FINANCIAMIENTO", title="5 preguntas antes de [[pedir plata prestada]]", sub="Para tu negocio"),
    _D("PREGUNTA", 1, "¿Para qué la necesito, [[exactamente]]?", "Definí el destino y el monto. Pedir de más o sin un fin claro suele salir caro."),
    _D("PREGUNTA", 2, "¿Con qué ingresos [[la devuelvo]]?", "Pensá de dónde va a salir cada cuota, mes a mes, y no solo el día que te aprueban."),
    _D("PREGUNTA", 3, "¿Cuánto me cuesta [[en total]]?", "Mirá todo lo que vas a pagar, con intereses y gastos, y no solo el valor de la cuota."),
    _D("PREGUNTA", 4, "¿Y si [[vendo menos]]?", "Probá un escenario más flojo. ¿Podrías seguir pagando?"),
    _D("PREGUNTA", 5, "¿Hay [[otra alternativa]]?", "A veces ordenar la caja o cambiar los plazos de cobro resuelve parte del problema."),
    _CTA("¿Lo pensamos [[con tus números]]?"),
   ])

CARRUSELES[17] = dict(carpeta="17-negocio-sin-vos", fijado="",
   caption_tiktok="¿Tu negocio no funciona sin vos? 👇 5 pasos para dejar de ser el cuello de botella. 💾 Guardalo.\n\n" + DISCLAIMER + "\n\n#emprendedores #pymes #gestion #negocios",
   caption_ig="Si tu negocio se frena cuando vos no estás, tenés un cuello de botella: vos.\n\n5 pasos para empezar a ordenarlo:\n\n1. Anotá lo que hacés cada semana\n2. Marcá lo que se repite\n3. Escribí el paso a paso\n4. Delegá una tarea a la vez\n5. Mirá 3 indicadores\n\nSi querés ayuda para armar el orden de tu negocio, la primera llamada es gratuita: agendá en el link de la bio.\n\n" + DISCLAIMER + "\n\n#emprendedores #pymes #gestion #consultoriaempresarial",
   slides=[
    dict(t="portada", kicker="GESTIÓN", title="Si tu negocio [[no funciona sin vos]]", sub="5 pasos para dejar de ser el cuello de botella"),
    _D("PASO", 1, "Anotá lo que [[hacés]]", "Durante una semana, listá todas las tareas que hacés, desde las grandes hasta las chicas."),
    _D("PASO", 2, "Marcá lo que [[se repite]]", "Lo que hacés siempre igual es lo primero que se puede ordenar."),
    _D("PASO", 3, "Escribí el [[paso a paso]]", "Una lista corta de pasos para cada tarea. Si alguien más la sigue, tiene que salir parecido."),
    _D("PASO", 4, "Delegá [[una a la vez]]", "Empezá por una tarea simple, revisá cómo sale y recién ahí sumá otra."),
    _D("PASO", 5, "Mirá [[3 indicadores]]", "Elegí tres números simples, como ventas, caja y tiempo de entrega, y revisalos todas las semanas."),
    _CTA("¿Armamos [[el orden]] de tu negocio?"),
   ])

CALENDARIO += [
    (12, "2027-01-11", "Lun", "08:00", "Carrusel", "Orden y control", "5 mitos financieros que frenan a una pyme"),
    (13, "2027-01-13", "Mié", "08:00", "Carrusel", "Orden y control", "Cómo pagarte como dueño sin ahogar tu negocio"),
    (14, "2027-01-15", "Vie", "08:00", "Carrusel", "Precios y rentabilidad", "Vender al precio de lo que te costó te hace perder"),
    (15, "2027-01-18", "Lun", "08:00", "Carrusel", "Precios y rentabilidad", "No todos tus clientes te dejan ganancia"),
    (16, "2027-01-20", "Mié", "08:00", "Carrusel", "Presupuesto y planificación", "5 preguntas antes de pedir plata prestada"),
    (17, "2027-01-22", "Vie", "08:00", "Carrusel", "Orden y control", "Si tu negocio no funciona sin vos"),
]

LINKEDIN.update({
 12: "Cinco mitos financieros que frenan a una pyme:\n\n1. «Si vendo mucho, me va bien»\n2. «Después ordeno los números»\n3. «Mi contador se ocupa de todo»\n4. «Crecer es vender más»\n5. «Mi plata y la del negocio son la misma»\n\nEstán explicados en el documento adjunto.\n\n¿Cuál escuchás más seguido?\n\n" + DISCLAIMER + "\n\n#finanzas #pymes #emprendedores #consultoriafinanciera",
 13: "¿Cuánto se lleva el dueño del negocio? Si no está definido, es difícil saber cuánto gana realmente la empresa.\n\nCuatro pasos: una cuenta separada, un monto fijo de retiro, cubrir primero los costos del negocio y revisarlo todos los meses.\n\nEl detalle está en el documento adjunto.\n\n" + DISCLAIMER + "\n\n#pymes #emprendedores #finanzas #gestion",
 14: "Cuando los costos suben, vender al valor de lo que se pagó puede no alcanzar para volver a comprar.\n\nEse es el costo de reposición: lo que cuesta reponer hoy lo que se vendió.\n\nEjemplo ilustrativo: se compra a 100, se vende a 130 y, al reponer, ya cuesta 120. De los 30 que parecían ganancia, quedan 10.\n\n" + DISCLAIMER + "\n\n#precios #pymes #finanzas #costos",
 15: "Vender a un cliente no siempre es ganar con ese cliente.\n\nCuatro señales para revisar: pide descuentos seguido, paga tarde, pide muchos ajustes o compra poco para el tiempo que lleva atenderlo.\n\nConviene mirar la ganancia por cliente y no solo cuánto compra.\n\n" + DISCLAIMER + "\n\n#rentabilidad #pymes #clientes #finanzas",
 16: "Cinco preguntas antes de pedir plata prestada para un negocio:\n\n1. ¿Para qué la necesito, exactamente?\n2. ¿Con qué ingresos la voy a devolver?\n3. ¿Cuánto me cuesta en total, y no solo la cuota?\n4. ¿Qué pasa si vendo menos de lo previsto?\n5. ¿Hay otra alternativa?\n\nEstán desarrolladas en el documento adjunto.\n\n" + DISCLAIMER + "\n\n#financiamiento #pymes #emprendedores #finanzas",
 17: "Si un negocio se frena cuando el dueño no está, el dueño es el cuello de botella.\n\nCinco pasos para empezar a ordenarlo: anotar lo que se hace, marcar lo que se repite, escribir el paso a paso, delegar una tarea a la vez y seguir tres indicadores.\n\n" + DISCLAIMER + "\n\n#gestion #pymes #emprendedores #consultoriaempresarial",
})

PERFIL.update(
    ig_bio="Consultoría financiera y empresarial 📊\nNúmeros claros para decidir mejor\nPymes y emprendedores · Argentina y LatAm\nPrimera llamada gratis 👇",
    tt_bio="Consultoría financiera y empresarial para pymes. 1ª llamada gratis 👇",
    fb_intro="Consultoría financiera y empresarial para pymes y emprendedores. Primera llamada gratis.",
    li_tagline="Consultoría financiera y empresarial para pymes y emprendedores de Argentina y Latinoamérica | Costos, caja, presupuesto y estrategia | Primera llamada gratuita",
)
