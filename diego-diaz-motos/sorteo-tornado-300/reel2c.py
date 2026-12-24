"""Reel 2 v4 'Así fue el sorteo': the winner (Jorge) is the protagonist.
Cold open (he was driving and did not know) -> short behind the scenes (12:00, 1200 people, the draw, 928) ->
the call: he answers, gets the news -> his story -> thanks -> end card.
Music (v5, Nahuel 24/12): Roze - Tu jardin con enanitos (he wants it from 0:46; the Deezer preview starts at 0:48).
The cumbia beat (bed 11.27 s) kicks in on the flash that reveals the winner on the laptop. reel2b.py is the Bad version."""
import sys, json; sys.path.insert(0, '/root/ddm/scripts')
from eng import *
S = lambda a, b, **k: dict(c='0009', a=a, b=b, **k)
J = dict(enh=True, gmax=22)            # Jorge, heard through the phone speaker
SND = '/home/user/Axel-Castro-/sounds/video'
BB = json.load(open('/root/ddm/mus2/jar_bed.json'))
DROP = 11.2747                          # bed time where the cumbia beat kicks in

segs = [
    # cuts before the reveal stay put (nosnap) so the cumbia kicks in exactly on the reveal flash
    S(471.10, 472.16, nosnap=True, z=1.04, ay=0.33),                                   # Diego: no se si te enteraste
    S(474.44, 477.30, nosnap=True, z=1.10, ay=0.32, **J),                              # Jorge: estoy manejando, no me entere
    S(108.74, 110.42, nosnap=True, tr='whip', z=(1.0, 1.05), ay=0.36),                 # las doce, lo hacemos ahora?
    S(112.30, 113.62, nosnap=True, z=1.08, ay=0.34, labels=[('ASÍ FUE EL SORTEO', 330, 54)]),   # vamos a hacer el sorteo
    S(118.28, 119.98, nosnap=True, v=('0008', 44.0), z=(1.0, 1.06), ax=0.5, ay=0.55),  # mas de 1200 personas -> Diego next to the prize
    S(141.56, 147.40, tr='flash', z=(1.05, 1.1), ay=0.4, drop=DROP),                 # el ganador es Jorge Jara, numero 928 (laptop, phone line blurred)
    S(151.36, 152.63, v=('0009', 187.6), z=(1.04, 1.08), ay=0.35),        # ahora lo vamos a llamar en vivo -> Diego calling
    S(193.86, 194.90, tr='whip', z=1.06, ay=0.34),                        # Jorge tiene que atender
    S(258.38, 259.18, z=1.12, ay=0.34),                                   # vamos Jorgito
    S(455.78, 456.72, z=1.06, ay=0.35),                                   # aca esta atendiendo Jorge
    S(461.76, 462.48, z=1.12, ay=0.34),                                   # hola Jorge?
    S(462.48, 464.20, z=1.12, ay=0.34, labels=[('JORGE · EL GANADOR', 330, 54)], **J),   # hola si
    S(479.84, 481.58, z=1.06, ay=0.33),                                   # hoy sorteamos la Tornado 300
    S(482.22, 484.10, v=('0008', 48.0), z=(1.0, 1.06), ax=0.6, ay=0.45),  # y tu numero salio ganador (raw framing cuts his face)
    S(484.74, 486.00, z=(1.16, 1.04), ay=0.34, **J),           # Jorge: jodeme
    S(527.34, 532.30, v=('0009', 528.4), z=1.06, ay=0.36, **J),           # te habia escrito unos dias antes por una moto
    S(532.96, 534.60, z=1.14, ay=0.34, brk=True, **J),                              # vi el sorteo y dije bueno me anoto
    S(625.72, 626.50, tr='whip', z=1.08, ay=0.35, **J),                   # no lo puedo creer
    S(626.80, 627.86, z=1.08, ay=0.35),                                   # feliz feliz
    S(641.42, 642.20, z=1.04, ay=0.33, **J),                              # listo muchas gracias
    S(649.92, 650.66, z=1.08, ay=0.35),                                   # un abrazo Jorge
    # 'tenemos el ganador ya' left the ending hanging (Nahuel 24/12): close on two complete sentences
    S(661.04, 662.62, z=1.06, ay=0.4),                                    # ahora ya tenemos el ganador de la moto
    S(675.64, 677.40, tr='whip', z=1.06, ay=0.36),                        # y proximamente vamos a estar largando
    S(678.16, 679.00, z=1.14, ay=0.34),                                   # (eh,) un nuevo sorteo
    dict(c='0006', a=0.4, b=2.6, mute=True, z=(1.0, 1.05), ax=0.5, ay=0.5, tr='whip',
         labels=[('DIEGO DÍAZ MOTOS', 300, 66), ('SEGUINOS PARA EL PRÓXIMO SORTEO', 428, 46)]),
]
spec = dict(
    cover=dict(clip='0009', t=475.6, z=1.10, ay=0.32, labels=[('TODAVÍA NO SABÍA', 1140, 66), ('QUE SE GANÓ UNA MOTO 0KM', 1255, 66)]),
    segs=segs,
    repl={'CUÁL': 'CUÁL'},
    music=dict(path='/root/ddm/mus2/jar_bed.wav', offset=0, norm=-16, db=-17, lift=0, carve='always'),
    beats=BB['beats'],
    alt_spk={('0009', 'speaker_2')},
    tr_sfx={'whip': (f'{SND}/whoosh_2.wav', -17, 0.12), 'flash': (f'{SND}/hit.wav', -15, 0.0)},
    sfx=[dict(path=f'{SND}/whoosh_2.wav', t=0.38, db=-16)],
    autox=True,
)
drop_idx = next(i for i, s in enumerate(segs) if s.get('drop'))
spec['music']['offset'] = DROP - nominal_start(spec, drop_idx)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/root/ddm/out/reel2b.mp4'
    print('music offset', round(spec['music']['offset'], 3))
    render(spec, out, preview=next((p for p in ('caps', 'audio') if p in sys.argv), None))
