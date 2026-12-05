"""Add the chapter الحروف المتحرّكة (book lesson 2) to the confirmed pilot, in the same learner flow.

Reads: the baseline built page (its DATA and TABLES), course.json (book rule + table), recordings.csv,
the reader list (her marked words, ⟦ ⟧), the Uthmani corpus, and the folder of cut clips.
Writes: the merged page. Nothing Quranic is typed here: words come from the list, the book's table or the corpus.

usage: add_haraka.py baseline.html course.json recordings.csv reader_list.csv quran.json audio_dir template.html out.html
"""
import csv, json, os, re, sys, unicodedata

base_html, course_json, recs_csv, reader_csv, corpus_json, audio_dir, tpl, out = sys.argv[1:9]
page = open(base_html, encoding='utf-8').read()
def grab(name):
    m = re.search(r'const ' + name + r' = (\{.*?\});\n', page)
    return json.loads(m.group(1).replace('<\\/', '</'))
DATA, TABLES = grab('DATA'), grab('TABLES')
course = json.load(open(course_json, encoding='utf-8'))
SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}
recs = {r['code']: r for r in csv.DictReader(open(recs_csv, encoding='utf-8'))}
reader = {r[0]: r[1] for r in csv.reader(open(reader_csv, encoding='utf-8')) if r}
corpus = json.load(open(corpus_json, encoding='utf-8'))
have = {f[:-4] for f in os.listdir(audio_dir) if f.endswith('.mp3')}

def base(s):  # letters only, for whole-word checks
    s = unicodedata.normalize('NFD', s)
    s = re.sub(r'[ً-ٰٟۖ-ۭـ]', '', s)
    return s.replace('ٱ', 'ا')
def words(s):
    return [base(w) for w in s.split() if base(w)]

CL = re.compile(r'([ء-يٱ])([ً-ٰٟۖ-ۭـ]*)')
def red_last(word):
    """The last pronounced letter of a word in red (the moving letter the rule is about)."""
    ms = [m for m in CL.finditer(word) if '۟' not in m.group(2)]
    m = ms[-1]
    return word[:m.start()] + '<span class="r">' + m.group(0) + '</span>' + word[m.end():]

def said(code):
    """What she reads on the clip, from the reader list, her marked words highlighted."""
    t = reader[code]
    if code.endswith('-Q'):  # a stop take ends on her marked word (checked by listening with speech recognition)
        t = t[:t.index('⟧') + 1]
    return re.sub(r'⟦(.*?)⟧', r'<span class="hit">\1</span>', t)

def audio(code, label):
    return {'code': code, 'label': label, 'ok': code in have, 'reader': recs[code]['reader'], 'said': said(code)}

sec = SEC['L2-A']
T = sec['tables'][0]
rule = sec['rule']
# her rule, word for word; the footnote on ة sits under the book's table (row 6 carries the *), course.json put it in the next lesson
q_def = next(p for p in rule if p.startswith('رسمًا:'))
q_wasl = next(p for p in rule if p.startswith('-وصلًا'))
q_waqf = next(p for p in rule if p.startswith('-وقفًا'))
q_ta = next(p for p in SEC['L3-A1']['rule'] if p.startswith('*تُلفظ(التا المربوطة)'))

def check(code, shown):
    """Before publishing: the clip's marked words must be the words shown, and must sit in the ayah under it."""
    marked = re.search(r'⟦(.*?)⟧', reader[code]).group(1)
    ctx = words(recs[code]['context'])
    sw = words(shown)
    assert words(marked) == sw, (code, marked, shown)
    assert any(ctx[i:i + len(sw)] == sw for i in range(len(ctx))), (code, shown)

ex = []
def add_wasl(code, pair, joined, src):
    check(code, pair)
    first, rest = pair.split(' ', 1)
    ex.append({'kind': 'haraka', 'mode': 'wasl', 'label': 'وصلًا · ' + src, 'word': red_last(first) + ' ' + rest,
               'form': joined, 'say': 'يُلفظ الحرف مع حركته', 'tag': '1', 'ctx': recs[code]['context'],
               'audio': [audio(code, 'استمع وصلًا')]})
def add_waqf(code, word, stop, src):
    check(code, word)
    ex.append({'kind': 'haraka', 'mode': 'waqf', 'label': 'وقفًا · ' + src, 'word': red_last(word),
               'form': stop, 'say': 'بالتّسكين للحرف', 'tag': '+1', 'ctx': recs[code]['context'],
               'audio': [audio(code, 'استمع وقفًا')]})

def stop_form(cell):
    parts = [p for p in re.split(r'\s{2,}', cell) if p.strip()]
    return parts[-1].strip()

# book rows 1 and 2: her recordings
for i, (cw, cq) in enumerate([('L2-A-01-W', 'L2-A-01-Q'), ('L2-A-02-W', 'L2-A-02-Q')], start=1):
    pair, joined, waqf = T[i]
    word = re.split(r'\s{2,}', waqf)[0].strip()
    add_wasl(cw, pair, joined, 'من جدول الكتاب')
    add_waqf(cq, word, stop_form(waqf), 'من جدول الكتاب')
# rows 3 and 4 were replaced by the author (Nov 2026) with examples from al-Baqarah 3; no written stop form in the book
add_wasl('L2-A-08-W', recs['L2-A-08-W']['segment'], '', 'مثال من المؤلّفة')
add_waqf('L2-A-07-Q', recs['L2-A-07-Q']['segment'], '', 'مثال من المؤلّفة')
add_waqf('L2-A-08-Q', recs['L2-A-08-Q']['segment'], '', 'مثال من المؤلّفة')
for e in ex:
    assert all(a['ok'] for a in e['audio']), e['audio']

Q_WASL = 'تصل هذه الكلمة بما بعدها. كيف يُلفظ الحرف الأحمر؟'
Q_WAQF = 'إذا وقفت على هذه الكلمة، كيف يُلفظ آخرها؟'
OPTS = ['بحركته كما رُسمت، بزمن 1', 'بالتّسكين، بزمن +1']
quiz = []
for e in ex:
    w = e['mode'] == 'wasl'
    quiz.append({'word': e['word'], 'q': Q_WASL if w else Q_WAQF, 'options': OPTS, 'correct': 0 if w else 1,
                 'explain': q_wasl if w else q_waqf, 'audio': e['audio'][0]})
wasl_q = [x for x in quiz if x['correct'] == 0]
waqf_q = [x for x in quiz if x['correct'] == 1]
mixed = [x for pair in zip(wasl_q, waqf_q) for x in pair] + wasl_q[len(waqf_q):] + waqf_q[len(wasl_q):]

unit = {'id': 'haraka', 'chapter': 'haraka', 'title': 'الحروف المتحركة بفتحة أو ضمة أو كسرة',
        'learn': {'quote': [q_def, q_wasl, q_waqf, q_ta],
                  'key': {'glyphs': 'ــَـ   ــُـ   ــِـ', 'say': 'وصلًا: حركة واحدة', 'tag': '1',
                          'cases': [{'label': 'وصلًا', 'word': ex[0]['word'], 'form': ex[0]['form']},
                                    {'label': 'وقفًا بالتّسكين', 'word': ex[1]['word'], 'form': ex[1]['form']}]}},
        'examples': ex,
        'try': {'example': 1, 'note': 'وقفتَ على الكلمة بحركتها، ولم تسكّن آخرها', 'book': q_waqf},
        'quiz': quiz, 'ayah': mixed[:6], 'review': mixed[6:] or mixed[:3],
        'listen_for': 'وصلًا: الحرف بحركته في زمن حركة واحدة دون توقّف؛ وقفًا: تسكين آخر الكلمة بزمن حركة + بعض حركة'}

def ayat(s, a1, a2):
    ch = next(c for c in corpus if c['id'] == s)
    digits = '٠١٢٣٤٥٦٧٨٩'
    return ' '.join(v['text'] + ' ' + ''.join(digits[int(d)] for d in str(v['id'])) for v in ch['verses'][a1 - 1:a2])
check_text = ayat(3, 110, 110)
for i in (4, 5, 6):  # the book's rows 4-6 come from this ayah
    sw = words(T[i][0]); cw = words(check_text)
    assert any(cw[k:k + len(sw)] == sw for k in range(len(cw))), T[i][0]
chapter = {'id': 'haraka', 'title': 'الحروف المتحرّكة', 'units': ['haraka'], 'mix': 'وصلًا بحركة، ووقفًا بالتّسكين',
           'check': {'ref': 'سورة آل عمران، الآية ١١٠', 'text': check_text}}

DATA['chapters'] = [c for c in DATA['chapters'] if c['id'] != 'haraka']
DATA['units'] = [u for u in DATA['units'] if u['id'] != 'haraka']
DATA['chapters'].insert(0, chapter)  # the book's order: this lesson comes before الحروف السّاكنة
DATA['units'].insert(0, unit)

import html as H
QM = re.compile(r'[ً-ْٰۖ-ۭ]')
def table_html(rows):
    o = ['<table>']
    for i, r in enumerate(rows):
        tag = 'th' if i == 0 else 'td'
        o.append('<tr>' + ''.join(f'<{tag}{" class=q" if QM.search(c) and i else ""}>{H.escape(c).replace(chr(10), "<br>")}</{tag}>' for c in r) + '</tr>')
    return ''.join(o) + '</table>'
TABLES['haraka'] = table_html(T)

t = open(tpl, encoding='utf-8').read()
t = t.replace('__DATA__', json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/'))
t = t.replace('__TABLES__', json.dumps(TABLES, ensure_ascii=False).replace('</', '<\\/'))
open(out, 'w', encoding='utf-8').write(t)
print('examples', len(ex), 'quiz', len(quiz), 'ayah', len(unit['ayah']), 'review', len(unit['review']))
for e in ex:
    print(e['mode'], e['audio'][0]['code'], re.sub('<[^>]+>', '', e['word']), '|', e['form'], '|', re.sub('<[^>]+>', '', e['audio'][0]['said']))
