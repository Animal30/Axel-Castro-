import json,sys
n=sys.argv[1]
d=json.load(open(f'/root/ddm/tx/c{n}.json'))
ws=[w for w in d['words'] if w['type']!='spacing']
line=[];spk=None;st=None;last=0
def flush():
    if line: print(f"[{st:7.2f}-{last:7.2f}] {spk}: {''.join(line).strip()}")
for w in ws:
    s=w.get('speaker_id','?')
    gap=w['start']-last
    if line and (s!=spk or gap>0.8 or len(line)>60):
        flush(); line=[]
    if not line: st=w['start']; spk=s
    line.append((' ' if w['type']=='word' else ' ')+w['text'])
    last=w['end']
flush()
