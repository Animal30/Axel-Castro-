import sys,subprocess
from PIL import Image
# usage: crop.py name clip t cx
def grab(clip,t,cx,out):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f'/mnt/project-files/{clip}.MOV','-frames:v','1','/root/st/crops/_full.png'],check=True)
    im=Image.open('/root/st/crops/_full.png').convert('RGB'); W,H=im.size; cw=int(H*9/16)
    x0=max(0,min(W-cw,int(cx-cw/2))); im.crop((x0,0,x0+cw,H)).resize((1080,1920),Image.LANCZOS).save(out,quality=95)
if __name__=='__main__':
    specs=[l.split() for l in open(sys.argv[1]) if l.strip()]
    ims=[]
    for n,clip,t,cx in specs:
        grab(clip,float(t),int(cx),f'/root/st/crops/{n}.jpg'); ims.append((n,Image.open(f'/root/st/crops/{n}.jpg').resize((216,384))))
    s=Image.new('RGB',(216*len(ims),400),'black')
    from PIL import ImageDraw; d=ImageDraw.Draw(s)
    for i,(n,im) in enumerate(ims): s.paste(im,(i*216,16)); d.text((i*216+4,2),n,fill='yellow')
    s.save('/root/st/crops/sheet.jpg')
