from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
sys.path.insert(0,'.')
from title_style import title_layer
W=H=1080; TOP=int(sys.argv[1]); NY=int(sys.argv[2]); TY=int(sys.argv[3])
im=Image.open('/root/.claude/uploads/2741e507-593e-54f2-8a6f-0298c66c57c1/622c6f68-image.jpg').convert('RGB')
im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS).crop((0,TOP,W,TOP+H)).convert('RGBA')
d=ImageDraw.Draw(im); f=ImageFont.truetype('fonts/BarlowCondensed-SemiBold.ttf',40); t='NUEVO INGRESO'; tr=14
ws=[d.textlength(c,font=f) for c in t]; x=W/2-(sum(ws)+tr*(len(t)-1))/2
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh); xx=x
for c,w in zip(t,ws): sd.text((xx,NY),c,font=f,fill=(0,0,0,170),stroke_width=3,stroke_fill=(0,0,0,170)); xx+=w+tr
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
for c,w in zip(t,ws): d.text((x,NY),c,font=f,fill=(255,255,255,255)); x+=w+tr
tl,bot=title_layer(W,H,'RENAULT','LOGAN 2025',y=TY,max_w=740,size=170,brand_size=56)
im.alpha_composite(tl); im.convert('RGB').save('portada-renault-logan-2025-1x1.png'); im.convert('RGB').resize((540,540)).save('/tmp/lg3.jpg'); print(bot)
