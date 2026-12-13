import sys,os,subprocess
sys.argv=[sys.argv[0]]
import importlib.util
sp=importlib.util.spec_from_file_location('ex8','/home/user/ex/build/ex8.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
import glob
m.SM={f'{i+1:02d}':f for i,f in enumerate(sorted(glob.glob('/home/user/cy/raw/*.mp4')))}
tmp='/home/user/ex/build/scy'; os.makedirs(tmp,exist_ok=True); m.tmp=tmp
B=0.48847; SONG='/mnt/project-files/uploads/hearth/ea66fe5b-dbfb-4626-b006-504a099de555'; DROP=21.126
SH=[('02',0.0,3),('10',0.5,2),('04',0.1,2),('05',0.5,3),('06',0.4,3),('07',0.5,2),('08',0.4,2),('09',0.4,2),('03',1.5,3)]
COVER=0.5; END=2.4
parts=[];o=COVER
m.tmp=tmp
for i,(k,ss,nb) in enumerate(SH):
    d=nb*B; f=f'{tmp}/c{i}.mp4'
    m.sh(f'ffmpeg -v error -y -ss {ss} -i {m.src(k)} -t {d+0.1:.3f} -vf "{m.broll_vf(d)}" -an -t {d:.3f} -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p {f}'); parts.append(f)
body=sum(n for _,_,n in SH)*B; total=COVER+body+END
m.sh(f'ffmpeg -v error -y -ss 2.267 -i {m.src("02")} -vf "scale=1080:1920:flags=lanczos" -frames:v 1 {tmp}/cover_raw.png')
_w=m.W; m.W='/home/user/ex/build/nost'; _c=m.cover_img(f'{tmp}/cover_raw.png',265,'KELLER','CYGNUS 150'); m.W=_w; _c.save(f'{tmp}/cover.png')
m.sh(f'ffmpeg -v error -y -loop 1 -framerate 30 -t {COVER} -i {tmp}/cover.png -c:v libx264 -crf 12 -pix_fmt yuv420p {tmp}/cover.mp4')
m.endcard(f'{tmp}/end.mp4')
open(f'{tmp}/v.txt','w').write(''.join(f"file '{p}'\n" for p in [f'{tmp}/cover.mp4']+parts+[f'{tmp}/end.mp4']))
s0=DROP-COVER
m.sh(f'ffmpeg -v error -y -f concat -safe 0 -i {tmp}/v.txt -ss {s0:.3f} -i {SONG} -t {total:.2f} -af "loudnorm=I=-14:TP=-1.5,afade=t=out:st={total-1.2:.2f}:d=1.2" -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -map 0:v -map 1:a -shortest -movflags +faststart /home/user/ex/out/cygnus-showcase.mp4')
print('ok',total)
