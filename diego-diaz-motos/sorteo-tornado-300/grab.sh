#!/bin/bash
# grab.sh clip step dur
n=$1; step=$2; dur=$3
for t in $(seq 0 $step $dur); do
  ffmpeg -v error -y -ss $t -i raw/c$n.mp4 -frames:v 1 -vf "scale=-2:360" -q:v 4 fr/c${n}_$(printf %04d $t).jpg
done
