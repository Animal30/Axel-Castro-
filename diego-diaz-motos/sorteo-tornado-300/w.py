import json,sys
n=sys.argv[1]; a=float(sys.argv[2]); b=float(sys.argv[3])
d=json.load(open(f'/root/ddm/tx/c{n}.json'))
out=[]
for w in d['words']:
    if w['type']=='spacing': continue
    if a<=w['start']<=b: out.append(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}{'' if w.get('speaker_id')=='speaker_0' else '['+str(w.get('speaker_id'))[-1]+']'}")
print(' '.join(out))
