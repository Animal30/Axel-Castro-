# Genera una página con los KPIs de las campañas Housing de List With Liaison (en inglés).
# Uso: python3 build_kpis.py   (deja ListWithLiaison_Housing_KPIs.pdf en esta carpeta)
import pathlib, subprocess

HERE = pathlib.Path(__file__).parent
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"

KPIS = [
    ("TOTAL SPEND", "$763.20"),
    ("LEADS", "8"),
    ("COST PER LEAD", "$95.40"),
    ("FORM OPENS", "270"),
    ("FORM COMPLETION", "3%"),
    ("BEST CAMPAIGN", "Pembroke Pines"),
]
cards = "".join(f"<div><span>{k}</span><b>{v}</b></div>" for k, v in KPIS)

page = f'''<section class="page">
  <div class="eyebrow">LIST WITH LIAISON · META ADS</div>
  <h1>Housing campaigns · KPIs</h1>
  <p class="lead">November 19 to December 14, 2026 · Facebook and Instagram · Broward County</p>
  <div class="kpis">{cards}</div>
  <div class="hl">
    <p><b>Pembroke Pines:</b> 6 of the 8 leads, at $45.33 per lead.</p>
    <p><b>Since December 5:</b> $217 spent, 60 form opens, 0 leads.</p>
  </div>
  <div class="foot"><span>Source: Meta Ads Manager, as of December 14, 2026</span><span>LIST WITH LIAISON</span></div>
</section>'''

CSS = """
@page { size: letter; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: #0c1112; font-family: Inter, Arial, sans-serif; color: #f2f5f4; }
.page { width: 8.5in; height: 11in; padding: 0.8in 0.7in; position: relative; background: #0c1112; }
.eyebrow { font-size: 8.5pt; font-weight: 700; letter-spacing: .1em; color: #5af5b1; }
h1 { font-size: 26pt; font-weight: 800; margin-top: 14pt; }
.lead { color: #a7b3b0; font-size: 10.5pt; margin-top: 8pt; }
.kpis { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12pt; margin-top: 30pt; }
.kpis div { background: #131b1a; border: .75pt solid #22302d; border-radius: 9pt; padding: 22pt 20pt 24pt; }
.kpis span { display: block; font-size: 8.5pt; letter-spacing: .08em; color: #66716e; margin-bottom: 12pt; font-weight: 700; }
.kpis b { font-size: 32pt; font-weight: 800; color: #5af5b1; }
.hl { margin-top: 18pt; background: #0f2620; border: .75pt solid #1f5a46; border-radius: 9pt; padding: 16pt 18pt; }
.hl p { font-size: 11pt; color: #c3ccca; line-height: 1.6; }
.hl p + p { margin-top: 6pt; }
.hl b { color: #f2f5f4; }
.foot { position: absolute; left: .7in; right: .7in; bottom: .5in; display: flex; justify-content: space-between; border-top: .75pt solid #1f2a28; padding-top: 10pt; font-size: 7.5pt; letter-spacing: .05em; color: #66716e; }
"""

doc = f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><title>List With Liaison Housing KPIs</title><style>{CSS}</style></head><body>{page}</body></html>"
src = HERE / "_tmp_kpis.html"; src.write_text(doc)
pdf = HERE / "ListWithLiaison_Housing_KPIs.pdf"
subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=4000", f"--print-to-pdf={pdf}", str(src)], check=True, stderr=subprocess.DEVNULL)
src.unlink()
print(pdf)
