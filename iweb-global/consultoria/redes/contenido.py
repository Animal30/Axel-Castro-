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
