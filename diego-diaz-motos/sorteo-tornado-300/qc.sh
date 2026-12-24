#!/bin/bash
# qc.sh file tag times...
f=$1; tag=$2; shift 2
rm -f qc/${tag}_*.jpg
for t in "$@"; do ffmpeg -v error -y -ss $t -i $f -frames:v 1 -vf scale=-2:480 qc/${tag}_$t.jpg; done
python3 -I - "$tag" <<'PY'
import sys,glob,os
from PIL import Image, ImageDraw
tag=sys.argv[1]
fs=sorted(glob.glob(f'/root/ddm/qc/{tag}_*.jpg'),key=lambda f:float(os.path.basename(f)[len(tag)+1:-4]))
ims=[Image.open(f) for f in fs]; w,h=ims[0].size; cols=8
s=Image.new('RGB',(cols*w,((len(ims)+cols-1)//cols)*h)); d=ImageDraw.Draw(s)
for i,(f,im) in enumerate(zip(fs,ims)):
    x,y=(i%cols)*w,(i//cols)*h; s.paste(im,(x,y)); d.text((x+4,y+4),os.path.basename(f)[len(tag)+1:-4],fill='yellow')
s.save(f'/root/ddm/qc/{tag}_sheet.jpg',quality=85)
PY
