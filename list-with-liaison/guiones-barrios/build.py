# Genera el PDF de guiones de List With Liaison (Michael Lenis): 4 barrios de Broward + 2 ángulos nuevos.
# Uso: python3 build.py   (deja ListWithLiaison_Guiones_Barrios.pdf en esta carpeta)
import html, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"

ZIPS = [
    ("33301", "Fort Lauderdale (Las Olas, Las Olas Isles)", "$3,012,500", "45"),
    ("33316", "Fort Lauderdale (Harbor Beach, Rio Vista)", "$2,587,500", "21"),
    ("33330", "Southwest Ranches", "$1,550,000", "34"),
    ("33062", "Pompano / Lighthouse Point", "$1,375,000", "54"),
    ("33305 / 33304", "Wilton Manors, Victoria Park", "~$1.3M", "54 / 38"),
    ("33308", "Coral Ridge", "$1,068,750", "53"),
    ("33076", "Parkland", "$1,022,500", "171"),
    ("33327 / 33331", "Weston", "$995,000", "69 / 59"),
    ("33326", "Weston", "$840,000", "73"),
]

ADS = [
    dict(title="Weston Homeowners", angle="Neighborhood · Commission math", length="25-28 sec", tag="BARRIO",
         hook="Quick update for homeowners in Weston.",
         alts=["Weston homeowners, this one's for you.",
               "If you own a home in Weston, don't list it before you hear this."],
         core=["Homes here are selling for around a million dollars. At 6% commission, that's sixty thousand dollars out of your pocket.",
               "I'm Lenis, and I built List With Liaison to change that.",
               "It's five hundred dollars to list, then just one percent when it sells. You still get professional photos, full MLS exposure and a licensed broker.",
               "[PROOF, only if real: \"I've already helped sellers in Weston keep more of their equity.\"]"],
         cta="Fill out the short form and I'll show you your numbers. I heard there's a better way. List With Liaison.",
         note="Weston: 33326, 33327, 33331. In Meta we target the city of Weston with a 15-mile radius (Housing does not allow ZIP targeting)."),
    dict(title="Parkland Homeowners", angle="Neighborhood · Commission math", length="25-28 sec", tag="BARRIO",
         hook="Quick update for homeowners in Parkland.",
         alts=["Parkland, most sellers never question this.",
               "Selling in Parkland? Read the commission line twice."],
         core=["Parkland homes are selling for around a million dollars, and most sellers never question the commission. At 6%, that's sixty thousand dollars.",
               "I'm Lenis. Five hundred dollars to list, then one percent when it sells, with full MLS exposure and a licensed broker on your side.",
               "[PROOF, only if real.]"],
         cta="Tap the form below and I'll send you your numbers. I heard there's a better way. List With Liaison.",
         note="Parkland is the high-end area with the most sales in Broward (171 in Q2 2026). Meta's city key for Parkland still needs to be looked up."),
    dict(title="Southwest Ranches Homeowners", angle="Neighborhood · Commission math", length="25-28 sec", tag="BARRIO",
         hook="Quick update for homeowners in Southwest Ranches.",
         alts=["Southwest Ranches, here's what 6% really costs you.",
               "Big lot, big home, big commission. Unless you do this."],
         core=["When your home is worth a million and a half, six percent commission is ninety thousand dollars.",
               "I'm Lenis, and I created List With Liaison for exactly that.",
               "Five hundred dollars to list, then one percent when it sells. Professional marketing, MLS exposure, full broker support.",
               "[PROOF, only if real.]"],
         cta="Fill out the form below and let's look at your numbers. I heard there's a better way. List With Liaison.",
         note="Large homes on large lots. Median ~$1.55M in Q2 2026. Say \"around a million and a half\", not an exact figure."),
    dict(title="Fort Lauderdale: Las Olas, Victoria Park, Coral Ridge", angle="Neighborhood · Commission math", length="25-28 sec", tag="BARRIO",
         hook="Quick update for homeowners in Las Olas, Victoria Park and Coral Ridge.",
         alts=["Fort Lauderdale homeowners, the commission alone is a six-figure bill.",
               "Own a home near Las Olas? Watch this before you list."],
         core=["Homes in these neighborhoods sell for well over a million dollars. At 6%, the commission alone is a six-figure bill.",
               "I'm Lenis. Five hundred dollars to list, then one percent when it sells, with full MLS exposure and a licensed broker.",
               "[PROOF, only if real.]"],
         cta="Click the form below and I'll show you what you'd keep. I heard there's a better way. List With Liaison.",
         note="ZIPs 33301, 33316, 33304, 33308: $1M to $3M. Fort Lauderdale is already one of the 6 cities in the campaigns."),
    dict(title="My Home Didn't Sell", angle="New angle · Expired / relist", length="~25 sec", tag="ÁNGULO NUEVO",
         hook="If your home didn't sell the first time, it wasn't bad luck.",
         alts=["Your listing expired? Here's what usually went wrong.",
               "If you tried to sell in Weston and it didn't work, it wasn't bad luck."],
         core=["It's almost always one of three things: price, presentation, or reach.",
               "I'm Lenis. Most sellers relist with the same agent and the same plan, and wonder why nothing changes.",
               "I built List With Liaison to do it differently. Five hundred dollars to list, then one percent when it sells, with professional marketing and full MLS exposure."],
         cta="Fill out the short form and I'll walk you through what to change. I heard there's a better way. List With Liaison.",
         note="High-intent audience: people who already tried to sell. Smaller audience, so it may spend slower. There is already an \"Expired Home\" video in Meta (11.6 sec, barely tested) that can run this angle right away."),
    dict(title="What's Your Home Worth Today?", angle="New angle · Home value", length="~25 sec", tag="ÁNGULO NUEVO",
         hook="Quick question for homeowners in Weston. Do you know what your home would sell for today?",
         alts=["Most homeowners have no idea what their house is worth right now.",
               "Curious what your home would sell for? Here's how to find out, no pressure."],
         core=["There are fewer homes on the market than a year ago, and many owners have no idea what theirs is worth.",
               "I'm Lenis. I'll send you your home value, with no pressure to sell.",
               "And if you ever decide to sell, it's five hundred dollars to list and just one percent when it sells."],
         cta="Fill out the short form and I'll send you your home value. I heard there's a better way. List With Liaison.",
         note="Lower-friction offer: brings more curious owners and fewer ready sellers, so the cost per lead should be clearly lower to be worth it. Broward had ~23% fewer homes for sale in Aug 2026 than a year earlier (Miami Realtors)."),
]

def esc(s): return html.escape(s, quote=False)
N = len(ADS)

rows = "".join(f"<tr><td>{z}</td><td>{esc(a)}</td><td>{p}</td><td>{s}</td></tr>" for z, a, p, s in ZIPS)
cover = f'''<section class="page">
  <div class="eyebrow">LIST WITH LIAISON · MICHAEL LENIS</div>
  <h1>New ad scripts:<br>high-value Broward neighborhoods<br>+ 2 new angles</h1>
  <p class="lead">Six video scripts in Michael's voice (first person, English). Four open by naming the neighborhood. Two test angles that are not about the commission.</p>
  <div class="box"><div class="bh"><em>01</em>WHERE THE HIGHER-VALUE HOMES ARE (BROWARD, SINGLE-FAMILY, Q2 2026)</div>
    <table><tr><th>ZIP</th><th>Area</th><th>Median price</th><th>Sales</th></tr>{rows}</table>
    <p class="small">Source: Florida Realtors / Miami Realtors ZIP reports, Q2 2026. Neighborhood names per ZIP are approximate: verify. Pembroke Pines, where the past leads came from, sits around $715K to $770K.</p></div>
  <div class="box"><div class="bh"><em>02</em>STRUCTURE OF EACH VIDEO (25-28 SEC)</div>
    <table><tr><th>Seconds</th><th>What he says</th></tr>
    <tr><td>0-3</td><td>Hook: neighborhood + homeowners</td></tr>
    <tr><td>3-10</td><td>The problem: what the commission costs at that price</td></tr>
    <tr><td>10-20</td><td>The solution: $500 to list, 1% when it sells, what's included</td></tr>
    <tr><td>20-25</td><td>Real proof (only if true) + ask to fill out the form</td></tr>
    <tr><td>25-28</td><td>"I heard there's a better way. List With Liaison."</td></tr></table></div>
  <div class="box note"><div class="bh"><em>03</em>RULES BEFORE FILMING</div>
    <p>Housing ads cannot target a ZIP or a neighborhood, only a city with a 15-mile radius. The neighborhood lives in the spoken hook, not in the targeting.</p>
    <p>Say "around a million", never an exact figure. Prices are last quarter's medians.</p>
    <p>Brackets [PROOF] are for real results only. If there is no real sale in that area, cut the line.</p>
    <p>Confirm with Michael that the 6% example includes the buyer's agent. If not, adjust the math.</p>
    <p>Every ad caption ends with: "Results vary by home and sale price."</p>
    <p>Avoid age, divorce, inheritance or money-trouble angles: Meta treats them as sensitive in Housing.</p></div>
  <div class="foot"><span>LIST WITH LIAISON · AD SCRIPTS</span><span>OVERVIEW</span></div>
</section>'''

pages = [cover]
for i, a in enumerate(ADS):
    core = "".join(f"<p>{esc(p)}</p>" for p in a["core"])
    pages.append(f'''<section class="page">
  <div class="eyebrow">LIST WITH LIAISON · MICHAEL LENIS</div>
  <div class="top"><span class="sc"><i></i>SCRIPT {i+1} OF {N}</span><span class="tag">{a["tag"]}</span></div>
  <h2>{esc(a["title"])}</h2>
  <div class="angle">{esc(a["angle"])}</div>
  <div class="facts">
    <div><span>FORMAT</span><b>Talking head</b></div>
    <div><span>LENGTH</span><b>{a["length"]}</b></div>
    <div><span>CHANNEL</span><b>Facebook · Housing</b></div>
    <div><span>DESTINATION</span><b class="kw">Lead form</b></div>
  </div>
  <div class="box"><div class="bh"><em>01</em>THE HOOK</div><p class="hook">“{esc(a["hook"])}”</p>
    <div class="alts"><span>ALTERNATE HOOKS · TEST THE FIRST 3 SECONDS</span>{"".join(f"<p>“{esc(h)}”</p>" for h in a["alts"])}</div></div>
  <div class="box"><div class="bh"><em>02</em>CORE MESSAGE</div><div class="core">{core}</div></div>
  <div class="box cta"><div class="bh"><em>03</em>CALL TO ACTION</div><p class="hook">“{esc(a["cta"])}”</p></div>
  <div class="box note"><div class="bh"><em>04</em>NOTES</div><p>{esc(a["note"])}</p></div>
  <div class="foot"><span>LIST WITH LIAISON · AD SCRIPTS</span><span>{i+1:02d} / {N:02d}</span></div>
</section>''')

CSS = """
@page { size: letter; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: #0c1112; font-family: Inter, Arial, sans-serif; color: #f2f5f4; }
.page { width: 8.5in; height: 11in; padding: 0.62in 0.62in 0.6in; position: relative; overflow: hidden; break-after: page; background: #0c1112; }
.page:last-child { break-after: auto; }
.eyebrow { font-size: 8.2pt; font-weight: 700; letter-spacing: .1em; color: #5af5b1; }
h1 { font-size: 20pt; font-weight: 800; line-height: 1.2; margin-top: 16pt; }
.lead { color: #a7b3b0; font-size: 10.2pt; line-height: 1.6; margin-top: 10pt; }
.foot { position: absolute; left: .62in; right: .62in; bottom: .42in; display: flex; justify-content: space-between; border-top: .75pt solid #1f2a28; padding-top: 10pt; font-size: 7.1pt; letter-spacing: .06em; color: #66716e; }
.tag { font-size: 7.3pt; font-weight: 700; letter-spacing: .1em; padding: 3pt 9pt; border-radius: 10pt; color: #0c1112; background: #5af5b1; }
.top { display: flex; justify-content: space-between; align-items: center; margin-top: 16pt; }
.sc { font-size: 8.2pt; font-weight: 700; letter-spacing: .08em; color: #5af5b1; display: flex; align-items: center; gap: 8pt; }
.sc i { width: 14pt; height: 1.5pt; background: #5af5b1; display: inline-block; }
h2 { font-size: 20pt; font-weight: 800; margin-top: 12pt; line-height: 1.2; }
.angle { color: #a7b3b0; font-size: 10.1pt; margin-top: 4pt; }
.facts { display: grid; grid-template-columns: repeat(4, 1fr); gap: 7pt; margin-top: 14pt; }
.facts div { background: #131b1a; border: .75pt solid #22302d; border-radius: 6pt; padding: 10pt 10pt 12pt; }
.facts span { display: block; font-size: 7.1pt; letter-spacing: .06em; color: #66716e; margin-bottom: 8pt; }
.facts b { font-size: 9.4pt; font-weight: 700; }
.kw { color: #5af5b1; }
.box { background: #131b1a; border: .75pt solid #22302d; border-radius: 7pt; padding: 12pt 13pt; margin-top: 9pt; }
.bh { font-size: 7.9pt; font-weight: 700; letter-spacing: .08em; color: #66716e; margin-bottom: 8pt; }
.bh em { font-style: normal; color: #5af5b1; font-size: 9.8pt; margin-right: 7pt; }
.hook { font-size: 10.8pt; font-weight: 700; line-height: 1.45; }
.core p { font-size: 9.2pt; color: #c3ccca; line-height: 1.7; }
.core p + p { margin-top: 5pt; }
.box.cta { background: #0f2620; border-color: #1f5a46; }
.alts { margin-top: 9pt; padding-top: 8pt; border-top: .75pt solid #22302d; }
.alts span { display: block; font-size: 6.8pt; font-weight: 700; letter-spacing: .08em; color: #66716e; margin-bottom: 4pt; }
.alts p { font-size: 8.8pt; color: #a7b3b0; line-height: 1.6; }
.box.note p { font-size: 8.4pt; color: #a7b3b0; line-height: 1.65; }
.box.note p + p { margin-top: 3pt; }
table { width: 100%; border-collapse: collapse; font-size: 8.2pt; }
th { text-align: left; font-size: 7.2pt; letter-spacing: .06em; color: #66716e; font-weight: 700; padding: 0 6pt 5pt 0; }
td { padding: 2.5pt 6pt 2.5pt 0; border-top: .75pt solid #22302d; color: #dfe6e4; }
.small { font-size: 7.4pt; color: #66716e; margin-top: 7pt; line-height: 1.5; }
"""

doc = f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><title>List With Liaison Ad Scripts</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
src = HERE / "_tmp.html"; src.write_text(doc)
pdf = HERE / "ListWithLiaison_Guiones_Barrios.pdf"
subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=4000", f"--print-to-pdf={pdf}", str(src)], check=True, stderr=subprocess.DEVNULL)
src.unlink()
print(pdf)
