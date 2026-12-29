#!/bin/bash
# vsheet.sh video.mp4 -> video_sheet.jpg (frame at 0 and then every 1.25 s)
f="$1"; ffmpeg -v error -y -i "$f" -vf "select='eq(n\,0)+not(mod(n\,38))',scale=216:384,tile=8x3:padding=4:color=white" -vsync vfr -frames:v 1 "${f%.mp4}_sheet.jpg"
