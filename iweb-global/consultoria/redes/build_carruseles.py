# Carruseles de iWeb Global (consultoría) en el estilo azul del feed: PNG 1080x1350 + captions + texto alternativo.
# Uso: python3 build_carruseles.py   ->  carruseles/<carpeta>/slide-NN.png
import base64, html, io, json, pathlib, re, subprocess, sys, tempfile
from PIL import Image

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from contenido import CARRUSELES, IMAGENES

LOGO_SRC = HERE.parent.parent / "placas/assets/logo.png"
OUT = HERE / "carruseles"

src = Image.open(LOGO_SRC).convert("RGBA")
azul = src.copy()
px = azul.load()
for y in range(azul.height):
    for x in range(azul.width):
        r, g, b, a = px[x, y]
        if a > 0 and r > 190 and g > 190 and b > 190:
            px[x, y] = (0x1d, 0x5b, 0xa4, a)


def b64(im):
    buf = io.BytesIO(); im.save(buf, "PNG"); return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


LOGO_AZUL, LOGO_BLANCO = b64(azul), b64(src)

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:'Inter','Inter Display',Arial,sans-serif;background:#f6f8fb;color:#0a1b33}
body.dark{background:#0c1627;color:#fff}
body.cover{background:#fff}
.cover .rule{background:#e3e9f2}
.hint{position:absolute;right:80px;top:1250px;font-size:27px;font-weight:700;color:#1d5ba4;letter-spacing:.04em}
.logo{position:absolute;top:78px;left:80px;height:74px}
.wrap{position:absolute;left:80px;right:80px;top:250px;height:850px;display:flex;flex-direction:column;justify-content:center}
.kicker{font-size:27px;letter-spacing:.2em;font-weight:700;color:#1d5ba4;margin-bottom:26px}
.dark .kicker{color:#7db2f0}
.title{font-weight:800;line-height:1.06;letter-spacing:-.015em;font-size:86px}
.title.xl{font-size:100px}
.title em{font-style:normal;color:#1d5ba4}
.dark .title em{color:#7db2f0}
.sub{font-size:40px;line-height:1.38;color:#3b4a60;margin-top:34px;font-weight:400;max-width:900px}
.dark .sub{color:rgba(255,255,255,.86)}
.num{position:absolute;top:150px;right:80px;font-size:300px;font-weight:800;line-height:1;color:#dfe7f2}
.rule{position:absolute;left:80px;right:80px;top:1218px;height:2px;background:#dbe3ee}
.dark .rule{background:rgba(255,255,255,.22)}
.foot{position:absolute;left:80px;top:1250px;font-size:27px;font-weight:600;color:#1d5ba4}
.dark .foot{color:#fff}
.btn{display:inline-block;margin-top:44px;background:#7db2f0;color:#0c1627;font-weight:800;font-size:42px;padding:24px 44px;border-radius:12px}
"""


def fmt(s):
    return re.sub(r"\[\[(.+?)\]\]", r"<em>\1</em>", html.escape(s, quote=False))


def render(s, cover=False):
    # cover=True: portada de carrusel con fondo blanco (las portadas de los reels son azules)
    light = cover and s["t"] == "portada"
    dark = s["t"] in ("portada", "cta") and not light
    cls = "title xl" if s["t"] == "portada" else "title"
    num = f'<div class="num">{s["n"]}</div>' if s.get("n") and s["t"] == "dato" else ""
    btn = '<div><span class="btn">iwebglobal.com.ar</span></div>' if s["t"] == "cta" else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{"dark" if dark else ("cover" if light else "")}">'
            f'<img class="logo" src="{LOGO_BLANCO if dark else LOGO_AZUL}">{num}'
            f'<div class="wrap"><div class="kicker">{html.escape(s["kicker"])}</div><div class="{cls}">{fmt(s["title"])}</div>'
            f'<div class="sub">{html.escape(s["sub"])}</div>{btn}</div><div class="rule"></div><div class="foot">iWeb Global</div>{'<div class="hint">Deslizá →</div>' if light else ''}</body></html>')


tmp = pathlib.Path(tempfile.mkdtemp())
jobs = []
for _id, c in CARRUSELES.items():
    d = OUT / c["carpeta"]
    d.mkdir(parents=True, exist_ok=True)
    n = len(c["slides"])
    alt = []
    for i, s in enumerate(c["slides"], start=1):
        f = tmp / f"{c['carpeta']}-{i:02d}.html"
        f.write_text(render(s, cover=True), encoding="utf-8")
        jobs.append([str(f), str(d / f"slide-{i:02d}.png")])
        alt.append(f"Slide {i} de {n}: {re.sub(r'[\\[\\]]', '', s['title'])}. {s['sub']}")
    (d / "caption-tiktok.txt").write_text(c["caption_tiktok"] + "\n", encoding="utf-8")
    (d / "caption-instagram.txt").write_text(c["caption_ig"] + "\n", encoding="utf-8")
    (d / "texto-alternativo.txt").write_text("\n".join(alt) + "\n", encoding="utf-8")

for _id, im in IMAGENES.items():
    d = OUT / ("imagenes/" + im["carpeta"])
    d.mkdir(parents=True, exist_ok=True)
    s = dict(t=im["tipo"], kicker=im["kicker"], title=im["title"], sub=im["sub"])
    f = tmp / f"img-{im['carpeta']}.html"
    f.write_text(render(s), encoding="utf-8")
    jobs.append([str(f), str(d / "post.png")])
    (d / "caption-tiktok.txt").write_text(im["caption_tiktok"] + "\n", encoding="utf-8")
    (d / "caption-instagram.txt").write_text(im["caption_ig"] + "\n", encoding="utf-8")
    (d / "texto-alternativo.txt").write_text(re.sub(r"[\\[\\]]", "", im["title"]) + ". " + im["sub"] + "\n", encoding="utf-8")

js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
      "const pg=await b.newPage({viewport:{width:1080,height:1350}});"
      f"for(const [h,o] of {json.dumps(jobs)}){{await pg.goto('file://'+h);await pg.waitForTimeout(150);await pg.screenshot({{path:o}});}}await b.close();}})();")
(tmp / "r.cjs").write_text(js)
subprocess.run(["node", str(tmp / "r.cjs")], check=True)
print("OK", len(jobs), "slides")
