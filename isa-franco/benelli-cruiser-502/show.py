# Benelli Cruiser 502 - showcase (Vento 15.4 s, cortes cada 0.5 s, portada solo titulo, logo color final). Basado en ex sc5.py
import sys,os
sys.argv=[sys.argv[0]]
import importlib.util
sp=importlib.util.spec_from_file_location('ex8','/home/user/ex/build/ex8.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
B='/home/user/bn'; tmp=B+'/sc'; os.makedirs(tmp,exist_ok=True); m.tmp=tmp
m.src=lambda k: f'{B}/c{k}.mp4'
BEAT=0.5; SONG='/home/user/ex/build/vento.wav'
SH=[('01',0.5,3),('02',0.3,3),('04',0.0,3),('06',3.4,3),('07',0.0,2),('14v',0.8,2),('08',0.0,2),('03',3.2,3),('02',4.0,2),('03',0.0,2)]
COVER=0.5; END=2.4
parts=[]
for i,(k,ss,nb) in enumerate(SH):
    d=nb*BEAT; f=f'{tmp}/c{i}.mp4'
    m.sh(f'ffmpeg -v error -y -ss {ss} -i {m.src(k)} -t {d+0.1:.3f} -vf "{m.broll_vf(d)}" -an -t {d:.3f} -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}'); parts.append(f)
body=sum(n for _,_,n in SH)*BEAT; total=COVER+body+END
# v3 (Nahuel 15-12): portada en DIAGONAL = 3/4 de frente desde abajo, rueda delantera entera (clip 04, cuadro mas nitido 2.35 s), titulo arriba sobre el cielo TY 420, sin sticker
CK=os.environ.get('CK','04'); CT=os.environ.get('CT','2.35')
m.sh(f'ffmpeg -v error -y -ss {CT} -i {m.src(CK)} -vf "scale=1080:1920:flags=lanczos" -frames:v 1 {tmp}/cover_raw.png')
_w=m.W; m.W='/home/user/ex/build/nost'; _c=m.cover_img(f'{tmp}/cover_raw.png',int(os.environ.get('TY','420')),'BENELLI','CRUISER 502'); m.W=_w; _c.save(f'{tmp}/cover.png')
m.sh(f'ffmpeg -v error -y -loop 1 -framerate 30 -t {COVER} -i {tmp}/cover.png -c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/cover.mp4')
m.endcard(f'{tmp}/end.mp4')
open(f'{tmp}/v.txt','w').write(''.join(f"file '{p}'\n" for p in [f'{tmp}/cover.mp4']+parts+[f'{tmp}/end.mp4']))
m.sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/v.txt -i {SONG} -t {total:.2f} -af "loudnorm=I=-14:TP=-1.5,afade=t=out:st={total-1.2:.2f}:d=1.2" -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -map 0:v -map 1:a -shortest -movflags +faststart {B}/out/show.mp4')
print('ok',total)
