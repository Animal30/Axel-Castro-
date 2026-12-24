import ast,sys,collections
H=collections.defaultdict(dict); R={}
for fn in sys.argv[1:]:
    for l in open(fn):
        p=l.split()
        if 'done' in l: R.setdefault(p[0],[]).append((float(p[1]),float(p[2]))); continue
        h=ast.literal_eval(l[l.index('['):]); H[p[0]][round(float(p[1]),2)]=max(x[0] for x in h)
for c in sorted(R):
    for a,b in R[c]:
        s=''; t=a
        while t<=b+1e-6:
            v=H[c].get(round(t,2)); s+='.' if v is None else str(min(9,int(v*10))); t+=0.25
        print(f'{c} {a:5.1f}-{b:5.1f} {s}')
