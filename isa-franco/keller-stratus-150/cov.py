import sys
sys.argv=[sys.argv[0],'.','.']
exec(open('/home/user/hist/gen.py').read().split("ADDR = ")[0])
from PIL import Image, ImageFilter, ImageDraw
fr=Image.open('fr/raw.png').convert('RGB')
STK=Image.open('/mnt/project-files/isa-franco/brand/isafranco-sticker-portadas.png').convert('RGBA'); STK=STK.crop(STK.getbbox())
def base(scale):
    import numpy as np
    big=fr.resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
    w,h=int(W*scale),int(H*scale); b=np.asarray(big.resize((w,h),Image.LANCZOS))
    p=np.pad(b,((H-h,0),(0,W-w),(0,0)),mode='edge')
    # micro ruido para que la extension no se vea plana
    p=np.clip(p.astype(np.float32)+np.random.default_rng(1).normal(0,1.2,p.shape),0,255).astype(np.uint8)
    return Image.fromarray(p).convert('RGBA')
def stk(img,x,y,wid):
    s=STK.resize((wid,int(wid*STK.height/STK.width)),Image.LANCZOS); img.alpha_composite(s,(int(x),int(y))); return y+s.height
def L(): return Image.new('RGBA',(W,H),(0,0,0,0))
DX=262
A=base(1.0)
T=L(); y=sub(T,300,'K E L L E R',size=56,weight='Bold',color=(40,40,40)); y=headline(T,y-14,'STRATUS',size=170,maxw=470); y=headline(T,y-26,'150',size=170,maxw=470)
A.alpha_composite(T,(DX,0)); stk(A,540+DX-230,y+30,460)
print('A bottom',y+30+int(460*STK.height/STK.width))
A.convert('RGB').save('portada-A-moto-titulo.png')
B=base(1.0)
yb=stk(B,540+DX-250,330,500)
T=L(); sub(T,yb+16,'KELLER STRATUS 150',size=50,weight='Bold',color=(40,40,40)); B.alpha_composite(T,(DX,0))
B.convert('RGB').save('portada-B-logo.png')
