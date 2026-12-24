import sys, librosa, numpy as np, json
out={}
for n in sys.argv[1:]:
    y,sr=librosa.load(f'{n}.wav',sr=22050,mono=True)
    tempo,beats=librosa.beat.beat_track(y=y,sr=sr,units='time')
    oenv=librosa.onset.onset_strength(y=y,sr=sr)
    rms=librosa.feature.rms(y=y,hop_length=int(sr*0.5),frame_length=int(sr*0.5))[0]
    db=20*np.log10(rms+1e-9)
    out[n]=dict(tempo=float(np.atleast_1d(tempo)[0]),beats=[round(float(b),3) for b in beats])
    print(n, f'tempo {out[n]["tempo"]:.1f}', 'first beats', out[n]['beats'][:6])
    print('   rms/0.5s', ' '.join(f'{d:.0f}' for d in db))
json.dump(out,open('beats.json','w'))
