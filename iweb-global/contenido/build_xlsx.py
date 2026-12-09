# Genera el calendario de iWeb Global (xlsx) desde contenido.py. Uso: python3 build_xlsx.py
import pathlib, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from contenido import PIEZAS, PALABRAS_CLAVE, CTA_REGLAS

OUT = HERE.parent / "calendario-contenido-iweb-global.xlsx"
DARK, GOLD, SOFT, GREY = "111114", "D4AF37", "F6F1E3", "EDEDED"
thin = Side(style="thin", color="CCCCCC")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")
wb = Workbook()


def sheet(ws, headers, rows, widths, freeze="A2"):
    ws.append(headers)
    for r in rows:
        ws.append(r)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font, cell.fill = Font(bold=True, color=GOLD), PatternFill("solid", fgColor=DARK)
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = border
        ws.column_dimensions[get_column_letter(c)].width = widths[c - 1]
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
        for cell in row:
            cell.alignment, cell.border = wrap, border
    ws.row_dimensions[1].height = 34
    ws.freeze_panes = freeze


# ------------------------------------------------------------------ Calendario
ws = wb.active
ws.title = "Calendario"
H = ["#", "Sem.", "Fecha", "Día", "Hora (ARG)", "Plataforma", "Formato", "Quién", "Fijar", "Tipo", "Ángulo",
     "Público", "Gancho / portada", "Alternativas", "Estructura del guion", "CTA", "Palabra clave",
     "Texto del CTA", "Caption", "TikTok / reciclaje", "Planos y material", "Avisos", "Recurso a crear", "Estado"]
R = []
for p in PIEZAS:
    es_carr = p["formato"] == "Carrusel"
    plataforma = "Instagram (+ TikTok foto-carrusel)" if es_carr else "Instagram + TikTok"
    tiktok = "Subir como foto-carrusel con música de fondo." if es_carr else "Mismo video, sin marca de agua."
    canal, kw, texto = p["cta"]
    R.append([p["id"], p["semana"], p["fecha"], p["dia"], p["hora"], plataforma, p["formato"], p["quien"], p["pin"],
              p["tipo"], p["titulo"], p["publico"], p["hooks"][0], " | ".join(p["hooks"][1:]), p["estructura"],
              canal, kw, texto, p["caption"], tiktok, " · ".join(p["broll"]), p["aviso"], p["recurso"], "Pendiente"])
sheet(ws, H, R, [4, 5, 11, 6, 8, 20, 18, 16, 18, 14, 34, 28, 40, 44, 34, 18, 14, 40, 58, 28, 40, 40, 30, 11], freeze="D2")
dv = DataValidation(type="list", formula1='"Pendiente,Guion listo,Grabado,Editado,Publicado"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f"X2:X{ws.max_row}")
for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
    fmt = row[6].value or ""
    color = SOFT if "Carrusel" in fmt else ("FFFFFF" if "hablando" in fmt else GREY)
    for c in row[:10]:
        c.fill = PatternFill("solid", fgColor=color)
    if row[8].value:
        row[8].fill = PatternFill("solid", fgColor=GOLD)
        row[8].font = Font(bold=True)
    ws.row_dimensions[row[0].row].height = 150

# ------------------------------------------------------------------ Fijados
ws2 = wb.create_sheet("Posteos fijados")
sheet(ws2, ["Posición", "Contenido", "Cuándo", "Quién", "Estado"], [
    [1, "Quiénes somos (reel de los dos)", "Lunes 14/12, primera publicación", "Nahuel + Axel", "Fijar apenas se publique"],
    [2, "Cómo podemos ayudarte (carrusel)", "Martes 15/12", "Sin cara; foto de los dos en la portada", "Fijar apenas se publique"],
    [3, "Caso de testimonio", "Cuando exista un cliente real", "El cliente", "Hasta entonces, fijar el reel 'Cómo trabajamos un pedido de principio a fin' (3/1)"],
], [10, 44, 36, 36, 60])

# ------------------------------------------------------------------ Palabras clave
ws3 = wb.create_sheet("Palabras clave y CTA")
sheet(ws3, ["Palabra clave", "Qué hacemos cuando la reciben"], [list(x) for x in PALABRAS_CLAVE], [18, 90])
r0 = ws3.max_row + 2
ws3.cell(row=r0, column=1, value="Situación").font = Font(bold=True)
ws3.cell(row=r0, column=2, value="Mejor CTA y por qué").font = Font(bold=True)
for i, (a, b, c) in enumerate(CTA_REGLAS, start=1):
    ws3.cell(row=r0 + i, column=1, value=a).alignment = wrap
    ws3.cell(row=r0 + i, column=2, value=f"{b}. {c}").alignment = wrap

# ------------------------------------------------------------------ Ángulos
ws4 = wb.create_sheet("Ángulos ganadores")
usados = {1: "Presentación", 2: "Cómo ayudamos", 3: "Elegir proveedor", 4: "Courier vs carga", 5: "Costo real",
          6: "Año Nuevo Chino", 7: "Para quién es", 8: "Checklist", 9: "Objeción 'solo grandes'", 10: "Línea de tiempo",
          11: "Cómo trabajamos", 12: "Señales de alerta", 13: "Control de calidad", 14: "Muestra a pedido", 15: "Caja", 16: "Datos para cotizar"}
filas = [[v, f"Publicación #{k} del {PIEZAS[k-1]['fecha']}"] for k, v in usados.items()]
filas += [["Incoterms (FOB, EXW, CIF) para volumen", "Banco: próximo mes"],
          ["Marca propia con 500 a 1.000 unidades", "Banco: próximo mes"],
          ["Productos que requieren certificaciones", "Banco: próximo mes"],
          ["Cómo comparar dos cotizaciones", "Banco: próximo mes"],
          ["Pagar por adelantado: cuánto y cuándo", "Banco: definir primero la política de pago"],
          ["Consolidar varios proveedores en un envío", "Banco: próximo mes"],
          ["Tipo de cambio y margen en pedidos recurrentes", "Banco: próximo mes"],
          ["Caso de testimonio real", "Cuando exista el primero"]]
sheet(ws4, ["Ángulo", "Estado"], filas, [52, 52])

# ------------------------------------------------------------------ Historias
ws5 = wb.create_sheet("Historias y engagement")
sheet(ws5, ["Día", "Historia", "Frames", "Nota"], [
    ["Lunes", "Caja de preguntas: '¿Qué querés importar?'", "3 a 5", "Responder en las historias del martes"],
    ["Martes", "Encuesta: courier o carga", "3", "Mostrar el resultado el miércoles"],
    ["Miércoles", "B-roll del equipo en China o del depósito", "3", "Con texto corto"],
    ["Jueves", "Compartir la publicación de la semana", "3", "Con link a la web o al chat"],
    ["Viernes", "Una pregunta frecuente respondida en cámara (Nahuel o Axel)", "3 a 5", "Salen de los mensajes recibidos"],
    ["Sábado", "Producto del catálogo del momento", "3", "Sin precios: 'consultá la cotización'"],
    ["Domingo", "Adelanto de la semana", "3", "Prepara el lunes"],
    ["Todos los días", "Ronda de engagement de 20 minutos antes de publicar", "10 cuentas", "5 de alcance, 3 pares, 2 compradores potenciales. Comentar sin vender."],
], [16, 60, 12, 56])

# ------------------------------------------------------------------ Grabación
ws6 = wb.create_sheet("Plan de grabación")
sheet(ws6, ["Qué", "Cómo", "Qué cubre", "Notas"], [
    ["Sesión A: reels hablados (1 mañana)", "Nahuel graba #6 y #12 en solitario. Axel graba #4, #9 y #15 en solitario. Los dos graban juntos #1 y #11. Vertical 9:16, 1080x1920, luz natural de frente, vestuario liso.", "Reels hablados de las 4 semanas", "Tres tomas por reel. Leer el gancho dos veces. Cambiar de plano en cada frase."],
    ["Sesión B: voz en off y B-roll (1 tarde)", "Nahuel graba la voz de #3 y #14. Axel graba la voz de #8. Pantalla de búsquedas, muestras, cajas, etiquetas y documentos con datos tapados.", "Reels B-roll", "No mostrar datos de terceros ni precios reales."],
    ["Pedido al equipo en China", "Pedirles 10 clips verticales de 5 a 10 segundos: depósito, inspección, carga, camión, puerto.", "B-roll de proceso", "Con permiso de quien aparezca. Sin logos de terceros."],
    ["Material que falta", "Se completa con imágenes de stock o generadas, marcadas como ilustrativas.", "Rellenos", "Avisar 'imagen ilustrativa' en el texto."],
    ["Carruseles", "Diseño 1080x1350, fondo carbón con detalle dorado, tipografía grande legible en miniatura. Portada de 6 palabras o menos.", "6 carruseles", "En el #2, foto de Nahuel y Axel en la portada."],
    ["Roles de cada uno", "Completar qué experiencia o especialidad aporta cada uno, para elegir en qué temas habla quién. Hoy se repartieron para alternar.", "Todos", "Pendiente de confirmar."],
], [38, 78, 34, 50])

# ------------------------------------------------------------------ Competencia
ws7 = wb.create_sheet("Competencia")
sheet(ws7, ["Competidor", "Qué hace", "Qué hace bien en contenido", "Qué aprender", "Límites"], [
    ["Chinalat (china-lat.net)", "Agente de compras y logística China-Argentina/Uruguay", "15 testimonios en video, guía educativa, curso propio, WhatsApp con mensaje armado, doble destino, chat en el sitio", "Prueba social en video y educación gratis", "Seguidores no verificados. Instagram según su sitio: chinalatimportaciones"],
    ["Aerocargo", "Carga China-Argentina para pymes", "Notas en medios, precio por kilo y plazo declarados", "Precio y plazo concretos", "Cifras publicitarias, no verificadas"],
    ["Aerobox", "Courier de compras en el exterior", "Compras centralizadas en Miami", "Simpleza", "No es agente de compras en China"],
    ["Cómo verificar seguidores y formatos", "Abrir cada perfil, anotar seguidores, los 9 posts con más interacción, formato y gancho.", "Pasar 5 cuentas y se analizan con el método de ig-viral.", "", "Instagram no se puede consultar desde acá."],
], [34, 40, 62, 36, 50])

# ------------------------------------------------------------------ Reglas
ws8 = wb.create_sheet("Reglas y pendientes")
sheet(ws8, ["Tema", "Regla", "Estado"], [
    ["Palabra 'licencia'", "No usar 'tenemos licencia' ni 'sin permiso' hasta que un despachante confirme la redacción exacta. Decir 'importamos por vos' o 'gestionamos tu importación'.", "Pendiente de confirmar"],
    ["Razón social y CUIT", "Mostrar el nombre legal exacto en perfil, web y anuncios. Confirmar si es 'iWeb Global S.A.'.", "Pendiente de confirmar"],
    ["Año Nuevo Chino", "La fecha del 6/2/2027 salió de una sola fuente. Confirmar fecha y ventanas con proveedores.", "Verificar antes de publicar"],
    ["Límites del courier", "Las fuentes dan cifras distintas. No citar cifras.", "Verificar con despachante"],
    ["Testimonios", "Solo casos reales con permiso por escrito. Hasta entonces, proceso y educación.", "Regla fija"],
    ["Promesas", "Sin 'garantizado', 'el mejor precio', 'sin riesgo' ni ganancias aseguradas.", "Regla fija"],
    ["Ejemplos con números", "Marcarlos como 'ejemplo ilustrativo' y mostrar la cuenta.", "Regla fija"],
    ["Contenido sobre caja", "General, no asesoramiento financiero personalizado.", "Regla fija"],
    ["Anuncios", "Antes de promocionar un post, pasarlo por la política de Meta y de TikTok. Los datos del negocio deben coincidir con la web.", "Antes de pautar"],
], [30, 110, 28])

wb.save(OUT)
print("OK", OUT, len(PIEZAS), "piezas")
