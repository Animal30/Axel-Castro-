"""Build music beds from the 30 s Deezer previews (loops on whole bars) + beat grids.
Previews: mem = Memories (song 48.2-78.2 s), bad = Bad (47.7-77.7), jar = Tu jardín con enanitos (48.0-78.0), scm = Sweet Child O' Mine (47.8-77.8)."""
import json, sys, numpy as np, soundfile as sf, librosa
D = '/root/ddm/mus2'
PLANS = {
    'mem': [(0, 18.262), (3.495, 18.262), (3.495, 30.0)],
    'scm': [(0, 26.668), (11.517, 26.668), (11.517, 30.0)],
    'jar': [(0, 23.023), (12.585, 23.023), (12.585, 30.0)],
}
def build(name, plan, out=None):
    x, sr = sf.read(f'{D}/{name}.wav', dtype='float32', always_2d=True)
    xf = int(0.02 * sr)
    out_a = None
    for (a, b) in plan:
        seg = x[int(a * sr):int(b * sr)].copy()
        if out_a is None:
            out_a = seg
        else:
            r = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
            tail = out_a[-xf:] * (1 - r) + seg[:xf] * r
            out_a = np.concatenate([out_a[:-xf], tail, seg[xf:]])
    out = out or f'{D}/{name}_bed.wav'
    sf.write(out, out_a, sr, subtype='FLOAT')
    y = librosa.to_mono(out_a.T)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
    json.dump(dict(tempo=float(np.atleast_1d(tempo)[0]), beats=[round(float(b), 4) for b in beats]), open(out.replace('.wav', '.json'), 'w'))
    print(name, 'bed', round(len(out_a) / sr, 2), 's tempo', round(float(np.atleast_1d(tempo)[0]), 1), 'beats', len(beats))
if __name__ == '__main__':
    for n in (sys.argv[1:] or PLANS):
        build(n, PLANS[n])
