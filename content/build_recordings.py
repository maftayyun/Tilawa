import csv, json, re, sys
src, rec_json, out = sys.argv[1], sys.argv[2], sys.argv[3]
files = {f['title'][:-4] for f in json.load(open(rec_json)) if f['title'].endswith('.wav')}
MODE = {'W': 'wasl', 'Q': 'waqf', 'B': 'ibtida'}
def parts(code):
    m = re.match(r'^([A-Z]+\d?)-([A-Z]\d?[a-z]?)-(\d+[a-z]?)-([A-Z]\d?)$', code)
    return m.groups() if m else (code, '', '', '')
rows = []
for r in csv.DictReader(open(f'{src}/sunniya_reader_list.csv', encoding='utf-8-sig')):
    g, s, n, m = parts(r['code'])
    rows.append({'code': r['code'], 'group': g, 'section': s, 'row': n, 'mode': MODE.get(m[0], m), 'reader': 'author',
                 'segment': ' '.join(re.findall(r'⟦(.*?)⟧', r['text'])), 'context': r['text'].replace('⟦', '').replace('⟧', ''),
                 'note': r['note'], 'sura': '', 'ayah': '', 'source': (r['code'] + '.wav') if r['code'] in files else '',
                 'status': 'recorded' if r['code'] in files else 'missing file'})
for r in csv.DictReader(open(f'{src}/menshawi_cuts.csv', encoding='utf-8-sig')):
    g, s, n, m = parts(r['code'])
    rows.append({'code': r['code'], 'group': g, 'section': s, 'row': n, 'mode': MODE.get(m[0], m), 'reader': 'minshawi',
                 'segment': '', 'context': r['segment'], 'note': r['note'], 'sura': r['sura'], 'ayah': r['ayah'],
                 'source': r['everyayah'], 'status': 'needs cut'})
rows.sort(key=lambda x: x['code'])
with open(out, 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter((r['reader'], r['status']) for r in rows))
print([r['code'] for r in rows if r['status'] == 'missing file'])
