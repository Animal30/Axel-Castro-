import sys; sys.path.insert(0,'..')
from reelkit import build
G=lambda id,l,t,w,h,inner:f'<div id="{id}" class="glass" style="left:{l}px;top:{t}px;width:{w}px;height:{h}px">{inner}</div>'
S=[]
S.append((0,3.5,'<div id="a0" class="pill" style="top:340px">Diagnóstico</div><div id="a1" class="h" style="top:440px;font-size:100px">¿Cómo es un<br><span class="acc">diagnóstico<br>financiero?</span></div>',[("a0",.1,"left"),("a1",.2,"up")]))
st=[("1. Llamada gratuita","contás cómo funciona tu negocio",3.6),("2. Revisión de números","ventas, costos y gastos",6.6),("3. Informe con prioridades","dónde estás y qué priorizar",10.6),("4. Plan","definido juntos, si querés avanzar",20.8)]
h='<div id="b0" class="h" style="top:330px;font-size:68px">Así <span class="acc">funciona</span></div>'
an=[("b0",3.5,"up")]
for i,(t,s,tm) in enumerate(st):
    h+=G(f"c{i}",90,440+i*135,870,120,f'<b style="font-size:36px">{t}</b><i style="font-size:26px;margin-top:2px">{s}</i>'); an.append((f"c{i}",tm,"right"))
h+=G("d0",90,1000,870,130,'<b style="font-size:30px">Gestión y planificación. Sin recomendaciones de inversión ni de impuestos.</b>'); an.append(("d0",14.8,"pop"))
S.append((3.5,22.4,h,an))
S.append((22.2,25.4,'<div id="e0" class="h" style="top:340px;font-size:84px">Pedí tu<br><span class="acc">llamada gratuita</span></div><div id="e1" class="btn" style="top:700px">Agendar diagnóstico</div>'+G("e2",90,840,870,110,'<b>iwebglobal.com.ar</b>')+'<div id="e3" class="note" style="top:1010px">Contenido educativo. No es asesoramiento de inversiones, impositivo, contable ni legal. Voz generada con IA.</div>',[("e0",22.3,"up"),("e1",22.7,"pop"),("e2",23.0,"up"),("e3",23.4,"fade")]))
build('.',25.4,S,'assets/transcript.json',{"sabes":"sabés","¿Dónde":"dónde","priorizar?":"priorizar."})
