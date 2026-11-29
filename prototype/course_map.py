"""Build the course map: chapters -> sections -> book table + rule text -> recordings per row.
Reads only: the book (docx), the approved list v3 (zip), the recordings index. Writes JSON for the page (not for git)."""
import csv, json, re, sys, unicodedata
import openpyxl, docx
from docx.table import Table
from docx.text.paragraph import Paragraph

book, v3, recs_csv, out = sys.argv[1:5]

def norm(s):
    s = unicodedata.normalize('NFD', s or '')
    s = re.sub(r'[ً-ٰٟۖ-ۭـ‌-‏⁦-⁩]', '', s)
    return s.replace('ٱ', 'ا').replace('آ', 'ا').replace('أ', 'ا').replace('إ', 'ا')

# book body in order: paragraphs and tables
d = docx.Document(book)
body = []
for el in d.element.body.iterchildren():
    tag = el.tag.split('}')[1]
    if tag == 'p':
        t = Paragraph(el, d).text.strip()
        if t:
            body.append(('p', t))
    elif tag == 'tbl':
        tb = Table(el, d)
        rows = []
        for r in tb.rows:
            cells, prev = [], None
            for c in r.cells:  # merged cells repeat; keep each once
                if c._tc is prev:
                    continue
                prev = c._tc
                cells.append(c.text.strip())
            rows.append(cells)
        body.append(('t', rows))
tables = [(i, b[1]) for i, b in enumerate(body) if b[0] == 't']

# approved list v3: code -> lesson, section
wb = openpyxl.load_workbook(v3, read_only=True, data_only=True)
lst = [r for r in list(wb['القائمة'].iter_rows(values_only=True))[1:] if r[0]]
recs = {r['code']: r for r in csv.DictReader(open(recs_csv, encoding='utf-8'))}

CH_ORDER = ['L2', 'L3S', 'TR', 'L3D', 'L4', 'L5', 'MD', 'WS', 'L6']
def chapter_of(prefix):
    g, s = prefix.split('-')
    if g == 'L3':
        return 'L3S' if s[0] in 'AB' else 'L3D'
    return g

sections = {}
for r in lst:
    code, lesson, sec = r[0], r[1], r[2]
    prefix = '-'.join(code.split('-')[:2])
    s = sections.setdefault(prefix, {'id': prefix, 'chapter': chapter_of(prefix), 'lesson': lesson, 'title': sec, 'codes': []})
    s['codes'].append(code)

def target_words(code):
    r = recs.get(code, {})
    w = r.get('segment') or ''
    m = re.search(r'(?:الكلمة|قف على|صِل|ابدأ ب)[^:]*:\s*(.+?)(?:\s*\||$)', r.get('note') or '')
    if m:
        w = w or m.group(1)
    return [norm(x) for x in w.split() if len(norm(x)) > 1]

# match each section to the book table that holds most of its target words
used = {}
for sid, s in sections.items():
    words = [w for c in s['codes'] for w in target_words(c)]
    best, score = None, 0
    for bi, rows in tables:
        cell_text = norm(' '.join(' '.join(r) for r in rows))
        sc = sum(1 for w in words if w in cell_text)
        if sc > score:
            best, score = bi, sc
    s['table_body_index'] = best
    s['match'] = f'{score}/{len(words)}'
    used.setdefault(best, []).append(sid)

T = {n + 1: bi for n, (bi, _) in enumerate(tables)}  # book table number -> body index
OVR_TABLES = {'TR-H': [11, 12], 'TR-I': [13, 14], 'TR-J': [15, 16]}
OVR_PROSE = {  # sections the book teaches in prose: (start text, end text)
    'WS-A': ('الوقف: هو إحدى حالات التلاوة الثلاث', 'ب - السّكت'),
    'L6-A': ('حرفٍ متحركٍ بـحركة إعرابية(فتحة أو ضمة أو كسرة):', 'بحرف فوقه سكون:'),
    'L6-B': ('بحرف فوقه سكون:', 'بحرفٍ مشدّدٍ:'),
    'L6-E': ('في الأسماء السبعة', 'في الأفعال الأربعة'),
    'L6-I': ('والحرف الساكن الذي يليها هو حرف الهمزة', 'تمّ بحمد الله'),
    'MD-H': ('إشارة (ا۬)', 'إشارة المدّ'),
}
def prose(start, end):
    i = next(k for k, b in enumerate(body) if b[0] == 'p' and start in b[1])
    out = []
    for b in body[i:]:
        if b[0] == 'p' and out and end in b[1]:
            break
        if b[0] == 'p':
            out.append(b[1])
    return out[:14]
def rule_above(bi):
    k = bi - 1; paras = []
    while k >= 0 and body[k][0] == 'p':
        paras.append(body[k][1]); k -= 1
    return list(reversed(paras))[-8:]

for sid, s in sections.items():
    if sid in OVR_PROSE:
        s['rule'] = prose(*OVR_PROSE[sid]); s['tables'] = []
    else:
        nums = OVR_TABLES.get(sid)
        bis = [T[n] for n in nums] if nums else [s['table_body_index']]
        s['rule'] = rule_above(bis[0])
        if sid == 'L2-A':  # drop the key-terms list that ends just above this chapter
            k = max(i for i, t in enumerate(s['rule']) if t == 'الحروف المتحركة بحركة إعرابية')
            s['rule'] = s['rule'][k:]
        s['tables'] = [body[b][1] for b in bis]
    # attach each recording to the table row holding its word
    s['recs'] = []
    for c in s['codes']:
        r = recs[c]; ws = target_words(c); row = None
        for ti, tb in enumerate(s['tables']):
            for ri, cells in enumerate(tb[1:], start=1):
                txt = norm(' '.join(cells))
                if ws and all(w in txt for w in ws[:2]):
                    row = [ti, ri]; break
            if row: break
        s['recs'].append({'code': c, 'mode': r['mode'], 'reader': r['reader'], 'segment': r['segment'],
                          'context': r['context'], 'note': r['note'], 'row': row})
    s.pop('table_body_index', None)

intro = prose('كلمات مفتاح', '- الحروف المتحركة بحركة إعرابية')

chapters = []
for ch in CH_ORDER:
    secs = [s for s in sections.values() if s['chapter'] == ch]
    chapters.append({'id': ch, 'title': secs[0]['lesson'], 'sections': secs})
json.dump({'intro': intro, 'chapters': chapters}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
tot = att = 0
for ch in chapters:
    for s in ch['sections']:
        a = sum(1 for r in s['recs'] if r['row']); tot += len(s['recs']); att += a
        print(s['id'], 'tables', len(s['tables']), 'rule paras', len(s['rule']), 'recs on rows', f"{a}/{len(s['recs'])}")
print('intro paras', len(intro), '| recordings placed on a table row:', att, 'of', tot)
