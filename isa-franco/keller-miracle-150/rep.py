import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FD='/usr/share/fonts/opentype/inter/'
L1='TU PRÓXIMA KELLER,'; L2='TE ESPERA EN ISAFRANCO MOTOS'
f1=ImageFont.truetype(FD+'Inter-ExtraBold.otf',10)
# size line1 to 720 px like original
s=10
while ImageFont.truetype(FD+'Inter-ExtraBold.otf',s+1).getlength('TU PROXIMA KELLER,')<720: s+=1
f1=ImageFont.truetype(FD+'Inter-ExtraBold.otf',s)
s2=s
while ImageFont.truetype(FD+'Inter-ExtraBoldItalic.otf',s2).getlength(L2)>960: s2-=1
f2=ImageFont.truetype(FD+'Inter-ExtraBoldItalic.otf',s2)
print('sizes',s,s2)
def overlay(p):
    n1=int(round(len(L1)*p)); n2=int(round(len(L2)*p))
    lay=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(lay)
    # left-aligned typing but final text centered: compute full widths
    w1=f1.getlength(L1); w2=f2.getlength(L2)
    d.text((535-w1/2,863),L1[:n1],font=f1,fill=(255,255,255,255),anchor='ls')
    d.text((535-w2/2,950),L2[:n2],font=f2,fill=(255,255,255,255),anchor='ls')
    a=lay.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*0.85)))
    sh=Image.new('RGBA',lay.size,(0,0,0,255)); sh.putalpha(a)
    return Image.alpha_composite(sh,lay)
cap=cv2.VideoCapture('ref.mp4')
enc=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -i ref.mp4 -map 0:v -map 1:a -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart out.mp4',shell=True,stdin=subprocess.PIPE)
cache={}
i=0
while True:
    ok,f=cap.read()
    if not ok: break
    t=i/30
    if 7.38<=t<=11.64:
        r=f[780:990,20:1060]
        if t<7.95:
            mn=r.min(axis=2).astype(int); mx=r.max(axis=2).astype(int)
            m=((mn>120)&(mx-mn<45)).astype('uint8')*255
            band=np.zeros_like(m); band[25:100]=1; band[110:190]=1; m=m*band
        else:
            m=((r>200).all(axis=2)).astype('uint8')*255
        m=cv2.dilate(m,np.ones((9,9),np.uint8))
        r2=cv2.inpaint(r,m,7,cv2.INPAINT_TELEA); f[780:990,20:1060]=r2
        p=min(1,max(0,(t-7.40)/0.15))
        key=round(p,3)
        if key not in cache:
            o=overlay(1.0)
            if key<1: o.putalpha(o.split()[3].point(lambda v:int(v*key)))
            cache[key]=o
        im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).convert('RGBA')
        im=Image.alpha_composite(im,cache[key]).convert('RGB')
        f=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
    enc.stdin.write(f.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('done',i)
