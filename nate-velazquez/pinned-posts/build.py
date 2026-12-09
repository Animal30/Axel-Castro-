# Nate's 3 pinned posts: posting calendar + scripts (HTML -> PDF). Run: python3 build.py
import html, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
ACC = "#FF7A1A"
def esc(s): return html.escape(s, quote=False)

CTA = "Tap the link in my bio and answer 3 quick questions. I'll call you within 24 hours."

POSTS = [
    dict(slot="PIN 1 · LEFT", title="Who I Am", goal="A visitor knows who Nate is and who he helps in 30 seconds.",
         length="~30 sec", cover="QUIT BY WEEK 3?", post="Tue Dec 15",
         hook="Quit every diet by week 3?", hook_screen="QUIT EVERY DIET BY WEEK 3?",
         alts=["You don't need another diet. You need someone checking in every week.",
               "I'm not the coach who hands you a meal plan and disappears."],
         core=["I'm Nate, a nutrition coach in Tampa.",
               "{{One line in Nate's words: why he coaches. His own story, not a made-up one.}}",
               "Most people I coach are busy, over 30, and they've already tried keto, apps, and fasting.",
               "They aren't lazy. Their plan was built for a perfect week, and nobody has one.",
               "So we build yours around the food you already eat.",
               "Every Sunday you check in. I read it. Late meeting on Wednesday? We adjust.",
               "You never restart on a Monday again."],
         cta=CTA + " No more week 3.",
         screen=[("0:00", "QUIT EVERY DIET BY WEEK 3?"), ("0:03", "NATE · NUTRITION COACH · TAMPA"),
                 ("0:12", "BUSY. OVER 30. TRIED IT ALL."), ("0:17", "BUILT FOR A PERFECT WEEK"),
                 ("0:22", "YOUR FOOD. WEEKLY CHECK-INS."), ("0:31", "LINK IN BIO · 3 QUESTIONS")],
         film="Talking head, eye level, one location. Change framing every line (wide, close, walking into the kitchen, opening the fridge). The hook line starts already mid-motion, not on a still face.",
         score="Hook 81 STRONG · Human score 79.9 PASS"),
    dict(slot="PIN 2 · MIDDLE", title="How I Can Help You", goal="A visitor understands exactly what coaching with Nate looks like.",
         length="~35 sec", cover="WHAT HAPPENS AFTER THE PLAN", post="Sun Dec 13",
         hook="A meal plan won't fix your weight. What happens after it will.", hook_screen="A MEAL PLAN WON'T FIX THIS",
         alts=["If you've quit 3 diets this year, watch this before you try a fourth.",
               "Here's what happens when you hire me. And it's not a meal plan."],
         core=["Week 1, we look at your goals, your schedule, and what you actually eat on a Tuesday.",
               "Then we set your calories, your protein, and 3 or 4 meals you like.",
               "That's the easy part.",
               "Every week you check in. I read it, and you get one clear change to make.",
               "Work dinner on Thursday? Your kid's birthday? We adjust.",
               "You don't start over."],
         cta=CTA + " We'll plan what comes after.",
         screen=[("0:00", "A MEAL PLAN WON'T FIX THIS"), ("0:05", "WEEK 1: YOUR REAL LIFE"),
                 ("0:10", "CALORIES · PROTEIN · MEALS YOU LIKE"), ("0:16", "WEEKLY CHECK-IN"),
                 ("0:21", "LIFE HAPPENS? WE ADJUST."), ("0:29", "LINK IN BIO · 3 QUESTIONS")],
         film="Nate already recorded a \"When you hire me\" video that covers the middle. Re-record only the hook and the CTA, and edit the rest from that footage. B-roll: phone check-in form, grocery cart, a plate he'd actually eat.",
         score="Hook 80 STRONG · Human score 84.2 PASS"),
    dict(slot="PIN 3 · RIGHT", title="Client Testimonial (Sabita)", goal="Proof. A real client, in her own words, right before the visitor taps the link.",
         length="~35 sec", cover="SHE KEPT HER FAVORITE FOODS", post="Fri Dec 11",
         hook="Sabita kept her favorite foods. She stopped overeating.", hook_screen="SHE KEPT HER FAVORITE FOODS",
         alts=["You're not failing your diet. Your diet is failing you. Sabita found out.",
               "You don't have to give up the food you love to lose weight. Ask Sabita."],
         core=["SABITA (clip 0:15-0:19): \"Not trying to cut down or give up on everything that I enjoy.\" (cut the \"um\" before it)",
               "SABITA (clip 0:34-0:36): \"Replacing juice with more water.\" (she says \"replacing, um, juice\": cut the \"um\")",
               "SABITA (clip 0:40-0:46): \"Just because you need to cut back on certain things doesn't mean you don't get to enjoy them.\"",
               "SABITA (clip 1:10-1:12): \"I'm human, and I cheat.\"",
               "SABITA (clip 1:23-1:25): \"He's always been able to bring me back.\"",
               "NATE (voiceover over her clip): No more McDonald's fries just to get some energy.",
               "NATE: She still eats what she likes. For months now, every single week, she's had me in her corner."],
         cta=CTA + " Keep your favorite foods.",
         screen=[("0:00", "SHE KEPT HER FAVORITE FOODS"), ("0:03", "REAL CLIENT · SABITA"),
                 ("0:09", "JUICE → WATER"), ("0:13", "STILL ENJOYS HER FOOD"),
                 ("0:20", "BAD DAYS HAPPEN"), ("0:30", "LINK IN BIO · 3 QUESTIONS")],
         film="Her video is already recorded (the one used in the ads). Use only her real words, trimmed, never reworded. Clip times are from the original video, checked against the word-by-word transcript. Hook as text on screen at frame 1 over her face. Nate records only the last 2 lines and the CTA. Burn in captions: most people watch muted.",
         score="Hook 83 STRONG · Her quotes stay word for word"),
]

CAL = [
    ("Thu Dec 10", "Record", "One 20-minute session: hook + CTA for all 3, plus the full \"Who I Am\" script. Same shirt for all 3 is fine."),
    ("Fri Dec 11", "Post + pin", "Testimonial (Sabita). Pin it right away."),
    ("Sun Dec 13", "Post + pin", "How I Can Help You. Pin it."),
    ("Tue Dec 15", "Post + pin", "Who I Am. Pin it last so it shows up first, on the left."),
    ("Wed Dec 16", "Clean up", "Unpin the old photo. Check the grid on a phone: the 3 covers should read left to right as one story."),
]

pages = []
cal_rows = "".join(f"<tr><td class='d'>{d}</td><td class='a'>{a}</td><td>{esc(t)}</td></tr>" for d, a, t in CAL)
order = "".join(f"<div class='pin'><span>{p['slot']}</span><b>{esc(p['title'])}</b><em>COVER: “{esc(p['cover'])}”</em><i>{esc(p['goal'])}</i></div>" for p in POSTS)
pages.append(f"""<section class="page">
  <div class="eyebrow">NATE VELAZQUEZ · @_NATEVELAZQUEZ</div>
  <h1>3 Pinned Posts</h1>
  <div class="angle">The first thing someone sees after an ad sends them to your profile. Left to right, it tells one story: who you are, how you help, the proof.</div>
  <div class="vs">PROFILE ORDER</div>
  <div class="pins">{order}</div>
  <div class="vs">CALENDAR</div>
  <table>{cal_rows}</table>
  <div class="box note"><p>Instagram shows the post you pinned last on the left. That's why the testimonial goes up first and "Who I Am" goes up last. Every post ends with the same ask, so a visitor gets one clear next step no matter which one they watch.</p></div>
  <div class="foot"><span>NATE VELAZQUEZ · PINNED POSTS</span><span>01 / 04</span></div>
</section>""")

for i, p in enumerate(POSTS):
    core = "".join(f"<p>{esc(c)}</p>" for c in p["core"]).replace("{{", "<mark>").replace("}}", "</mark>")
    scr = "".join(f"<div><span>{t}</span>{esc(s)}</div>" for t, s in p["screen"])
    pages.append(f"""<section class="page">
  <div class="eyebrow">NATE VELAZQUEZ · @_NATEVELAZQUEZ</div>
  <div class="top"><span class="sc"><i></i>{p['slot']}</span><span class="tag">POST {p['post'].upper()}</span></div>
  <h2>{esc(p['title'])}</h2>
  <div class="angle">{esc(p['goal'])}</div>
  <div class="facts"><div><span>LENGTH</span><b>{p['length']}</b></div><div><span>FORMAT</span><b>Reel 9:16</b></div><div><span>COVER TEXT</span><b>{esc(p['cover'])}</b></div><div><span>CHECKS</span><b>{esc(p['score'])}</b></div></div>
  <div class="box"><div class="bh"><em>01</em>THE HOOK · FIRST 3 SECONDS</div><p class="hook">“{esc(p['hook'])}”</p>
    <div class="alts"><span>BACKUP HOOKS</span>{''.join(f'<p>“{esc(h)}”</p>' for h in p['alts'])}</div></div>
  <div class="box"><div class="bh"><em>02</em>THE MESSAGE</div><div class="core">{core}</div></div>
  <div class="box cta"><div class="bh"><em>03</em>CALL TO ACTION</div><p class="hook">“{esc(p['cta'])}”</p></div>
  <div class="two"><div class="box"><div class="bh">ON-SCREEN TEXT</div><div class="scr">{scr}</div></div>
  <div class="box"><div class="bh">HOW TO FILM IT</div><p class="small">{esc(p['film'])}</p></div></div>
  <div class="foot"><span>NATE VELAZQUEZ · PINNED POSTS</span><span>{i+2:02d} / 04</span></div>
</section>""")

CSS = f"""
@page {{ size: letter; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ background: #0a0a0a; font-family: Inter, Arial, sans-serif; color: #f4f4f4; }}
.page {{ width: 8.5in; height: 11in; padding: .6in .6in .6in; position: relative; overflow: hidden; break-after: page; background: #0a0a0a; }}
.page:last-child {{ break-after: auto; }}
.eyebrow {{ font-size: 8pt; font-weight: 700; letter-spacing: .1em; color: {ACC}; }}
h1 {{ font-size: 30pt; font-weight: 800; margin-top: 14pt; }}
h2 {{ font-size: 21pt; font-weight: 800; margin-top: 10pt; }}
.angle {{ color: #a8a8a8; font-size: 10pt; margin-top: 5pt; line-height: 1.5; }}
.vs {{ font-size: 8pt; font-weight: 700; letter-spacing: .1em; color: #6b6b6b; margin: 18pt 0 8pt; }}
.pins {{ display: grid; grid-template-columns: repeat(3,1fr); gap: 8pt; }}
.pin {{ background: #141414; border: .75pt solid #262626; border-top: 2.5pt solid {ACC}; border-radius: 7pt; padding: 11pt; }}
.pin span {{ font-size: 7pt; font-weight: 700; letter-spacing: .08em; color: {ACC}; }}
.pin b {{ display: block; font-size: 12pt; margin: 6pt 0 5pt; }}
.pin em {{ display: block; font-style: normal; font-size: 7.6pt; font-weight: 700; color: #e6e6e6; margin-bottom: 6pt; }}
.pin i {{ font-style: normal; font-size: 8.2pt; color: #a8a8a8; line-height: 1.5; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; }}
td {{ border-bottom: .75pt solid #222; padding: 9pt 6pt; color: #bdbdbd; vertical-align: top; line-height: 1.5; }}
td.d {{ color: #fff; font-weight: 700; width: 1in; }} td.a {{ color: {ACC}; font-weight: 700; width: .95in; }}
.top {{ display: flex; justify-content: space-between; align-items: center; margin-top: 14pt; }}
.sc {{ font-size: 8.2pt; font-weight: 700; letter-spacing: .08em; color: {ACC}; display: flex; align-items: center; gap: 8pt; }}
.sc i {{ width: 14pt; height: 1.5pt; background: {ACC}; display: inline-block; }}
.tag {{ font-size: 7.3pt; font-weight: 700; letter-spacing: .1em; padding: 3pt 9pt; border-radius: 10pt; color: {ACC}; background: rgba(255,122,26,.14); }}
.facts {{ display: grid; grid-template-columns: .7fr .7fr 1.3fr 1.3fr; gap: 6pt; margin-top: 12pt; }}
.facts div {{ background: #141414; border: .75pt solid #262626; border-radius: 6pt; padding: 8pt 9pt; }}
.facts span {{ display: block; font-size: 6.8pt; letter-spacing: .06em; color: #6b6b6b; margin-bottom: 5pt; }}
.facts b {{ font-size: 8.4pt; font-weight: 700; }}
.box {{ background: #141414; border: .75pt solid #262626; border-radius: 7pt; padding: 10pt 12pt; margin-top: 8pt; }}
.bh {{ font-size: 7.6pt; font-weight: 700; letter-spacing: .08em; color: #6b6b6b; margin-bottom: 6pt; }}
.bh em {{ font-style: normal; color: {ACC}; font-size: 9.6pt; margin-right: 7pt; }}
.hook {{ font-size: 11pt; font-weight: 700; line-height: 1.45; }}
.core p {{ font-size: 9pt; color: #c4c4c4; line-height: 1.6; }}
.core p + p {{ margin-top: 4pt; }}
mark {{ background: rgba(255,122,26,.18); color: {ACC}; padding: 0 3pt; border-radius: 3pt; }}
.box.cta {{ background: #1c1108; border-color: #5a2d0c; }}
.alts {{ margin-top: 8pt; padding-top: 7pt; border-top: .75pt solid #262626; }}
.alts span {{ display: block; font-size: 6.8pt; font-weight: 700; letter-spacing: .08em; color: #6b6b6b; margin-bottom: 3pt; }}
.alts p {{ font-size: 8.6pt; color: #a8a8a8; line-height: 1.55; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; }}
.scr div {{ font-size: 8pt; font-weight: 700; color: #e6e6e6; padding: 2.5pt 0; }}
.scr span {{ display: inline-block; width: 30pt; color: {ACC}; }}
.small {{ font-size: 8.4pt; color: #b0b0b0; line-height: 1.6; }}
.box.note {{ margin-top: 14pt; }} .box.note p {{ font-size: 8.6pt; color: #a8a8a8; line-height: 1.65; }}
.foot {{ position: absolute; left: .6in; right: .6in; bottom: .4in; display: flex; justify-content: space-between; border-top: .75pt solid #1f1f1f; padding-top: 9pt; font-size: 7pt; letter-spacing: .06em; color: #666; }}
"""

doc = f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><title>Nate Velazquez Pinned Posts</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
src = HERE / "_tmp.html"; src.write_text(doc)
pdf = HERE / "NateVelazquez_PinnedPosts.pdf"
subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=4000", f"--print-to-pdf={pdf}", str(src)], check=True, stderr=subprocess.DEVNULL)
src.unlink()
print(pdf)
