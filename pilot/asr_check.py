"""Speech-recognition check of recordings: prints the words heard in each file, with times.
Use before publishing: each clip's words must equal the words shown under it; a stop clip must end on her marked word.
It checks words only, not lengths, vibration or heaviness.

setup:  python3 -m venv fw && fw/bin/pip install faster-whisper   (Hugging Face downloads work in the cloud workspace)
usage:  fw/bin/python -I asr_check.py medium out.json clip1.mp3 clip2.wav ...
"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

model, out_path, files = sys.argv[1], sys.argv[2], sys.argv[3:]
m = WhisperModel(model, device='cpu', compute_type='int8')
out = {}
for f in files:
    pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(audio, language='ar', word_timestamps=True, beam_size=5)
    words = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in segs for w in s.words]
    name = f.rsplit('/', 1)[-1].rsplit('.', 1)[0]
    out[name] = words
    print(name, ' '.join(f'{w}[{a}-{b}]' for w, a, b in words), flush=True)
json.dump(out, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
