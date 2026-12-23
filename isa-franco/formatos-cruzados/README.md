# Formatos cruzados (2026-12-22, prueba pedida por Nahuel)

- Benelli Cruiser 502 con el formato del reel de la Voge (réplica del Honda CBR, 60 fps): `python3 rp2.py bncbr`
  -> /mnt/project-files/isa-franco/benelli-cruiser-502/benelli-cruiser-502-reel-formato-voge.mp4 (16.1 s).
  2026-12-23: la primera versión tenía 3 cuadros de la toma anterior a los 4.6 s y a los 5.9 s (cache de cuadros
  compartido entre tomas). Corregida en benelli-cruiser-502-reel-formato-voge-corregido.mp4 (mismo audio).
  Música = la del reel de la Voge (voge-650-dsx/reel-cinematico/audio.py). Color `grade_dusk_bn.py`
  (atardecer de la Voge adaptado a moto negra con sol fuerte).
- Voge 650 DSX con el formato del reel de la Benelli (estilo Lamborghini, 30 fps): `python3 rp2.py vglam`
  -> /mnt/project-files/isa-franco/voge-650-dsx/voge-650-dsx-reel-formato-benelli.mp4 (16.2 s).
  Música = la del reel de la Benelli (benelli-cruiser-502/reel-cinematico/audio_bn.py). Color grade3.

`rp2.py` es el motor de benelli-cruiser-502/reel-cinematico/bn_rp.py con la configuración en un módulo aparte
(FPS de salida, fps de cada fuente, tomas, color, logo). Necesita en el path shots.py (Voge) y bn_shots.py/grade3.py (Benelli).
Personas: m02 de la Voge solo 0-0.24 s (después entra en cuadro un hombre sentado en el local); c11 de la Benelli siempre
con zoom >= 1.5 y encuadre bajo (estacionamiento con gente atrás).
