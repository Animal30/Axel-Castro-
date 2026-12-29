#!/usr/bin/env python3
"""Builds /home/user/durell-tanda1/ : index.html + 720p videos + posters, from /root/durell/out/batch and captions."""
import os, subprocess, html, json
SRC = '/root/durell/out/batch'
CAP = '/root/durell/captions'
OUT = '/home/user/durell-tanda1'
os.makedirs(f'{OUT}/v', exist_ok=True)
V = [
 ('01', '01_first_zumba_class', 'First Zumba class', 'Total beginners', 'Takes away the fear of not knowing the steps and invites them to a first class.', 'DM ZUMBA'),
 ('02', '02_deadlift_checklist', 'Deadlift checklist', 'People who lift and want a coach', 'Four clear cues that show you know your stuff, then an offer to check their form.', 'DM FORM'),
 ('03', '03_30_minute_session', '30 minute session', 'Busy professionals', 'Shows that 30 minutes, 2 to 3 times a week, is a real plan. Sells the in-person packages.', 'DM START'),
 ('04', '04_what_you_need_zumba', 'What you need for Zumba', "People who think they can't dance", 'Sneakers, water and the will to show up. Straight from your website.', 'DM ZUMBA'),
 ('05', '05_day_in_my_life', 'Day in my life', 'Your community', 'The person behind the coach: your own training, your clients and your Zumba nights.', 'Follow'),
 ('06', '06_leg_day', 'Leg day in 5 moves', 'Gym-goers', 'A workout people save and come back to, with sets and reps.', 'Save'),
 ('07', '07_upper_body', 'Upper body in 5 moves', 'Gym-goers', 'Second workout of the series, ends with an offer for a custom plan.', 'DM PLAN'),
 ('08', '08_why_people_quit', 'Why people quit by February', 'People who always fall off', 'January timing. Sells 1-1 training as the fix for training alone.', 'DM TRAIN'),
 ('09', '09_bring_a_friend', 'Bring a friend', 'Moms, couples, coworkers, friend groups', 'Built for tags and shares, so each post reaches new people.', 'Tag'),
 ('10', '10_god_first', 'God first', 'Your community', 'Your quote and your values: trainer, instructor, God first.', 'Follow'),
]
cards = []
for k, name, title, aud, why, cta in V:
    src = f'{SRC}/{name}.mp4'
    vid, pos = f'v/{k}.mp4', f'v/{k}.jpg'
    if not os.path.exists(f'{OUT}/{vid}'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264',
                        '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                        '-movflags', '+faststart', f'{OUT}/{vid}'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-frames:v', '1', '-vf', 'scale=540:960', '-q:v', '3',
                    f'{OUT}/{pos}'], check=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True).stdout)
    cap = open(f'{CAP}/{k}.txt').read().strip()
    cards.append(f'''<article><video src="{vid}" poster="{pos}" controls playsinline preload="none"></video>
<div class="meta"><span class="n">{k}</span><span class="d">{dur:.0f} s</span><span class="c">{html.escape(cta)}</span></div>
<h2>{html.escape(title)}</h2>
<p class="aud">For: <b>{html.escape(aud)}</b></p>
<p>{html.escape(why)}</p>
<details><summary>Caption ({len(cap)} characters)</summary><pre>{html.escape(cap)}</pre></details></article>''')
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Durell - first batch of 10 reels</title>
<meta name="claude:search" content="A dark review page with ten vertical reels for a Zumba instructor and personal trainer in Tampa. Each card shows the video, who it is for, why it works, its call to action and its caption. Looks like a content calendar board in black, pink and yellow.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Anton&family=Manrope:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#0b0b10;--ink:#f6f6f8;--pink:#ff2e88;--yel:#ffd23f;--mute:#a7a7b4}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Manrope,system-ui,sans-serif;overflow-x:clip}}
header{{max-width:1240px;margin:0 auto;padding:40px 20px 8px}}
h1{{font:400 clamp(38px,7vw,64px)/1.02 Anton,Impact,sans-serif;margin:0;text-transform:uppercase}}
h1 span{{color:var(--pink)}}
header p{{color:var(--mute);max-width:700px;margin:12px 0 0}}
main{{max-width:1240px;margin:0 auto;padding:20px;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:24px}}
article{{background:#15151d;border-radius:18px;padding:14px;display:flex;flex-direction:column;gap:8px}}
video{{width:100%;aspect-ratio:9/16;border-radius:12px;background:#000;display:block}}
.meta{{display:flex;gap:8px;align-items:center;font-weight:800;font-size:13px}}
.meta .n{{color:var(--pink)}} .meta .d{{color:var(--mute)}} .meta .c{{margin-left:auto;background:var(--pink);color:#0b0b10;border-radius:99px;padding:2px 10px}}
h2{{font:400 26px/1.05 Anton,Impact,sans-serif;margin:2px 0 0;text-transform:uppercase}}
p{{margin:0;color:#d6d6de;font-size:15px}} .aud b{{color:var(--yel)}}
details{{background:#0f0f15;border-radius:10px;padding:8px 10px}} summary{{cursor:pointer;font-weight:800;color:var(--yel)}}
pre{{white-space:pre-wrap;font:14px/1.5 Manrope,system-ui,sans-serif;color:#e8e8ee;margin:8px 0 0}}
footer{{max-width:1240px;margin:0 auto;padding:8px 20px 48px;color:var(--mute)}}
</style></head><body>
<header><h1>10 reels for <span>Durell</span></h1>
<p>Each one talks to one kind of person and asks for one thing. Real footage only, light edit, your pink on clean bold type, text kept off your face. Captions are ready to paste and all fit under 500 characters.</p></header>
<main>
{chr(10).join(cards)}
</main>
<footer>Vertical 9:16, 16 to 27 seconds, ready for Reels, TikTok and Facebook.</footer>
</body></html>'''
open(f'{OUT}/index.html', 'w').write(page)
print('ok')
