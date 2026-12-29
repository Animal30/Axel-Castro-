import sys, subprocess, os
sys.path.insert(0, '/root/durell/scripts')
from build import shot_filter, RAW
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
c = [x.split('@') for x in sys.argv[2:]]
os.makedirs('/tmp/cand', exist_ok=True)
def run(i):
    src, ss = c[i][0], float(c[i][1])
    s = {'src': src, 'ss': ss, 'hlg': not src.startswith(('IMG_7724', '238AFC'))}
    vf = shot_filter(s).replace('scale=1080:1920', 'scale=216:384').replace(',unsharp=5:5:0.6:5:5:0', '')
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',RAW+src,'-vf',vf,'-frames:v','1',f'/tmp/cand/{i}.jpg'])
with ThreadPoolExecutor(3) as ex: list(ex.map(run, range(len(c))))
cols = 8; rows = (len(c)+cols-1)//cols
sh = Image.new('RGB', (cols*220, rows*404), 'white'); d = ImageDraw.Draw(sh)
for i in range(len(c)):
    r, k = divmod(i, cols)
    try: sh.paste(Image.open(f'/tmp/cand/{i}.jpg'), (k*220, r*404+18))
    except Exception: pass
    d.text((k*220+2, r*404+2), f'{c[i][0][4:8]}@{c[i][1]}', fill='black')
sh.save(sys.argv[1])
