# Diego Díaz Motos: reels del sorteo de la Honda Tornado 300 (24/12/2026)

Material: carpeta de Drive 1t2_EvHj0HKwH2dO7tVkCIw8TIE00QZJr (6 clips DJI 4K HEVC 23.976 fps; 0001/0005-0008 verticales con rotación,
0009 = 11 min del sorteo y la llamada, guardado sin rotación: se gira con transpose=2).
Bajar con `gdown --folder <url> -O /root/ddm/raw`, linkear como raw/c0001.mp4 … c0009.mp4, transcribir con ElevenLabs scribe_v1 (tx/cNNNN.json).

- `eng.py`: motor (extrae segmentos a 1080x1920 intra, compositor con zoom/whip/flash, subtítulos Barlow Black con palabra activa en caja azul,
  etiquetas estilo IG del cliente en Montserrat ExtraBold Italic sobre azul #3897F1, reloj en vivo, mezcla con música y ducking, loudnorm -14).
  Desenfoca el teléfono de Jorge que se ve en la pantalla de la compu (0009, 139.5-151 s) con seguimiento por template matching.
  `autox=True` centra el zoom en la cara (Haar, necesita opencv-python-headless<5).
- `reel1.py` la llamada al ganador, `reel2.py` el sorteo con reloj, `reel3.py` servicio y agradecimiento, `reel4.py` soñar a lo grande (Navidad).
- Primera ronda de música: Innerbloom (r1), vácuo (r2), Unhinged (r3), Dreamin slowed (r4), de uploads/hearth.

## Segunda ronda (24/12, pedidos de Nahuel)

- Canciones que eligió Nahuel (YouTube no se puede bajar desde la nube: se usan los previews de 30 s de Deezer, api.deezer.com/track/<id>):
  r1 Memories (David Guetta ft. Kid Cudi, 5594020), r2 Bad (Guetta & Showtek ft. Vassy, 76520669), r3 Sweet Child O' Mine (518457332),
  r4 Tu jardín con enanitos (Roze, 3369144461; él lo quería desde 0:46, el preview arranca en 0:48).
  `beds.py` arma una cama de ~50-60 s empalmando el preview a compás entero (`loopk.py` busca los empalmes) y guarda los beats en mus2/<n>_bed.json.
- `snap_cuts` mueve los cortes al beat cuando el habla lo permite; `drop=` clava un corte en el drop de la canción (r2: el "Jodeme" de Jorge).
- La voz de Jorge (sale del parlante del teléfono) usa una versión limpiada (`enh=True`, cadena ENH_AF) y sus subtítulos van en caja blanca
  con texto azul marino (`alt_spk`), los de Diego en azul.
- MÚSICA PAREJA: Nahuel no quiere que la música suba en los silencios de Diego. Todos los reels usan `lift=0, carve='always'`
  (la música queda al mismo nivel y con el mismo EQ todo el tiempo).
- Cada reel tiene su propio cierre (no repetir el final de otro): r1 "gracias por elegirnos", r3 "felices fiestas", r4 Diego agradeciendo a la gente
  de Neuquén (0006 83-88.5). r3 arranca con la frase completa del éxito (0006 103.98-108.05).
- `reel2b.py` es el sorteo rehecho con Jorge de protagonista (sin cuenta regresiva larga); `reel2.py` queda como la versión del reloj.
- `python3 reelN.py <salida.mp4> caps` imprime los subtítulos sin renderizar; `audio` remezcla el sonido sobre el video del último render
  (necesita /root/ddm/tmp_<nombre>_v.mp4).
