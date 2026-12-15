# Durell Lorenz: talking guide for the 3 pinned posts (HTML -> PDF). In English, written to Durell.
# Only what he says. Filming, on-screen text, captions and design are handled by the team.
# Run: python3 build.py   (needs Playwright's Chromium, and internet for the Anton font)
import base64, html, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
COVER = base64.b64encode((HERE / "cover.jpg").read_bytes()).decode()
E = lambda s: html.escape(s, quote=False)
KW = "START"
K = f'<span class="kw">{KW}</span>'

def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

def box(n, title, body, cls=""):
    return f'<div class="box {cls}"><div class="bh"><em>{n}</em>{title}</div>{body}</div>'

def page(body, num, label):
    return f'''<section class="page">
  <div class="eyebrow">DURELL LORENZ · @PERFECTPERSONAA · PINNED POSTS</div>
  {body}
  <div class="foot"><span>{label}</span><span>{num}</span></div>
</section>'''

def post(n, title, sub, length, hooks, points, cta, note=""):
    alts = "".join(f"<p>“{h}”</p>" for h in hooks[1:])
    return f'''
  <div class="top"><span class="sc"><i></i>PINNED POST {n} OF 3</span><span class="tag">VIDEO · {length}</span></div>
  <h2>{title}</h2>
  <div class="angle">{sub}</div>
  {box("01", "HOW TO OPEN · FIRST 3 SECONDS", f'<p class="hook">“{hooks[0]}”</p><div class="alts"><span>OR, IF IT FEELS MORE LIKE YOU</span>{alts}</div>')}
  {box("02", "WHAT TO TALK ABOUT", '<p class="note">Read the points, then say them your way. No need to memorize anything.</p>' + ul(points))}
  {box("03", "HOW TO CLOSE", f'<p class="hook">“{cta}”</p>', "cta")}
  {f'<p class="pnote">{note}</p>' if note else ''}
'''

pages = []

# ---------- Cover ----------
pages.append(f'''<section class="page cover">
  <div class="cv-photo" style="background-image:url(data:image/jpeg;base64,{COVER})"></div>
  <div class="cv-shade"></div>
  <div class="cv-in">
    <div class="eyebrow">DURELL LORENZ · @PERFECTPERSONAA</div>
    <h1><span class="w">YOUR 3</span><br><span class="p">PINNED</span><br><span class="y">POSTS</span></h1>
    <p class="cv-sub">What to talk about in the three videos that will live at the top of your profile.</p>
    <div class="cv-tags"><span>Personal training · Tampa</span><span>Online coaching</span><span>Zumba</span></div>
  </div>
  <div class="foot"><span>PREPARED FOR DURELL BY NAHUEL &amp; AXEL</span><span>DECEMBER 2026</span></div>
</section>''')

# ---------- Intro ----------
intro = f'''
  <div class="top"><span class="sc"><i></i>BEFORE YOU START</span><span class="tag">READ FIRST</span></div>
  <h2>Why these 3 videos</h2>
  <p class="lead">These are the first three things people see when they open your profile. Each one answers a question they have about you.</p>
  <div class="three">
    <div><em>01</em><b>Who are you?</b><span>Meet Durell</span><p>Share your story, your energy and your faith. People connect with you before they train with you.</p></div>
    <div><em>02</em><b>How can people work with you?</b><span>3 ways to train with me</span><p>Personal training, online coaching and Zumba, explained simply.</p></div>
    <div><em>03</em><b>Why does your way work?</b><span>Cardio isn't enough</span><p>Teach something real and show your method. This is the one that turns followers into clients.</p></div>
  </div>
  {box("A", "WHO YOU'RE TALKING TO", ul([
      "People of all genders, 28 to 50, in Tampa. Many of them already dance in your classes.",
      "They do cardio and classes, but their body isn't changing the way they want.",
      "The weight room feels intimidating, or they've started before and lost consistency.",
      "They want to feel <b>strong and confident</b>, not just lose weight.",
      "Talk to one of them, like you would after class. Not to “everyone”.",
  ]))}
  {box("B", "ONE WORD AT THE END OF EVERY VIDEO", f'<p class="txt">All three videos close the same way: <b>“DM me the word {K}.”</b> When someone sends it, reply personally, ask about their goal, and invite them to a free assessment.</p>', "cta")}
'''
pages.append(page(intro, "01 / 04", "BEFORE YOU START"))

# ---------- Post 1 ----------
pages.append(page(post(1, "Meet Durell", "Who you are, what you believe and who you help", "45-60 SEC",
    ["I'm Durell, a personal trainer here in Tampa. If we haven't met yet, here's what you should know about me.",
     "The secret to getting ahead is getting started. Let me tell you what that means to me.",
     "Three things you should know about me before you ever train with me."],
    ["<b>Introduce yourself:</b> personal trainer here in Tampa, helping people get stronger in person and online. Mention that you also teach Zumba and group fitness, and that you bring that same energy to every session.",
     "<b>Tell your real start:</b> one honest moment from your story. When fitness changed something for you, or when you decided to start. Two or three sentences. This is the part people remember.",
     "<b>Share what you believe:</b> the secret to getting ahead is getting started. Starting is the hardest part, and you're there for that first step and every step after.",
     "<b>Say what you help people with:</b> strength, endurance, real body transformation, accountability and confidence.",
     "<b>Show how it feels to train with you:</b> God first, always. You work hard and you have fun.",
     "<b>Say who it's for:</b> people who do cardio and don't see changes, or who feel nervous in the weight room."],
    f"I train people in person here in Tampa, and I'm opening online coaching. If you're ready to get started, DM me the word {K}."),
    "02 / 04", "PINNED POST 1 · MEET DURELL"))

# ---------- Post 2 ----------
pages.append(page(post(2, "3 Ways to Train With Me", "Your offer, simple and clear. No prices: let people ask.", "30-45 SEC",
    ["There are three ways to train with me, and one of them is right for you.",
     "Whether you're in Tampa or not, you can train with me. Here's how.",
     "People ask me all the time how they can work with me. Here are your three options."],
    ["<b>Option 1, personal training in Tampa:</b> in person, built around your goals. Strength, endurance and real transformation, 2-3 times a week.",
     "<b>Option 2, online coaching:</b> a program made for you, weekly check-ins and feedback on your form, wherever you live. You're opening the first spots now.",
     "<b>Option 3, Zumba:</b> come dance with you at EōS Fitness and Crunch Fitness. Every level, no experience needed.",
     "<b>How it starts:</b> every client begins with a free assessment. You talk about their goals, see where they are today and build their plan. No pressure.",
     "<b>If they're not sure which one:</b> tell them to message you and you'll be honest about where to start."],
    f"Not sure which one is for you? DM me the word {K}, tell me your goal, and I'll tell you where I'd start."),
    "03 / 04", "PINNED POST 2 · 3 WAYS TO TRAIN WITH ME"))

# ---------- Post 3 ----------
pages.append(page(post(3, "Why Cardio Alone Isn't Changing Your Body", "Teach something real and show your method", "35-50 SEC",
    ["I teach Zumba, and I'm about to tell you something most cardio lovers don't want to hear.",
     "Doing cardio four times a week and your body still looks the same? This is for you.",
     "Cardio burns calories. Strength changes your shape."],
    ["<b>Cardio is great:</b> for the heart, endurance and mood. Tell them to keep dancing.",
     "<b>But it's not what changes your shape:</b> to look and feel different, you need to build muscle.",
     "<b>Strength training 2-3 times a week:</b> squats, hinges, pushes, pulls. Nothing crazy.",
     "<b>Get a little stronger every week:</b> a bit more weight or one more rep. That's where the change happens.",
     "<b>Recovery matters:</b> sleep and enough protein. The body changes when you rest, not only when you sweat.",
     "<b>Your method, Get Started:</b> free assessment, a plan built for them, training with weekly check-ins, transformation."],
    f"If you're ready to add strength to your routine and don't know where to start, DM me the word {K}. I'll tell you where I'd begin with you."),
    "04 / 04", "PINNED POST 3 · CARDIO ISN'T ENOUGH"))

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Anton&display=swap');
@page { size: letter; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: #0b0b10; font-family: Inter, Arial, sans-serif; color: #f6f5f8; }
.page { width: 8.5in; height: 11in; padding: .58in .6in .6in; position: relative; overflow: hidden; break-after: page; background: #0b0b10; }
.page:last-child { break-after: auto; }
.page::before { content: ""; position: absolute; width: 5in; height: 5in; left: -2in; top: -2.2in; background: radial-gradient(circle, rgba(255,46,136,.22), transparent 65%); }
.page::after { content: ""; position: absolute; width: 5in; height: 5in; right: -2.2in; bottom: -2.4in; background: radial-gradient(circle, rgba(25,227,214,.13), transparent 65%); }
.page > * { position: relative; z-index: 1; }
.eyebrow { font-size: 7.8pt; font-weight: 700; letter-spacing: .14em; color: #19e3d6; }
.foot { position: absolute; left: .6in; right: .6in; bottom: .38in; display: flex; justify-content: space-between; border-top: .75pt solid #24232c; padding-top: 9pt; font-size: 7pt; letter-spacing: .08em; color: #6c6a76; }
.top { display: flex; justify-content: space-between; align-items: center; margin-top: 14pt; }
.sc { font-size: 8pt; font-weight: 700; letter-spacing: .1em; color: #ff2e88; display: flex; align-items: center; gap: 8pt; }
.sc i { width: 14pt; height: 1.5pt; background: #ff2e88; display: inline-block; }
.tag { font-size: 7.2pt; font-weight: 700; letter-spacing: .1em; padding: 3pt 9pt; border-radius: 10pt; color: #ffd23f; background: rgba(255,210,63,.13); }
h2 { font-family: Anton, Impact, sans-serif; font-weight: 400; font-size: 27pt; line-height: 1.05; margin-top: 7pt; text-transform: uppercase; letter-spacing: .01em; }
.angle { color: #a9a7b4; font-size: 9.8pt; margin-top: 5pt; }
.lead { color: #c9c7d2; font-size: 10pt; line-height: 1.6; margin-top: 8pt; }
.facts { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6pt; margin-top: 11pt; }
.facts div { background: #14131a; border: .75pt solid #25242d; border-radius: 6pt; padding: 8pt 9pt 10pt; }
.facts span { display: block; font-size: 6.8pt; letter-spacing: .08em; color: #6c6a76; margin-bottom: 6pt; }
.facts b { font-size: 9.2pt; font-weight: 700; }
.kw { color: #ff2e88; font-weight: 800; letter-spacing: .03em; }
.box { background: #14131a; border: .75pt solid #25242d; border-radius: 7pt; padding: 13pt 14pt; margin-top: 11pt; }
.bh { font-size: 7.6pt; font-weight: 700; letter-spacing: .09em; color: #77758a; margin-bottom: 6pt; }
.bh em { font-style: normal; color: #19e3d6; font-size: 9.4pt; margin-right: 6pt; }
.hook { font-size: 12pt; font-weight: 700; line-height: 1.45; }
.box.cta { background: linear-gradient(135deg, rgba(255,46,136,.14), rgba(25,227,214,.08)); border-color: rgba(255,46,136,.45); }
.alts { margin-top: 7pt; padding-top: 7pt; border-top: .75pt solid #25242d; }
.alts span { display: block; font-size: 6.6pt; font-weight: 700; letter-spacing: .08em; color: #6c6a76; margin-bottom: 3pt; }
.alts p { font-size: 9.6pt; color: #b3b1bd; line-height: 1.55; }
ul { list-style: none; }
li { font-size: 9.6pt; color: #b9b7c3; line-height: 1.6; padding-left: 12pt; position: relative; }
li + li { margin-top: 6pt; }
li::before { content: ""; position: absolute; left: 0; top: 5.5pt; width: 5pt; height: 5pt; border-radius: 50%; background: #ff2e88; }
li b, .txt b { color: #f6f5f8; }
ul.sm li { font-size: 8.2pt; }
.note { font-size: 8pt; color: #ffd23f; margin-bottom: 6pt; font-style: italic; }
.txt { font-size: 9pt; color: #b9b7c3; line-height: 1.6; }
.txt.sm { font-size: 8.2pt; }
.txt + .txt { margin-top: 5pt; }
.pnote { font-size: 8pt; color: #77758a; font-style: italic; margin-top: 8pt; }
.muted { color: #77758a !important; font-style: italic; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; }
.two .box { margin-top: 8pt; }
.three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 7pt; margin-top: 12pt; }
.three div { background: #14131a; border: .75pt solid #25242d; border-radius: 7pt; padding: 11pt; }
.three em { font-family: Anton, Impact, sans-serif; font-style: normal; font-size: 22pt; color: #ff2e88; display: block; line-height: 1; }
.three div:nth-child(2) em { color: #19e3d6; } .three div:nth-child(3) em { color: #ffd23f; }
.three b { display: block; font-size: 10.5pt; margin-top: 6pt; }
.three span { display: block; font-size: 7.4pt; color: #77758a; margin-top: 3pt; letter-spacing: .02em; }
.three p { font-size: 8.4pt; color: #b3b1bd; line-height: 1.5; margin-top: 6pt; }
table.slides { width: 100%; border-collapse: separate; border-spacing: 0 4pt; margin-top: 8pt; }
.slides th { text-align: left; font-size: 6.8pt; letter-spacing: .09em; color: #6c6a76; padding: 0 8pt 2pt; }
.slides td { background: #14131a; padding: 7pt 8pt; vertical-align: top; border-top: .75pt solid #25242d; border-bottom: .75pt solid #25242d; }
.slides td:first-child { border-left: .75pt solid #25242d; border-radius: 6pt 0 0 6pt; }
.slides td:last-child { border-right: .75pt solid #25242d; border-radius: 0 6pt 6pt 0; }
.slides .n { font-family: Anton, Impact, sans-serif; font-size: 16pt; color: #ff2e88; width: 26pt; text-align: center; }
.slides .sl { display: block; font-size: 6.6pt; font-weight: 700; letter-spacing: .1em; color: #19e3d6; }
.slides b { display: block; font-size: 9.6pt; margin-top: 1pt; }
.slides p { font-size: 8.2pt; color: #b3b1bd; line-height: 1.45; margin-top: 2pt; }
.slides .ph { width: 1.85in; font-size: 7.8pt; color: #8c8a98; font-style: italic; line-height: 1.45; }
.cover { padding: 0; }
.cover::before, .cover::after { display: none; }
.cv-photo { position: absolute; inset: 0; background-size: cover; background-position: center 20%; }
.cv-shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(11,11,16,.15) 0%, rgba(11,11,16,.35) 35%, rgba(11,11,16,.92) 62%, #0b0b10 80%); }
.cv-in { position: absolute; left: .6in; right: .6in; bottom: 1.05in; }
.cover h1 { font-family: Anton, Impact, sans-serif; font-weight: 400; font-size: 70pt; line-height: .95; margin-top: 10pt; }
.w { color: #fff; } .p { color: #ff2e88; } .y { color: #ffd23f; }
.cv-sub { font-size: 11pt; color: #d6d4de; line-height: 1.55; margin-top: 14pt; max-width: 5.6in; }
.cv-tags { display: flex; gap: 6pt; margin-top: 14pt; }
.cv-tags span { font-size: 7.6pt; font-weight: 700; letter-spacing: .06em; padding: 4pt 10pt; border-radius: 12pt; border: .75pt solid rgba(25,227,214,.5); color: #19e3d6; }
.cover .foot { z-index: 2; }
"""

doc = f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><title>Durell Lorenz · Pinned Posts</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
src = HERE / "_tmp.html"; src.write_text(doc)
pdf = HERE / "DurellLorenz_PinnedPosts.pdf"
subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu",
                "--no-pdf-header-footer", "--virtual-time-budget=6000", f"--print-to-pdf={pdf}", str(src)],
               check=True, stderr=subprocess.DEVNULL)
src.unlink()
print(pdf)
