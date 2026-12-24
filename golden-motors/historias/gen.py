import sys; sys.path.insert(0,'/home/user/Axel-Castro-/golden-motors')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from title_style import title_layer, _f, GOLD_TOP, GOLD_BOT
W,H=1080,1920
UP='/root/.claude/uploads/2741e507-593e-54f2-8a6f-0298c66c57c1/'
def bg(src):
    if src.startswith('/'):
        im=Image.open(src).convert('RGB'); w,h=im.size; cw=int(h*9/16)
        if cw<=w: x0=(w-cw)//2; im=im.crop((x0,0,x0+cw,h))
        else: ch=int(w*16/9); im=im.crop((0,(h-ch)//2,w,(h-ch)//2+ch))
        return im.resize((W,H),Image.LANCZOS).convert('RGBA')
    return Image.open(f'/root/st/crops/{src}.jpg').convert('RGBA')
def shadow_draw(base,drawfn,blur=12,op=0.75,off=(0,6)):
    m=Image.new('L',(W,H),0); drawfn(ImageDraw.Draw(m),255)
    sh=Image.new('RGBA',(W,H),(0,0,0,255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*op)))
    base.alpha_composite(sh,off); return m
def tracked(base,text,y,size=46,tr=14,lines=True,col=(255,255,255)):
    f=_f('SemiBold',size); d=ImageDraw.Draw(base)
    ws=[d.textlength(c,font=f) for c in text]; tw=sum(ws)+tr*(len(text)-1); x0=W/2-tw/2
    def dr(dd,fill):
        x=x0
        for c,w in zip(text,ws): dd.text((x,y),c,font=f,fill=fill); x+=w+tr
        if lines:
            ly=y+int(size*0.62); dd.line((x0-30-90,ly,x0-30,ly),fill=fill,width=3); dd.line((x0+tw+30,ly,x0+tw+120,ly),fill=fill,width=3)
    shadow_draw(base,dr,blur=8,op=0.8,off=(0,3)); dr(d,col+(255,))
    return y+size+18
def gold(base,text,y,size=190,maxw=960):
    f=_f('Black',size); d=ImageDraw.Draw(base)
    while d.textlength(text,font=f)>maxw: size-=4; f=_f('Black',size)
    tw=d.textlength(text,font=f); x=W/2-tw/2
    m=shadow_draw(base,lambda dd,fl: dd.text((x,y),text,font=f,fill=fl),blur=12,op=0.7,off=(0,10))
    d.text((x,y),text,font=f,fill=(40,26,0,170),stroke_width=4,stroke_fill=(40,26,0,170))
    bb=m.getbbox(); g=Image.new('RGBA',(W,H)); gd=ImageDraw.Draw(g)
    for yy in range(bb[1],bb[3]+1):
        k=(yy-bb[1])/max(1,bb[3]-bb[1]); gd.line((0,yy,W,yy),fill=tuple(int(GOLD_TOP[i]+(GOLD_BOT[i]-GOLD_TOP[i])*k) for i in range(3))+(255,))
    g.putalpha(m); base.alpha_composite(g)
    return bb[3]+22
def white(base,text,y,size=66,weight='Bold'):
    f=_f(weight,size); d=ImageDraw.Draw(base)
    while d.textlength(text,font=f)>980: size-=2; f=_f(weight,size)
    tw=d.textlength(text,font=f); x=W/2-tw/2
    shadow_draw(base,lambda dd,fl: dd.text((x,y),text,font=f,fill=fl),blur=10,op=0.85,off=(0,4))
    d.text((x,y),text,font=f,fill=(255,255,255,255),stroke_width=2,stroke_fill=(20,20,20,200))
    return y+int(size*1.2)
def pill(base,text,y,size=50):
    f=_f('SemiBold',size); d=ImageDraw.Draw(base); tw=d.textlength(text,font=f)
    pw,ph=tw+80,size+40; x0=W/2-pw/2
    shadow_draw(base,lambda dd,fl: dd.rounded_rectangle((x0,y,x0+pw,y+ph),ph/2,fill=fl),blur=14,op=0.5,off=(0,6))
    d.rounded_rectangle((x0,y,x0+pw,y+ph),ph/2,fill=(14,12,8,225),outline=(230,176,40,255),width=3)
    d.text((W/2,y+ph/2),text,font=f,fill=(255,255,255,255),anchor='mm')
    return y+ph+20
ADDR='Octavio Pinto 3181 · Córdoba'
HRS='Lunes a viernes de 9 a 18 hs'
S=[ # name, bg, y, items
('01-buen-dia','a3',560,[('t','GOLDEN MOTORS'),('g','¡BUEN DÍA!'),('w','Ya estamos trabajando para vos'),('p','Octavio Pinto 3181 · 9 a 18 hs')]),
('02-buen-lunes','c1',300,[('t','GOLDEN MOTORS'),('g','¡BUEN LUNES!'),('w','Arrancamos la semana con todo'),('p',ADDR)]),
('03-buen-martes','h1',300,[('t','GOLDEN MOTORS'),('g','¡BUEN MARTES!'),('w','Vení a conocer el auto que buscás'),('p','Abiertos de 9 a 18 hs')]),
('04-buen-miercoles','g1',260,[('t','GOLDEN MOTORS'),('g','¡FELIZ MIÉRCOLES!'),('w','Mitad de semana, ideal para venir'),('p',ADDR)]),
('05-buen-jueves','c2',300,[('t','GOLDEN MOTORS'),('g','¡BUEN JUEVES!'),('w','Te esperamos hasta las 18 hs'),('p',ADDR)]),
('06-buen-viernes','d1',300,[('t','GOLDEN MOTORS'),('g','¡BUEN VIERNES!'),('w','Hoy te esperamos hasta las 18 hs'),('p',ADDR)]),
('06c-buen-viernes-mini','/root/st/crops/mini6_9.png',350,[('t','GOLDEN MOTORS'),('g','¡BUEN VIERNES!'),('w','Hoy te esperamos hasta las 18 hs'),('p',ADDR)]),
('07-buen-finde','m1',600,[('t','GOLDEN MOTORS'),('g','¡BUEN FINDE!'),('w','Nos vemos el lunes desde las 9 hs'),('p',ADDR)]),
('08-te-esperamos','a2',600,[('t','GOLDEN MOTORS'),('g','TE ESPERAMOS'),('w',HRS),('p',ADDR)]),
('09-tu-usado','f2',300,[('t','GOLDEN MOTORS'),('g','¿TENÉS UN USADO?'),('w','Te lo cotizamos sin compromiso'),('p','Traelo o escribinos por mensaje')]),
('10-financiamos','c3',330,[('t','GOLDEN MOTORS'),('g','FINANCIAMOS'),('g2','HASTA EL 50%'),('w','Consultanos por mensaje'),]),
('11-nuevo-ingreso-logan',UP+'622c6f68-image.jpg',None,'logan'),
('12-nuevo-ingreso-amarok',UP+'79eb02a9-image.jpg',None,'amarok'),
('13-encuesta','a1',400,[('g','¿QUÉ AUTO BUSCÁS?'),('w','Contanos y te avisamos cuando entre')]),
]
def main():
  only=sys.argv[1:]
  for name,src,y,items in S:
      if only and not any(o in name for o in only): continue
      b=bg(src)
      if items in ('logan','amarok'):
          yy=300; yy=tracked(b,'NUEVO INGRESO',yy,size=50,tr=16,lines=False)
          brand,model,sub=(('RENAULT','LOGAN','Life 1.6 16V · 2025') if items=='logan' else ('VOLKSWAGEN','AMAROK','Trendline 4x2 · 2021'))
          lay,bot=title_layer(W,H,brand,model,y=yy+4,size=190,brand_size=60); b.alpha_composite(lay)
          yy=white(b,sub,bot+26,size=62,weight='SemiBold')
          pill(b,'Golden Motors · '+ADDR,1560,size=44)
      else:
          yy=y
          for k,t in items:
              if k=='t': yy=tracked(b,t,yy)
              elif k=='g': yy=gold(b,t,yy)
              elif k=='g2': yy=gold(b,t,yy-6,size=150)
              elif k=='w': yy=white(b,t,yy+6)
              elif k=='p': yy=pill(b,t,yy+14)
      b.convert('RGB').save(f'/root/st/out/golden-historia-{name}.png')
      print(name)

if __name__ == '__main__': main()
