import json, re, subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
def chunks(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=noise=-38dB:d=0.35', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', out)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    ev = re.findall(r'silence_(start|end): ([\d.]+)', out)
    segs, start = [], 0.0
    for kind, t in ev:
        t = float(t)
        if kind == 'start':
            if t - start > 0.25: segs.append([start, t])
        else:
            start = t
    if dur - start > 0.25 and (not ev or ev[-1][0] == 'end'): segs.append([start, dur])
    return [s for s in segs if s[1] - s[0] > 0.4], dur
files = sorted(f[:-4] for f in os.listdir('/home/claude/audio/raw') if f.endswith('.wav'))
with ThreadPoolExecutor(8) as ex:
    res = dict(zip(files, ex.map(lambda c: chunks(f'/home/claude/audio/raw/{c}.wav'), files)))
json.dump({c: {'segs': s, 'dur': d} for c, (s, d) in res.items()}, open('/home/claude/audio/chunks.json', 'w'))
import collections
cnt = collections.Counter((c.split('-')[-1], min(len(s), 4)) for c, (s, d) in res.items())
print(sorted(cnt.items()))
