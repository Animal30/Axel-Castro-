# Página de Facebook de Nate: textos listos para pegar + embudo

Página: Macro Nutrition Coach (106996395596094). Textos en inglés (es lo que ven los clientes).
Todo el embudo apunta a una sola acción: **mandar un mensaje con la palabra CHECK-IN**. Es la misma palabra de la campaña de DMs y de los anuncios.

## 1. Cover photo

Archivo: `Nate_Facebook_Cover_1640x924.png` (1640 x 924, el tamaño que recomienda Facebook).
El texto y el logo están dentro de la franja central (1640 x 624), que se ve completa en compu y en celular.
Para cambiar algo: editar `cover.html` y correr `node shot.js` desde esta carpeta.

## 2. Bio (máximo 101 caracteres)

```
Helping busy adults lose fat without giving up the food they love. 1:1 online coaching. Apply below
```
(99 caracteres)

## 3. Details

| Campo | Qué poner |
|---|---|
| Category | Coach + Health & Wellness Website. No usar "Nutritionist" ni "Dietitian": son títulos con licencia en EE. UU. |
| Address | No poner dirección. En **Service area** poner Tampa, FL, y en la bio aclarar que es online |
| Phone / WhatsApp | El de Nate, solo si va a atender. Si no, dejarlo vacío: todo entra por Messenger |
| Email | El email de trabajo de Nate |
| Hours | "Hours: Mon–Fri 9 AM – 6 PM" (horario en que responde mensajes) |
| Price range | $$$ |
| Services | Las 3 de abajo |

**Services** (sin precio: el precio se da en la llamada)

1. **Foundation · 12 weeks.** Custom nutrition plan, weekly check-ins with written feedback, messaging Mon–Fri.
2. **Transformation · 16 weeks.** Everything in Foundation plus a 1:1 call every 2 weeks and personal video feedback on every check-in.
3. **Elite VIP · 6 months.** Weekly 1:1 calls, same-day replies, custom menus and recipes.

## 4. Links y botón

- **Botón de acción:** "Send message" (no "Learn more"). Es el que menos fricción tiene.
- **Link:** que vaya directo al formulario para aplicar (`natevelazquez.com/apply` o el que corresponda), no a la home.

## 5. Respuestas automáticas en Messenger (Meta Business Suite → Inbox → Automations)

**Instant reply** (al primer mensaje):
```
Hey! Thanks for reaching out. Type CHECK-IN and I'll send you 3 quick questions to see if coaching is a fit. I personally reply within 24 hours. - Nate
```

**Keyword "CHECK-IN"** (y variantes: checkin, check in):
```
Love it. 3 quick questions:
1. What's your main goal right now?
2. What's gotten in the way when you tried before?
3. What does a normal day of eating look like for you?
Answer here and I'll get back to you within 24 hours to set up a quick call.
```

**FAQ** (preguntas frecuentes, botones del chat): "How does coaching work?", "Do I have to give up foods I like?", "Is it online?". Cada una contesta en 2 líneas y termina con "Type CHECK-IN to apply."

## 6. Posteos fijados en Facebook

Fijar el **testimonio de Sabita** arriba de todo apenas esté editado (los mismos reels de `../pinned-posts/`).

## 7. El embudo

```
Anuncio / reel / posteo
   -> Perfil (cover + bio + testimonio fijado dicen lo mismo)
   -> Mensaje con "CHECK-IN" (respuesta automática con 3 preguntas)
   -> Nate responde en menos de 24 h y agenda la llamada
   -> Llamada de venta (04-script-llamada-de-venta.md)
   -> Paquete (07-paquetes-y-propuesta.md)
```

**Retargeting (para convertir seguidores en consultas):** hoy todos los anuncios excluyen a los seguidores, porque Nahuel lo pidió para alcance y engagement.
Falta una campaña chica que haga lo contrario: mostrarles a los seguidores y a quienes interactuaron en los últimos 60 días el testimonio de Sabita y el video de Willpower, con el formulario o el botón de mensaje. Se crea pausada y se activa solo cuando Nahuel confirme.
