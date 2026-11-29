"""Plan a cut for every author recording. The clip always keeps the target words:
W  -> the phrase chunk when her pauses match the pause marks, else the whole take;
Q  -> the take up to the end of the target (cut at a pause after it if she read on), text up to the target;
B  -> the whole take, text from the target.
Speech rate is learned from single-chunk W takes, to tell whether a Q take went on past the target."""
import csv, json, re, statistics
rl = {r['code']: r for r in csv.DictReader(open('/home/claude/drive/zip1/x/approved-2026-11-20/sunniya_reader_list.csv', encoding='utf-8-sig'))}
ch = json.load(open('/home/claude/audio/chunks.json'))
PAUSE = re.compile(r'[ۖ-ۛ]')
LET = re.compile(r'[ء-يٱ]')
def nlet(s): return len(LET.findall(s))
def clean(t): return re.sub(r'\s*[٠-٩]+\s*$', '', re.sub(r'\s+[٠-٩]+(?=\s)', '', t)).strip()
rates = []
for c, v in ch.items():
    if c.endswith('-W') and len(v['segs']) == 1:
        rates.append(nlet(rl[c]['text']) / (v['segs'][0][1] - v['segs'][0][0]))
RATE = statistics.median(rates)
plan, doubt = {}, []
for c, v in ch.items():
    t = clean(rl[c]['text']); segs, dur = v['segs'], v['dur']
    mode = c.split('-')[-1]
    plain = t.replace('⟦', '').replace('⟧', '')
    i, j = t.find('⟦'), t.rfind('⟧')
    pre = t[:j].replace('⟦', '').replace('⟧', '')          # text up to the end of the last target
    # keep a pause mark glued to the target word
    after = t[j + 1:]
    m = re.match(r'^[ۖ-ۜ]+', after)
    if m: pre += m.group(0)
    if not segs:
        a, b = 0.0, dur; how = 'whole (no speech detected)'; doubt.append(c)
    else:
        a, b = segs[0][0], segs[-1][1]
    text, how = plain, 'whole'
    marked = t
    if segs and mode == 'Q':
        speech = sum(y - x for x, y in segs)
        full_t, pre_t = nlet(plain) / RATE, nlet(pre) / RATE
        if abs(speech - pre_t) <= abs(speech - full_t) or len(segs) == 1:
            how = 'whole, read up to the target'
        else:
            # she read on: find the first pause after the estimated end of the target
            est, acc, cut = pre_t * (speech / full_t), 0.0, None
            for k, (x, y) in enumerate(segs):
                acc += y - x
                if acc >= est * 0.9:
                    cut = k; break
            if cut is not None and cut < len(segs) - 1:
                b = segs[cut][1]; how = f'up to pause {cut + 1}/{len(segs)}'
            else:
                how = 'whole, read on (no pause after target)'; doubt.append(c)
        text = pre
        marked = t[:j + 1] + (m.group(0) if m else '')
    elif segs and mode == 'B':
        text = t[i:].replace('⟦', '').replace('⟧', ''); how = 'whole, from the target'
        marked = t[i:]
    elif segs and mode == 'W':
        tgt = t[i + 1:j]
        phrases = [p for p in re.split(r'(?<=[ۖ-ۛ])\s+', plain) if p.strip()]
        if len(segs) > 1 and len(phrases) == len(segs) and not PAUSE.search(tgt[:-1]):
            k = next((n for n, p in enumerate(phrases) if tgt.split()[0] in p), None)
            if k is not None:
                a, b = segs[k]; how = f'phrase {k + 1}/{len(phrases)}'; text = phrases[k]
                mph = [p for p in re.split(r'(?<=[ۖ-ۛ])\s+', t) if p.strip()]
                marked = mph[k] if len(mph) == len(phrases) else text
    # target marked inside the text she reads
    targets = re.findall(r'⟦([^⟧]+)⟧', t)
    if marked.count('⟦') != marked.count('⟧'):
        marked = marked + '⟧' if marked.count('⟦') > marked.count('⟧') else '⟦' + marked
    plan[c] = {'marked': marked, 'start': round(max(0, a - 0.15), 3), 'end': round(min(dur, b + 0.15), 3), 'how': how, 'text': text,
               'targets': targets, 'chunks': len(segs), 'dur': round(dur, 1)}
json.dump(plan, open('/home/claude/audio/plan_all.json', 'w'), ensure_ascii=False, indent=1)
import collections
print('rate letters/s', round(RATE, 1))
print(collections.Counter(re.sub(r'\d+/\d+', 'n', p['how']) for p in plan.values()))
print('doubtful', doubt)
