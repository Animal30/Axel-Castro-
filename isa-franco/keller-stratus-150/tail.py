# Cierre: misma foto fija del reel (15.375 s en adelante), mismo fundido a negro, logo Isa Franco animado en vez del de Keller
import numpy as np, os
from PIL import Image, ImageFilter
W,H,FPS=1080,1920,24; T0=15.375; T1=19.48
fr=Image.open('fr/raw.png').convert('RGB').resize((W,H),Image.LANCZOS)
STK=Image.open('/mnt/project-files/isa-franco/brand/isafranco-sticker-portadas.png').convert('RGBA'); STK=STK.crop(STK.getbbox())
os.makedirs('tail',exist_ok=True)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
N=int(round((T1-T0)*FPS))
for i in range(N):
    t=T0+i/FPS
    b=1.0 if t<16.5 else max(0.0,1-(t-16.5)/1.15)
    img=Image.fromarray((np.asarray(fr).astype(np.float32)*b).astype(np.uint8)).convert('RGBA')
    p=ease((t-15.95)/0.45)
    if p>0:
        wid=int(620*(0.82+0.18*p)); s=STK.resize((wid,int(wid*STK.height/STK.width)),Image.LANCZOS)
        a=np.asarray(s).copy(); a[...,3]=(a[...,3]*p).astype(np.uint8); s=Image.fromarray(a)
        # sombra suave para separarlo del fondo claro
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); m=s.split()[3].point(lambda v:int(v*0.35)).filter(ImageFilter.GaussianBlur(14))
        x=(W-s.width)//2; y=960-s.height//2
        sh.paste(Image.merge('RGBA',[Image.new('L',s.size,0)]*3+[m]),(x,y+10)); img.alpha_composite(sh); img.alpha_composite(s,(x,y))
    img.convert('RGB').save(f'tail/{i:04d}.png',compress_level=1)
print(N)
