import sys, subprocess, numpy as np, cv2
src=open('/home/user/pc/people_check.py').read().split("\nif __name__")[0]; ns={}; exec(compile(src,'pc','exec'),ns)
def frame(c,t):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f'raw/{c}.mp4','-frames:v','1','-vf','scale=1080:1920','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True,stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw,np.uint8).reshape(1920,1080,3) if len(raw)==1080*1920*3 else None
segs=[a.split(':') for a in sys.argv[1:]]
for c,a,b in segs:
    a,b=float(a),float(b); t=a
    while t<=b+1e-6:
        img=frame(c,t)
        if img is not None:
            hits=[(round(s,2),int(x),int(y),int(w),int(h)) for s,x,y,w,h in ns['detect'](img,0.3)]
            for y0 in (0,420,840):
                hits+=[(round(s,2),int(x),int(y+y0),int(w),int(h)) for s,x,y,w,h in ns['detect'](np.ascontiguousarray(img[y0:y0+1080]),0.3)]
            if hits: print(c,f'{t:.2f}',hits,flush=True)
        t+=0.25
    print(c,a,b,'done',flush=True)
