# Ganchos para concesionarias (carrusel de 9 tarjetas)

48 ganchos de marketing adaptados a la venta de autos, en 6 categorías (curiosidad, miedo, confianza, empatía, sorpresa y polémica), más una tarjeta de portada, una de cómo usarlos y una de cuidados. Formato 1080x1350.

- `ganchos-01.png` a `ganchos-09.png`: las tarjetas listas para usar.
- `build.mjs`: genera las tarjetas. Para editar un texto, cambiá el contenido en `build.mjs` y volvé a correrlo:
  `node build.mjs <carpeta con @fontsource/anton y @fontsource/inter> <carpeta de salida>`
- Los `[campos]` se resaltan en naranja y se reemplazan con los datos de cada auto.
- Los ganchos con `*` se usan solo si son ciertos en esa concesionaria.
- La categoría 03 (ganchos 17 a 24, confianza) es propia: no estaba en el material de referencia.
