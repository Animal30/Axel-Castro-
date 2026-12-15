import subprocess,sys
from PIL import Image,ImageDraw
out=sys.argv[1]; items=[a.split('@') for a in sys.argv[2:]]
W,H=270,480; cols=min(8,len(items)); rows=(len(items)+cols-1)//cols
S=Image.new('RGB',(W*cols,(H+24)*rows))
for i,(c,t) in enumerate(items):
    fn=f'/home/user/vg/cand/{c}_{t}.png'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',t,'-i',f'/home/user/mt/raw/{c}.mp4','-frames:v','1','-vf','scale=1080:1920',fn],check=True)
    im=Image.open(fn).resize((W,H)); S.paste(im,((i%cols)*W,(i//cols)*(H+24)))
    ImageDraw.Draw(S).text(((i%cols)*W+4,(i//cols)*(H+24)+H+4),f'{c}@{t}',fill=(255,255,0))
S.save(out,quality=88)
