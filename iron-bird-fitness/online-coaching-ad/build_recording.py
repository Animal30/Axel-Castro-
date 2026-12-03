# Genera la hoja de grabación para Sam del anuncio de coaching online (HTML -> PDF), mismo estilo que
# fat-burning-ad/build_recording.py. Dos versiones: Fresno + Clovis y West Coast + USA.
# Uso: python3 build_recording.py [fonts.css]
import html, pathlib, subprocess, sys, glob

HERE = pathlib.Path(__file__).parent
FONTS = pathlib.Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else ""
OUT = "IronBird_OnlineCoaching_RecordingScript.pdf"

SETUP = ["Wear the Iron Bird tank. Same spot and same light for both versions, so we can mix the takes.",
         "Phone vertical (9:16), at eye level, good light on your face.",
         "Say each line straight to camera. Short pause between lines; we cut those out in editing.",
         "Do each line 2 or 3 times so we can pick the best take."]

SHARED = ["Most people over 30 already know what to do. What's missing is someone checking in when work, kids and life get in the way.",
          None,
          "With my online coaching you get a training plan and a nutrition plan built around your schedule, my guidance along the way, and access to the Iron Bird app to track your progress.",
          "You do the training. I make sure it's the right training and that you keep showing up, so one busy week doesn't turn into quitting.",
          "Tap “Apply Now” below, fill out the short form, and someone from my team will reach out."]

VERSIONS = [
    dict(title="Train With Sam Online", sub="Version 1 · Fresno + Clovis",
         hooks=["If you live in Fresno or Clovis, you're over 30, and you want a coach in your corner to get in better shape, this is for you.",
                "Hey Fresno and Clovis, there's one reason most people over 30 stop working out, and it has nothing to do with motivation.",
                "Hey Fresno and Clovis, how many gym memberships have you paid for and stopped using? There's a better way to get in shape after 30."],
         intro="I'm Sam, owner of Iron Bird Fitness here in Fresno. I've been coaching for over 10 years, and now I coach people online.",
         same=False),
    dict(title="Train With Sam Online", sub="Version 2 · West Coast + USA (Pacific time)",
         hooks=["If you're over 30 and you want a coach in your corner to get in better shape, this is for you.",
                "There's one reason most people over 30 stop working out, and it has nothing to do with motivation.",
                "How many gym memberships have you paid for and stopped using? There's a better way to get in shape after 30."],
         intro="I'm Sam, owner of Iron Bird Fitness in Fresno, California. I've been coaching for over 10 years, and now I coach people online.",
         same=True),
]

e = lambda s: html.escape(s, quote=False)
N = len(VERSIONS)
pages = []
for i, v in enumerate(VERSIONS):
    lines = list(SHARED); lines[1] = v["intro"]
    items = []
    for n, l in enumerate(lines, 2):
        shared = v["same"] and n != 3
        tag = '<span class="st">SAME AS VERSION 1 · RECORD ONCE</span>' if shared else ""
        items.append(f'<li class="{"same" if shared else ""}"><b>{n:02d}</b><p>{e(l)}</p>{tag}</li>')
    hooks = "".join(f'<div class="hk"><b>{"ABC"[k]}</b><p>{e(h)}</p></div>' for k, h in enumerate(v["hooks"]))
    pages.append(f"""<section class="page">
  <div class="eyebrow">IRON BIRD FITNESS · @IRONBIRDFIT</div>
  <div class="top"><span class="sc"><i></i>FOR SAM</span><span class="tag">RECORDING</span></div>
  <div class="vs">RECORDING SCRIPT · VERSION {i+1} OF {N}</div>
  <h2>{e(v["title"])}</h2>
  <div class="angle">{e(v["sub"])} · read the lines in order, straight to camera</div>
  <div class="facts">
    <div><span>FORMAT</span><b>Talking Head</b></div>
    <div><span>LENGTH</span><b>35-45 sec</b></div>
    <div><span>VIDEO</span><b>Vertical 9:16</b></div>
    <div><span>TAKES</span><b class="kw">2-3 per line</b></div>
  </div>
  <div class="box"><div class="bh"><em>01</em>RECORDING SETUP</div><div class="core">{"".join(f"<p>{e(s)}</p>" for s in SETUP)}</div></div>
  <div class="box cta"><div class="bh"><em>02</em>THE OPENING · RECORD ALL THREE (A, B, C), ONE AT A TIME, EACH FOLLOWED BY LINE 02</div>{hooks}</div>
  <div class="box"><div class="bh"><em>03</em>THE SCRIPT · LINES 02 TO 06, IN THIS ORDER</div><ol>{"".join(items)}</ol></div>
  <div class="foot"><span>IRON BIRD FITNESS · ONLINE COACHING · RECORDING SCRIPT</span><span>{i+1:02d} / {N:02d}</span></div>
</section>""")

CSS = """
@page { size: 8.5in 11in; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: #0b0b0f; font-family: Inter, Arial, sans-serif; color: #f3f3f5; }
.page { width: 8.5in; height: 11in; padding: .62in .61in; position: relative; overflow: hidden; break-after: page; background: #0b0b0f; }
.page:last-child { break-after: auto; }
.eyebrow { font-size: 7.4pt; font-weight: 700; letter-spacing: .1em; color: #5b7cff; }
.top { display: flex; justify-content: space-between; align-items: center; margin-top: 16pt; }
.sc { font-size: 7.4pt; font-weight: 700; letter-spacing: .1em; color: #5b7cff; display: flex; align-items: center; gap: 8pt; }
.sc i { width: 14pt; height: 1.5pt; background: #5b7cff; display: inline-block; }
.tag { font-size: 6.6pt; font-weight: 700; letter-spacing: .1em; color: #f5c518; background: #2b2812; border-radius: 9pt; padding: 3.5pt 8pt; }
.vs { font-size: 7.2pt; font-weight: 700; letter-spacing: .08em; color: #74747e; margin-top: 10pt; }
h2 { font-size: 21.5pt; font-weight: 800; line-height: 1.2; margin-top: 5pt; letter-spacing: -.01em; }
.angle { color: #a2a2ac; font-size: 10pt; margin-top: 4pt; }
.facts { display: grid; grid-template-columns: repeat(4, 1fr); gap: 7pt; margin-top: 12pt; }
.facts div { background: #131318; border: .75pt solid #26262e; border-radius: 5pt; padding: 10pt 10pt 13pt; }
.facts span { display: block; font-size: 6.4pt; letter-spacing: .08em; color: #74747e; margin-bottom: 9pt; }
.facts b { font-size: 9.6pt; font-weight: 700; }
.kw { color: #5b7cff; font-weight: 700; }
.box { background: #131318; border: .75pt solid #26262e; border-radius: 6pt; padding: 13pt 13pt 15pt; margin-top: 9pt; }
.bh { font-size: 7.2pt; font-weight: 700; letter-spacing: .08em; color: #74747e; margin-bottom: 8pt; }
.bh em { font-style: normal; color: #5b7cff; font-size: 9.5pt; margin-right: 8pt; }
.core p { font-size: 8.3pt; color: #a2a2ac; line-height: 1.5; }
.core p + p { margin-top: 1pt; }
ol { list-style: none; }
li { display: flex; gap: 10pt; align-items: baseline; padding: 4pt 0; }
li + li { border-top: .75pt solid #1f1f26; }
li b { color: #5b7cff; font-size: 8.6pt; font-weight: 700; min-width: 14pt; }
li p { font-size: 10.4pt; font-weight: 700; line-height: 1.4; }
.alts p { font-size: 9pt; color: #d6d6de; line-height: 1.6; font-weight: 600; }
.box.cta { background: #10142a; border-color: #2a3466; }
.foot { position: absolute; left: .61in; right: .61in; bottom: .4in; border-top: .75pt solid #1d1d24; padding-top: 7pt; display: flex; justify-content: space-between; font-size: 6.4pt; letter-spacing: .08em; color: #5a5a64; }
"""
CSS += """
li.same p { color: #8a8a94; font-weight: 600; }
li.same .st { margin-left: auto; font-size: 6pt; font-weight: 700; letter-spacing: .08em; color: #f5c518; white-space: nowrap; }
.hk { display: flex; gap: 10pt; align-items: baseline; padding: 4pt 0; }
.hk + .hk { border-top: .75pt solid #1f1f26; }
.hk b { color: #f5c518; font-size: 8.6pt; min-width: 14pt; }
.hk p { font-size: 10.4pt; font-weight: 700; line-height: 1.4; }
.facts div { padding-bottom: 9pt; }
.box { margin-top: 7pt; padding-bottom: 11pt; }
"""
doc = f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><title>Iron Bird Fitness · Recording Script</title><style>{FONTS}</style><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
src = HERE / "_tmp_rec.html"; src.write_text(doc)
chrome = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[-1]
subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=4000",
                f"--print-to-pdf={HERE/OUT}", str(src)], check=True, stderr=subprocess.DEVNULL)
src.unlink(); print(HERE/OUT)
