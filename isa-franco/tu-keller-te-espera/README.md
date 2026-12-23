# Isa Franco: "Tu Keller te espera" (réplica de formato)

Pedido de Nahuel (2026-12-23): replicar el reel de IG Df14RCyy5vI (concesionario Keller de otra ciudad) para Isa Franco,
con las mismas tomas cortas, zooms, tipografía y música, cambiando todas las tomas por las del local de Isa Franco
y el logo de la otra empresa por el de Isa Franco.

Entregado: `/mnt/project-files/isa-franco/keller-tu-keller-te-espera/isafranco-tu-keller-te-espera.mp4`
(1080x1920, 25 fps, 463 cuadros = 18.52 s, música de la referencia a -1.5 dB, -16.6 LUFS, pico -1 dBFS).

## Cómo se arma
- `tkcfg.py`: las 17 tomas con los mismos cortes que la referencia (cuadro a cuadro a 25 fps), clip, inicio,
  velocidad (`H1` = media velocidad para los clips de 60 fps) y keyframes de zoom/encuadre medidos en la referencia.
- `tk.py`: motor (derivado de `formatos-cruzados/rp2.py`): zoom digital con desenfoque de movimiento por submuestras,
  cámara lenta por flujo óptico, latigazo (whip) como tira [B|M|A] con desenfoque horizontal, grade cálido (`grade_tk.py`).
  `python3 tk.py preview [tomas]` hace una vista rápida; `python3 tk.py` el render final.
- `endcard.py`: cierre. "Tu / Keller / te espera" sobre fondo oscuro con grano (máscaras `end/*.png` sacadas de la
  referencia, mismas entradas, brillo y zoom lento), círculo blanco con el logo color de Isa Franco, la "I" del logo
  vuela a su lugar y el logo oficial (sticker) entra con un barrido inclinado como la cursiva del logo.
- Música: el audio de la referencia (no está en el repo). Mux: `-af volume=-1.5dB -c:a aac -ar 48000 -t 18.52`.

## Fuentes (Drive de Isa Franco, copias locales en /home/user/tk/raw)
cy01-cy14 = Keller Sygnus 150 (2026-12-11, 60 fps), ex01-ex12 = Keller Exotic 150 (60 fps),
s01-s14 = local nuevo (2026-12-01, 30 fps).

## Trampas
- Los caches de cuadros del motor van por índice de cuadro: hay que limpiarlos al empezar cada toma
  (`render_shot` lo hace). Sin eso, una toma corta mostraba cuadros de la toma anterior (pasó con el golpe "EXOTIC").
- s02 después de 14.2 s tiene dos hombres en la oficina de arriba a la izquierda. ex05 antes de 5.75 muestra las piernas
  del que filma. ex12 a 0.25 s tiene un ciclista detrás del scooter (se usa desde 0.55).
- Detecciones falsas revisadas: motos de la vidriera (cy02, ex07), un pilar en s08.
