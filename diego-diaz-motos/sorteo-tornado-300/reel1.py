import sys; sys.path.insert(0, '/root/ddm/scripts')
from eng import *
S = lambda a, b, **k: dict(c='0009', a=a, b=b, **k)
segs = [
    S(477.62, 481.60, z=1.08, ax=0.45, ay=0.35),
    S(482.20, 483.50, v=('0008', 48.0), z=(1.0, 1.06), ay=0.45),
    S(484.60, 490.10, z=(1.0, 1.07), ay=0.35),
    S(527.30, 532.28, v=('0005', 18.0), z=(1.0, 1.08), ay=0.55, tr='whip'),            # Jorge: te habia escrito
    S(532.28, 534.62, v=('0009', 134.0), z=(1.05, 1.12), ay=0.4),                      # vi el sorteo -> laptop spinning
    S(559.86, 562.38, v=('0009', 141.0), z=(1.05, 1.1), ay=0.4, labels=[('GANÓ CON EL N° 928', 360, 54)]),                       # 900 y algo -> 928
    S(594.55, 597.60, tr='whip', z=1.08, ax=0.6, ay=0.35),
    S(599.30, 602.40, z=1.18, ax=0.6, ay=0.33),
    S(603.45, 605.20, z=1.08, ax=0.6, ay=0.35),
    S(606.02, 606.80, z=1.18, ax=0.6, ay=0.33),
    S(607.62, 609.44, z=1.08, ax=0.6, ay=0.35),
    S(610.08, 612.02, z=1.18, ax=0.6, ay=0.33),
    S(615.20, 617.66, z=1.08, ax=0.6, ay=0.35),
    S(618.00, 618.98, z=1.18, ax=0.6, ay=0.33),
    S(625.76, 626.50, z=1.08, ax=0.6, ay=0.35),
    S(628.40, 629.66, z=1.18, ax=0.6, ay=0.33),
    S(630.38, 631.72, z=1.08, ax=0.6, ay=0.35),
    S(642.70, 644.92, v=('0005', 33.1), z=(1.0, 1.05), ax=0.5, ay=0.55),             # gracias por elegirnos -> Diego walks to the moto (raw framing cuts his face here)
    S(644.92, 647.05, z=(1.08, 1.13), ax=0.66, ay=0.35),
    dict(c='0008', a=44.0, b=46.2, mute=True, z=(1.0, 1.05), ay=0.55, tr='whip', labels=[('DIEGO DÍAZ MOTOS', 300, 66), ('SEGUINOS PARA EL PRÓXIMO SORTEO', 428, 46)]),
]
spec = dict(
    cover=dict(clip='0009', t=488.8, labels=[('LO LLAMAMOS EN VIVO', 1140, 66), ('Y SE GANÓ UNA MOTO 0KM', 1255, 66)]),
    segs=segs,
    repl={'000': 'MIL', 'DIEZ': '10'},
    skip={('0009', 599.92)},
    music=dict(path='/root/ddm/mus/innerbloom.wav', offset=56.2, db=-23, lift=7),
    sfx=[dict(path='/home/user/Axel-Castro-/sounds/video/whoosh_2.wav', t=0.38, db=-16)],
    overlays=[],
)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/root/ddm/out/reel1.mp4'
    os.makedirs('/root/ddm/out', exist_ok=True)
    caps = render(spec, out, preview=('caps' if 'caps' in sys.argv else None))
