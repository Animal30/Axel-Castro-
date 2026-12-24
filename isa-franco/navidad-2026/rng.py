import json, sys
sys.path.insert(0,'b')
from sc import S
rng=[]
for k in ['crono110','stratus','quasar']:
    tl=json.load(open(f't_{k}/timeline.json'))
    for v in tl['vp']:
        a,b,c,s0,o,nat=v
        if not nat: rng.append((c,s0,s0+(b-a)))
B=json.load(open('mus/sbeats.json'))
for k,c in S.items():
    per=B[c['song']]['per']
    for (vc,vs,nb) in c['shots']: rng.append((vc,vs,vs+nb*per))
    h=c['hero']; rng.append((h[0],h[1],h[1]))
for k in ['crono110','stratus','quasar']:
    tl=json.load(open(f't_{k}/timeline.json'))
from collections import defaultdict
d=defaultdict(list)
for c,a,b in rng: d[c].append((a,b))
off=float(sys.argv[1]) if len(sys.argv)>1 else 0
for c in sorted(d):
    iv=sorted(d[c]); m=[list(iv[0])]
    for a,b in iv[1:]:
        if a<=m[-1][1]+0.3: m[-1][1]=max(m[-1][1],b)
        else: m.append([a,b])
    for a,b in m: print(f'{c}:{a+off:.3f}:{b:.3f}')
