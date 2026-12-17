"""Generador de composiciones HyperFrames (estilo glass explainer) para los reels de consultoría.
Uso: from reelkit import build; build(carpeta, dur, scenes, fixes)
scenes = [(start, end, html, [(selector_id, t, tipo), ...]), ...]
tipo: 'up' (sube), 'left' (entra desde la izquierda), 'right' (desde la derecha), 'pop' (rebote), 'fade'
"""
import json, html as H, re, os
CSS = """
:root{--accent:#7db2f0;--blue:#1D5BA4;--navy:#0A1B33}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#05101f;font-family:Inter,Arial,sans-serif;color:#fff}
#logo{position:absolute;left:120px;top:190px;width:158px;height:84px;z-index:20}
.scene{position:absolute;left:0;top:0;width:1080px;height:1920px}
.h{position:absolute;left:90px;right:120px;font-weight:900;line-height:1.04;letter-spacing:-.02em}
.acc{color:var(--accent)}
.pill{position:absolute;left:90px;display:inline-flex;padding:12px 30px;border:3px solid rgba(125,178,240,.6);border-radius:100px;font-weight:700;font-size:34px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
.cap{position:absolute;left:90px;right:190px;top:1190px;height:160px;display:flex;flex-wrap:wrap;align-content:center;column-gap:.3em;justify-content:center;text-align:center;font-weight:900;font-size:58px;line-height:1.15;text-shadow:0 4px 22px rgba(0,0,0,.7);z-index:30}
.w{opacity:.45}
.dots{background-image:radial-gradient(rgba(255,255,255,.13) 2px,transparent 2.4px);background-size:38px 38px}
.glass{position:absolute;border-radius:26px;background:linear-gradient(135deg,rgba(255,255,255,.16),rgba(255,255,255,.05));border:1.5px solid rgba(255,255,255,.24);padding:14px 26px;display:flex;flex-direction:column;justify-content:center}
.glass b{font-size:40px;font-weight:800;line-height:1.1}
.glass i{font-size:30px;font-style:normal;font-weight:600;color:var(--accent);line-height:1.2;margin-top:6px}
.btn{position:absolute;left:90px;width:870px;height:100px;border-radius:100px;background:var(--blue);display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:900}
.note{position:absolute;left:90px;right:190px;font-size:28px;line-height:1.25;color:#b9c9e0;font-weight:600}
.badge{position:absolute;left:90px;padding:18px 40px;border-radius:100px;background:var(--accent);color:var(--navy);font-weight:900;font-size:46px}
.num{position:absolute;left:90px;font-weight:900;font-size:260px;line-height:1;color:var(--accent);letter-spacing:-.04em}
.bar{position:absolute;left:90px;height:60px;border-radius:14px;background:linear-gradient(90deg,var(--blue),var(--accent))}
"""
ANIM = {
 'up':   '{opacity:0,y:40}|{opacity:1,y:0,duration:.55,ease:"power3.out"}',
 'left': '{opacity:0,x:-50}|{opacity:1,x:0,duration:.5,ease:"power3.out"}',
 'right':'{opacity:0,x:60}|{opacity:1,x:0,duration:.5,ease:"power3.out"}',
 'pop':  '{opacity:0,scale:.85,y:20}|{opacity:1,scale:1,y:0,duration:.45,ease:"back.out(1.6)"}',
 'fade': '{opacity:0}|{opacity:1,duration:.4}',
 'grow': '{opacity:1,scaleX:0,transformOrigin:"left center"}|{opacity:1,scaleX:1,duration:.8,ease:"power2.out"}',
}
def words(transcript, fixes, dur):
    W = json.load(open(transcript)); toks = []
    for w in W:
        for p in re.split(r'(?=¿)', w['text']):
            if p: toks.append([fixes.get(f"@{w['start']:.1f}", fixes.get(p, p)), w['start']])
    out = []
    for i, (w, st) in enumerate(toks):
        en = toks[i+1][1] if i+1 < len(toks) else dur-0.4
        out.append((w, st, min(en, st+1.3)-st))
    return out
def build(folder, dur, scenes, transcript, fixes={}, audio='assets/voz.mp3', maxw=3):
    ws = words(os.path.join(folder, transcript), fixes, dur)
    caps, cur = [], []
    for w, st, d in ws:
        cur.append((w, st, d))
        if len(cur) == maxw or re.search(r'[.?,:]$', w): caps.append(cur); cur = []
    if cur: caps.append(cur)
    body = ''; js = ''
    for k, (s, e, htm, anims) in enumerate(scenes):
        body += f'<div id="s{k}" class="scene clip" data-layout-allow-safe-zone data-start="{s:.2f}" data-duration="{e-s:.2f}" data-track-index="{2+k}">{htm}</div>\n'
        js += f'sc("#s{k}",{s:.2f},{e:.2f});\n'
        for sel, t, kind in anims:
            a, b = ANIM[kind].split('|')
            js += f'tl.fromTo("#{sel}",{a},{b},{t:.2f});\n'
    ch = ''; cj = ''
    for i, c in enumerate(caps):
        s = c[0][1]; e = c[-1][1] + c[-1][2]
        ch += f'<div id="cap{i}" class="cap clip" data-start="{s:.2f}" data-duration="{e-s+.05:.2f}" data-track-index="30">' + ' '.join(f'<span id="k{i}_{j}" class="w">{H.escape(w)}</span>' for j, (w, _, _) in enumerate(c)) + '</div>\n'
        cj += f'tl.fromTo("#cap{i}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:"power3.out"}},{s:.2f});\n'
        for j, (w, st, d) in enumerate(c):
            cj += f'tl.fromTo("#k{i}_{j}",{{opacity:.45,color:"#fff"}},{{opacity:1,color:"#7db2f0",duration:.07}},{st:.2f});tl.to("#k{i}_{j}",{{color:"#fff",duration:.07}},{st+d:.2f});\n'
    page = f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<title>iWeb Global - reel consultoría</title>
<script src="assets/gsap.min.js"></script>
<style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 80% 8%,#17407a 0%,#0A1B33 55%,#050d1a 100%)"></div>
<div class="dots" style="position:absolute;inset:0;opacity:.9"></div>
<img id="logo" class="clip" data-start="0" data-duration="{dur}" data-track-index="1" src="assets/logo-white.png" alt="iWeb Global"/>
{body}<div id="caps">
{ch}</div>
<audio id="voz" data-start="0" data-duration="{dur}" data-track-index="99" src="{audio}" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
function sc(id,s,e){{tl.fromTo(id,{{opacity:0}},{{opacity:1,duration:.25}},s);tl.to(id,{{opacity:0,duration:.2}},e-.2);}}
{js}{cj}
window.__timelines["main"]=tl;tl.seek(0);
</script></body></html>'''
    open(os.path.join(folder, 'index.html'), 'w').write(page)
