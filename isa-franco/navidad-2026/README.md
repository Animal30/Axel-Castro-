# Isa Franco: videos de Navidad 2026 (Keller Crono 110, Stratus Plus 150, Quasar 250)

Material: carpeta de Drive `1TmMNZQVsTTVh8s_TbF_HHnn2RUkCcDjS` (30 clips DJI 0551-0595, 4K vertical, 23.976 fps, micrófono corbatero).
Entregas: `/mnt/project-files/isa-franco/navidad-2026/` (presentación + showcase de cada moto, 6 videos, cada uno con otra música).

## Cómo se arma
- `plans.py`: guion de cada presentación. Cada segmento es (clip de audio, inicio, fin, tomas, opciones); `'='` es la imagen nativa del mismo clip.
  Opciones: `eng` (sonido del motor, música muda), `z`/`bz` zoom con `ax`/`ay` de anclaje (una toma puede llevar su propio dict), `xi`/`xo` corte exacto.
- `nv.py <moto> <salida.mp4>`: presentación. Corta silencios por energía (10 ms, -31 dB, huecos > 0.30 s), voz a -17 LUFS mono (-14 en estéreo),
  música en loop de la vista previa de 30 s a -32 LUFS bajo la voz, subtítulos de Whisper large-v3 agrupados por frase (<= 20 letras, ningún grupo < 0.25 s),
  portada de 12 cuadros y logo color sobre blanco 2.4 s.
- `sc.py <moto> <salida.mp4>`: showcase. Tomas (clip, inicio, pulsos) cortadas sobre la grilla de pulsos de librosa (`sbeats.json`).
- Control de personas: `pchk.py clip:t0:t1 ...` (YOLOX cada 0.25 s en cuadro entero + 3 recortes), `rng.py` junta los tramos usados, `pcmap.py` hace el mapa.
  Verificación de cortes de audio: `vw.py large-v3 video t0:t1`.

## Músicas (vistas previas de Deezer en loop)
| Video | Tema |
|---|---|
| Crono 110 presentación | Vince Guaraldi Trio, Linus and Lucy |
| Stratus Plus 150 presentación | Booker T. & the M.G.'s, Jingle Bells |
| Quasar 250 presentación | Trans-Siberian Orchestra, Christmas Eve/Sarajevo 12/24 |
| Crono 110 showcase | Bobby Helms, Jingle Bell Rock |
| Stratus Plus 150 showcase | Chuck Berry, Run Rudolph Run |
| Quasar 250 showcase | Trans-Siberian Orchestra, Wizards in Winter |

## Tramos con gente (no usar)
0551 2.0-3.4 conductor en auto blanco · 0554 0-2.8 gente dentro del local tras el vidrio · 0555 9.8-10.2 y 11.2-12.5 reflejo del presentador ·
0556 0-5.5 presentador, 8.5-10.3 hombre dentro del local, 11.0 y 15.4-15.7 mano, 16.5-17.8 reflejo arriba a la izquierda, desde 19.0 pierna ·
0570 0-1 y 5.5-6.5 mano · 0571 mano y zapatillas · 0574 0-5 presentador, 6.2-8.8 peatón, 15.2-20.5 auto con conductor y mano, 24.25 brazo en el espejo, desde 27.1 gente sentada dentro del local ·
0578 0-6.8 presentador al fondo · 0579 desde 2.75 peatón lejos detrás del cerco · 0585 desde 20.2 persona en la calle ·
0592 0-19 presentador y motociclista, 19-32 y 35+ reflejos · 0593 6.0 y 14.0-14.3 motociclista, 8.0 hombre detrás de un auto ·
0594 3-7.5 chico parado · 0595 2.2-3.5 reflejo · 0560 gente en la puerta.
