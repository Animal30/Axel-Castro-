import sys, importlib; sys.path.insert(0, '/root/ddm/scripts')
from eng import *
m = importlib.import_module(sys.argv[1])
for s in m.spec['segs']:
    f0 = fidx(s['a']); n = fidx(s['b']) - f0
    vc, vt = s.get('v', (s['c'], None))
    seg_file(vc, f0 if vt is None else fidx(vt), n)
print('prefetched', sys.argv[1])
