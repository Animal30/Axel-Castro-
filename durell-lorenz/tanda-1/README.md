# Durell Lorenz, tanda 1 (10 reels)

- `gen_specs.py` writes one JSON spec per video (shots, beat-length cuts, texts). Run it, then `build.py <spec>` for each (or `runall.sh`).
- Raw clips: Drive folder in `../muestras/ids.txt`, downloaded to /root/durell/raw/.
- Music: clean Deezer 30 s previews (see `gen_specs.py`), downloaded to /root/durell/mus/; 02 uses the Higgsfield beat music1.mp3.
- Fonts: Montserrat (variable, ExtraBold) and Anton from Google Fonts, in /root/durell/fonts/.
- `preview.py` / `cand.py` make crop previews to check framing before rendering; `vsheet.sh` makes a frame sheet of a render.
- Captions in `captions/` (all under 500 characters for Metricool/Threads).
- Delivered: /mnt/project-files/dure-flores/tanda-1/
