import sys, librosa, numpy as np
# loop candidates whose length is a whole number of bars (multiples of 4 beats)
n = sys.argv[1]; ks = [int(k) for k in sys.argv[2].split(',')]
y, sr = librosa.load(f'{n}.wav', sr=22050, mono=True); hop = 256
C = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop); C = C / (np.linalg.norm(C, axis=0, keepdims=True) + 1e-9)
M = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=sr, hop_length=hop, n_mels=64))
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop)
bt = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
W = int(1.5 * sr / hop)
res = []
for i in range(len(beats)):
    for k in ks:
        j = i + k
        if j >= len(beats) or bt[i] < 1.6 or bt[j] > 29.9 - 1.6:
            continue
        a, b = beats[i], beats[j]
        s1 = np.mean(np.sum(C[:, a - W:a + W] * C[:, b - W:b + W], axis=0))
        s2 = -np.mean(np.abs(M[:, a - W:a + W] - M[:, b - W:b + W]))
        res.append((s1 * 10 + s2 * 0.5, s1, s2, bt[i], bt[j], k))
res.sort(reverse=True)
print(n, 'tempo', float(np.atleast_1d(tempo)[0]), 'nbeats', len(bt))
for r in res[:6]:
    print('  score %.2f chroma %.3f mel %.1f a=%.3f b=%.3f beats=%d' % r)
