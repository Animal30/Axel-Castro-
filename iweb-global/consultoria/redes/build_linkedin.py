# Versión LinkedIn de cada posteo: texto, primer comentario y adjunto (carrusel en PDF, imagen o nota de video).
# Uso: python3 build_linkedin.py  (correr build_carruseles.py antes)
import glob, pathlib, shutil, sys
from PIL import Image
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from contenido import CALENDARIO, CARRUSELES, IMAGENES, REELS, LINKEDIN, PRIMER_COMENTARIO

OUT = HERE / "linkedin"
slug = lambda s: "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")[:40]
for pid, fecha, dia, hora, fmt, pilar, tema in CALENDARIO:
    d = OUT / f"{pid:02d}-{slug(tema)}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "post.txt").write_text(LINKEDIN[pid] + "\n", encoding="utf-8")
    (d / "primer-comentario.txt").write_text(PRIMER_COMENTARIO + "\n", encoding="utf-8")
    if fmt == "Carrusel":
        carpeta = CARRUSELES[pid]["carpeta"]
        files = sorted(glob.glob(str(HERE / "carruseles" / carpeta / "slide-*.png")))
        ims = [Image.open(f).convert("RGB") for f in files]
        ims[0].save(d / "documento.pdf", save_all=True, append_images=ims[1:], resolution=100)
    elif fmt == "Imagen":
        shutil.copy(HERE / "carruseles/imagenes" / IMAGENES[pid]["carpeta"] / "post.png", d / "imagen.png")
    else:
        (d / "VIDEO.txt").write_text("Subir el mismo reel (vertical) como video nativo de LinkedIn. El video se produce después de aprobar el guion.\n", encoding="utf-8")
print("OK", len(CALENDARIO), "posteos de LinkedIn")
