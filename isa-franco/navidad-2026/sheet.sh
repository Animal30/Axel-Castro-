#!/bin/bash
# sheet.sh video out.jpg step
d=/tmp/claude-0/sh_$$; rm -rf $d; mkdir -p $d
ffmpeg -nostdin -v error -i "$1" -vf "fps=1/${3:-0.5},scale=150:267" $d/%03d.jpg
python3 - "$d" "$2" "${3:-0.5}" <<'PY'
import sys,glob
from PIL import Image, ImageDraw
d,out,st=sys.argv[1],sys.argv[2],float(sys.argv[3])
fs=sorted(glob.glob(d+'/*.jpg')); cols=14; rows=(len(fs)+cols-1)//cols
S=Image.new('RGB',(150*cols,281*rows)); dr=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    x=(i%cols)*150; y=(i//cols)*281; S.paste(Image.open(f),(x,y)); dr.text((x+3,y+268),f'{i*st:.1f}',fill='yellow')
S.save(out,quality=80); print(out,S.size)
PY
rm -rf $d
