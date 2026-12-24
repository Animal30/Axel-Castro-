import sys; sys.path.insert(0, '/root/ddm/scripts')
from eng import *
import json
MB = json.load(open('/root/ddm/mus2/scm_bed.json'))
def S(c, a, b, **k): return dict(c=c, a=a, b=b, **k)
Z1 = dict(z=1.0, ay=0.32); Z2 = dict(z=1.14, ay=0.3)
segs = [
    S('0006', 103.98, 108.05, **Z2),                       # el exito de DDM depende del exito de cada persona que tiene con nosotros (whole sentence, Nahuel 24/12)
    S('0006', 59.74, 60.48, tr='whip', **Z1),              # estamos terminando un
    S('0006', 61.36, 62.52, **Z1),                         # año de mucha satisfaccion
    S('0006', 62.78, 65.10, **Z2),                         # hemos entregado motos a lo largo de todo el pais
    S('0006', 65.46, 67.48, **Z1),                         # este año tuvimos la oportunidad de viajar a Jujuy
    S('0006', 67.88, 68.48, **Z2),                         # a Rosario
    S('0006', 68.96, 69.72, **Z1),                         # a Entre Rios
    S('0006', 70.26, 71.18, **Z2),                         # a Neuquen
    S('0006', 74.34, 75.78, **Z1),                         # hace muy poco estuvimos viajando
    S('0006', 76.22, 78.26, **Z2),                         # a la provincia de Neuquen entregamos cinco motos
    S('0006', 88.52, 89.24, **Z1),                         # cuando estuvimos
    S('0006', 89.74, 90.56, **Z1),                         # este fin de semana
    S('0006', 91.02, 93.48, **Z2),                         # por esta provincia mucha gente nos paraba para saludarnos
    S('0008', 8.78, 9.86, tr='whip', ay=0.32),             # realmente muy contento
    S('0008', 10.40, 10.80, z=1.12, ay=0.3),              # porque
    S('0008', 11.28, 12.98, z=1.12, ay=0.3),               # el reconocimiento que nos estan brindando
    S('0008', 13.36, 15.98, ay=0.32),                      # no quepa duda que va de la mano tambien del servicio que brindamos
    S('0008', 16.34, 19.00, z=1.12, ay=0.3),               # y que lo hacemos de una manera responsable y con excelencia
    S('0006', 7.44, 8.68, tr='whip', **Z1),                # hay mucha gente que de pronto
    S('0006', 9.32, 12.64, **Z2),                          # no tiene las condiciones economicas de poder comprarse una moto 0km
    S('0006', 13.10, 14.38, **Z1),
    S('0006', 14.38, 15.36, v=('0009', 529.40), z=1.08, ax=0.5, ay=0.35),   # con esta propuesta -> Diego on the call with the winner (moto mirror covers his face in the raw)                         # y de pronto aparecer nosotros con esta propuesta
    S('0006', 19.02, 19.98, v=('0009', 530.38), z=1.08, ax=0.5, ay=0.35),                         # es algo que realmente
    S('0006', 20.58, 21.76, v=('0009', 531.34), z=1.08, ax=0.5, ay=0.35),                         # llena de mucha satisfaccion
    S('0009', 673.62, 675.32, tr='whip', z=1.08, ax=0.55, ay=0.35),   # gracias a todos los que participaron
    S('0009', 680.22, 682.88, z=1.16, ax=0.55, ay=0.33),   # felices fiestas para todos y un prospero año nuevo
    dict(c='0005', a=19.0, b=21.0, mute=True, z=(1.0, 1.05), ay=0.55, tr='whip', labels=[('DIEGO DÍAZ MOTOS', 300, 66), ('MOTOS 0KM · ENVÍOS A TODO EL PAÍS', 428, 44)]),
]
spec = dict(
    cover=dict(clip='0006', t=104.6, z=1.14, ay=0.3, labels=[('EL SECRETO DE NUESTRO', 1170, 62), ('SERVICIO', 1280, 62)]),
    segs=segs,
    fix={('0006', 104.88): 'Motos', ('0006', 9.32): 'no', ('0006', 11.9): '0KM', ('0006', 12.1): ''},
    repl={'CINCO': '5'},
    music=dict(path='/root/ddm/mus2/scm_bed.wav', offset=MB['beats'][4] - 0.5, norm=-16, db=-17, lift=0, carve='always'),   # Guns N' Roses - Sweet Child O' Mine
    beats=MB['beats'],
    sfx=[dict(path='/home/user/Axel-Castro-/sounds/video/whoosh_2.wav', t=0.38, db=-16)],
    autox=True,
)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/root/ddm/out/reel3.mp4'
    render(spec, out, preview=next((p for p in ('caps', 'audio') if p in sys.argv), None))
