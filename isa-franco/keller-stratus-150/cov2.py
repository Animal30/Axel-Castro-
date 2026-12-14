# Portada Stratus v2: titulo con la tipografia del reel (STRATUS 150 extraido del cuadro 5.2 s) + KELLER en Orbitron 900 ensanchada e inclinada
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
fr=Image.open('fr/raw.png').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
STK=Image.open('/mnt/project-files/isa-franco/brand/isafranco-sticker-portadas.png').convert('RGBA'); STK=STK.crop(STK.getbbox())
def crisp(a):  # a float 0..1 upscaled -> bordes limpios
    return np.clip((a-0.5)*1.8+0.5,0,1)
def stratus(width):
    a=Image.open('fr/stratus_alpha.png'); h=int(a.height*width/a.width)
    a=np.asarray(a.resize((width,h),Image.LANCZOS)).astype(np.float32)/255
    return crisp(cv2.GaussianBlur(a,(0,0),0.8))
def keller(width, shear=0.42, sx=1.35, track=10):
    fo=ImageFont.truetype('/root/.fonts/Orbitron%5Bwght%5D.ttf',200); fo.set_variation_by_axes([900])
    t='KELLER'; w=int(sum(fo.getlength(c) for c in t)+track*5)+60
    im=Image.new('L',(w,300),0); d=ImageDraw.Draw(im); x=20
    for c in t: d.text((x,20),c,font=fo,fill=255); x+=fo.getlength(c)+track
    im=im.crop(im.getbbox()); im=im.resize((int(im.width*sx),int(im.height*0.9)),Image.LANCZOS)
    pad=int(im.height*shear)+10; im2=Image.new('L',(im.width+pad,im.height),0); im2.paste(im,(pad,0))
    im2=im2.transform(im2.size,Image.AFFINE,(1,shear,0,0,1,0),Image.BICUBIC); im2=im2.crop(im2.getbbox())
    h=int(im2.height*width/im2.width); return np.asarray(im2.resize((width,h),Image.LANCZOS)).astype(np.float32)/255
def put(img,a,x,y,top=(84,84,84),bot=(118,118,118)):
    P=30; a=np.pad(np.where(a<0.12,0,a),P); x-=P; y-=P; h,w=a.shape; g=np.linspace(0,1,h)[:,None,None]; col=np.array(top)*(1-g)+np.array(bot)*g
    col=np.broadcast_to(col,(h,w,3))
    # sombra suave
    sh=Image.fromarray((a*255*0.35).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))
    z=Image.new('L',sh.size,0); img.alpha_composite(Image.merge('RGBA',[z,z,z,sh]),(int(x)+3,int(y)+6))
    layer=Image.fromarray(np.dstack([col,a*255]).astype(np.uint8),'RGBA'); img.alpha_composite(layer,(int(x),int(y)))
img=fr.convert('RGBA'); CX=812
k=keller(350); s=stratus(500)
y=330; put(img,k,CX-k.shape[1]/2+6,y); y+=k.shape[0]+28
put(img,s,CX-s.shape[1]/2,y); y+=s.shape[0]+40
sw=440; st=STK.resize((sw,int(sw*STK.height/STK.width)),Image.LANCZOS); img.alpha_composite(st,(CX-sw//2,y))
print('bottom',y+st.height)
img.convert('RGB').save('portada-v2.png')
