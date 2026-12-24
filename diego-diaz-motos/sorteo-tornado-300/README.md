# Diego Díaz Motos: reels del sorteo de la Honda Tornado 300 (24/12/2026)

Material: carpeta de Drive 1t2_EvHj0HKwH2dO7tVkCIw8TIE00QZJr (6 clips DJI 4K HEVC 23.976 fps; 0001/0005-0008 verticales con rotación,
0009 = 11 min del sorteo y la llamada, guardado sin rotación: se gira con transpose=2).
Bajar con `gdown --folder <url> -O /root/ddm/raw`, linkear como raw/c0001.mp4 … c0009.mp4, transcribir con ElevenLabs scribe_v1 (tx/cNNNN.json).

- `eng.py`: motor (extrae segmentos a 1080x1920 intra, compositor con zoom/whip/flash, subtítulos Barlow Black con palabra activa en caja azul,
  etiquetas estilo IG del cliente en Montserrat ExtraBold Italic sobre azul #3897F1, reloj en vivo, mezcla con música y ducking, loudnorm -14).
  Desenfoca el teléfono de Jorge que se ve en la pantalla de la compu (0009, 139.5-151 s) con seguimiento por template matching.
  `autox=True` centra el zoom en la cara (Haar, necesita opencv-python-headless<5).
- `reel1.py` la llamada al ganador, `reel2.py` el sorteo con reloj, `reel3.py` servicio y agradecimiento, `reel4.py` soñar a lo grande (Navidad).
- Música: Innerbloom (r1), vácuo (r2), Unhinged (r3), Dreamin slowed (r4), de uploads/hearth (ver music-files en memoria).
