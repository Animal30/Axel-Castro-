# CarMax Automotores · Catálogo del sitio (30/11/2026)

Proyecto Lovable "Car Max Automotores" `a5694234-c8a0-491a-ae4a-3123372a2949` (dominio carmaxcordoba.com). Los cambios están en el preview. **No se publicó.**

## Qué se hizo
- Se sacaron los 6 autos de ejemplo (SW4, Stepway, Silverado, Amarok Highline, Toro, Tracker) y sus fotos.
- `Product` ahora tiene `images: string[]`. La primera foto es la portada de la tarjeta y la primera del detalle. El detalle tiene galería con miniaturas, flechas y deslizamiento.
- Se sacó el bloque "Aplicaciones" (era texto inventado). Las pestañas solo muestran categorías con autos (hoy: Todos, SUVs, Pickups).
- Datos de cada ficha: solo los de la planilla "STOCK GONCHO" (año, km, color, combustible). Sin precio, sin financiación, sin afirmaciones de estado.

## Autos cargados (en este orden)
| # | Auto | Fotos | Portada (frente) |
|---|---|---|---|
| 1 | Citroën C4 Cactus THP 2019 | 6 | 01 |
| 2 | VW Nivus Highline 2020 | 9 | 01 |
| 3 | VW Amarok Cabina Simple 2016 | 10 | 01 |
| 4 | Fiat Strada Working D-C 2013 | 10 | 01 |
| 5 | VW Saveiro Cabina Extendida 2013 | 10 | 01 |
| 6 | VW Amarok Highline 4x4 2015 | 7 | 01 |
| 7 | Toyota Hilux SRV 3.0 4x4 2010 | 10 | 01 |
| 8 | Chevrolet Trailblazer Premier 2.8 2022 | 7 | 01 |

Fotos de origen: Drive `Website ` (`1RRETdKXc3K_z5f5XeT_kzfJPooMy0NwU`) y `Catálogo ` (`1O8DAH-BkCtxsefJdlrsP264S9vXOWhXo`). Se pasaron a JPEG de 1000 px de ancho y se sacaron las repetidas. Ninguna foto es de frente puro en todos los autos: se eligió la más frontal y cercana.

## Dudas a confirmar con Nahuel / CarMax
1. **Hilux:** la carpeta "Toyota Hilux 3.0 4x4" tiene 4 fotos de una Hilux de generación nueva con caja manual. La planilla dice SRV 3.0 4x4 MT 2010 (generación vieja). Se cargó la de generación vieja (fotos IMG_3548 a 3557). Las 4 fotos de la nueva no se usaron, porque no coincide con ninguna fila de la planilla (la SRV 2.8 AT 2018 es automática).
2. **Amarok Highline dorada** (IMG_3541 a 3547): no estaba en ninguna carpeta de auto. Se asignó a la fila "Amarok Highline 4x4 MT 2015 dorado" por color, caja manual y cuero.
3. **Nivus:** la planilla dice "115,OOO" (letras O). Se cargó 115.000 km.
4. **Hilux SRV 2.8 AT:** la planilla dice año "2918". No se cargó; falta confirmar 2018.
5. Autos de consigna cargados (hay que confirmar que se pueden publicar): Cactus, Nivus, Trailblazer.
6. Precio: la propuesta prometía precio en la ficha. Falta que CarMax lo confirme.

## Sin fotos todavía (de la planilla)
Chevrolet Spin, Chevrolet High Country, Fiat Cronos, Ford Ranger Safety, Ford Ranger Black 2026, Peugeot 208 Allure, Toyota Corolla XEi, Toyota Hilux SRV 2.8 AT, VW Up Move.

## Para publicar
Falta el sí de Nahuel y revisar el preview: `https://id-preview--a5694234-c8a0-491a-ae4a-3123372a2949.lovable.app`

## Ajuste del catálogo (30/11/2026, más tarde)
- El catálogo muestra 6 autos al entrar. "Ver más" suma de a 6 y desaparece cuando no quedan. Cada pestaña (Todos, SUVs, Pickups) arranca de nuevo en 6. Hoy: Todos 8, SUVs 3, Pickups 5.
- La portada de la tarjeta llena todo el cuadro (proporción 3:4, `object-cover`, `object-position: center 65%`), sin franjas negras. La galería del detalle no se tocó.
- Sigue sin publicar.

## Hero con video (30/11/2026)
- Fondo del hero: `hero-escritorio.mp4` (1920x1080, 25 s) en pantallas horizontales y `hero-celular.mp4` (720x1280, 23 s) en pantallas verticales. Se elige con `matchMedia("(min-aspect-ratio: 1/1)")`, se carga un solo video y cambia al girar el celular. Sin audio, en loop, `object-cover`.
- Portada de cada video: su primer cuadro. Con "reducir movimiento" se muestra solo esa imagen.
- Capas: oscurecido suave `bg-carbon/35` más viñeteado. Ya no se usan en el hero el velo naranja, la grilla, el ruido ni el polvo. El asset `cm-hero.jpg` quedó en el proyecto sin uso.
- Los videos pesan 7,6 MB (escritorio) y 3,4 MB (celular), y se usaron tal cual.
- Probado en preview con Playwright a 1280x800 y 390x844. Sin probar en iPhone ni Android reales. Sigue sin publicar.

## WhatsApp y publicación (30/11/2026)
- Número de WhatsApp del vendedor: 351 533-8576 (wa.me/5493515338576). Ya estaba en `src/data/site.ts`, y todos los botones y enlaces salen de ahí: "Contactanos" del header, hero, WhatsApp flotante, tarjeta de contacto, formulario y botón de cada auto. El nombre del vendedor no se muestra en el sitio.
- Se corrigió el formulario de contacto, que decía "351 206-0775" (número equivocado): ahora usa la constante `PHONE`.
- Se borró el testimonio que nombraba al vendedor.
- **Publicado** el 30/11/2026: https://carmaxcordoba.com (también https://carmaxautomotores.lovable.app). Verificado en vivo: catálogo nuevo con 6 autos y "Ver más", sin los autos viejos, sin "Gonzalo", sin el número equivocado.

## Pendiente de revisar con Nahuel (contenido que ya estaba en el sitio, sin respaldo)
- Testimonios con nombre y apellido (Marcelo Duarte, Gustavo Sandoval, Ana Belén Ríos): parecen de ejemplo. Si no son de clientes reales, hay que sacarlos.
- Números del sitio: "+15 años en el rubro", "+900 vehículos entregados", "100% unidades revisadas", "+6 marcas".
- Frases: "historial verificado", "kilometraje real", "revisión mecánica", "precios claros". Hay que confirmarlas con CarMax.

## Autos vendidos (30/11/2026, noche)
- Strada Working D-C y Hilux SRV 3.0 4x4 (2010) marcadas como vendidas: ficha verde "VENDIDO", foto atenuada, y pasan al final de la lista (detrás de "Ver más"). En el detalle, el botón dice "Consultar por unidades similares" con mensaje precargado propio.
- Para marcar otro auto como vendido: `sold: true` en `src/data/site.ts`. Los vendidos se ordenan solos al final.
- El Ford EcoSport nunca estuvo cargado en el catálogo (solo hay un video suyo en el Drive), así que no hubo nada que tocar.
- Publicado y verificado en vivo: a primera vista quedan Cactus, Nivus, Amarok cabina simple, Saveiro, Amarok Highline y Trailblazer.
