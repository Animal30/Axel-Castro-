"""Showcase cinematico del VW Up 2017 (1/12, Nahuel): mismo motor que cine_long.py (cortes en golpes de la cancion,
transiciones por tipo de golpe, tomas del auto entero sin recorte), portada con la tipografia refinada a la misma altura que el video de consignacion.
RAW=<dir con u01..u16 en orden de grabacion> WORK=<dir> python3 up_cine.py <wav> <offset> <end> [plan]   (v2: <espresso.wav> 12.30 16.80)

v2 (17/12, Nahuel): habia 3-4 tomas de la parte de atras y el orden no seguia el auto. Orden nuevo: entrada en reversa (igual),
rueda, perfil de costado, UN perfil de atras, insignia up!, logo VW (del frente, para no sumar otra toma de atras), 2 del interior
(estereo/tablero y asientos; sale el volante, que mostraba las rodillas del camarografo) y cierre con el auto entero de
tres cuartos bajo el cartel. Musica: algo fresco y liviano (auto chico 1.0, muy buscado por el publico femenino) en vez de Vento:
"Espresso" de Sabrina Carpenter (preview de 30 s de Deezer), desde 12.30 s ("Yeah, one touch and I brand-newed it for ya"),
cortes a mano sobre los bombos (ESPRESSO; AUTO=1 usa auto_plan)."""
import os, sys
SCRN = '/tmp/claude-0/-home-user/74e478c3-632a-51d9-acc1-5b85b595e003/scratchpad'
os.environ.setdefault('RAW', f'{SCRN}/up/raw'); os.environ.setdefault('REFINED', '1')
import cine_long as L
import cine_show as C

UP2 = [('u01', 8.9, 9.7),    # portada: entrando en reversa bajo el cartel (igual que v1)
       ('u12', 0.0, 1.5),    # rueda sola
       ('u08', 0.6, 2.3),    # perfil de costado: puertas del lado derecho (en 2.4 aparece algo en el reflejo del vidrio)
       ('u09', 5.8, 8.3),    # perfil de atras: termina con el auto entero de tres cuartos trasero
       ('u11', 5.3, 6.5),    # insignia up!: acercamiento desde atras (u03 mostraba al camarografo reflejado en la optica y en la chapa;
                             # aca la chapa plateada lo refleja muy suave; antes de 5.2 pasa un peaton por la izquierda)
       ('u13', 0.0, 1.1),    # logo VW del frente
       ('u06', 1.35, 2.55),  # interior: estereo y tablero (desde 2.9 se ve una persona de celeste por el parabrisas)
       ('u06', 8.5, 11.0),   # interior: asiento del acompanante y asientos traseros (antes de 8.4 se ven peatones por la ventanilla;
                             # u04: pasa una moto con una persona por la ventanilla)
       ('u08', 4.5, 7.8)]    # cierre: de la optica al auto entero de tres cuartos bajo el cartel (u08 dura 7.93 s)
# Espresso desde 12.30 s: bombo cada 1.16 s (1.24, 2.38, 3.54, 4.70 ... del video); el golpe mas fuerte (entrada del estribillo) en 2.96.
# Cortes a mano sobre esos golpes para que cada toma dure 1.1-2.9 s a velocidad casi normal (auto_plan dejaba tomas a 0.5x y a 1.5x).
ESPRESSO = dict(offset=12.30, end=16.80, cuts=[1.24, 2.96, 4.70, 7.00, 8.16, 9.29, 10.46, 12.78],
                types=['B', 'drop', 'T', 'T', 'T', 'B', 'T', 'soft'])
UP2_FULL = {'u01', 'u08', 'u09', 'u11', 'u13'}   # sin estabilizador ni recorte (auto entero e insignias)
C.CARS['up'] = dict(song=None, t=('VOLKSWAGEN', 'UP'), cy=440, end=0, cuts=[], shots=[])
L.SHOTS['up'] = UP2; L.FULL['up'] = UP2_FULL
L.NOZOOM.update({'u11', 'u13'})

if __name__ == '__main__':
    wav, off, end = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    if os.environ.get('AUTO') == '1': P = L.auto_plan(wav, UP2, off, end)
    else: P = dict(wav=wav, offset=off, end=end, cuts=ESPRESSO['cuts'], types=ESPRESSO['types'], shots=UP2)
    L.PLANS['up'] = P
    b = [0.0] + P['cuts'] + [end]
    for i, (clip, ss, se) in enumerate(UP2):
        d = b[i + 1] - b[i]; print(f"{i} {clip} {ss}-{se} {b[i]:5.2f}-{b[i + 1]:5.2f} d={d:.2f} speed={(se - ss) / d:.2f} in={P['types'][i - 1] if i else '-'}")
    if len(sys.argv) > 4 and sys.argv[4] == 'plan': sys.exit()
    wd = os.environ['WORK']; os.makedirs(wd, exist_ok=True); os.chdir(wd); L.build('up')
