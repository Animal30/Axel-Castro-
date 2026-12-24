import sys; sys.path.insert(0, '/root/ddm/scripts')
from eng import *
BASE = {'0005': 42355, '0006': 42496, '0007': 42661, '0008': 43017, '0009': 43092}
def S(c, a, b, clock=False, **k):
    d = dict(c=c, a=a, b=b, **k)
    if clock:
        d['clk'] = BASE[c] + a
    return d
segs = [
    S('0005', 38.44, 39.14, z=1.06, ax=0.38, ay=0.35),
    S('0005', 40.36, 44.56, z=1.14, ax=0.36, ay=0.33),
    S('0005', 44.56, 45.36, v=('0001', 11.0), z=(1.0, 1.04), ay=0.5, tr='whip'),
    S('0005', 46.14, 48.12, v=('0001', 11.8), z=(1.04, 1.1), ay=0.5),
    S('0006', 27.20, 28.56, clock=True, tr='whip', ay=0.35),
    S('0006', 30.20, 32.26, clock=True, z=1.1, ay=0.33),
    S('0007', 17.04, 17.90, clock=True, tr='whip', ay=0.35),
    S('0007', 19.84, 20.76, clock=True, z=1.1, ay=0.33),
    S('0008', 27.96, 28.86, clock=True, tr='whip', ay=0.4),
    S('0008', 29.58, 32.04, clock=True, z=1.1, ay=0.4),
    S('0009', 26.36, 27.36, clock=True, tr='whip', ay=0.35),
    S('0009', 30.20, 31.42, clock=True, z=1.1, ay=0.33),
    S('0009', 97.86, 99.76, clock=True, tr='whip', ay=0.35),
    S('0009', 112.72, 113.62, clock=True, z=1.1, ay=0.33),
    S('0009', 136.40, 138.00, clock=True, z=(1.0, 1.1), ay=0.45, sub=False, tr='whip'),     # numbers spinning
    S('0009', 141.58, 147.42, z=(1.08, 1.0), ay=0.45, tr='flash'),                            # el ganador es Jorge Jara 928
    S('0009', 193.86, 196.00, tr='whip', ay=0.35),                                            # Jorge tiene que atender + ring
    S('0009', 405.42, 408.70, z=1.1, ay=0.33),                                                # de no atender se vuelve a iniciar
    S('0009', 455.78, 456.72, tr='whip', ay=0.35),                                            # aca esta atendiendo Jorge
    S('0009', 461.76, 462.46, z=1.1, ay=0.33),                                                # hola Jorge
    S('0009', 479.84, 481.58, z=1.0, ay=0.35),
    S('0009', 482.22, 483.48, v=('0008', 48.0), z=(1.0, 1.06), ay=0.45),
    S('0009', 484.70, 486.00, z=1.0, ay=0.35),                                                # Jodeme
    S('0009', 657.78, 659.26, tr='whip', ay=0.35),
    S('0009', 659.86, 660.86, z=1.1, ay=0.33),
    S('0009', 673.64, 675.30, ay=0.35),
    S('0009', 675.66, 677.40, z=1.1, ay=0.33),
    S('0009', 678.14, 678.92, ay=0.35),
    dict(c='0005', a=20.6, b=22.4, mute=True, z=(1.0, 1.05), ay=0.55, tr='whip', labels=[('DIEGO DÍAZ MOTOS', 300, 66), ('MOTOS 0KM · ENVÍOS A TODO EL PAÍS', 428, 44)]),
]
# output times of segments for sfx
t = 12
otimes = []
for s in segs:
    n = fidx(s['b']) - fidx(s['a']); otimes.append((t / FPS, (t + n) / FPS)); t += n
sfx = [dict(path='/home/user/Axel-Castro-/sounds/video/whoosh_2.wav', t=0.38, db=-16)]
for s, (o0, o1) in zip(segs, otimes):
    if s.get('tr') == 'whip':
        sfx.append(dict(path='/home/user/Axel-Castro-/sounds/video/whoosh_1.wav', t=max(0, o0 - 0.18), db=-20))
    if 'clk' in s:
        tt = o0
        while tt < o1 - 0.1:
            sfx.append(dict(path='/root/ddm/mus/ticktock.wav', t=tt, db=-24)); tt += 1.0
    if s.get('tr') == 'flash':
        sfx.append(dict(path='/home/user/Axel-Castro-/sounds/video/hit.wav', t=o0, db=-14))
        sfx.append(dict(path='/home/user/Axel-Castro-/sounds/video/riser.wav', t=max(0, o0 - 1.6), db=-20))
spec = dict(
    cover=dict(clip='0008', t=16.0, labels=[('ASÍ FUE EL SORTEO', 1150, 66), ('DE LA TORNADO 300', 1265, 66)]),
    segs=segs,
    clock=dict(y=330, size=50),
    repl={'DOSCIENTAS': '1200', 'CATORCE': '14', 'DOCE': '12', 'NUEVE': '9', 'TRES': '3', 'DOS': '2', 'DIEZ': '10'},
    skip={('0005', 46.5)},
    music=dict(path='/root/ddm/mus/vacuo.wav', offset=9.0, db=-27, lift=6),
    sfx=sfx,
)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/root/ddm/out/reel2.mp4'
    render(spec, out, preview=('caps' if 'caps' in sys.argv else None))
