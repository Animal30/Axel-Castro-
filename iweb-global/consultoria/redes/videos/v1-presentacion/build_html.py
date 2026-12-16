import json,html
T=json.load(open('assets/tramos.json'))
TXT=["Cambiamos: ahora ordenamos los números de tu negocio.",
"iWeb Global ahora es una consultoría financiera y empresarial.",
"Ayudamos a pymes y emprendedores de Argentina y Latinoamérica. A entender sus costos. A ordenar su caja. Y a planificar cómo crecer.",
"Hacemos diagnóstico, costos y precios, flujo de caja, presupuesto, estrategia y tablero de control.",
"Todo a distancia y en español. La primera llamada es gratuita.",
"Agendá tu diagnóstico en el link de la bio."]
DUR=31.6
# captions: chunks of <=3 words, time proportional to chars
caps=[];tl=[]
for t,txt in zip(T,TXT):
    ws=txt.split(); chunks=[ws[i:i+3] for i in range(0,len(ws),3)]
    tot=sum(len(w)+2 for w in ws); span=t['end']-t['start']; cur=t['start']
    for ch in chunks:
        ct=[]
        for w in ch:
            d=(len(w)+2)/tot*span; ct.append((w,cur,d)); cur+=d
        caps.append(ct)
capsh="";capjs=""
for i,ct in enumerate(caps):
    s=ct[0][1]; e=ct[-1][1]+ct[-1][2]
    capsh+=f'<div id="cap{i}" class="cap clip" data-start="{s:.2f}" data-duration="{e-s+.05:.2f}" data-track-index="9">'+" ".join(f'<span id="k{i}_{j}" class="w">{html.escape(w)}</span>' for j,(w,_,_) in enumerate(ct))+'</div>\n'
    capjs+=f'tl.fromTo("#cap{i}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:"power3.out"}},{s:.2f});\n'
    for j,(w,ws_,d) in enumerate(ct):
        capjs+=f'tl.fromTo("#k{i}_{j}",{{opacity:.45,color:"#fff"}},{{opacity:1,color:"#7db2f0",duration:.07}},{ws_:.2f});tl.to("#k{i}_{j}",{{color:"#fff",duration:.07}},{ws_+d:.2f});\n'
css=open('/dev/null').read()
H=f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<title>iWeb Global - Presentación consultoría</title>
<script src="assets/gsap.min.js"></script>
<style>
:root{{--accent:#7db2f0;--blue:#1D5BA4;--navy:#0A1B33}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#05101f;font-family:Inter,Arial,sans-serif;color:#fff}}
#logo{{position:absolute;left:120px;top:190px;width:158px;height:84px;z-index:20}}
.scene{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.h{{position:absolute;left:90px;right:120px;font-weight:900;line-height:1.04;letter-spacing:-.02em}}
.acc{{color:var(--accent)}}
.pill{{position:absolute;left:90px;display:inline-flex;padding:12px 30px;border:3px solid rgba(125,178,240,.6);border-radius:100px;font-weight:700;font-size:34px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}}
.cap{{position:absolute;left:90px;right:190px;top:1190px;height:160px;display:flex;flex-wrap:wrap;align-content:center;column-gap:.3em;justify-content:center;text-align:center;font-weight:900;font-size:58px;line-height:1.15;text-shadow:0 4px 22px rgba(0,0,0,.7);z-index:30}}
.w{{opacity:.45}}
.dots{{background-image:radial-gradient(rgba(255,255,255,.13) 2px,transparent 2.4px);background-size:38px 38px}}
.glass{{position:absolute;border-radius:26px;background:linear-gradient(135deg,rgba(255,255,255,.16),rgba(255,255,255,.05));border:1.5px solid rgba(255,255,255,.24);padding:14px 26px;display:flex;flex-direction:column;justify-content:center}}
.glass b{{font-size:40px;font-weight:800;line-height:1.1}}
.glass i{{font-size:30px;font-style:normal;font-weight:600;color:var(--accent);line-height:1.2;margin-top:6px}}
.ico{{font-size:64px;line-height:1;margin-bottom:6px}}
.btn{{position:absolute;left:90px;width:870px;height:100px;border-radius:100px;background:var(--blue);display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:900}}
.note{{position:absolute;left:90px;right:190px;font-size:28px;line-height:1.25;color:#b9c9e0;font-weight:600}}
.badge{{position:absolute;left:90px;padding:18px 40px;border-radius:100px;background:var(--accent);color:var(--navy);font-weight:900;font-size:46px}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 80% 8%,#17407a 0%,#0A1B33 55%,#050d1a 100%)"></div>
<div class="dots" style="position:absolute;inset:0;opacity:.9"></div>
<img id="logo" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" src="assets/logo-white.png" alt="iWeb Global"/>
<div id="s1" class="scene clip" data-layout-allow-safe-zone data-start="0" data-duration="4.3" data-track-index="2">
 <div id="a0" class="pill" style="top:340px">Consultoría</div>
 <div id="a1" class="h" style="top:440px;font-size:112px">Cambiamos:<br><span class="acc">ahora ordenamos</span><br>los números<br>de tu negocio</div></div>
<div id="s2" class="scene clip" data-layout-allow-safe-zone data-start="4.3" data-duration="4.8" data-track-index="3">
 <div id="b0" class="pill" style="top:340px">iWeb Global</div>
 <div id="b1" class="h" style="top:440px;font-size:104px">Consultoría<br><span class="acc">financiera</span><br>y empresarial</div>
 <div id="b2" class="glass" style="left:90px;top:900px;width:870px;height:130px;flex-direction:row;align-items:center"><b>Pymes y emprendedores · Argentina y Latam</b></div></div>
<div id="s3" class="scene clip" data-layout-allow-safe-zone data-start="9.1" data-duration="8.7" data-track-index="4">
 <div id="c0" class="h" style="top:340px;font-size:76px">Qué <span class="acc">hacemos</span> por tu negocio</div>
 <div id="c1" class="glass" style="left:90px;top:520px;width:870px;height:150px"><b>1. Entender tus costos</b><i>cuánto cuesta realmente lo que vendés</i></div>
 <div id="c2" class="glass" style="left:90px;top:700px;width:870px;height:150px"><b>2. Ordenar tu caja</b><i>cuándo entra y cuándo sale la plata</i></div>
 <div id="c3" class="glass" style="left:90px;top:880px;width:870px;height:150px"><b>3. Planificar cómo crecer</b><i>con números, no a ciegas</i></div></div>
<div id="s4" class="scene clip" data-layout-allow-safe-zone data-start="17.8" data-duration="5.3" data-track-index="5">
 <div id="d0" class="h" style="top:330px;font-size:70px">6 servicios, <span class="acc">una mirada</span></div>
 <div id="e0" class="glass" style="left:90px;top:470px;width:420px;height:150px"><b>Diagnóstico</b></div>
 <div id="e1" class="glass" style="left:540px;top:470px;width:420px;height:150px"><b>Costos y precios</b></div>
 <div id="e2" class="glass" style="left:90px;top:645px;width:420px;height:150px"><b>Flujo de caja</b></div>
 <div id="e3" class="glass" style="left:540px;top:645px;width:420px;height:150px"><b>Presupuesto</b></div>
 <div id="e4" class="glass" style="left:90px;top:820px;width:420px;height:150px"><b>Estrategia</b></div>
 <div id="e5" class="glass" style="left:540px;top:820px;width:420px;height:150px"><b>Tablero de control</b></div></div>
<div id="s5" class="scene clip" data-layout-allow-safe-zone data-start="23.1" data-duration="5.2" data-track-index="6">
 <div id="f0" class="h" style="top:340px;font-size:100px">Todo a distancia<br><span class="acc">y en español</span></div>
 <div id="f1" class="badge" style="top:760px">Primera llamada gratuita</div></div>
<div id="s6" class="scene clip" data-layout-allow-safe-zone data-start="28.3" data-duration="3.3" data-track-index="7">
 <div id="g0" class="h" style="top:340px;font-size:84px">Agendá tu<br><span class="acc">diagnóstico gratuito</span></div>
 <div id="g1" class="btn" style="top:700px">Agendar diagnóstico</div>
 <div id="g2" class="glass" style="left:90px;top:840px;width:870px;height:110px;align-items:center"><b>iwebglobal.com.ar</b></div>
 <div id="g3" class="note" style="top:1010px">Contenido educativo. No es asesoramiento de inversiones, impositivo, contable ni legal. Voz generada con IA.</div></div>
<div id="caps">
{capsh}</div>
<audio id="voz" data-start="0" data-duration="{DUR}" data-track-index="10" src="assets/voz.mp3" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
function sc(id,s,e){{tl.fromTo(id,{{opacity:0}},{{opacity:1,duration:.25}},s);tl.to(id,{{opacity:0,duration:.2}},e-.2);}}
sc("#s1",0,4.3);sc("#s2",4.3,9.1);sc("#s3",9.1,17.8);sc("#s4",17.8,23.1);sc("#s5",23.1,28.3);sc("#s6",28.3,{DUR});
tl.fromTo("#a0",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.4}},.1);
tl.fromTo("#a1",{{opacity:0,y:40,scale:.96}},{{opacity:1,y:0,scale:1,duration:.6,ease:"power3.out"}},.25);
tl.fromTo("#b0",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.4}},4.4);
tl.fromTo("#b1",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.6,ease:"power3.out"}},4.55);
tl.fromTo("#b2",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},6.4);
tl.fromTo("#c0",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.5}},9.2);
tl.fromTo("#c1",{{opacity:0,x:60}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},11.6);
tl.fromTo("#c2",{{opacity:0,x:60}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},13.6);
tl.fromTo("#c3",{{opacity:0,x:60}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},15.4);
tl.fromTo("#d0",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.5}},17.85);
[["e0",17.9],["e1",18.5],["e2",19.4],["e3",20.1],["e4",20.8],["e5",21.4]].forEach(a=>tl.fromTo("#"+a[0],{{opacity:0,scale:.9,y:20}},{{opacity:1,scale:1,y:0,duration:.45,ease:"back.out(1.6)"}},a[1]));
tl.fromTo("#f0",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.6,ease:"power3.out"}},23.2);
tl.fromTo("#f1",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.5,ease:"back.out(1.8)"}},25.2);
tl.fromTo("#g0",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},28.4);
tl.fromTo("#g1",{{opacity:0,scale:.9}},{{opacity:1,scale:1,duration:.4}},29.0);
tl.fromTo("#g2",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.4}},29.4);
tl.fromTo("#g3",{{opacity:0}},{{opacity:1,duration:.4}},29.8);
{capjs}
window.__timelines["main"]=tl;tl.seek(0);
</script></body></html>'''
open('index.html','w').write(H)
