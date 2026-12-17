import sys; sys.path.insert(0,'..')
from reelkit import build
G=lambda id,l,t,w,h,inner:f'<div id="{id}" class="glass" style="left:{l}px;top:{t}px;width:{w}px;height:{h}px">{inner}</div>'
S=[]
S.append((0,4.1,'<div id="a0" class="pill" style="top:340px">Consultoría</div><div id="a1" class="h" style="top:440px;font-size:96px">¿Tu negocio vende,<br><span class="acc">pero no sabés<br>cuánto ganás?</span></div>',[("a0",.1,"left"),("a1",.2,"up")]))
S.append((4.1,6.8,'<div id="b1" class="h" style="top:440px;font-size:112px">Cambiamos:<br><span class="acc">ahora ordenamos</span><br>los números<br>de tu negocio</div>',[("b1",4.15,"up")]))
S.append((6.6,9.6,'<div id="c0" class="pill" style="top:340px">iWeb Global</div><div id="c1" class="h" style="top:440px;font-size:104px">Consultoría<br><span class="acc">financiera</span><br>y empresarial</div>',[("c0",6.7,"left"),("c1",6.8,"up")]))
S.append((9.5,15.2,'<div id="d0" class="h" style="top:340px;font-size:84px">¿Para <span class="acc">quién?</span></div>'+G("d1",90,520,870,150,'<b>Pymes</b><i>negocios en marcha</i>')+G("d2",90,700,870,150,'<b>Emprendedores</b><i>que quieren crecer con orden</i>')+G("d3",90,880,870,150,'<b>Argentina y Latinoamérica</b>'),[("d0",9.6,"up"),("d1",11.5,"right"),("d2",11.9,"right"),("d3",12.9,"right")]))
S.append((15.1,20.8,'<div id="e0" class="h" style="top:340px;font-size:84px">¿Para <span class="acc">qué?</span></div>'+G("e1",90,520,870,150,'<b>Entender tus costos</b>')+G("e2",90,700,870,150,'<b>Ordenar tu caja</b>')+G("e3",90,880,870,150,'<b>Planificar cómo crecer</b>'),[("e0",15.2,"up"),("e1",16.0,"right"),("e2",18.2,"right"),("e3",19.4,"right")]))
sv=["Diagnóstico","Costos y precios","Flujo de caja","Presupuesto","Estrategia","Tablero de control"]
pos=[(90,470),(540,470),(90,645),(540,645),(90,820),(540,820)]
sh='<div id="f0" class="h" style="top:330px;font-size:70px">¿Qué <span class="acc">hacemos?</span></div>'+''.join(G(f"g{i}",x,y,420,150,f"<b>{n}</b>") for i,((x,y),n) in enumerate(zip(pos,sv)))
S.append((20.6,29.6,sh,[("f0",20.7,"up")]+[(f"g{i}",t,"pop") for i,t in enumerate([22.7,23.9,25.1,26.3,27.3,28.1])]))
S.append((29.4,34.2,'<div id="h0" class="h" style="top:340px;font-size:100px">Todo a distancia<br><span class="acc">y en español</span></div><div id="h1" class="badge" style="top:760px">Primera llamada gratuita</div>',[("h0",29.5,"up"),("h1",33.4,"pop")]))
S.append((34.0,38.0,'<div id="i0" class="h" style="top:340px;font-size:84px">Pedí tu<br><span class="acc">diagnóstico</span></div><div id="i1" class="btn" style="top:700px">Agendar diagnóstico</div>'+G("i2",90,840,870,110,'<b>iwebglobal.com.ar</b>')+'<div id="i3" class="note" style="top:1010px">Contenido educativo. No es asesoramiento de inversiones, impositivo, contable ni legal. Voz generada con IA.</div>',[("i0",34.1,"up"),("i1",34.6,"pop"),("i2",35.0,"up"),("i3",35.5,"fade")]))
build('.',38.0,S,'assets/transcript.json',{"sabes":"sabés","IWebGlobal":"iWeb Global","eWebGlobal":"iWeb Global","avío.":"bio.","del":"de la"} )
