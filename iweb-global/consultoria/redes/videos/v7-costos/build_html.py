import sys; sys.path.insert(0,'..')
from reelkit import build
G=lambda id,l,t,w,h,inner:f'<div id="{id}" class="glass" style="left:{l}px;top:{t}px;width:{w}px;height:{h}px">{inner}</div>'
S=[]
S.append((0,2.4,'<div id="a0" class="pill" style="top:340px">Costos</div><div id="a1" class="h" style="top:440px;font-size:96px">¿Cuánto te<br>cuesta <span class="acc">realmente</span><br>vender?</div>',[("a0",.1,"left"),("a1",.2,"up")]))
S.append((2.3,8.0,'<div id="b0" class="h" style="top:330px;font-size:64px">Lo que <span class="acc">todos cuentan</span></div>'+G("b1",90,500,870,150,'<b>Lo que pagaste por el producto o el material</b>'),[("b0",2.4,"up"),("b1",4.0,"pop")]))
it=[("Comisiones de cobro",9.7),("Envío",11.3),("Impuestos",12.2),("Tu propio tiempo",13.1)]
h='<div id="c0" class="h" style="top:330px;font-size:64px">Lo que <span class="acc">casi nadie</span> cuenta</div>'; an=[("c0",8.1,"up")]
for i,(n,t) in enumerate(it):
    h+=G(f"c{i+1}",90,470+i*150,870,120,f'<b>{n}</b>'); an.append((f"c{i+1}",t,"right"))
S.append((8.0,14.9,h,an))
S.append((14.7,19.1,'<div id="d0" class="h" style="top:340px;font-size:84px">Si no los sumás,<br><span class="acc">tu margen<br>no es el real</span></div>',[("d0",14.8,"up")]))
S.append((18.9,22.9,'<div id="e0" class="h" style="top:340px;font-size:68px">Hacé una <span class="acc">lista</span></div>'+G("e1",90,480,870,150,'<b>Todo lo que se gasta para vender una unidad</b>')+G("e2",90,670,870,110,'<b>Sumalo</b>'),[("e0",19.0,"up"),("e1",19.8,"pop"),("e2",22.8,"pop")]))
S.append((22.7,27.4,'<div id="f0" class="h" style="top:340px;font-size:84px">Y recién ahí,<br><span class="acc">fijá el precio</span></div>'+G("f1",90,720,870,130,'<b style="font-size:34px">Comentá COSTOS y te mandamos una plantilla</b>')+'<div id="f2" class="note" style="top:890px">Contenido educativo. No es asesoramiento de inversiones, impositivo, contable ni legal. Voz generada con IA.</div>',[("f0",23.0,"up"),("f1",24.6,"pop"),("f2",25.2,"fade")]))
build('.',27.4,S,'assets/transcript.json',{"@14.9":"los","crees":"creés","Hace":"Hacé","fija":"fijá"})
