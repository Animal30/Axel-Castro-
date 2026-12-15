# Durell Lorenz: the 3 pinned posts for Instagram (HTML -> PDF). In English, to send to Durell.
# Run: python3 build.py   (needs the Chromium that comes with Playwright, and internet for the Anton font)
import base64, html, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
COVER = base64.b64encode((HERE / "cover.jpg").read_bytes()).decode()
E = lambda s: html.escape(s, quote=False)
KW = "START"

def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

def kw(s):
    return E(s).replace(KW, f'<span class="kw">{KW}</span>')

def box(n, title, body, cls=""):
    return f'<div class="box {cls}"><div class="bh"><em>{n}</em>{title}</div>{body}</div>'

def facts(rows):
    return '<div class="facts">' + "".join(f"<div><span>{a}</span><b>{b}</b></div>" for a, b in rows) + "</div>"

def page(body, num, label):
    return f'''<section class="page">
  <div class="eyebrow">DURELL LORENZ · @PERFECTPERSONAA · PINNED POSTS</div>
  {body}
  <div class="foot"><span>{label}</span><span>{num}</span></div>
</section>'''

pages = []

# ---------- Cover ----------
pages.append(f'''<section class="page cover">
  <div class="cv-photo" style="background-image:url(data:image/jpeg;base64,{COVER})"></div>
  <div class="cv-shade"></div>
  <div class="cv-in">
    <div class="eyebrow">DURELL LORENZ · @PERFECTPERSONAA</div>
    <h1><span class="w">YOUR 3</span><br><span class="p">PINNED</span><br><span class="y">POSTS</span></h1>
    <p class="cv-sub">The first three posts every new visitor sees on your profile. Their job: tell people who you are, how to train with you, and why your way works.</p>
    <div class="cv-tags"><span>Personal training · Tampa</span><span>Online coaching</span><span>Zumba</span></div>
  </div>
  <div class="foot"><span>PREPARED FOR DURELL BY NAHUEL &amp; AXEL</span><span>DECEMBER 2026</span></div>
</section>''')

# ---------- Strategy ----------
strategy = f'''
  <div class="top"><span class="sc"><i></i>THE PLAN</span><span class="tag">READ FIRST</span></div>
  <h2>Why these 3 posts</h2>
  <p class="lead">When someone finds you, from a Zumba class, a Reel or a friend, they open your profile and decide in a few seconds if they follow, message or leave. The three pinned posts answer the three questions in their head.</p>
  <div class="three">
    <div><em>01</em><b>Who is he?</b><span>Reel · “Meet Durell”</span><p>Your story, your energy, your faith. People connect with you before they buy from you.</p></div>
    <div><em>02</em><b>How do I work with him?</b><span>Carousel · “3 ways to train with me”</span><p>Personal training, online coaching and Zumba, explained in one swipe.</p></div>
    <div><em>03</em><b>Why does it work?</b><span>Reel · “Why cardio alone isn't changing your body”</span><p>Teaches something real and shows your method. This is the one that turns followers into clients.</p></div>
  </div>
  {box("A", "WHO WE'RE TALKING TO", ul([
      "Mostly women, 28 to 50, in Tampa, many of them already dancing in your classes.",
      "They do cardio and classes but their body isn't changing the way they want.",
      "The weight room feels intimidating, or they've started before and lost consistency.",
      "They want to feel <b>strong and confident</b>, not just lose weight.",
      "Talk to one of them, the way you'd talk to someone after class. Not to “everyone”.",
  ]))}
  {box("B", "ONE CALL TO ACTION, EVERYWHERE", f'<p class="txt">Every pinned post ends the same way: <b>“DM me the word <span class="kw">{KW}</span>.”</b> One word is easy to send, and it lets you see right away who came from the pinned posts. Reply personally, ask about their goal, and invite them to a free assessment.</p>')}
  {box("C", "HOW TO PIN THEM IN THE RIGHT ORDER", ul([
      "Post all three first. Then pin from the profile grid: tap the post › ••• › <b>Pin to your profile</b>.",
      "The post you pin last shows up first. So pin <b>#3 first</b>, then <b>#2</b>, and <b>#1 last</b>, to read left to right: Meet Durell › 3 ways › The method.",
      "Use the same cover style on all three (photo of you + 2-4 big words) so the top row looks like one brand.",
  ]))}
'''
pages.append(page(strategy, "01 / 05", "STRATEGY"))

# ---------- Post 1 ----------
p1 = f'''
  <div class="top"><span class="sc"><i></i>PINNED POST 1 OF 3</span><span class="tag">REEL</span></div>
  <h2>Meet Durell</h2>
  <div class="angle">Who I am, what I believe and who I help</div>
  {facts([("FORMAT", "Talking head + b-roll"), ("LENGTH", "45-60 sec"), ("COVER TEXT", "MEET DURELL"), ("DM KEYWORD", f'<span class="kw">{KW}</span>')])}
  {box("01", "THE HOOK · FIRST 3 SECONDS", '<p class="hook">“If you\'ve taken my Zumba class, you know the energy. Here\'s what you don\'t know about me.”</p>'
       '<div class="alts"><span>OTHER WAYS TO OPEN · PICK THE ONE THAT FEELS LIKE YOU</span>'
       '<p>“The secret to getting ahead is getting started. Let me tell you what that means to me.”</p>'
       '<p>“Three things you should know about me before you ever train with me.”</p></div>')}
  {box("02", "WHAT TO SAY · TALKING POINTS, NOT A SCRIPT", '<p class="note">Don\'t memorize this. Read the points, then say them your way. A small laugh or a pause is better than a perfect take.</p>' + ul([
      "<b>Who you are:</b> “I'm Durell, personal trainer, group fitness and Zumba instructor here in Tampa.”",
      "<b>Your real start:</b> one honest moment from your own story. When fitness changed something for you, or when you decided to start. Keep it to 2-3 sentences. This is the part people remember.",
      "<b>What you believe:</b> “The secret to getting ahead is getting started.” Starting is the hardest part, and you're there for that first step and every step after.",
      "<b>What you help with:</b> strength, endurance, real body transformation, accountability and confidence.",
      "<b>How it feels:</b> God first, always. “We're going to work hard, and we're going to have fun.”",
      "<b>Who it's for:</b> “If you do cardio and your body isn't changing, or the weight room makes you nervous, I'm your guy.”",
  ]))}
  {box("03", "CALL TO ACTION", f'<p class="hook">“I train people in person here in Tampa, and I\'m opening online coaching. If you\'re ready to get started, DM me the word {KW}.”</p>'.replace(KW, f'<span class="kw">{KW}</span>'), "cta")}
  <div class="two">
    {box("", "WHAT TO FILM (B-ROLL)", ul(["You teaching Zumba (the crowd, the energy)", "Training a client: spotting, cheering, high five", "Your own workout, 2-3 heavy sets", "A real moment: morning coffee, driving to the gym, praying or reading if you're comfortable sharing it", "You smiling straight at the camera to close"], "sm"))}
    {box("", "ON-SCREEN TEXT + CAPTION", '<p class="txt sm"><b>On screen:</b> “Meet Durell 👋 Trainer · Zumba · Tampa”</p><p class="txt sm"><b>Caption:</b> “If we haven\'t met yet: I\'m Durell. Trainer, Zumba instructor, and a big believer that the secret to getting ahead is getting started. If you\'re ready for your first step, DM me ' + f'<span class="kw">{KW}</span>' + '. God first 🙏🏾 #tampapersonaltrainer #tampafitness #zumbatampa”</p>')}
  </div>
'''
pages.append(page(p1, "02 / 05", "PINNED POST 1 · MEET DURELL"))

# ---------- Post 2 ----------
slides = [
    ("1", "COVER", "3 WAYS TO TRAIN WITH ME", "In Tampa or from anywhere 👉", "Photo of you in the gym, looking at the camera, big text on top."),
    ("2", "HI", "Hi, I'm Durell 👋", "Personal trainer, group fitness and Zumba instructor in Tampa. My thing: helping you get stronger, more confident, and finally get started.", "Smiling portrait (the blue suit photo works)."),
    ("3", "OPTION 1", "1:1 Personal Training", "In person in Tampa. Sessions built around your goals: strength, endurance and real transformation. 30 or 60 minutes, 2-3x a week.", "You coaching a client mid-set."),
    ("4", "OPTION 2", "Online Coaching · Now opening", "A custom program made for you, weekly check-ins and form feedback, wherever you live.", "You checking a client's form video on your phone."),
    ("5", "OPTION 3", "Zumba with me", "Come dance with me at EōS Fitness and Crunch Fitness. High energy, every level, no experience needed.", "Wide shot of your class with you in front."),
    ("6", "HOW TO START", "It starts with a free assessment", "We talk about your goals, see where you are today, and build your plan. No pressure.", "You and a client talking, notebook or phone in hand."),
    ("7", "CTA", "Not sure which one is for you?", f"DM me the word {KW} and tell me your goal. I'll tell you honestly where I'd start.", "Same style as the cover, you pointing at the camera."),
]
rows = "".join(f'<tr><td class="n">{n}</td><td><span class="sl">{E(t)}</span><b>{E(h)}</b><p>{kw(b)}</p></td><td class="ph">{E(ph)}</td></tr>' for n, t, h, b, ph in slides)
p2 = f'''
  <div class="top"><span class="sc"><i></i>PINNED POST 2 OF 3</span><span class="tag">CAROUSEL</span></div>
  <h2>3 Ways to Train With Me</h2>
  <div class="angle">Your offer, explained in one swipe. No prices: people DM to ask, and that starts the conversation.</div>
  {facts([("FORMAT", "Carousel · 7 slides"), ("SIZE", "1080 × 1350 (4:5)"), ("COVER TEXT", "3 WAYS TO TRAIN"), ("DM KEYWORD", f'<span class="kw">{KW}</span>')])}
  <table class="slides"><thead><tr><th>#</th><th>SLIDE TEXT</th><th>PHOTO</th></tr></thead><tbody>{rows}</tbody></table>
  {box("", "CAPTION", f'<p class="txt sm">“Three ways to work with me 👇 In-person training here in Tampa, online coaching from anywhere, or come dance with me at Zumba. Whatever your goal is, the first step is the same: getting started. DM me <span class="kw">{KW}</span> and tell me what you want to change this year. #tampapersonaltrainer #onlinecoaching #tampafitness”</p><p class="txt sm muted">We design the slides. You only need to send the photos listed above (or let us pick from what you have).</p>')}
'''
pages.append(page(p2, "03 / 05", "PINNED POST 2 · 3 WAYS TO TRAIN WITH ME"))

# ---------- Post 3 ----------
p3 = f'''
  <div class="top"><span class="sc"><i></i>PINNED POST 3 OF 3</span><span class="tag">REEL</span></div>
  <h2>Why Cardio Alone Isn't Changing Your Body</h2>
  <div class="angle">Educational · Your method · The post that turns followers into clients</div>
  {facts([("FORMAT", "Talking head + demos"), ("LENGTH", "35-50 sec"), ("COVER TEXT", "CARDIO ISN'T ENOUGH"), ("DM KEYWORD", f'<span class="kw">{KW}</span>')])}
  {box("01", "THE HOOK · FIRST 3 SECONDS", '<p class="hook">“I teach Zumba, and I\'m about to tell you something most cardio lovers don\'t want to hear.”</p>'
       '<div class="alts"><span>OTHER WAYS TO OPEN</span>'
       '<p>“Doing cardio four times a week and your body still looks the same? This is for you.”</p>'
       '<p>“Cardio burns calories. Strength changes your shape.”</p></div>')}
  {box("02", "WHAT TO SAY · TALKING POINTS", ul([
      "<b>Cardio is great.</b> Your heart, your endurance, your mood. Keep dancing, I'll see you in class.",
      "<b>But it's not what changes your shape.</b> If you want to look and feel different, you need to build muscle.",
      "<b>Strength training 2-3 times a week.</b> Squats, hinges, pushes, pulls. Nothing crazy.",
      "<b>Get a little stronger every week.</b> A bit more weight or one more rep. That's where the change happens.",
      "<b>Recover:</b> sleep and enough protein. Your body changes when you rest, not only when you sweat.",
      "<b>The Get Started method:</b> free assessment › a plan built for you › train and check in every week › transform.",
  ]))}
  {box("03", "CALL TO ACTION", f'<p class="hook">“If you\'re ready to add strength to your routine and don\'t know where to start, DM me the word <span class="kw">{KW}</span>. I\'ll tell you where I\'d begin with you.”</p>', "cta")}
  <div class="two">
    {box("", "WHAT TO FILM", ul(["Open on 2 seconds of you dancing in class, then cut to you talking in the weight room", "Demos, 2-3 sec each: goblet squat, dumbbell Romanian deadlift, dumbbell row", "Adding a plate or picking up heavier dumbbells (“get stronger”)", "Close on you, direct to camera, for the call to action"], "sm"))}
    {box("", "ON-SCREEN TEXT + CAPTION", f'<p class="txt sm"><b>On screen:</b> “Cardio ✅ Strength ✅✅” · then the 4 method steps as you say them.</p><p class="txt sm"><b>Caption:</b> “Love your cardio, keep it. But if your body isn\'t changing, strength is the missing piece. DM me <span class="kw">{KW}</span> and let\'s build your plan 💪🏾 #strengthtraining #tampapersonaltrainer #womenwholift”</p><p class="txt sm muted">When you have your first client transformation (with their permission), we swap this pin for it.</p>')}
  </div>
'''
pages.append(page(p3, "04 / 05", "PINNED POST 3 · CARDIO ISN'T ENOUGH"))

# ---------- Filming guide ----------
guide = f'''
  <div class="top"><span class="sc"><i></i>BEFORE YOU HIT RECORD</span><span class="tag">CHECKLIST</span></div>
  <h2>How to film so it feels like you</h2>
  <p class="lead">Authentic doesn't mean messy. It means you, talking like you talk, with good light and good sound. We handle the editing; you bring the energy.</p>
  <div class="two">
    {box("01", "SETUP", ul(["Phone vertical (9:16), 4K or 1080p, back camera if someone helps you", "Camera at eye level, a little above is fine", "Face a window or the gym lights, never with a window behind you", "Use your wireless mic: sound matters more than image", "Clean the lens"], "sm"))}
    {box("02", "DELIVERY", ul(["Read the talking points, put the phone down, and say them your way", "Do 2-3 takes of each part. Keep the mistakes and laughs: we choose", "Say the hook with energy, like you just walked up to someone", "Look at the lens, not at the screen", "Pause 2 seconds before and after each take"], "sm"))}
  </div>
  <div class="two">
    {box("03", "B-ROLL BANK · FILM ONCE, USE FOR WEEKS", ul(["Teaching Zumba: wide shot + close-ups (ask the gym first)", "Training clients (with their OK on camera)", "Your own workouts", "Daily life: driving, meals, getting ready, faith moments you want to share", "Lots of 5-10 second clips, steady"], "sm"))}
    {box("04", "SENDING IT TO US", ul(["Upload the raw files (no edits, no filters) to the shared Google Drive folder", "One folder per post: “Pinned 1”, “Pinned 2”, “Pinned 3”", "Add 5-10 photos for the carousel", "Tell us anything you don't want shown (people, places)", "We send back edits for your OK before anything goes live"], "sm"))}
  </div>
  {box("", "ORDER OF WORK", f'<p class="txt">Week 1: film Pinned 1 and 3, send photos for Pinned 2 · We edit and send them for your review · Post and pin all three on the same day · Reply to every <span class="kw">{KW}</span> DM within 24 hours. Next up: the 7-video content calendar.</p>', "cta")}
'''
pages.append(page(guide, "05 / 05", "FILMING GUIDE"))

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
.box { background: #14131a; border: .75pt solid #25242d; border-radius: 7pt; padding: 10pt 12pt; margin-top: 8pt; }
.bh { font-size: 7.6pt; font-weight: 700; letter-spacing: .09em; color: #77758a; margin-bottom: 6pt; }
.bh em { font-style: normal; color: #19e3d6; font-size: 9.4pt; margin-right: 6pt; }
.hook { font-size: 10.6pt; font-weight: 700; line-height: 1.45; }
.box.cta { background: linear-gradient(135deg, rgba(255,46,136,.14), rgba(25,227,214,.08)); border-color: rgba(255,46,136,.45); }
.alts { margin-top: 7pt; padding-top: 7pt; border-top: .75pt solid #25242d; }
.alts span { display: block; font-size: 6.6pt; font-weight: 700; letter-spacing: .08em; color: #6c6a76; margin-bottom: 3pt; }
.alts p { font-size: 8.7pt; color: #b3b1bd; line-height: 1.55; }
ul { list-style: none; }
li { font-size: 8.8pt; color: #b9b7c3; line-height: 1.55; padding-left: 12pt; position: relative; }
li + li { margin-top: 3.5pt; }
li::before { content: ""; position: absolute; left: 0; top: 5.5pt; width: 5pt; height: 5pt; border-radius: 50%; background: #ff2e88; }
li b, .txt b { color: #f6f5f8; }
ul.sm li { font-size: 8.2pt; }
.note { font-size: 8pt; color: #ffd23f; margin-bottom: 6pt; font-style: italic; }
.txt { font-size: 9pt; color: #b9b7c3; line-height: 1.6; }
.txt.sm { font-size: 8.2pt; }
.txt + .txt { margin-top: 5pt; }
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
