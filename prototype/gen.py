import json, re, sys, unicodedata

src, tpl_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
data = json.load(open(src, encoding='utf-8'))
words = {}
for c in data:
    for v in c['verses']:
        for w in v['text'].split():
            words.setdefault(re.sub(r'[ۖ-ۜ]', '', w), 1)

CL = re.compile(r'([ء-يٱ])([ً-ٰٟۖ-ۭـ]*)')
SH = 'ّ'


def corpus(word_base):
    """Return the corpus spelling whose letters and marks match, ignoring mark order."""
    key = lambda s: [(m.group(1), ''.join(sorted(m.group(2)))) for m in CL.finditer(unicodedata.normalize('NFD', s))]
    hits = [w for w in words if key(w) == key(word_base)]
    if not hits:
        raise SystemExit('not in corpus: ' + word_base)
    return hits[0]


def mark(word, cls='r', style=None, only=None):
    """Wrap the first shadda cluster (or a chosen letter's) in a span."""
    for m in CL.finditer(word):
        if SH in m.group(2) and (only is None or m.group(1) == only):
            attr = f' style="{style}"' if style else f' class="{cls}"'
            return word[:m.start()] + f'<span{attr}>' + m.group(0) + '</span>' + word[m.end():], m.group(0)
    raise SystemExit('no shadda in ' + word)


# her table, lesson 3 slide: word, wasl split (first, second), waqf
table = [  # the book's table of doubled letters; stop forms as the book writes them
    ('ٱلۡحَقُّ', 'ـقۡـ', 'ـقُ', 'ٱلۡحَقۡقۡ', 'اهتزاز', {'wasl': 'L3-C-01-W', 'waqf': 'L3-C-01-Q'}),
    ('رَبِّهِمۡ', 'بۡـ', 'بِـ', None, None, {}),
    ('ٱلطُّورَ', 'ـطۡـ', 'ـطُـ', None, None, {'wasl': 'L3-C-03-W'}),
    ('مُصَدِّقٗا', 'ـدۡ', 'ـدِ', None, None, {}),
    ('بِضَآرِّينَ', 'رۡ', 'رِ', None, None, {'wasl': 'L3-C-05-W'}),
    ('حَجَّ', 'ـجۡـ', 'ـجَ', 'حَجۡجۡ', 'اهتزاز', {'waqf': 'L3-C-06-Q'}),
]
# phrase each recording was cut to (at her pauses): 'to_mark' = up to the first pause mark after the word,
# 'word' = up to the word (she stops on it), 'all' = the whole snippet
CUTS = {'L3-C-01-W': 'to_mark', 'L3-C-01-Q': 'word', 'L3-C-03-W': 'all', 'L3-C-05-W': 'to_mark', 'L3-C-06-Q': 'word'}
import csv as _csv
_ctx = {r['code']: r for r in _csv.DictReader(open(sys.argv[4], encoding='utf-8'))}
def phrase(code, word):
    ctx = re.sub(r'\s*[\u0660-\u0669]+\s*$', '', _ctx[code]['context']).split()
    i = next(k for k, w in enumerate(ctx) if re.sub(r'[\u06D6-\u06DC]', '', w) == re.sub(r'[\u06D6-\u06DC]', '', word))
    how = CUTS[code]
    if how == 'word':
        return ctx[:i + 1], i
    if how == 'to_mark':
        for k in range(i, len(ctx)):
            if re.search(r'[\u06D6-\u06DC]', ctx[k]):
                return ctx[:k + 1], i
    return ctx, i
REC = {}
ex_html = []
for w, a, b, wq, note, recs in table:
    cw = corpus(w)
    marked, cluster = mark(cw)
    btns = []
    for mode, code in recs.items():
        ph, i = phrase(code, cw)
        ph = list(ph); ph[i] = mark(ph[i])[0] if SH in ph[i] else ph[i]
        REC[code] = {'src': f'audio/{code}.mp3', 'html': ' '.join(ph)}
        label = 'استمع وصلًا' if mode == 'wasl' else 'استمع وقفًا'
        btns.append(f'<button type="button" class="btn out sm" data-play="{code}">{label}</button>')
    audio = ('<div class="row">' + ''.join(btns) + '</div><p class="said q" hidden></p>') if btns else '<p class="note">تسجيل هذا المثال يُضاف لاحقًا من قراءة المنشاوي</p>'
    waqf = (f'<dd class="q">{wq}</dd><dd class="t">{note}</dd>' if wq
            else '<dd class="t">لا وقف وسط الكلمة</dd>')
    ex_html.append(
        '  <div class="card ex">'
        f'<p class="w q">{marked}</p>'
        '<dl>'
        f'<div><dt>الحرف المشدّد</dt><dd class="q r">{cluster}</dd></div>'
        f'<div><dt>وصلًا</dt><dd class="q r">{a} {b}</dd></div>'
        f'<div><dt>وقفًا</dt>{waqf}</div>'
        f'</dl>{audio}</div>')

try_word = corpus('ٱلۡحَقُّ')
try_marked, try_cluster = mark(try_word)
try_dark, _ = mark(try_word, style='color:#FF8C86')

# Al-Muzzammil 1-4 from the corpus
muz = [c for c in data if c['id'] == 73][0]['verses'][:4]
splits = {  # in reading order: first part, second part
    0: ('يۡـ', 'ـيُـ'), 1: ('ـزۡ', 'زَ'), 2: ('ـلۡـ', 'ـلَـ'), 3: ('لۡـ', 'ـلَـ'), 4: ('تۡـ', 'ـتِـ'),
}
apply, ayat_html, plain_html, k = [], [], [], 0
digits = '٠١٢٣٤٥٦٧٨٩'
for v in muz:
    out = []
    for w in v['text'].split():
        found, nm = None, False
        for m in CL.finditer(w):
            if SH in m.group(2):
                if m.group(1) in 'نم':
                    nm = True
                elif found is None:
                    found = m
        nm_attr = ' data-nm="1"' if nm else ''
        if found:
            if k not in splits:
                raise SystemExit('unexpected extra shadda in ' + w)
            a, b = splits[k]
            if a.strip('ـ')[0] != found.group(1):
                raise SystemExit(f'split mismatch {a} vs {found.group(1)}')
            inner = w[:found.start()] + '<span class="hl">' + found.group(0) + '</span>' + w[found.end():]
            out.append(f'<button type="button" class="aw" data-t="{k}"{nm_attr} aria-pressed="false">{inner}</button>')
            apply.append({'word': w, 'c': found.group(0), 'a': a, 'b': b})
            k += 1
        else:
            out.append(f'<button type="button" class="aw" data-t=""{nm_attr} aria-pressed="false">{w}</button>')
    num = ''.join(digits[int(ch)] for ch in str(v['id']))
    ayat_html.append(' '.join(out) + f' <span class="an">{num}</span>')
    plain_html.append(v['text'] + f' <span class="an">{num}</span>')
assert k == len(splits), k

fix_word = apply[4]['word']
html = open(tpl_path, encoding='utf-8').read()
rep = {
    '__EXAMPLES__': '\n'.join(ex_html),
    '__TRY_WORD_DARK__': try_dark,
    '__TRY_WORD__': try_marked,
    '__Q_SHADDA__': try_cluster,
    '__Q_B_WAQF__': 'ـقۡ',
    '__Q_A__': 'ـقۡـ',
    '__Q_B__': 'ـقُ',
    '__AYAT_PLAIN__': ' '.join(plain_html),
    '__AYAT__': ' '.join(ayat_html),
    '__COUNT__': 'خمسة حروف مشدّدة ملوّنة',
    '__APPLY_JSON__': json.dumps(apply, ensure_ascii=False),
    '__REC_JSON__': json.dumps(REC, ensure_ascii=False),
    '__FIX_TITLE__': f'التاء المشدّدة في «<span class="q" style="font-size:22px">{fix_word}</span>»: السّاكن الأول أقصر من زمنه',
}
for a, b in rep.items():
    html = html.replace(a, b)
if len(sys.argv) > 5 and '__COURSE_JSON__' in html:
    import os
    course = json.load(open(sys.argv[5], encoding='utf-8'))
    TITLES = {'L2': 'الحروف المتحركة بحركة إعرابية', 'L3S': 'الحروف السّاكنة', 'TR': 'التفخيم والترقيق',
              'L3D': 'الحروف المشدّدة', 'L4': 'الحروف المعرّاة', 'L5': 'الحروف المنوّنة',
              'MD': 'الأصوات المدّيّة', 'WS': 'الوقف والسّكت', 'L6': 'الابتداء'}
    def split_ctx(r):
        ctx = r['context']
        cands = [r['segment']] if r['segment'] else []
        m = re.search(r'(?:الكلمة|قف على|صِل|ابدأ ب[^:]*)\s*:\s*([^|]+)', r['note'] or '')
        if m:
            cands.append(m.group(1).strip())
        for c in cands:
            if c and c in ctx:
                i = ctx.index(c)
                return ctx[:i], c, ctx[i + len(c):]
        return ctx, '', ''
    out = {'intro': course['intro'], 'chapters': []}
    for ch in course['chapters']:
        secs = []
        for s in ch['sections']:
            recs = []
            for r in s['recs']:
                pre, hit, post = split_ctx(r)
                recs.append({'code': r['code'], 'mode': r['mode'], 'reader': r['reader'], 'row': r['row'],
                             'pre': pre, 'hit': hit, 'post': post})
            secs.append({'id': s['id'], 'title': s['title'], 'rule': s['rule'], 'tables': s['tables'], 'recs': recs})
        out['chapters'].append({'id': ch['id'], 'title': TITLES[ch['id']], 'sections': secs})
    audio_dir = os.path.join(os.path.dirname(out_path), 'audio')
    have = sorted(f[:-4] for f in os.listdir(audio_dir) if f.endswith('.mp3')) if os.path.isdir(audio_dir) else []
    l3c = next(s for ch in course['chapters'] for s in ch['sections'] if s['id'] == 'L3-C')
    html = html.replace('__COURSE_JSON__', json.dumps(out, ensure_ascii=False).replace('</', '<\\/'))
    html = html.replace('__AUDIO_JSON__', json.dumps(have))
    html = html.replace('__L3C_DEF__', ''.join(f'<p>{p}</p>' for p in l3c['rule'][1:3]))
    hits = sum(1 for ch in out['chapters'] for s in ch['sections'] for r in s['recs'] if r['hit'])
    print('course: sections', sum(len(c['sections']) for c in out['chapters']), 'word found in its ayah', hits, '| audio', len(have))
left = re.findall(r'__[A-Z_0-9]+__', html)
if left:
    raise SystemExit('unreplaced: ' + ', '.join(left))
open(out_path, 'w', encoding='utf-8').write(html)
print('ok', len(apply), [d['word'] for d in apply])
