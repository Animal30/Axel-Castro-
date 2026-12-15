# Portada presentacion Benelli v4 (Nahuel 15-12): SIN sticker de Isa Franco, titulo compacto ARRIBA de su cabeza
# (dentro del recorte del feed: arriba de y 285, abajo del pelo ~y 400). Mismo estilo rojo Barlow Condensed Black + linea chica blanca.
import os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FD=os.path.expanduser('~/.fonts/')
def title(src,out,big='CRUISER 502',small='BENELLI',sb=100,ss=40,bottom=392,cx=540,edge=5,gap=16,sp=10):
    im=Image.open(src).convert('RGBA'); W,H=im.size
    fb=ImageFont.truetype(FD+'barlow-condensed-Black.ttf',sb)
    mask=Image.new('L',im.size,0); md=ImageDraw.Draw(mask)
    md.text((cx,0),big,font=fb,fill=255,anchor='ma'); bb=mask.getbbox(); dy=bottom-bb[3]
    mask=Image.new('L',im.size,0); ImageDraw.Draw(mask).text((cx,dy),big,font=fb,fill=255,anchor='ma'); bb=mask.getbbox(); h=bb[3]-bb[1]
    grad=Image.new('RGBA',im.size); gd=ImageDraw.Draw(grad); top=(255,96,78);bot=(190,18,26)
    for y in range(bb[1],bb[3]+1):
        t=(y-bb[1])/max(h,1); gd.line([(0,y),(W,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3))+(255,))
    e=mask.filter(ImageFilter.MaxFilter(edge)); im=Image.composite(Image.new('RGBA',im.size,(255,255,255,255)),im,e)
    im.paste(grad,(0,0),mask); d=ImageDraw.Draw(im)
    fs=ImageFont.truetype(FD+'barlow-condensed-SemiBold.ttf',ss)
    tw=sum(fs.getlength(c)+sp for c in small)-sp; x=cx-tw/2; base=bb[1]-gap
    # sombra suave para que la linea blanca se lea sobre el vidrio
    sh=Image.new('L',im.size,0); sd=ImageDraw.Draw(sh); xx=x
    for c in small: sd.text((xx,base),c,font=fs,fill=200,anchor='ls'); xx+=fs.getlength(c)+sp
    capb=sh.getbbox(); sh=sh.filter(ImageFilter.GaussianBlur(4)); im=Image.composite(Image.new('RGBA',im.size,(0,0,0,255)),im,sh.point(lambda v:int(v*0.55)))
    d=ImageDraw.Draw(im)
    for c in small: d.text((x,base),c,font=fs,fill='white',anchor='ls'); x+=fs.getlength(c)+sp
    ly=(capb[1]+capb[3])//2; L=110
    d.line([(cx-tw/2-L-24,ly),(cx-tw/2-24,ly)],fill=(255,255,255,255),width=3); d.line([(cx+tw/2+24,ly),(cx+tw/2+L+24,ly)],fill=(255,255,255,255),width=3)
    im.convert('RGB').save(out); return capb[1],bb[3]
if __name__=='__main__':
    src,out=sys.argv[1],sys.argv[2]; kw={}
    for a in sys.argv[3:]:
        k,v=a.split('='); kw[k]=int(v)
    print(title(src,out,**kw))
