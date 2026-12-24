#!/bin/bash
n=$1; rot=$2
VF="scale=1080:1920:flags=lanczos,hqdn3d=1.5:1.5:3:3,unsharp=7:7:0.9:5:5:0,eq=contrast=1.04:saturation=1.06,format=yuv420p"
if [ "$rot" = "1" ]; then VF="transpose=2,$VF"; fi
ffmpeg -v error -y -i raw/c$n.mp4 -map 0:v:0 -vf "$VF" -c:v libx264 -preset veryfast -crf 13 -g 1 -bf 0 -an mz/c$n.mp4
ffmpeg -v error -y -i raw/c$n.mp4 -map 0:a:0 -ac 2 -ar 48000 -c:a pcm_s16le mz/c$n.wav
echo done $n
