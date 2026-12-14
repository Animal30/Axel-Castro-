# Genera el reporte en inglés de las campañas Housing de List With Liaison (Meta Ads).
# Uso: python3 build.py   (deja ListWithLiaison_Housing_Report.pdf en esta carpeta)
import pathlib, subprocess

HERE = pathlib.Path(__file__).parent
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"

CAMPAIGNS = [  # name, start, spend, form opens (link clicks), leads
    ("Pembroke Pines", "Nov 25", 271.95, 133, 6),
    ("SocialSizzle (first version)", "Nov 19", 122.18, 24, 1),
    ("Stop Paying 6% VSL", "Nov 21", 105.12, 46, 1),
    ("Static ads / 6 cities", "Dec 10", 64.14, 14, 0),
    ("Silver Lakes", "Dec 5", 59.07, 24, 0),
    ("SocialSizzle / 6 cities", "Dec 11", 52.71, 6, 0),
    ("AI Woman", "Nov 19", 46.49, 7, 0),
    ("Commissions Optional", "Dec 7", 41.54, 16, 0),
]
spend = sum(c[2] for c in CAMPAIGNS); opens = sum(c[3] for c in CAMPAIGNS); leads = sum(c[4] for c in CAMPAIGNS)

def money(x): return f"${x:,.2f}"
rows = "".join(
    f"<tr><td>{n}</td><td>{s}</td><td class='r'>{money(sp)}</td><td class='r'>{o}</td><td class='r'><b>{l}</b></td>"
    f"<td class='r'>{money(sp/l) if l else '—'}</td></tr>" for n, s, sp, o, l in CAMPAIGNS)
rows += (f"<tr class='tot'><td>Total</td><td></td><td class='r'>{money(spend)}</td><td class='r'>{opens}</td>"
         f"<td class='r'>{leads}</td><td class='r'>{money(spend/leads)}</td></tr>")

page1 = f'''<section class="page">
  <div class="eyebrow">LIST WITH LIAISON · META ADS REPORT</div>
  <h1>Housing campaigns: results and next steps</h1>
  <p class="lead">All Meta campaigns run under the Housing special ad category with the new lead form, from November 19 to December 14, 2026. Facebook and Instagram, Broward County.</p>
  <div class="kpis">
    <div><span>TOTAL SPEND</span><b>{money(spend)}</b></div>
    <div><span>LEADS</span><b>{leads}</b></div>
    <div><span>COST PER LEAD</span><b>{money(spend/leads)}</b></div>
    <div><span>FORM COMPLETION</span><b>{leads/opens*100:.0f}%</b></div>
  </div>
  <div class="box"><div class="bh"><em>01</em>RESULTS BY CAMPAIGN</div>
    <table><tr><th>Campaign</th><th>Start</th><th class="r">Spend</th><th class="r">Form opens</th><th class="r">Leads</th><th class="r">Cost / lead</th></tr>{rows}</table>
    <p class="small">"Form opens" = people who clicked the ad button, which opens the lead form. All campaigns are currently paused.</p></div>
  <div class="box"><div class="bh"><em>02</em>KEY FINDINGS</div>
    <p><b>Pembroke Pines is the only clear winner.</b> It brought 6 of the 8 leads at $45 each. Its hook named the neighborhood and gave concrete proof ("I've already saved your neighbors over $24,000").</p>
    <p><b>The ads get attention; the form loses people.</b> 270 people opened the form and only 8 sent it (3%). A typical Meta lead form converts 15% to 30% of opens.</p>
    <p><b>Since December 5: $217 spent, 60 form opens, 0 leads.</b> The static carousels had a good click-through rate (up to 2.4%), so the drop happens inside the form, not in the ad.</p>
    <p><b>Housing rules limit targeting.</b> No ZIP code, age or neighborhood targeting; only cities with a 15-mile radius. Results got 3 to 6 times more expensive after the switch to Housing.</p></div>
  <div class="foot"><span>LIST WITH LIAISON · META ADS</span><span>01 / 02</span></div>
</section>'''

page2 = '''<section class="page">
  <div class="eyebrow">LIST WITH LIAISON · META ADS REPORT</div>
  <div class="box"><div class="bh"><em>03</em>WHY PEOPLE OPEN THE FORM BUT DON'T SEND IT</div>
    <p>These are the usual causes. We need to review the current form against each one:</p>
    <ul>
      <li><b>Too many questions,</b> or open-ended ones. Every extra question loses people.</li>
      <li><b>"Higher intent" form type,</b> which adds a review screen before submitting. Many people drop off there.</li>
      <li><b>Fields that are not pre-filled,</b> so people have to type their name, email or phone.</li>
      <li><b>No trust line.</b> A required phone number without saying who calls and why scares people off.</li>
    </ul></div>
  <div class="box"><div class="bh"><em>04</em>RECOMMENDED NEXT STEPS</div>
    <ol>
      <li><b>Fix the form first.</b> Shorter version: name, phone and email pre-filled, at most one multiple-choice question (for example "When are you thinking of selling?"), "more volume" type, and a trust line such as "Michael will text you your numbers. No spam." Meta forms can't be edited, so this means a new form connected to the ads.</li>
      <li><b>Restart with what already worked.</b> Pembroke Pines, with the new form, is the safest test.</li>
      <li><b>Test new neighborhood hooks.</b> Scripts are ready for Weston, Parkland, Southwest Ranches and Fort Lauderdale (Las Olas, Victoria Park, Coral Ridge), plus two new angles: "My home didn't sell" and "What's your home worth today?". Proof lines should only be used if they are real.</li>
      <li><b>Judge each ad after about $100 of spend,</b> by cost per lead and by lead quality (how many actually want to sell).</li>
      <li><b>Consider a WhatsApp or Messenger version</b> if the new form still doesn't convert after about 15 more opens.</li>
    </ol></div>
  <div class="box note"><div class="bh"><em>05</em>NOTES</div>
    <p>Figures come from Meta Ads Manager (lifetime of each campaign) as of December 14, 2026.</p>
    <p>This report assumes every Housing campaign uses the new lead form. If one of the first campaigns (Nov 19 or 21) still used an older form, totals shift slightly.</p>
    <p>A retargeting test (people who opened the form but didn't submit) was set up, but the audience was too small for Meta to deliver, so the campaign was switched to an open audience in the 6 cities.</p></div>
  <div class="foot"><span>LIST WITH LIAISON · META ADS</span><span>02 / 02</span></div>
</section>'''

CSS = """
@page { size: letter; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: #0c1112; font-family: Inter, Arial, sans-serif; color: #f2f5f4; }
.page { width: 8.5in; height: 11in; padding: 0.62in 0.62in 0.6in; position: relative; overflow: hidden; break-after: page; background: #0c1112; }
.page:last-child { break-after: auto; }
.eyebrow { font-size: 8.2pt; font-weight: 700; letter-spacing: .1em; color: #5af5b1; }
h1 { font-size: 21pt; font-weight: 800; line-height: 1.2; margin-top: 14pt; }
.lead { color: #a7b3b0; font-size: 9.8pt; line-height: 1.6; margin-top: 8pt; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 7pt; margin-top: 14pt; }
.kpis div { background: #131b1a; border: .75pt solid #22302d; border-radius: 6pt; padding: 10pt 11pt 12pt; }
.kpis span { display: block; font-size: 7pt; letter-spacing: .06em; color: #66716e; margin-bottom: 7pt; }
.kpis b { font-size: 16pt; font-weight: 800; color: #5af5b1; }
.box { background: #131b1a; border: .75pt solid #22302d; border-radius: 7pt; padding: 12pt 13pt; margin-top: 10pt; }
.bh { font-size: 7.9pt; font-weight: 700; letter-spacing: .08em; color: #66716e; margin-bottom: 8pt; }
.bh em { font-style: normal; color: #5af5b1; font-size: 9.8pt; margin-right: 7pt; }
.box p, .box li { font-size: 9pt; color: #c3ccca; line-height: 1.6; }
.box p + p { margin-top: 6pt; }
.box b { color: #f2f5f4; }
ul, ol { padding-left: 14pt; } li + li { margin-top: 5pt; }
table { width: 100%; border-collapse: collapse; font-size: 8.6pt; }
th { text-align: left; font-size: 7.2pt; letter-spacing: .06em; color: #66716e; font-weight: 700; padding: 0 6pt 5pt 0; }
td { padding: 4pt 6pt 4pt 0; border-top: .75pt solid #22302d; color: #dfe6e4; }
.r { text-align: right; }
tr.tot td { font-weight: 800; color: #5af5b1; border-top: 1.2pt solid #5af5b1; }
.small { font-size: 7.4pt !important; color: #66716e !important; margin-top: 7pt; }
.box.note p { font-size: 8.2pt; color: #a7b3b0; }
.foot { position: absolute; left: .62in; right: .62in; bottom: .42in; display: flex; justify-content: space-between; border-top: .75pt solid #1f2a28; padding-top: 10pt; font-size: 7.1pt; letter-spacing: .06em; color: #66716e; }
"""

doc = f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><title>List With Liaison Housing Report</title><style>{CSS}</style></head><body>{page1}{page2}</body></html>"
src = HERE / "_tmp.html"; src.write_text(doc)
pdf = HERE / "ListWithLiaison_Housing_Report.pdf"
subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=4000", f"--print-to-pdf={pdf}", str(src)], check=True, stderr=subprocess.DEVNULL)
src.unlink()
print(pdf)
