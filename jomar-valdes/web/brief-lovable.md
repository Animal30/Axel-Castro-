# Coach Jota Valdés · Website brief (Lovable)

Build a one-page, bilingual (English default + Spanish toggle) personal-brand website for **Coach Jota Valdés** (Jomar Valdés), a sport performance and corrective exercise coach in **Orlando, FL**. Instagram: @coach.jotavaldes (https://instagram.com/coach.jotavaldes). Link hub: https://beacons.ai/coachjotavaldes

It must feel like a premium, high-energy athletic brand (Nike Training / track-at-night feel), with the same level of motion and polish as our other coach sites: preloader, custom cursor, scroll reveals, parallax hero, crossed marquee tapes, scroll-drawn process line, hover-tilt cards, floating contact button, scroll-to-top, legal pages and SEO.

## Brand & design system

**Concept: "Night track."** Dark stadium-at-night background, his brand teal as the main color, electric blue for speed, and a warm gold only for premium moments (Gold membership, key CTAs).

- Background `#0A0E11` (near-black, slight blue), surface `#121A1F`, border `rgba(255,255,255,0.08)`.
- Primary **teal `#16C2B0`** (his logo color, brightened). Secondary **electric blue `#2EA8E6`** (from his catalog headings). Accent **gold `#F2B84B`**.
- Membership metals: Gold `#F2B84B → #C98A1E`, Silver `#D7DEE3 → #8E9AA3`, Basic copper `#E9A27A → #B5643C`.
- Fonts: display **Barlow Condensed** 700/800, uppercase, often *italic* (matches his italic racing-style logo); body **Manrope**.
- Logo (text): small "COACH" above **JOTA.VALDÉS** in heavy italic condensed teal, tagline "Sport Performance / Corrective Exercise" in small caps.
- Signature visual: **speed lines**. Thin diagonal streaks (teal/blue) that sweep across the hero and behind section titles; a lane-line / track texture (subtle white stripes at 4% opacity) in some section backgrounds; film grain at very low opacity.
- Cards: radius 20px, dark surface, 1px border, hover = slight tilt toward cursor + teal glow border.
- Buttons: pill, uppercase condensed. Primary = teal gradient (teal → blue) with dark text and a shine sweep on hover. Secondary = ghost with white border that turns teal on hover.
- Motion: reveal = fade + 24px rise, ease [0.22, 1, 0.36, 1], 0.7s, staggered. Respect prefers-reduced-motion everywhere.
- No em dashes (—) anywhere in visible copy.

## Images (attached)

- `train-stance.jpg`: Jota in an athletic stance, Puerto Rico flag behind. **Hero image.**
- `train-trx.jpg`: TRX crow/plank, Puerto Rico flag behind. Method / #JOTACREW section.
- `portrait-teal.jpg`: studio headshot, teal polo. About section.
- `yosemite.jpg`: black-and-white, sitting on a cliff in Yosemite. Final CTA background (darkened).
- `instagram-profile.webp`: screenshot of his Instagram profile, for reference only (bio, tone, post style). Do not put the screenshot on the site.

## Page structure & copy (English; Spanish version below)

### 0. Preloader
A short "starting line" loader: "3 · 2 · 1 · GO" in big italic condensed numbers, then a teal speed line wipes across and reveals the site. Under 1.6s. Skip on reduced motion.

### 1. Header
Logo left. Links: Training · Method · Memberships · About · FAQ. Right: EN / ES toggle + primary button **"Book your assessment"** (→ beacons link, new tab). Transparent on top, dark glass after scrolling. Mobile: full-screen menu.

### 2. Hero
- Kicker (letter-by-letter reveal): ORLANDO, FL · ATHLETE DEVELOPMENT
- H1, three lines, staggered rise (line 2 teal, line 3 blue):
  **FASTER.**
  **STRONGER.**
  **BUILT TO LAST.**
- Sub: Speed, strength and athletic development for athletes who want to compete at their best and stay healthy all season. 1:1, partner and group training with Coach Jota Valdés.
- Buttons: **Book your assessment** (primary, beacons link) · **See memberships** (ghost, → #memberships)
- Trust row (small caps): M.Sc. Sports Training & Nutrition · NASM PES & YES · Orlando, FL
- Photo with parallax and dark gradient so text reads; speed lines sweeping across; small "scroll" indicator.

### 3. Marquee
Two crossed tapes (teal and blue), opposite directions: SPEED · STRENGTH · POWER · AGILITY · MOBILITY · CORRECTIVE EXERCISE · #JOTACREW

### 4. Training (#training): "What we train"
Title: **Training built around your sport and your body**
Four cards with icon, number and text:
1. **Sport Performance.** Mobility, core, balance, plyometrics, speed and agility, strength, power and endurance, trained the way your sport moves. The goal: show up on game day at your best and injury-free.
2. **Corrective Exercise.** We assess how you move to find the imbalances behind pain and poor coordination, then fix them. Key for preventing injuries and for coming back from one.
3. **Youth Training.** Bodyweight and light-load training that teaches kids the fundamental movements and coordination, keeps it fun, and builds healthy habits around food and activity.
4. **Weight Loss & Muscle Gain.** A fully personalized, progressive plan that mixes training methods so your body keeps changing, with guidance on nutrition and cardio for your goal.

### 5. Method (#method): "How it works"
Title: **Four steps. Three months. Real change.**
Intro: Every program is built on a 3-month commitment, because that's how long it takes to see real performance changes.
Vertical line drawn with scroll, nodes light up:
1. **Assessment.** We test how you move, your strength and your weak spots. $80 for new clients, included in your package if you sign up the same day on Autopay.
2. **Your plan.** A program built for your sport, your level and your goal.
3. **Train.** 1:1, with a partner or in a small group. Every session adapted to you.
4. **Re-assess.** Progress checks and adjustments, so you keep moving forward.
Side image: train-trx.jpg with tilt frame.

### 6. Memberships (#memberships)
Title: **Pick your membership**
Intro: All plans are monthly. Choose Autopay for 3 months and get the lower price.

A global toggle at the top: **Autopay (3-month plan)** / **Pay as you go**. Prices animate (count) when switching.

Three cards (metal-colored top bar, badge, name, tagline, session selector, price, included list, CTA). Inside each card, a segmented selector for the number of sessions per month updates the price.

**GOLD · Premium Personal Training** (badge "Most complete", gold glow, slightly bigger in the middle on desktop)
Tagline: One-on-one coaching, fully built around you.
- 1 session: $85 (single session, prepaid. Not affected by the toggle)
- 8 sessions / month: Autopay $450 · Pay as you go $500
- 12 sessions / month: Autopay $650 · Pay as you go $700
Included: Personalized routine for your needs and goals · Nutrition guidance to improve your eating habits · Monthly evaluations and adjustments · JOTA.CREW shirt

**SILVER · Couples Training**
Tagline: Train with your partner and push each other.
- 1 session: $100 (prepaid)
- 8 sessions / month: Autopay $650 · Pay as you go $700
- 12 sessions / month: Autopay $800 · Pay as you go $850
Included: Routines adapted to each person's level, trained together · General assessment and follow-up assessment

**BASIC · Group Classes**
Tagline: Train with the crew in a motivating, fun environment.
- 1 session: $65 (prepaid)
- 4 sessions / month: Autopay $250 · Pay as you go $300
- 12 sessions / month: Autopay $350 · Pay as you go $400
Included: General assessment to know your starting level · Group routine with each person adapted to their level

CTA on each card: **Start with the assessment** (→ beacons link).

Fine print under the cards (small, muted): Every plan starts with an $80 assessment, included in your package if you sign up the same day on Autopay. Packages must be used within the month. Autopay plans run for a minimum of 3 months; ending early has a $150 fee.

### 7. About (#about)
Title: **Meet Coach Jota**
Portrait (portrait-teal.jpg) with offset frame and parallax; floating badge "NASM PES · YES".
Text:
- Jomar "Jota" Valdés is a sport performance and corrective exercise coach in Orlando. He trains athletes to be faster, stronger and harder to injure, and helps adults and kids move and feel better.
- His approach comes from formal training: a B.A. in Sports Technology from Inter American University of Puerto Rico and an M.Sc. in Sports Training and Nutrition from the European University of Madrid (Real Madrid University School).
Credentials list as chips/badges: B.A. Sports Technology · M.Sc. Sports Training & Nutrition · NASM Certified Personal Trainer · NASM Youth Exercise Specialist · NASM Performance Enhancement Specialist · Certified TRX Trainer · Certified Functional Kettlebell Training
Quote block (italic, large, teal quote mark): "Dare to connect, to bring out the best in yourself, to improve your performance and to think about a healthy future."

### 8. #JOTACREW (#crew)
Title: **Join the #JOTACREW**
Text: Training clips, athlete sessions and tips every week on Instagram.
Photo grid with hover zoom: train-stance, train-trx, yosemite, portrait (or a tasteful mosaic). Button: **Follow @coach.jotavaldes**.

### 9. FAQ (#faq)
- **Do I need to be an athlete?** No. Athletes are the core, but Jota also coaches adults who want to lose weight or build muscle, people coming back from an injury, and kids.
- **Why does every plan start with an assessment?** It shows how you move and where your imbalances are, so your program fits you from day one. It costs $80 and is included if you sign up the same day on Autopay.
- **What does Autopay mean?** You pay monthly with a 3-month minimum and get the lower price. Leaving before the 3 months has a $150 fee.
- **Do unused sessions roll over?** No. Each package is used within its month.
- **Can I train with my partner or friends?** Yes. Silver is for two people training together, and Basic is a group class.

### 10. Final CTA (#contact)
Background: yosemite.jpg darkened, with parallax.
Title: **Your first step: the assessment.**
Text: Spots are limited. Book your assessment and get a plan built for you.
Buttons: **Book your assessment** (beacons) · **Message on Instagram** (ghost → instagram.com/coach.jotavaldes)
Small map of Orlando, FL (Google Maps embed, dark filtered) with a label "Orlando, FL".

### 11. Footer
Logo, short tagline, links, Instagram, © 2026 Coach Jota Valdés. Links to Privacy Policy and Terms (create simple pages).

### Floating button
Bottom right: WhatsApp floating button (+1 689 299 4477, https://wa.me/16892994477, prefilled message in the active language). Instagram DM stays as a secondary link. Email not available yet: keep it as an empty constant in the data file and hide it until filled. No testimonials section: social proof is the athletes' training videos on his Instagram (#JOTACREW links there).

## Spanish version
Add a full Spanish version (EN default; detect `navigator.language` es* on first visit; remember choice; EN / ES toggle in the header). Translate all copy into natural, neutral Latin American Spanish using "tú", no em dashes, keeping brand words in English (#JOTACREW, Autopay, Gold / Silver / Basic, NASM, TRX). Prices and fine print must match exactly.

## SEO
Title: "Coach Jota Valdés | Sport Performance & Personal Training in Orlando". Description: "Speed, strength and athletic development in Orlando. 1:1, couples and group training with Coach Jota Valdés. Book your assessment." Open Graph image from the hero.

## Quality bar
Excellent on iPhone (390px) and desktop. Lazy-load images below the fold, no layout shift, animations on transform/opacity only. All copy in one data/translations file.
