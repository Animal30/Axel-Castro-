# Resumen del libro + calendario de contenido (4 semanas) para L. T. Webb (HTML -> PDF).
# Uso: python3 build.py   (genera LTWebb_ContentPlan_Month1.pdf al lado de este archivo)
import base64, glob, html, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
COVER = "data:image/jpeg;base64," + base64.b64encode((HERE / "portada-elegida.jpg").read_bytes()).decode()

def esc(s): return html.escape(s, quote=False)

# ---------------------------------------------------------------- BOOK SUMMARY
LOGLINE = ("A military widow, cancer survivor, college professor and blues singer tells the funny, messy and "
           "sometimes heartbreaking truth about her walk with God, and lands on one idea: nobody is 100%, "
           "and that is exactly why we need Jesus.")

CONCEPT = [
    "L. T. Webb calls herself 93% Christian. She is saved, she loves Jesus, and she is still a work in progress. "
    "Only Jesus is 100%. \"If we were 100%, we wouldn't need Him.\"",
    "The other 7% is \"still under construction\": a little cussing when somebody tests her, a love for street bikes, "
    "energy drinks, the Isley Brothers in her headphones, and a side-eye for people who judge.",
    "The running joke is that her number keeps dropping while she writes. She recalculates after a cuss-out, "
    "drops to 85% after playing Cupid, and admits she was at 78.2% after her father passed. The point: "
    "God is grading hearts, not math. It's about progress, not percentages.",
]

ARC = [
    ("Part 1 · The confessions", "Chapters 1 to 6",
     "Light, funny and very honest. Rock bottom on the couch, her \"holy trinity\" (motorcycles, the Isley Brothers and a "
     "potty mouth), young love with her husband across Germany and France, quitting cigarettes, three Red Bulls at 3:47 a.m., "
     "\"cut grass warfare\" with her neighbor, and setting up three couples by astrology (one guy fell asleep at Chili's)."),
    ("Part 2 · The turn", "Chapters 7 and 8",
     "She stops joking and lays out her life in ten lines: a military childhood, marrying the love of her life, becoming a "
     "widow with twins, grief, depression, stripping to provide for her kids, cancer, two suicide attempts and a night on "
     "Newport Beach when she told God to fix her life or end it. Then the climb: going back to school in her forties "
     "(\"Moses was 80!\"), a degree, and a vision of unity built on Malachi 2:10."),
    ("Part 3 · The deep testimony", "Chapters 9 to 11",
     "Marijuana as an escape from sadness (and a very funny ode to the munchies), a morning in Paris when she prayed "
     "\"Lord, if you can part the Red Sea, you can part this fog in my head\", how God \"shows up and shows out\", "
     "and the two suicide attempts, sixteen years apart. On the darkest night, the faces of her twins brought her back. "
     "It closes on forgiveness, starting with forgiving yourself."),
    ("Part 4 · The letters", "Closing pages",
     "Letters of gratitude to the reader, a love letter to the United States (including a bald eagle that refused a selfie), "
     "and letters in Spanish and Portuguese to Ecuador, Brazil and South America. These are ready-made content for the "
     "translated editions."),
]

THEMES = [
    ("Grace over perfection", "God wants a willing heart, not a perfect score."),
    ("Humor as honesty", "If you can laugh at your mess, you can face it."),
    ("\"But God\"", "Every low point in the book turns on those two words."),
    ("Forgiveness", "It starts with forgiving yourself. \"Love feels so much better than hate.\""),
    ("It's never too late", "Back to school in her forties, a master's degree, a professor today."),
    ("Unity", "One Creator, one human family (Malachi 2:10)."),
]

AUDIENCE = ("Believers who are tired of pretending, people who left church because they felt judged, and anyone who has "
            "fought depression, grief or addiction. Mostly women 35+, Black and Latina Christian communities, military "
            "families. In her words: \"the believers, the questioners, the strugglers, and the ones who've fallen but get back up again.\"")

VOICE = ("Talks like a friend at the kitchen table: \"y'all\", \"AMEN!\", \"Don't judge me!\", \"But God.\" "
         "Self-roasting, loud, warm, then suddenly very serious. Every post should sound like her, never like a ministry brand.")

CARE = [
    ("Suicide", "Never describe methods on social media. Every post that touches it carries the 988 Suicide & Crisis Lifeline in the caption."),
    ("Marijuana", "OK in organic posts as part of her story. Never in paid ads: Meta rejects drug references."),
    ("Sex and \"freak-nastiness\"", "Keep it PG: a wink, not details. The joke is the percentage, not the act."),
    ("Politics", "The book cites her other title. Keep these accounts about faith and the book only."),
]

# ---------------------------------------------------------------- STRATEGY
PILLARS = [
    ("THE 93% MATH", "The percentage system: what's in her 7%, recalculations, \"run your own numbers\". The hook of the whole brand."),
    ("HOLY FAILS", "Short funny true stories from the book. They get shared."),
    ("TESTIMONY", "The real story: widow, twins, cancer, depression, rock bottom. Builds trust and buyers."),
    ("FAITH FOR THE MESSY", "A verse or idea, said her way: rounding up, forgiveness, God's timing."),
    ("THE AUTHOR + THE BOOK", "Who she is, the cover, the launch. Turns followers into buyers."),
]

RULES = [
    "5 posts a week: 3 Reels (Mon, Wed, Fri) + 2 carousels or quote posts (Tue, Thu).",
    "Reels: she speaks to camera in one take, 30 to 60 sec, captions on screen. The on-screen hook shows in the first second.",
    "Every post ends with ONE call to action. The book CTA uses the keyword 93 (comment 93 and we DM her list).",
    "Before launch the CTA builds the list. After launch, swap \"comment 93\" for \"link in bio\" on the same posts.",
    "Stories every day: a poll from the post (\"What's your percentage?\"), a behind-the-scenes clip, or a reader's comment.",
    "Post Reels at 12:00 or 19:00 Eastern. Answer every comment in the first hour.",
]

# ---------------------------------------------------------------- CALENDAR (20 posts)
# fmt: REEL / CAROUSEL / QUOTE · pillar index · source = chapter in the book
POSTS = [
  # WEEK 1 · Meet the 93%
  dict(w=1, day="Mon", fmt="REEL", p=0, src="Introduction", title="Why 93%?",
       screen="I'm 93% Christian. Don't judge me.",
       hook="I'm 93% Christian. And before you clutch your pearls, let me explain the math.",
       core=["Only one person ever hit 100%, and He's up there watching my every awkward attempt to be holy.",
             "If I were 100%, I wouldn't need Jesus. Neither would you.",
             "So I'm saved, I love Him, and the other 7%? Still under construction. Some cussing, some street bikes, a lot of energy drinks."],
       cta="Comment your percentage. Be honest. I won't judge... much.",
       cap="Only Jesus is 100%. The rest of us are works in progress. What's your number?"),
  dict(w=1, day="Tue", fmt="CAROUSEL", p=0, src="Chapter 4", title="Where my missing 7% went",
       screen="Where my missing 7% went (a breakdown)",
       hook="Slide 1: I did the math on my missing 7%. It's worse than I thought.",
       core=["Slide 2: 2.8% · being a little too spicy with my husband. We were young. I've repented. Mostly.",
             "Slide 3: 2% · cussing you out if you push me. East Coast style. I'm working on it.",
             "Slide 4: 1% · street bikes. A Ducati that hums like it was made in heaven.",
             "Slide 5: 1.2% left. God's still deciding what to do with that.",
             "Slide 6: He's not grading on a curve. He's working on my heart."],
       cta="Save this, then tell me: what's in YOUR 7%?",
       cap="I broke down my unsaved 7%. Your turn. Keep it clean in the comments, y'all."),
  dict(w=1, day="Wed", fmt="REEL", p=1, src="Chapter 4", title="Three Red Bulls at 3:47 a.m.",
       screen="3:47 a.m. Three Red Bulls. Me, negotiating with Jesus.",
       hook="It's 3:47 in the morning and I just drank three Red Bulls back to back. Let me tell you how that went.",
       core=["At first I thought it was the Holy Spirit. I was gonna clean the house, do the laundry and cure world hunger before sunrise.",
             "Twenty minutes later my heart was racing so fast I thought I'd outrun my own salvation.",
             "Then I googled \"how much Red Bull is too much\". Big mistake. Google will have you planning your funeral.",
             "Lesson: Jesus didn't turn water into Red Bull for a reason. Did I drink another one after that? Yes. One."],
       cta="Send this to your friend who thinks caffeine is a spiritual gift.",
       cap="Moderation is key, folks. I learned it the hard way at 4 a.m."),
  dict(w=1, day="Thu", fmt="CAROUSEL", p=3, src="Chapter 5", title="We round up",
       screen="We all round up our own holiness.",
       hook="Slide 1: The problem with Christians? We round up.",
       core=["Slide 2: We round up our good deeds. \"I went to church twice this month. That's basically tithing my time.\"",
             "Slide 3: We round up our patience. \"I didn't yell. I raised my voice in a passionate way.\"",
             "Slide 4: We round up our holiness. \"I ain't cussed today, so I'm walking in righteousness.\"",
             "Slide 5: But God ain't fooled by our fuzzy math. He's looking at the real numbers.",
             "Slide 6: And He loves us anyway. Be honest about your number and let Him do the rounding."],
       cta="Which one are you guilty of? Comment 1, 2 or 3.",
       cap="Be honest about where you're at. God already knows anyway."),
  dict(w=1, day="Fri", fmt="REEL", p=4, src="About the Author + Abstract", title="Meet the author",
       screen="I'm a professor, a trainer, a blues singer... and I wrote THIS.",
       hook="I'm a college professor, a fitness trainer, a blues singer, a military widow and a cancer survivor. And I wrote a book called I'm 93% Christian.",
       core=["I could have written the polished, church-approved version of my testimony. I didn't.",
             "This one has the cussing, the bad decisions, the depression, and every time God picked me back up.",
             "Because Jesus didn't come to save the perfect. He came to save the messy."],
       cta="Follow along. I'm sharing the whole story here before the book comes out.",
       cap="Raw, unfiltered and real. Not for the easily offended. For everybody else, welcome."),

  # WEEK 2 · Holy fails
  dict(w=2, day="Mon", fmt="REEL", p=1, src="Chapter 5", title="Cut grass warfare",
       screen="My neighbor cut a perfect line between our lawns...",
       hook="My neighbor cut a perfect line right where our lawns meet. His side? Golf course. My side? The wilderness. So I did what any holy woman would do.",
       core=["I didn't cuss. Growth!",
             "I got my mower out and cut my side to match his line exactly. If he was gonna be petty, I was gonna be petty AND righteous.",
             "Was that turning the other cheek? No ma'am. But I didn't pull up his flowers either. See? Progress.",
             "It's not about percentages. It's about progress."],
       cta="Comment the pettiest holy thing you've ever done.",
       cap="Homeownership will show you exactly how unholy you really are."),
  dict(w=2, day="Tue", fmt="CAROUSEL", p=0, src="Chapter 5", title="My spiritual calculator",
       screen="I ran my holiness numbers this week.",
       hook="Slide 1: I pulled out my spiritual calculator this week. Pray for me.",
       core=["Slide 2: Cussed somebody out (almost justified) · minus 3%",
             "Slide 3: Nearly ran someone off the road · minus 2%",
             "Slide 4: Rolled my eyes when the usher moved me from my corner seat · minus 1%",
             "Slide 5: Chick-fil-A I didn't need, because it's \"God's chicken\" · minus 1%",
             "Slide 6: Some days I'm 85%. Some days I'm 72%. He works on our hearts, not our math."],
       cta="Run your own numbers. Drop your score below.",
       cap="Grab your spiritual calculator, be honest, and let God do the rounding."),
  dict(w=2, day="Wed", fmt="REEL", p=1, src="Chapter 6", title="The worst Cupid in history",
       screen="I set up 3 couples using astrology. It went how you think.",
       hook="I once set up three couples at the same time using their star signs. I thought I had a gift. I had a problem.",
       core=["Couple one: she yelled at him the whole date and he fell asleep. At a Chili's.",
             "Couple two: my cousin told the waiter, \"Don't give him no dessert, he don't need the sugar.\" He called me crying.",
             "Couple three: he left her at the restaurant before the appetizer.",
             "By Friday everybody had blocked me. I was asking the stars for guidance instead of asking God."],
       cta="Comment the worst setup you've ever been on. And never let me play Cupid again.",
       cap="Ask God, not the horoscope. Learned that one the expensive way."),
  dict(w=2, day="Thu", fmt="REEL", p=3, src="Chapter 9", title="The prayer in a Paris hotel mirror",
       screen="The prayer I said in a Paris hotel mirror.",
       hook="I was in Paris, about to walk into an important meeting, and I was not in my right mind. Last night's bad decision was still with me.",
       core=["I was crying and doing my makeup at the same time. The enemy was in my ear: what kind of Christian shows up like this?",
             "So I put both hands on that hotel dresser and prayed out loud: \"Lord, if you can part the Red Sea, you can part this fog in my head.\"",
             "I walked into that room sharp, clear and confident. That wasn't me. That was God showing up and showing out.",
             "The devil didn't book my flight. I made that choice. And God still covered me."],
       cta="Save this prayer for the morning you need it.",
       cap="Isaiah 41:10. Fear thou not, for I am with thee. (Organic only: do not boost this one.)"),
  dict(w=2, day="Fri", fmt="CAROUSEL", p=4, src="Chapters 2 and 9", title="Things I'm still working on",
       screen="Christian things I'm still working on (don't judge me)",
       hook="Slide 1: Things I'm still working on as a 93% Christian. Don't judge me.",
       core=["Slide 2: Writing my book with the Isley Brothers' \"In Between the Sheets\" in my headphones. Forgive me, Lord.",
             "Slide 3: Energy drinks. We have a complicated relationship.",
             "Slide 4: The side-eye I give people who judge me.",
             "Slide 5: Putting my Fruity Pebbles in the freezer first. Okay, that one's not a sin. It's a ministry.",
             "Slide 6: A closet full of old concert tees. Grace covers that too."],
       cta="Which one are you? Comment the slide number.",
       cap="Work in progress. Every single day. AMEN!"),

  # WEEK 3 · The real story
  dict(w=3, day="Mon", fmt="REEL", p=2, src="Chapter 7", title="The part the church version leaves out",
       screen="The part of my story the church version would leave out.",
       hook="Here's the part of my testimony the polished church version would have left out.",
       core=["I married the love of my life at 18. He passed away while serving this country, and I raised our twins alone.",
             "Grief. Depression. I did things to survive and feed my kids that I never thought I'd do.",
             "I beat cancer. I hit rock bottom on a beach in Newport Beach and screamed at God to fix my life or end it.",
             "I'm not sharing this to shock you. I'm sharing it because God was in every single one of those moments. I just didn't see Him yet."],
       cta="If any of this is your story too, comment \"me too\". You're not alone.",
       cap="Every word is true. And through all of it, God was there. If you're struggling, call or text 988.",
       note="Agree with L. T. beforehand how much of the list she wants to say on camera."),
  dict(w=3, day="Tue", fmt="CAROUSEL", p=3, src="Chapter 8", title="Too old to go back to school?",
       screen="I thought I was too old and not smart enough.",
       hook="Slide 1: In my forties I thought I was too old and not smart enough to go back to school.",
       core=["Slide 2: I walked into that classroom, looked at all those 18-year-olds and said, \"Lord, what am I doing here?\"",
             "Slide 3: Then I remembered Moses. He was EIGHTY when God called him.",
             "Slide 4: I prayed over every exam. One day, in the middle of a test, it clicked.",
             "Slide 5: Today I have a master's degree and I teach college.",
             "Slide 6: It's not about your ability. It's about God's ability. Stop waiting. Start praying."],
       cta="Comment the dream you think you're too old for. I'll pray over it.",
       cap="Philippians 4:13. It's not too late. It never was."),
  dict(w=3, day="Wed", fmt="REEL", p=2, src="Chapter 11", title="My twins saved my life",
       screen="On my darkest night, I saw two faces.",
       hook="On the darkest night of my life, I truly believed nobody would miss me. Then I saw two faces.",
       core=["My twins. Two beautiful souls who needed their mama, even when I couldn't see my own worth.",
             "That was enough to bring me back. I chose to stay.",
             "Today they're grown and serving in the Navy, and I thank God every day that we are all still here.",
             "God gave me my babies to save me from myself."],
       cta="If you're in that place right now, call or text 988. Then come back and tell me you stayed.",
       cap="You are not alone. 988 Suicide & Crisis Lifeline, call or text, 24/7.",
       note="No details of how. Calm, close-up, one take. Pin a comment with 988."),
  dict(w=3, day="Thu", fmt="QUOTE", p=3, src="Introduction + Chapter 11", title="If we were 100%",
       screen="If we were 100% holy, what would we need God for?",
       hook="Quote card, cover colors (black and rose gold): \"If we were 100% holy, what would we need God for?\" L. T. Webb",
       core=["Caption tells the short version: \"Whether you feel 93%, 45%, or just 9% Christian, God will meet you where you are.\""],
       cta="Share this to your story for the friend who thinks they're too far gone.",
       cap="Whether you feel 93%, 45% or 9% Christian, He meets you where you are."),
  dict(w=3, day="Fri", fmt="REEL", p=2, src="Chapter 3", title="When the music stopped working",
       screen="The songs that saved me stopped working.",
       hook="I've been a singer for twenty years. Music was my lifeline. Then one day the songs that used to save me stopped working.",
       core=["Tupac, Nas, D'Angelo, Marvin. I played them all, and all I felt was hollow.",
             "I didn't understand it. I kept thinking about my grandfather laying his hands on my head to pray for me.",
             "Looking back, that emptiness was God calling me. The world's peace had run out, and He was offering His.",
             "\"Peace I leave with you; my peace I give you. Not as the world gives.\" John 14:27"],
       cta="What song carried you through your hardest season? Tell me below.",
       cap="Sometimes the emptiness is the invitation."),

  # WEEK 4 · Grace + the book
  dict(w=4, day="Mon", fmt="REEL", p=0, src="Chapter 7 (\"Attention all readers\")", title="Plot twist: 78.2%",
       screen="Plot twist: I dropped to 78.2% while writing this book.",
       hook="Plot twist: while I was writing a book called I'm 93% Christian, I dropped to 78.2%.",
       core=["My dad passed away. He was my buddy.",
             "Somebody disrespected his name and I wasn't having it. I'm not proud of the yelling match.",
             "God whispered: that's not the example you're supposed to be setting. And He calmed me down.",
             "Grief isn't a lack of faith. We're not supposed to be perfect. We're supposed to try again tomorrow."],
       cta="If you're grieving someone right now, drop their name below. I'll pray for you by name.",
       cap="Grief will test your percentage. Grace covers the difference."),
  dict(w=4, day="Tue", fmt="CAROUSEL", p=3, src="Chapter 11", title="Forgiveness isn't what you think",
       screen="Forgiveness isn't what you think.",
       hook="Slide 1: Forgiveness isn't what you've been told.",
       core=["Slide 2: It doesn't mean forgetting.",
             "Slide 3: It doesn't mean excusing what they did.",
             "Slide 4: It means releasing yourself so God can keep working in you.",
             "Slide 5: And it starts with the hardest person to forgive: you.",
             "Slide 6: Love feels so much better than hate."],
       cta="Save this for the day you need it.",
       cap="If we can't forgive ourselves, how can we forgive each other?"),
  dict(w=4, day="Wed", fmt="REEL", p=1, src="Letter to America", title="Bald eagles don't take selfies",
       screen="I tried to take a selfie with a bald eagle.",
       hook="I tried to take a selfie with a bald eagle. America said no.",
       core=["The handler said, \"Just don't make any sudden movements.\" I didn't. The eagle did.",
             "He spread those wings of freedom and screeched. I screamed. The tourists screamed.",
             "And I fell face-first in front of America's most sacred bird. He just stared at me like I offended his ancestors.",
             "Some days faith is just getting back up off the floor in front of everybody."],
       cta="Comment the most embarrassing fall you've ever had in public.",
       cap="Lesson learned: bald eagles don't take selfies."),
  dict(w=4, day="Thu", fmt="CAROUSEL", p=4, src="Back cover + Dedication", title="Who this book is (and isn't) for",
       screen="This book is NOT for everybody.",
       hook="Slide 1: My book is not for everybody. Let me save you some money.",
       core=["Slide 2: NOT for the easily offended.",
             "Slide 3: NOT for the overly righteous.",
             "Slide 4: NOT for anyone who thinks Christians can't laugh.",
             "Slide 5: It IS for the believers, the questioners, the strugglers, and the ones who've fallen and got back up.",
             "Slide 6: Funny, raw, and too real sometimes. With content warnings where it gets heavy."],
       cta="Comment 93 and I'll message you the day it comes out.",
       cap="If you believe in grace, laughter and second chances (or third, or fourth), this one's for you."),
  dict(w=4, day="Fri", fmt="REEL", p=4, src="The cover", title="Cover reveal",
       screen="COVER REVEAL",
       hook="Y'all. This is the cover of my book. And every detail on it means something.",
       core=["The halo? That's me trying. It glows, but it's a little crooked some days.",
             "The cross is the only 100% in the room. Jesus.",
             "And the cup of coffee? That's my 7%. Don't judge me.",
             "I'm 93% Christian. Don't Judge Me! Coming soon."],
       cta="Comment 93 and you'll be the first to know when it drops.",
       cap="It's real, y'all. I'm 93% Christian! Don't Judge Me! Comment 93 to get it first.",
       note="Show the printed cover or the cover on a phone, then her face reacting."),
]

FMT_COLOR = {"REEL": "#e7a98d", "CAROUSEL": "#c9b8f0", "QUOTE": "#9fd6c2"}
WEEK_TITLES = {1: "Meet the 93%", 2: "Holy fails", 3: "The real story", 4: "Grace + the book"}

# ---------------------------------------------------------------- PAGES
def foot(label, n): return f'<div class="foot"><span>L. T. WEBB · I\'M 93% CHRISTIAN! DON\'T JUDGE ME!</span><span>{label} · {n:02d}</span></div>'

pages = []
pn = 0
def add(inner, label):
    global pn; pn += 1
    pages.append(f'<section class="page">{inner}{foot(label, pn)}</section>')

# 1. Cover + logline
add(f'''
<div class="eyebrow">MAISON ENTERPRISES · CONTENT PLAN · MONTH 1</div>
<div class="hero">
  <img class="coverimg" src="{COVER}">
  <div class="herotext">
    <div class="kick">THE BOOK</div>
    <h1>I'm 93% Christian!<br><i>Don't Judge Me!</i></h1>
    <div class="by">by L. T. Webb</div>
    <p class="logline">{esc(LOGLINE)}</p>
    <div class="chosen"><b>Cover:</b> black and rose gold version (halo, cross, cup of coffee). All social graphics use its palette.</div>
    <div class="toc"><div><em>01</em>Book summary</div><div><em>02</em>Content strategy</div><div><em>03</em>4-week calendar</div><div><em>04</em>20 posts, ready to film</div></div>
  </div>
</div>''', "SUMMARY")

# 2. Summary: concept + arc
arc = "".join(f'<div class="arc"><div class="ah"><b>{esc(t)}</b><span>{esc(c)}</span></div><p>{esc(d)}</p></div>' for t, c, d in ARC)
add(f'''
<div class="kick">01 · BOOK SUMMARY</div>
<h2>What "93%" means</h2>
{''.join(f'<p class="body">{esc(p)}</p>' for p in CONCEPT)}
<h3>How the book moves</h3>
{arc}''', "SUMMARY")

# 3. Summary: themes, audience, voice, care
themes = "".join(f'<div class="theme"><b>{esc(a)}</b><span>{esc(b)}</span></div>' for a, b in THEMES)
care = "".join(f'<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>' for a, b in CARE)
add(f'''
<div class="kick">01 · BOOK SUMMARY</div>
<h2>Themes, reader and voice</h2>
<div class="themes">{themes}</div>
<h3>Who it's for</h3><p class="body">{esc(AUDIENCE)}</p>
<h3>Her voice</h3><p class="body">{esc(VOICE)}</p>
<h3>Handle with care</h3>
<table class="care">{care}</table>''', "SUMMARY")

# 4. Strategy
pill = "".join(f'<div class="pill"><em>{i+1}</em><b>{esc(a)}</b><span>{esc(b)}</span></div>' for i, (a, b) in enumerate(PILLARS))
rules = "".join(f"<li>{esc(r)}</li>" for r in RULES)
add(f'''
<div class="kick">02 · CONTENT STRATEGY</div>
<h2>Five pillars, one message</h2>
<p class="body">Core message of every post: <b>nobody is 100%, and God loves you at your real number.</b> The funny posts get her found, the testimony posts make people trust her, and the book posts turn that trust into sales.</p>
<div class="pills">{pill}</div>
<h3>How we post</h3><ul class="rules">{rules}</ul>''', "STRATEGY")

# 5. Calendar overview
rows = ""
for w in range(1, 5):
    rows += f'<tr class="wk"><td colspan="4">WEEK {w} · {esc(WEEK_TITLES[w]).upper()}</td></tr>'
    for i, p in enumerate(POSTS):
        if p["w"] != w: continue
        rows += (f'<tr><td class="d">{p["day"]}</td><td><span class="f" style="color:{FMT_COLOR[p["fmt"]]}">{p["fmt"]}</span></td>'
                 f'<td><b>{i+1:02d} · {esc(p["title"])}</b><br><span class="mut">“{esc(p["screen"])}”</span></td>'
                 f'<td class="mut">{esc(PILLARS[p["p"]][0].title())}</td></tr>')
add(f'''
<div class="kick">03 · CALENDAR</div>
<h2>4 weeks at a glance</h2>
<table class="cal"><tr><th>DAY</th><th>FORMAT</th><th>POST · ON-SCREEN HOOK</th><th>PILLAR</th></tr>{rows}</table>''', "CALENDAR")

# 6+. Post cards, two per page
def card(i, p):
    core = "".join(f"<p>{esc(c)}</p>" for c in p["core"])
    note = f'<div class="note">Production note: {esc(p["note"])}</div>' if p.get("note") else ""
    return f'''<div class="card">
  <div class="ch"><span class="num">{i+1:02d}</span><span class="f" style="color:{FMT_COLOR[p["fmt"]]}">{p["fmt"]}</span>
    <span class="mut">WEEK {p["w"]} · {p["day"].upper()} · {esc(PILLARS[p["p"]][0])} · {esc(p["src"]).upper()}</span></div>
  <h4>{esc(p["title"])}</h4>
  <div class="row"><div class="lb">ON SCREEN</div><div class="screen">{esc(p["screen"])}</div></div>
  <div class="row"><div class="lb">HOOK</div><div class="hook">“{esc(p["hook"])}”</div></div>
  <div class="row"><div class="lb">CORE</div><div class="core">{core}</div></div>
  <div class="row"><div class="lb cta">CTA</div><div class="hook ctat">{esc(p["cta"])}</div></div>
  <div class="row"><div class="lb">CAPTION</div><div class="capt">{esc(p["cap"])}</div></div>
  {note}
</div>'''

for k in range(0, len(POSTS), 2):
    pair = "".join(card(i, POSTS[i]) for i in range(k, min(k + 2, len(POSTS))))
    add(f'<div class="kick">04 · POSTS {k+1:02d}-{min(k+2, len(POSTS)):02d}</div>{pair}', "POSTS")

CSS = """
@page { size: letter; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { background: #0c0a0b; font-family: Inter, Arial, sans-serif; color: #f3ece8; }
.page { width: 8.5in; height: 11in; padding: .6in .62in .7in; position: relative; overflow: hidden; break-after: page; background: radial-gradient(ellipse at 50% -10%, #241a17 0%, #0c0a0b 55%); }
.page:last-child { break-after: auto; }
.eyebrow, .kick { font-size: 7.8pt; font-weight: 700; letter-spacing: .14em; color: #e7a98d; }
.foot { position: absolute; left: .62in; right: .62in; bottom: .4in; display: flex; justify-content: space-between; border-top: .75pt solid #2b2321; padding-top: 9pt; font-size: 6.8pt; letter-spacing: .08em; color: #7a6d68; }
h1 { font-family: Caladea, Georgia, serif; font-size: 30pt; line-height: 1.08; color: #f6d2c0; margin-top: 6pt; }
h1 i { color: #e7a98d; }
h2 { font-family: Caladea, Georgia, serif; font-size: 22pt; color: #f6d2c0; margin: 6pt 0 10pt; }
h3 { font-size: 8pt; letter-spacing: .14em; text-transform: uppercase; color: #e7a98d; margin: 16pt 0 7pt; }
.hero { display: grid; grid-template-columns: 3.05in 1fr; gap: 24pt; margin-top: 22pt; align-items: start; }
.coverimg { width: 3.05in; border-radius: 4pt; box-shadow: 0 10pt 30pt rgba(0,0,0,.6), 0 0 0 .75pt #3a2c28; }
.herotext .kick { margin-top: 8pt; }
.by { font-family: Caladea, Georgia, serif; font-style: italic; color: #b9a8a1; font-size: 12pt; margin-top: 6pt; }
.logline { font-size: 10.4pt; line-height: 1.65; margin-top: 16pt; color: #e8dcd6; }
.chosen { margin-top: 14pt; font-size: 8.6pt; line-height: 1.6; color: #b9a8a1; border-left: 2pt solid #e7a98d; padding: 6pt 9pt; background: #17110f; border-radius: 0 4pt 4pt 0; }
.chosen b { color: #f6d2c0; }
.toc { margin-top: 18pt; display: grid; gap: 7pt; }
.toc div { font-size: 9.4pt; color: #e8dcd6; border-bottom: .75pt solid #2b2321; padding-bottom: 6pt; }
.toc em { font-style: normal; color: #e7a98d; font-weight: 700; margin-right: 9pt; font-size: 8pt; }
.body { font-size: 9.5pt; line-height: 1.68; color: #d9ccc6; margin-bottom: 6pt; }
.body b { color: #f6d2c0; }
.arc { background: #151011; border: .75pt solid #2b2321; border-radius: 6pt; padding: 10pt 12pt; margin-top: 7pt; }
.ah { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4pt; }
.ah b { font-size: 9.8pt; color: #f6d2c0; } .ah span { font-size: 7.4pt; letter-spacing: .08em; color: #7a6d68; text-transform: uppercase; }
.arc p { font-size: 8.7pt; line-height: 1.62; color: #c9bbb5; }
.themes { display: grid; grid-template-columns: 1fr 1fr; gap: 7pt; }
.theme { background: #151011; border: .75pt solid #2b2321; border-radius: 6pt; padding: 9pt 11pt; }
.theme b { display: block; font-size: 9.4pt; color: #f6d2c0; margin-bottom: 3pt; } .theme span { font-size: 8.5pt; color: #c9bbb5; line-height: 1.5; }
table { width: 100%; border-collapse: collapse; }
.care td { font-size: 8.6pt; line-height: 1.55; padding: 7pt 8pt; border-bottom: .75pt solid #2b2321; vertical-align: top; color: #c9bbb5; }
.care td:first-child { width: 30%; font-weight: 700; color: #f6d2c0; }
.pills { display: grid; gap: 6pt; margin-top: 10pt; }
.pill { display: grid; grid-template-columns: 18pt 1.5in 1fr; align-items: baseline; background: #151011; border: .75pt solid #2b2321; border-radius: 6pt; padding: 9pt 11pt; }
.pill em { font-style: normal; color: #e7a98d; font-weight: 800; } .pill b { font-size: 8.6pt; letter-spacing: .06em; color: #f6d2c0; } .pill span { font-size: 8.6pt; color: #c9bbb5; line-height: 1.5; }
.rules { list-style: none; } .rules li { font-size: 9pt; line-height: 1.6; color: #d9ccc6; padding-left: 13pt; position: relative; margin-top: 4pt; }
.rules li::before { content: ""; position: absolute; left: 1pt; top: 6pt; width: 4.5pt; height: 4.5pt; border-radius: 50%; background: #e7a98d; }
.cal th { font-size: 6.9pt; letter-spacing: .12em; color: #7a6d68; text-align: left; padding: 4pt 6pt; border-bottom: 1pt solid #3a2c28; }
.cal td { font-size: 7.6pt; padding: 2.6pt 6pt; border-bottom: .75pt solid #221b19; vertical-align: top; line-height: 1.3; }
.cal td b { color: #f3ece8; font-weight: 600; }
.cal tr.wk td { font-size: 7.3pt; font-weight: 700; letter-spacing: .12em; color: #e7a98d; padding-top: 6pt; border-bottom: 1pt solid #3a2c28; }
.cal .d { width: 32pt; color: #b9a8a1; font-weight: 600; } .mut { color: #8f817b; }
.f { font-size: 6.9pt; font-weight: 800; letter-spacing: .1em; }
.card { background: #141011; border: .75pt solid #2b2321; border-radius: 8pt; padding: 11pt 13pt 10pt; margin-top: 9pt; height: 4.55in; overflow: hidden; }
.ch { display: flex; gap: 9pt; align-items: center; font-size: 6.9pt; letter-spacing: .08em; }
.num { font-family: Caladea, Georgia, serif; font-size: 15pt; color: #e7a98d; font-weight: 700; }
h4 { font-family: Caladea, Georgia, serif; font-size: 15pt; color: #f6d2c0; margin: 2pt 0 7pt; }
.row { display: grid; grid-template-columns: 52pt 1fr; gap: 8pt; padding: 4.5pt 0; border-top: .75pt solid #231c1a; }
.lb { font-size: 6.8pt; font-weight: 700; letter-spacing: .12em; color: #7a6d68; padding-top: 2pt; } .lb.cta { color: #e7a98d; }
.screen { font-size: 10.4pt; font-weight: 800; color: #fff; }
.hook { font-size: 9.8pt; font-weight: 600; line-height: 1.5; color: #f3ece8; } .ctat { color: #f6d2c0; }
.core p { font-size: 9pt; line-height: 1.55; color: #c9bbb5; } .core p + p { margin-top: 2.5pt; }
.capt { font-size: 8.8pt; line-height: 1.5; color: #b9a8a1; font-style: italic; }
.note { margin-top: 5pt; font-size: 7.8pt; color: #e7a98d; background: #1d1513; border-radius: 4pt; padding: 5pt 8pt; }
"""

doc = f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><title>L. T. Webb · Content Plan · Month 1</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
src = HERE / "_tmp.html"; src.write_text(doc)
pdf = HERE / "LTWebb_ContentPlan_Month1.pdf"
chrome = (glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome") or ["chromium"])[0]
subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=4000", f"--print-to-pdf={pdf}", str(src)], check=True, stderr=subprocess.DEVNULL)
src.unlink()

# Texto plano de todos los posts (para pasarlo por ig-human y para copiar y pegar)
txt = []
for i, p in enumerate(POSTS):
    txt += [f"#{i+1:02d} WEEK {p['w']} {p['day']} {p['fmt']} - {p['title']}", f"ON SCREEN: {p['screen']}", f"HOOK: {p['hook']}",
            *[f"- {c}" for c in p["core"]], f"CTA: {p['cta']}", f"CAPTION: {p['cap']}", ""]
(HERE / "posts.txt").write_text("\n".join(txt))
print(pdf)
