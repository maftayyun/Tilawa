"""Al-Minshawi's clips, played straight from EveryAyah in the learner's browser: for each approved code, the ayah file
and the start and end of the phrase that holds the target words, from quran-align's word timings (CC BY 4.0)."""
import csv, json, re, sys
sys.argv = ['x', '/home/claude/pilot/data.json', '/home/claude/allaudio', '/tmp/x.json']
ns = {}
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('/home/claude/scripts/chapters_build.py', encoding='utf-8').read(), 'cb', 'exec'), ns)
norm, word_match = ns['norm'], ns['word_match']
rows = list(csv.DictReader(open('/home/claude/drive/zip1/x/approved-2026-11-20/menshawi_cuts.csv', encoding='utf-8-sig')))
segs = json.load(open('/home/claude/qalign/minsh_segments.json'))
corpus = json.load(open('/home/claude/qsrc/pkg/package/dist/quran.json', encoding='utf-8'))
V = {(c['id'], v['id']): v['text'] for c in corpus for v in c['verses']}
PM = re.compile(r'[ۖ-ۛ]$')
plan, issues = {}, []
for r in rows:
    code = r['code']
    m = re.search(r'/(\d{3})(\d{3})\.mp3', r['everyayah'])
    su, ay = int(m.group(1)), int(m.group(2))
    words = V[(su, ay)].split()
    sg = segs.get(f'{su}:{ay}') or []
    if not sg or max(s[1] for s in sg) != len(words):
        issues.append((code, 'word timings do not fit this ayah')); continue
    tm = re.search(r':\s*([^|]+)', r['note'])
    tg = tm.group(1).strip() if tm else ''
    T = norm(tg).split()
    hit = None
    for i in range(len(words)):
        for j in range(i + 1, min(len(words), i + len(T) + 2) + 1):
            if word_match(tg, ' '.join(words[i:j])) == 2:
                hit = (i, j); break
        if hit: break
    if not hit:
        issues.append((code, f'target not found: {tg}')); continue
    i, j = hit
    mode = code.split('-')[-1]
    a = i
    if mode != 'B':
        while a > 0 and not PM.search(words[a - 1]) and i - a < 4:
            a -= 1
    b = j
    while b < len(words) and not PM.search(words[b - 1]) and b - j < 4:
        b += 1
    if mode == 'W' and b == j and j < len(words):
        b = j + 1  # a joined reading needs the word after
    def at(w, k):
        for s in sg:
            if s[0] <= w < s[1]:
                return s[k]
        return None
    st = at(a, 2); en = at(b - 1, 3)
    if st is None or en is None:
        issues.append((code, 'no timing for an edge word')); continue
    marked = ' '.join(words[a:i] + ['⟦' + ' '.join(words[i:j]) + '⟧'] + words[j:b])
    plan[code] = {'src': f'https://everyayah.com/data/Minshawy_Murattal_128kbps/{su:03d}{ay:03d}.mp3',
                  'start': round(max(0, st - 120) / 1000, 2), 'end': round((en + 150) / 1000, 2), 'marked': marked}
json.dump(plan, open('/home/claude/audio/minsh_plan.json', 'w'), ensure_ascii=False, indent=1)
print(len(plan), 'clips;', len(issues), 'issues'); [print('  ', x) for x in issues]
print(json.dumps(plan.get('L4-A-01-W'), ensure_ascii=False))
