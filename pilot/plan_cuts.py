import csv, json, re, subprocess, sys
recs = {r['code']: r for r in csv.DictReader(open('/home/claude/tilawa/content/recordings.csv', encoding='utf-8'))}
codes = json.load(open('/home/claude/pilot_ids.json')).keys()
PAUSE = re.compile(r'[ۖ-ۛ]')
def chunks(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=noise=-38dB:d=0.35', '-f', 'null', '-'], capture_output=True, text=True).stderr
    dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', out).group(3)) + 60 * int(re.search(r'Duration: (\d+):(\d+)', out).group(2))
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
plan = {}
for c in codes:
    r = recs[c]; segs, dur = chunks(f'raw/{c}.wav')
    ctx = re.sub(r'\s*[٠-٩]+\s*', ' ', r['context']).strip()
    mode = c.split('-')[-1]
    a, b = segs[0][0], segs[-1][1]; how = 'whole'
    seg = r['segment']
    words = ctx.split()
    def idx(w):
        base = lambda x: re.sub(r'[\u06D6-\u06DC]', '', x)
        first = base(w.split()[0]) if w else ''
        return next((i for i, x in enumerate(words) if base(x) == first), None)
    if mode == 'Q' and seg and len(segs) == 1 and idx(seg) is not None:
        ctx = ' '.join(words[:idx(seg) + len(seg.split())]); how = 'whole, up to the word'
    elif mode == 'B' and seg and idx(seg) is not None:
        ctx = ' '.join(words[idx(seg):]); how = 'whole, from the word'
    if mode == 'W' and seg and len(segs) > 1 and not PAUSE.search(seg.strip()[:-1] if seg else ''):
        phrases = [p for p in re.split(r'(?<=[ۖ-ۛ])\s+', ctx) if p.strip()]
        if len(phrases) == len(segs):
            k = next((i for i, p in enumerate(phrases) if r['segment'].split()[0] in p), None)
            if k is not None:
                a, b = segs[k]; how = f'phrase {k + 1}/{len(phrases)}'
                ctx = phrases[k]
    plan[c] = {'start': max(0, a - 0.15), 'end': min(dur, b + 0.15), 'how': how, 'text': ctx, 'chunks': len(segs), 'dur': round(dur, 1)}
json.dump(plan, open('/home/claude/audio/pilot_plan.json', 'w'), ensure_ascii=False, indent=1)
for c, p in plan.items():
    print(c, p['dur'], 'chunks', p['chunks'], '->', p['how'], f"{p['start']:.2f}-{p['end']:.2f}", '|', p['text'][:70])
