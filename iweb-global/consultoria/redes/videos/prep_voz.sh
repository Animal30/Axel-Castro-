#!/bin/bash
# uso: prep_voz.sh carpeta url  -> descarga, recorta silencios largos (>1.2 s -> 0.5 s) y transcribe
set -e
D=$1; U=$2; mkdir -p $D/assets
cp v1-presentacion/assets/gsap.min.js v1-presentacion/assets/logo-white.png $D/assets/ 2>/dev/null || true
cp v1-presentacion/hyperframes.json v1-presentacion/package.json $D/ 2>/dev/null || true
curl -sS -o $D/assets/raw.wav "$U"
ffmpeg -v error -y -i $D/assets/raw.wav -af "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=1.2:stop_threshold=-45dB:stop_silence=0.5" -codec:a libmp3lame -q:a 2 $D/assets/voz.mp3
ffprobe -v error -show_entries format=duration -of csv=p=0 $D/assets/voz.mp3
(cd $D/assets && npx --yes hyperframes@0.9.70 transcribe voz.mp3 --language es 2>&1 | tail -1)
python3 -c "
import json;d=json.load(open('$D/assets/transcript.json'));print(' '.join('%s[%.1f]'%(w['text'],w['start']) for w in d))"
