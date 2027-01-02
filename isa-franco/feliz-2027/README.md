# Isa Franco: "2026 → 2027" con la óptica de la Keller Quasar 250

Réplica del reel de Bajaj Dominar (Instagram DhnV7B5tqOF): el "2026" en letras de puntos, se va el 6, se prende la luz
de la moto y su forma completa el "2027", frase, "FELIZ AÑO NUEVO", glitch y logo a color sobre fondo blanco. Mismos tiempos y
misma música que el original (12,08 s, 24 fps).

- Toma: DJI 0595 (Drive de Navidad), Quasar 250 frente a la vidriera de Isa Franco. Vista de costado, la luz de día
  (barra arriba + carcasa a la derecha) forma un 7. Movimiento real de 3,67 a 5,5 s y después cuadro congelado.
- Trampas: un reflejo gris con forma de persona en la vidriera, a la izquierda de la camioneta blanca (0595 desde 4,9 s,
  queda 8 s en pantalla en el congelado): lo borra `limpiar.py` con LaMa. Antes de 3,6 s asoma en el borde izquierdo
  un poste gris detrás de la scooter roja que el detector de personas marca (0,78): por eso arranca en 3,67.
  El detector marca 0,57 en la scooter roja de arriba a la derecha (es la scooter).

```
ffmpeg -ss 3.40 -t 2.25 -i 0595.mp4 -vf scale=1080:1920:flags=lanczos -vsync 0 src/s_%03d.png
python3 limpiar.py src srcc lama_fp32.onnx
python3 build.py srcc ref.mp4 isafranco-logo-final-video.png isafranco-feliz-2027-quasar-v2.mp4
```

v2 (02/01/2027, Nahuel): el cierre pasa al logo a color sobre fondo blanco (isafranco-logo-final-video.png), el mismo de
todas las presentaciones de Isa Franco. No usar el logo blanco de la web (isafranco-logo-blanco.png).
