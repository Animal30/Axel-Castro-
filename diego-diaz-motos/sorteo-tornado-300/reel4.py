import sys; sys.path.insert(0, '/root/ddm/scripts')
from eng import *
import json
MB = json.load(open('/root/ddm/mus2/jar_bed.json'))
J = dict(enh=True, gmax=20)
def S(c, a, b, **k): return dict(c=c, a=a, b=b, **k)
segs = [
    # 0:01-0:03.5 the moto mirror sits on Diego's face in the raw (Nahuel 24/12): his voice over Diego presenting the moto (0001, wide, camera moving in; 0005 22-24 starts with Diego cut at the edge)
    S('0009', 8.24, 9.98, v=('0001', 9.6), z=(1.0, 1.03), ax=0.5, ay=0.5),          # si no tenes sueños no tenes vida
    S('0009', 10.38, 11.46, v=('0001', 11.34), z=(1.03, 1.05), ax=0.5, ay=0.5),     # siempre hay que soñar a lo grande
    S('0009', 14.98, 17.28, z=1.12, ay=0.32),       # cuando uno sueña los sueños se hacen realidad
    S('0009', 17.60, 21.54, z=1.0, ay=0.34),        # y yo creo que el ganador ... porque tambien soño
    S('0009', 32.00, 33.96, tr='whip', z=1.08, ay=0.33),   # Papa Noel le llega andando a la casa
    S('0009', 34.60, 35.76, z=1.18, ay=0.32),       # va a terminar el año
    S('0009', 36.24, 37.74, z=1.08, ay=0.33),       # feliz y contento
    S('0009', 37.74, 39.44, z=1.18, ay=0.32),       # creo que va a ser la frutilla del postre
    S('0008', 47.44, 48.74, tr='whip', ay=0.33),             # una vez entregamos una moto
    S('0008', 49.20, 50.30, z=1.12, ay=0.31),                # en Centenario
    S('0008', 50.40, 51.32, ay=0.33, brk=True),                        # y le pregunte a Ariel
    S('0008', 54.56, 55.36, z=1.12, ay=0.31),                # y le dije Ariel
    S('0008', 55.82, 56.70, ay=0.33),                        # como te sentis hoy
    S('0008', 56.80, 58.48, z=1.12, ay=0.31),                # feliz Diego me dice feliz
    S('0008', 59.18, 59.70, ay=0.33),
    S('0008', 59.70, 61.84, v=('0005', 18.0), z=(1.0, 1.06), ax=0.5, ay=0.5),   # la persona que recibe la moto -> the Tornado (raw pans off Diego with a phone in frame)                        # creo que la persona que recibe la moto tambien me va a decir lo mismo
    S('0008', 62.20, 62.74, z=1.15, ay=0.31),                # feliz
    S('0009', 479.84, 481.58, tr='whip', ay=0.35),           # hoy sorteamos la Tornado 300
    S('0009', 482.22, 483.48, v=('0009', 145.6), z=(1.04, 1.1), ay=0.45),              # y tu numero salio ganador
    S('0009', 484.70, 486.00, ay=0.35, **J),                      # Jodeme
    S('0009', 513.50, 514.22, z=1.12, ay=0.33, **J),              # no te puedo creer
    S('0009', 626.82, 628.40, z=1.08, ay=0.35),      # feliz feliz feliz feliz
    S('0009', 628.40, 629.66, z=1.18, ay=0.33),      # disfrutala porque creo que
    S('0009', 630.38, 631.74, z=1.08, ay=0.35),      # lo terminaste trayendo vos
    # close on Diego's thanks to the people of Neuquen (Ariel and Jorge are both from there). Reel 3 ends on 'felices fiestas' and reel 1 on
    # 'gracias por elegirnos': Nahuel 24/12 wants a different closing line in each reel
    S('0006', 82.86, 83.97, tr='whip', z=1.0, ay=0.32),        # muy agradecido con toda
    S('0006', 84.34, 88.56, z=1.12, ay=0.3),                   # (la,) la gente de la provincia de Neuquen que realmente tienen un cariño y un aprecio por nosotros
    # the Neuquen line sounds unfinished as a last line (Nahuel 24/12): close on dreaming bigger, the reel's theme
    S('0007', 69.56, 73.58, z=(1.0, 1.045), ax=0.45, ay=0.35),          # quien dice que en el futuro tal vez logremos sortear una moto similar
    S('0007', 73.58, 74.95, z=(1.045, 1.06), ax=0.45, ay=0.35, brk=True, nosnap=True),   # o tal vez mas grande que esta (same take; split only so 'tal vez' stays together on screen)
    dict(c='0008', a=44.0, b=46.2, mute=True, z=(1.0, 1.05), ay=0.55, tr='whip', labels=[('DIEGO DÍAZ MOTOS', 300, 66)]),
]
spec = dict(
    cover=dict(clip='0009', t=11.0, z=1.0, ay=0.34, labels=[('SIEMPRE HAY QUE', 1170, 66), ('SOÑAR A LO GRANDE', 1285, 66)]),
    segs=segs,
    fix={('0009', 8.76): 'sueños,', ('0006', 83.98): '', ('0007', 71.54): ''},
    music=dict(path='/root/ddm/mus2/jar_bed.wav', offset=11.2747 - 9.56, norm=-16, db=-17, lift=0, carve='always'),   # Roze - Tu jardin con enanitos (preview from 0:48); the beat kicks in on the first whip
    beats=MB['beats'],
    alt_spk={('0009', 'speaker_2')},
    sfx=[dict(path='/home/user/Axel-Castro-/sounds/video/whoosh_2.wav', t=0.38, db=-16)],
    autox=True,
)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/root/ddm/out/reel4.mp4'
    render(spec, out, preview=next((p for p in ('caps', 'audio') if p in sys.argv), None))
