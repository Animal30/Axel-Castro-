# correlacion de forma de onda SIN normalizar por energia local (evita picos falsos en partes bajas de la cancion)
import subprocess,sys,numpy as np
SR=8000
def load(p,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss),'-i',p]+(['-t',str(t)] if t else [])+['-ac','1','-ar',str(SR),'-af','highpass=f=40,lowpass=f=3000','-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,dtype=np.float32).astype(np.float64)
song=load(sys.argv[1]); song/=np.sqrt(np.mean(song**2))
for spec in sys.argv[2:]:
    vid,v0,vd=spec.split(','); v0=float(v0); vd=float(vd)
    x=load(vid,v0,vd); x=x-x.mean(); x/=np.sqrt(np.sum(x**2))
    n=1<<int(np.ceil(np.log2(len(song)+len(x))))
    c=np.fft.irfft(np.fft.rfft(song,n)*np.conj(np.fft.rfft(x,n)),n)[:len(song)-len(x)]
    a=np.abs(c); i=int(np.argmax(a)); z=(a[i]-a.mean())/a.std()
    top=[round(t/SR,2) for t in np.argsort(-a)[:6]]
    print(f'{vid.split("/")[-1][:40]} [{v0}+{vd}] -> cancion {i/SR:.3f} (t0 -> {i/SR-v0:.3f}) z={z:.1f} top {top}')
