"""Content check, to run before every publish (walk.py checks the flow, not the content):
every recording's words must sit, as whole words, in its own example row and in the ayah text shown under it.
Usage: python3 audit.py <pilot data.json> <audio dir> <data_all.json>"""
import contextlib, io, json, re, sys
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(__file__.replace('audit.py', 'chapters_build.py'), encoding='utf-8').read(), 'cb', 'exec'), ns)
data = json.load(open(sys.argv[3], encoding='utf-8'))
recs = {r['code']: r for ch in ns['course']['chapters'] for s in ch['sections'] for r in s['recs']}
strip = lambda x: re.sub(r'<[^>]+>', ' ', x)
bad = 0
for u in data['units']:
    if u['chapter'] in ('sakin', 'waqf'):
        continue
    for i, e in enumerate(u['examples']):
        forms = [p for x in [e['word']] + [c['html'] for c in e['cells']] for p in re.split(r'<br>|←', x)]
        for a in e['audio']:
            tg = ns['target'](recs[a['code']])
            in_row = e['label'] == 'مثال أضافته المؤلّفة' or any(ns['word_match'](tg, strip(f)) for f in forms)
            in_said = not a['said'] or ns['word_match'](tg, strip(a['said']))
            if not (in_row and in_said):
                bad += 1
                print(u['id'], i + 1, a['code'], '| target:', tg, '| in row:', in_row, '| in ayah text:', in_said)
print('problems:', bad)
