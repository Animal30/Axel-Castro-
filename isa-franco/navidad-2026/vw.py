import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
# vw.py model video t0:t1 ...
m = WhisperModel(sys.argv[1], device='cpu', compute_type='int8', cpu_threads=4)
for r in sys.argv[3:]:
    a, b = map(float, r.split(':'))
    raw = subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',str(b-a),'-i',sys.argv[2],'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)/32768
    segs,_ = m.transcribe(x, language='es', word_timestamps=True, beam_size=5, vad_filter=False)
    print(r, ' '.join(f'{w.word.strip()}[{a+w.start:.2f}]' for s in segs for w in s.words), flush=True)
