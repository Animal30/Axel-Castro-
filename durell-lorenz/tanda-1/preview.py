#!/usr/bin/env python3
"""preview.py spec.json -> /root/durell/out/prev/<name>.jpg : start/mid/end frame of each shot (crop applied)."""
import json, sys, subprocess, os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from build import shot_filter, RAW
from PIL import Image, ImageDraw

sp = json.load(open(sys.argv[1]))
d = f"/root/durell/out/prev/{sp['name']}"
os.makedirs(d, exist_ok=True)
jobs = []
for i, s in enumerate(sp['shots']):
    for j, off in enumerate([0.05, s['dur'] / 2, s['dur'] - 0.1]):
        p = f'{d}/{i:02d}_{j}.jpg'
        vf = shot_filter(s).replace('scale=1080:1920', 'scale=216:384').replace(',unsharp=5:5:0.6:5:5:0', '')
        if os.path.exists(p) and os.path.getsize(p) > 0 and not os.environ.get('FORCE'):
            continue
        jobs.append(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['ss'] + off), '-i', RAW + s['src'], '-vf', vf,
                     '-frames:v', '1', p])
with ThreadPoolExecutor(3) as ex:
    list(ex.map(subprocess.run, jobs))
n = len(sp['shots'])
rows = (n + 3) // 4
sheet = Image.new('RGB', (4 * 3 * 220, rows * 404), 'white')
dr = ImageDraw.Draw(sheet)
for i in range(n):
    r, c = divmod(i, 4)
    for j in range(3):
        try:
            im = Image.open(f'{d}/{i:02d}_{j}.jpg')
            sheet.paste(im, ((c * 3 + j) * 220, r * 404 + 18))
        except Exception:
            pass
    dr.text((c * 660 + 4, r * 404 + 2), f"{i} {sp['shots'][i]['src']} {sp['shots'][i]['ss']}", fill='black')
sheet.save(f"/root/durell/out/prev/{sp['name']}.jpg", quality=85)
print('ok', sp['name'])
