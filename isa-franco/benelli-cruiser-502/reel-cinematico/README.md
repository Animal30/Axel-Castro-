# Benelli Cruiser 502: reel con el estilo del Lamborghini de la concesionaria "RA" (15.2 s, 25 fps)

Referencia: video que mandó Nahuel el 2026-12-22 (Lamborghini Aventador SV blanco frente a la concesionaria).
Estilo copiado: los mismos 13 cortes (1.24 2.04 2.64 3.28 5.24 6.48 7.68 8.44 9.04 9.68 10.88 11.72 s),
cada toma entra con un movimiento rápido que frena en 0.1-0.2 s (rampa de velocidad + empuje o apertura digital),
algunas aceleran antes del corte (barrido), plano general al principio y al final, color cálido con sombras teal
y mucho contraste, la misma música (se desvanece sola), logo color sobre blanco 2.4 s.

- `bn_shots.py`: tomas de la Benelli (clips DJI c01-c08 de Drive 1KDJ_si80aqWBJcdQZofiEqlYAESpgcQ7, c14v = insignia
  del clip 14 recortado a vertical) con sus rampas y encuadres. Orden: 3/4 frente con el local, insignia, faro,
  rueda delantera, 3/4 que se abre, contrapicado con cielo, rueda trasera, escapes, asiento, tablero, motor,
  tanque, cierre con la moto entera de 3/4 trasero frente al local.
- `bn_rp.py`: motor (fuente 4K, salida 1080x1920 30 fps, desenfoque de movimiento por submuestras, cuadros intermedios
  por flujo óptico DIS para la cámara lenta de fuentes de 30 fps). `python3 bn_rp.py span` muestra qué tramo usa cada toma.
- `grade3.py`: color (balance cálido, curva S fuerte, sombras apenas teal, altas cálidas). `grade2.py` fue la prueba anterior.
- `audio_bn.py`: música del reel de referencia + silencio hasta el final del logo (-14.1 LUFS).

Salida: /mnt/project-files/isa-franco/benelli-cruiser-502/benelli-cruiser-502-reel-cinematico.mp4 (16.2 s).
