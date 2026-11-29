"""Version 2 of the learner page: the same three chapters, with the review's fixes.

Reads the data inside the current built page (nothing Quranic is typed here), fixes it, and writes it
into template_v2.html + app_v2.js.

usage: polish_v2.py built.html template_v2.html app_v2.js audio_prefix out.html

Fixes to the data:
- the red letter sat on the silent alif in فَتَمَنَّوُاْ; it goes on the و, the letter that is stopped on
- stop and pause marks inside an ayah: the mark and its letter in red, the word lightly marked
  (a browser draws a mark alone in the colour of its letter, so a red mark on its own showed black)
- the answer is no longer always in the same place: each question's options are mixed, the same way on every visit
- الحروف المتحرّكة: the options are worded as the book's column headers
- the ة footnote shows with ٱلصَّلَوٰةَ, in the example and in the answer
- the second part of each chapter also asks about the first, so its questions do not all share one answer
"""
import hashlib, json, random, re, sys

built, tpl, js, audio_prefix, out = sys.argv[1:6]
page = open(built, encoding='utf-8').read()
def grab(name):
    m = re.search(r'const ' + name + r' = (\{.*?\});\n', page)
    return json.loads(m.group(1).replace('<\\/', '</'))
DATA, TABLES = grab('DATA'), grab('TABLES')
U = {u['id']: u for u in DATA['units']}
plain = lambda s: re.sub(r'<[^>]+>', '', s)
LET, MARKS = 'ء-يٱ', 'ً-ٰٟۖ-ۭ'

# 1. red on the و of فَتَمَنَّوُاْ, not on the silent alif
ALIF = re.compile(r'([' + LET + r'][' + MARKS + r']*)<span class="r">(ا[' + MARKS + r']*)</span>')
def fix_alif(w):
    return ALIF.sub(r'<span class="r">\1</span>\2', w)

# 2. a stop or pause mark: its letter and the mark in red, inside a lightly marked word
MARK = re.compile(r'([^\s<>]*?)([' + LET + r'][' + MARKS + r']*?)<span class="r">([ۖ-ۜ])</span>')
def fix_mark(w):
    return MARK.sub(r'<span class="mkw">\1<span class="r">\2\3</span></span>', w)

def fix_word(w):
    return fix_mark(fix_alif(w))

ITEMS = ('examples', 'quiz', 'ayah', 'review')
for u in DATA['units']:
    for k in ITEMS:
        for it in u[k]:
            it['word'] = fix_word(it['word'])
    for e in u['examples']:  # «·» reads like the zero «٠» next to Arabic digits
        e['label'] = e['label'].replace(' · ', '، ')
    for c in u['learn']['key'].get('cases', []):
        c['word'] = fix_word(c['word'])

# 3. الحروف المتحرّكة: her wording for the two answers (the book's column headers)
h = U['haraka']
h['title'] = h['title'].replace('المتحركة', 'المتحرّكة')
HER = ['يُلفظ الحرف مع حركته بزمن= حركة واحدة', 'بالتّسكين للحرف بزمن= حركة + بعض حركة']
nows = lambda s: re.sub(r'\s+', '', s)
assert all(nows(x) in nows(plain(TABLES['haraka'])) for x in HER), 'not the book headers'
for k in ('quiz', 'ayah', 'review'):
    for it in h[k]:
        it['options'] = HER[:]
# her footnote on ة, where ة is the stopped letter
note = next(p for p in h['learn']['quote'] if p.startswith('*تُلفظ(التا المربوطة)'))
for k in ITEMS:
    for it in h[k]:
        stop = it.get('mode') == 'waqf' if k == 'examples' else it['correct'] == 1
        if stop and re.search(r'<span class="r">ة', it['word']):  # only when stopping on it
            it['note'] = note

# 4. the second part of each chapter also asks about the first (its own answers are all the same)
for c in DATA['chapters']:
    if len(c['units']) == 2:
        a, b = U[c['units'][0]], U[c['units'][1]]
        extra = [dict(x) for x in a['ayah'][:2]]
        b['ayah'] = b['ayah'][:2] + extra[:1] + b['ayah'][2:4] + extra[1:] + b['ayah'][4:]

# 5. mix each question's options, the same way every time (seeded by the question itself)
def seed(it):
    return int(hashlib.sha256((plain(it['word']) + '|' + it['q']).encode()).hexdigest()[:12], 16)
def shuffle(it):
    opts = it['options']
    order = list(range(len(opts)))
    random.Random(seed(it)).shuffle(order)
    right = opts[it['correct']]
    it['options'] = [opts[i] for i in order]
    it['correct'] = it['options'].index(right)
for u in DATA['units']:
    for k in ('quiz', 'ayah', 'review'):
        for it in u[k]:
            shuffle(it)
    random.Random(u['id']).shuffle(u['quiz'])  # the chapter drill draws from this order
    u.pop('listen_for', None)

# report: where the right answer sits now
for u in DATA['units']:
    print(u['id'].ljust(7), 'quiz', [x['correct'] for x in u['quiz']], 'ayah', [x['correct'] for x in u['ayah']])

t = open(tpl, encoding='utf-8').read()
code = open(js, encoding='utf-8').read()
code = code.replace('__DATA__', json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/'))
code = code.replace('__TABLES__', json.dumps(TABLES, ensure_ascii=False).replace('</', '<\\/'))
code = code.replace('__AUDIO__', audio_prefix)
t = re.sub(r'<script>.*</script>', lambda m: '<script>\n' + code + '</script>', t, flags=re.S)
assert '__DATA__' not in t and '__AUDIO__' not in t
open(out, 'w', encoding='utf-8').write(t)
print('written', out, len(t) // 1024, 'KB')
