import sys, librosa, numpy as np
for n in sys.argv[1:]:
    y,sr=librosa.load(f'{n}.wav',sr=22050,mono=True); hop=256
    C=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=hop); C=C/(np.linalg.norm(C,axis=0,keepdims=True)+1e-9)
    M=librosa.feature.melspectrogram(y=y,sr=sr,hop_length=hop,n_mels=64); M=librosa.power_to_db(M)
    tempo,beats=librosa.beat.beat_track(y=y,sr=sr,hop_length=hop)
    fr=lambda t:int(t*sr/hop)
    W=fr(1.5)
    best=[]
    bt=librosa.frames_to_time(beats,sr=sr,hop_length=hop)
    for i,a in enumerate(beats):
        for j,b in enumerate(beats):
            ta,tb=bt[i],bt[j]
            if tb-ta<11 or ta<1.6 or tb>29.9-1.6: continue
            ca=C[:,a-W:a+W]; cb=C[:,b-W:b+W]
            s1=np.mean(np.sum(ca*cb,axis=0))
            ma=M[:,a-W:a+W]; mb=M[:,b-W:b+W]
            s2=-np.mean(np.abs(ma-mb))
            best.append((s1*10+s2*0.5,s1,s2,ta,tb))
    best.sort(reverse=True)
    print(n,'tempo',np.atleast_1d(tempo)[0])
    for r in best[:5]: print('   score %.2f chroma %.3f mel %.1f  a=%.3f b=%.3f len=%.2f'%(r[0],r[1],r[2],r[3],r[4],r[4]-r[3]))
