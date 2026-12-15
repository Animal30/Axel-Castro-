# Cesar's Construction (@cesar_construccion_)

Remodelación de casas en Atlanta, GA: cocinas, baños, carpintería, pintura, ampliaciones y más. Bio: "You dream it, we build it".

## Sitio web (Lovable)

- En vivo: https://cesars-construction.lovable.app
- Editor: https://lovable.dev/projects/e1481edf-cb26-4fbf-87cc-7d87bc860d88 (remix del sitio de Durell, rediseñado completo)
- Estética: azul marino + dorado metálico del logo, intro con el logo dibujándose, EN/ES.
- Secciones: inicio, servicios con filtros, proceso en 4 pasos, proyectos con antes/después, about, testimonios ocultos (`SHOW_TESTIMONIALS = false`), zona de servicio, presupuesto gratis, legales (/privacy-policy, /terms).
- Contacto en `src/data/site.ts`: `phone`, `whatsapp`, `email` vacíos. Hasta que se carguen, el formulario copia el pedido y abre el DM de Instagram; con WhatsApp cargado pasa solo a WhatsApp.
- Sin precios.

## Pendiente del cliente

- Teléfono / WhatsApp y email.
- Fotos reales de trabajos (hoy todas son generadas con IA).
- Confirmar "Licensed & insured" (está en el inicio).
- Reseñas reales.
- Dominio propio (cambiar `SITE_URL`).
- Revisión de los textos legales por un abogado.
