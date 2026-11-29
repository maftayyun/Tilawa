"""Build the pilot's lesson data for two chapters (الحروف الساكنة, الوقف والسكت).
Every rule is quoted from the book; every Quranic word comes from the approved recording list
(Uthmani) or, for stop forms, from the book's own tables; checkpoint ayat from the Uthmani corpus."""
import csv, json, re, sys, unicodedata

recs_csv, course_json, plan_json, corpus_json, audio_dir, out = sys.argv[1:7]
import os
recs = {r['code']: r for r in csv.DictReader(open(recs_csv, encoding='utf-8'))}
course = json.load(open(course_json, encoding='utf-8'))
SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}
plan = json.load(open(plan_json, encoding='utf-8'))
corpus = json.load(open(corpus_json, encoding='utf-8'))
have = {f[:-4] for f in os.listdir(audio_dir) if f.endswith('.mp3')}

CL = re.compile(r'([ء-يٱ])([ً-ٰٟۖ-ۭـ]*)')
SUKUN = 'ۡ'

def mark(word, which):
    """Wrap one letter cluster in <span class="r">: 'sukun' = first letter carrying a sukun, 'last' = the stop letter."""
    ms = list(CL.finditer(word))
    if which == 'sukun':
        m = next(m for m in ms if SUKUN in m.group(2))
    else:  # last pronounced letter: skip a silent alef (small high rounded zero) and a bare final alef after waw
        cand = [m for m in ms if '۟' not in m.group(2)]
        m = cand[-1]
        if m.group(1) == 'ا' and not m.group(2) and len(cand) > 1:
            m = cand[-2]
    return word[:m.start()] + '<span class="r">' + m.group(0) + '</span>' + word[m.end():]

def book_quote(sid, starts):
    """Paragraphs of a section's rule text that start with any of the given words, verbatim."""
    out = []
    for p in SEC[sid]['rule']:
        if any(p.startswith(s) for s in starts):
            out.append(p)
    if len(out) != len(starts):
        raise SystemExit(f'quote not found in {sid}: {starts}')
    return out

def target(code):
    r = recs[code]
    if r['segment']:
        return r['segment']
    m = re.search(r'الكلمة\s*:\s*([^|]+)', r['note'])
    return m.group(1).strip()

def said(code):
    """What she reads on the clip, with the target word marked."""
    if code not in plan:
        return ''
    text = plan[code]['text']
    t = target(code)
    i = text.find(t)
    return text if i < 0 else text[:i] + '<span class="hit">' + t + '</span>' + text[i + len(t):]

def audio(code, label):
    return {'code': code, 'label': label, 'ok': code in have, 'reader': recs[code]['reader'], 'said': said(code)}

def stop_cells(table, row):
    cell = table[row][1]
    parts = [p.strip().replace('ٱ ', 'ٱ') for p in re.split(r'\s{2,}', cell) if p.strip()]
    return parts  # [written, stop form, quality]

# ---------- chapter 1: الحروف الساكنة ----------
T2 = SEC['L3-A1']['tables'][0]
T3 = SEC['L3-B1']['tables'][0]

def sakin_examples(prefix_r, prefix_l, table, n_rows, quality):
    ex = []
    for i in range(1, n_rows + 1):
        code = f'{prefix_r}-{i:02d}-W'
        w = target(code)
        ex.append({'kind': 'right', 'label': 'فوقها سكون · وصلًا', 'word': mark(w, 'sukun'),
                   'form': '', 'quality': quality, 'tag': '+1',
                   'audio': [audio(code, 'استمع وصلًا')]})
    for i in range(1, n_rows + 1):
        code = f'{prefix_l}-{i:02d}-Q'
        w = target(code)
        written, form, q = stop_cells(table, i)
        ex.append({'kind': 'left', 'label': 'سُكّنت بالوقف عليها', 'word': mark(w, 'last'),
                   'form': form, 'quality': q, 'tag': '+1',
                   'audio': [audio(code, 'استمع وقفًا')]})
    return ex

Q_RIGHT = 'كيف يُلفظ الحرف الأحمر؟'
Q_LEFT = 'إذا وقفت على هذه الكلمة، كيف يُلفظ آخرها؟'
OPT_RIGHT = ['يهتزّ في مخرجه، بزمن +1', 'يثبت في مخرجه، بزمن +1', 'بحركة واحدة، بزمن 1']
OPT_LEFT = ['ساكنًا يهتزّ، بزمن +1', 'ساكنًا ثابتًا، بزمن +1', 'بحركته كما رُسمت، بزمن 1']

def sakin_quiz(examples, correct, explain):
    items = []
    for e in examples:
        a = e['audio'][0]
        if not a['ok']:
            continue
        right = e['kind'] == 'right'
        items.append({'word': e['word'], 'q': Q_RIGHT if right else Q_LEFT, 'options': OPT_RIGHT if right else OPT_LEFT,
                      'correct': correct, 'explain': explain, 'audio': a})
    return items

m_quote = book_quote('L3-A1', ['رسمًا: الحروف التي فوقها سكون', 'الحروف السّاكنة المهتزّة'])
t_quote = book_quote('L3-B1', ['الحروف السّاكنة الثابتة'])
m_ex = sakin_examples('L3-A1', 'L3-A2', T2, 5, 'اهتزاز')
t_ex = sakin_examples('L3-B1', 'L3-B2', T3, 12, 'ثبات')

units = [
    {'id': 'sak-m', 'chapter': 'sakin', 'title': 'الحروف السّاكنة المهتزّة',
     'learn': {'quote': m_quote,
               'key': {'glyphs': 'ق ط ب ج د', 'say': 'تهتزّ في مخرجها', 'tag': '+1',
                       'cases': [{'label': 'فوقها سكون', 'word': m_ex[0]['word']},
                                 {'label': 'سُكّنت بالوقف', 'word': m_ex[5]['word'], 'form': m_ex[5]['form']}]}},
     'examples': m_ex,
     'try': {'example': 5, 'note': 'الحرف الأخير ثبت ولم يهتزّ', 'book': 'تهتزّ في مخرجها أثناء لفظها وبزمن= حركة + بعض حركة'},
     'quiz': sakin_quiz(m_ex, 0, m_quote[1]),
     'listen_for': 'اهتزاز الحرف الساكن، وزمنه حركة + بعض حركة'},
    {'id': 'sak-t', 'chapter': 'sakin', 'title': 'الحروف السّاكنة الثابتة',
     'learn': {'quote': t_quote,
               'key': {'glyphs': 'كل الحروف عدا ق ط ب ج د', 'say': 'تثبت في مخرجها', 'tag': '+1',
                       'cases': [{'label': 'فوقها سكون', 'word': t_ex[0]['word']},
                                 {'label': 'سُكّنت بالوقف', 'word': t_ex[14]['word'], 'form': t_ex[14]['form']}]}},
     'examples': t_ex,
     'try': {'example': 14, 'note': 'الحرف الأخير اهتزّ، وهو من الحروف الثابتة', 'book': 'تُلفظ هذه الحروف بزمن= حركة+ بعض حركة، في حالة من الثبات في المخرج'},
     'quiz': sakin_quiz(t_ex, 1, t_quote[0]),
     'listen_for': 'ثبات الحرف الساكن في مخرجه دون اهتزاز، وزمنه حركة + بعض حركة'},
]

# ---------- chapter 2: الوقف والسكت ----------
ws_rule = SEC['WS-A']['rule']
def ws_line(prefix):
    return next(p for p in ws_rule if p.startswith(prefix))
MARKS = [  # (mark, book example line prefix, book ruling prefix, codes)
    ('ۚ', 'ج', 'يجوز الوقف على ـو', [('WS-A-01-W', 'استمع وصلًا'), ('WS-A-01-Q', 'استمع وقفًا')], 0),
    ('ۖ', 'ۖ', 'يجوز الوقف على {مَرۡجِعُكُمۡۖ', [('WS-A-02-W', 'استمع وصلًا'), ('WS-A-02-Q', 'استمع وقفًا')], 1),
    ('ۗ', 'ۗ', 'يجوز الوقف على ألف', [('WS-A-03-W', 'استمع وصلًا'), ('WS-A-03-Q', 'استمع وقفًا')], 2),
    ('ۛ', 'ۛ', 'يجوز للقارئ الوقف على موضع', [('WS-A-04-Q', 'وقف على الأولى'), ('WS-A-05-W', 'وصل الموضعين')], 4),
    ('ۘ', 'ۘ', 'يلزم الوقف على لفظ الجلالة', [('WS-A-06-Q', 'استمع وقفًا'), ('WS-A-06-B', 'استمع ابتداءً')], 3),
]
WAQF_OPTS = ['يجوز الوقف، ويجوز الوصل', 'يجوز الوقف، ويُستحب الوصل', 'يجوز الوقف، ويُستحب الوقف', 'يلزم الوقف، ولا يجوز الوصل', 'إن وقفت على الأولى فلا تقف على الثانية']
waqf_ex, waqf_quiz = [], []
for mk, ex_prefix, rule_prefix, codes, correct in MARKS:
    example_line = ws_line(ex_prefix)
    ruling = ws_line(rule_prefix)
    first = codes[0][0]
    ctx = recs[first]['context']
    ctx_marked = ctx.replace(mk, '<span class="r">' + mk + '</span>')
    waqf_ex.append({'kind': 'mark', 'label': 'إشارة الوقف', 'mark': '\u0640' + mk, 'word': ctx_marked, 'ruling': ruling,
                    'audio': [audio(c, l) for c, l in codes]})
    waqf_quiz.append({'word': ctx_marked, 'q': 'ماذا تفعل عند الإشارة الحمراء؟', 'options': WAQF_OPTS, 'correct': correct,
                      'explain': ruling, 'audio': audio(codes[0][0], codes[0][1]), 'audio2': audio(codes[1][0], codes[1][1])})

sakt_rule = SEC['WS-B']['rule']
sakt_quote = [p for p in sakt_rule if p.startswith(('السّكت:', 'رسمًا : تظهر', '-وصلًا؛ فوق', 'وقفًا؛ على ما قبل'))]
T43 = SEC['WS-B']['tables'][0]
sakt_ex, sakt_quiz = [], []
SAKT_W = ['تسكت دون أخذ نفس بزمن حركتين، ثم تتابع', 'تقف وتأخذ نفسًا، ثم تتابع', 'تصل دون سكت']
SAKT_Q = ['تقف وقفًا تامًّا، وتُلغى السكتة', 'تسكت بزمن حركتين ثم تتابع', 'تصل بما بعدها']
for i in range(1, 6):
    place, wasl_form, waqf_form = T43[i][0], T43[i][1], T43[i][2]
    a = []
    for mode, label in (('W', 'استمع وصلًا'), ('Q', 'استمع وقفًا')):
        code = f'WS-B-{i:02d}-{mode}'
        if code in recs:
            a.append(audio(code, label))
    ctx = recs[a[0]['code']]['context'] if a else place
    sakt_ex.append({'kind': 'sakt', 'label': 'موضع السكت', 'word': place.replace('ۜ', '<span class="r">ۜ</span>'),
                    'form': wasl_form, 'form2': waqf_form, 'audio': a})
    for x in a:
        if not x['ok']:
            continue
        w = x['code'].endswith('W')
        sakt_quiz.append({'word': ctx.replace('ۜ', '<span class="r">ۜ</span>'),
                          'q': 'وصلتَ إلى إشارة السكت الحمراء ولم تقف عندها. ماذا تفعل؟' if w else 'وقفتَ على الكلمة التي عليها إشارة السكت. ماذا يحدث للسكتة؟',
                          'options': SAKT_W if w else SAKT_Q, 'correct': 0,
                          'explain': sakt_quote[2] if w else sakt_quote[3], 'audio': x})

units += [
    {'id': 'waqf', 'chapter': 'waqf', 'title': 'إشارات الوقف',
     'learn': {'quote': [ws_line('الوقف: هو إحدى'), ws_line('١ على رؤوس الآي'), ws_line('عند إشارات الوقف')],
               'key': {'marks': [{'mark': '\u0640' + mk, 'ruling': WAQF_OPTS[c]} for mk, _, _, _, c in MARKS]}},
     'examples': waqf_ex,
     'try': {'example': 4, 'note': 'وصلتَ لفظ الجلالة بما بعده، والإشارة توجب الوقف', 'book': ws_line('يلزم الوقف على لفظ الجلالة')},
     'quiz': waqf_quiz,
     'listen_for': 'أين تقف المؤلّفة، وأين تصل، ومن أين تبدأ بعد الوقف'},
    {'id': 'sakt', 'chapter': 'waqf', 'title': 'السّكت',
     'learn': {'quote': sakt_quote,
               'key': {'glyphs': 'ۜ', 'say': 'وصلًا: سكتة دون نفس', 'tag': '2',
                       'cases': [{'label': 'وصلًا', 'word': T43[1][1]}, {'label': 'وقفًا', 'word': T43[1][2]}]}},
     'examples': sakt_ex,
     'try': {'example': 0, 'note': 'أخذتَ نفسًا عند السكتة', 'book': sakt_quote[2]},
     'quiz': sakt_quiz,
     'listen_for': 'سكتة قصيرة دون أخذ نفس، بزمن حركتين، ثم المتابعة'},
]

# checkpoints: one recitation per chapter, text from the Uthmani corpus
def ayat(s, a1, a2):
    ch = next(c for c in corpus if c['id'] == s)
    digits = '٠١٢٣٤٥٦٧٨٩'
    return ' '.join(v['text'] + ' ' + ''.join(digits[int(d)] for d in str(v['id'])) for v in ch['verses'][a1 - 1:a2])
chapters = [
    {'id': 'sakin', 'title': 'الحروف السّاكنة', 'units': ['sak-m', 'sak-t'], 'mix': 'ميّز المهتزّ من الثابت',
     'check': {'ref': 'سورة الفلق، الآيتان ١ و٢', 'text': ayat(113, 1, 2)}},
    {'id': 'waqf', 'title': 'الوقف والسّكت', 'units': ['waqf', 'sakt'], 'mix': 'إشارات الوقف والسكت معًا',
     'check': {'ref': 'سورة الحاقة، الآيتان ٢٨ و٢٩', 'text': ayat(69, 28, 29)}},
]
# practice in the ayah: up to 6 items per section, alternating the two kinds; the rest go to the chapter review
for u in units:
    q = u['quiz']
    a = [x for x in q if x['q'] in (Q_RIGHT,) or 'وصلتَ' in x['q'] or 'الإشارة' in x['q']]
    b = [x for x in q if x not in a]
    mixed = [x for pair in zip(a, b) for x in pair] + a[len(b):] + b[len(a):]
    u['ayah'] = mixed[:6]
    u['review'] = mixed[6:] or mixed[:3]
json.dump({'chapters': chapters, 'units': units}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
for u in units:
    print(u['id'], 'examples', len(u['examples']), 'with audio', sum(1 for e in u['examples'] for a in e['audio'] if a['ok']), 'quiz', len(u['quiz']))
