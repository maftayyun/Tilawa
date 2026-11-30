"""Site v3: the index (a path of the book's chapters) and the first chapter in the new look.

The chapters already confirmed stay available in their earlier form under classic/.
Every Quranic word, form, rule and clip comes from the data inside the confirmed page; nothing Quranic is typed here.

usage: build.py <confirmed index.html> <images dir> <out dir>
  images dir holds bg.webp arch.webp lens.webp page.webp cover.webp end.webp (Dr. Ayman's Higgsfield images)
  out dir receives index.html, lesson.html, assets/, classic/index.html
"""
import json, os, re, shutil, sys

src, imgs, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
page = open(src, encoding='utf-8').read()
DATA = json.loads(re.search(r'const DATA = (\{.*?\});\n', page).group(1).replace('<\\/', '</'))
h = next(u for u in DATA['units'] if u['id'] == 'haraka')
EX = {e['audio'][0]['code']: e for e in h['examples']}
plain = lambda s: re.sub(r'<[^>]+>', '', s)
CL = re.compile(r'([ء-يٱ][ً-ٰٟۖ-ۭ]*)$')

def red_last(word):
    m = CL.search(word)
    return word[:m.start()] + '<span class="r">' + m.group(1) + '</span>'

# al-Minshawi's murattal of the whole ayah (Aal Imran 101, the ayah of the book's rows 1-3), from EveryAyah. Trial: terms not yet checked.
MINSH = 'https://everyayah.com/data/Minshawy_Murattal_128kbps/003101.mp3'

def pair(wcode, qcode):
    w, q = EX[wcode], EX[qcode]
    first, second = w['word'].rsplit(' ', 1)
    assert plain(first) + second == w['form'], w['form']            # her joined form, from her table
    assert plain(q['word']) == plain(first)
    assert 'تَكۡفُرُونَ' in plain(w['audio'][0]['said'])            # her take is from Aal Imran 101
    return {'first': first, 'second': second, 'joinedRed': first + second, 'stopRed': red_last(q['form']),
            'wasl': wcode, 'waqf': qcode, 'minsh': MINSH}

q_def = next(p for p in h['learn']['quote'] if p.startswith('رسمًا'))
q_ta = next(p for p in h['learn']['quote'] if 'التا المربوطة' in p).lstrip('*')
salat = EX['L2-A-08-Q']['word']
assert EX['L2-A-08-W']['word'].startswith(salat)
p1, p2 = pair('L2-A-01-W', 'L2-A-01-Q'), pair('L2-A-02-W', 'L2-A-02-Q')
steps = [
    {'t': 'chapter'},
    {'t': 'cover', 'focus': re.search(r'<span class="r">(.*?)</span>', p1['first']).group(1)},
    {'t': 'learn', 'glyphs': '   '.join('ف' + m for m in ('َ', 'ُ', 'ِ')), 'quote': q_def},
    dict(p1, t='join'), dict(p1, t='stop'),
    dict(p2, t='join'), dict(p2, t='stop'),
    {'t': 'listen', 'items': [
        {'word': salat, 'code': 'L2-A-08-Q', 'stop': True, 'said': EX['L2-A-08-Q']['audio'][0]['said'], 'note': q_ta},
        {'word': salat, 'code': 'L2-A-08-W', 'stop': False, 'said': EX['L2-A-08-W']['audio'][0]['said']},
        {'word': EX['L2-A-07-Q']['word'], 'code': 'L2-A-07-Q', 'stop': True, 'said': EX['L2-A-07-Q']['audio'][0]['said']},
    ]},
    {'t': 'say', 'word': p1['first'], 'code': 'L2-A-01-Q', 'stopRed': p1['stopRed']},
    {'t': 'end'},
]
assert all(os.path.exists(os.path.join(os.path.dirname(src), 'audio', c + '.mp3'))
           for c in re.findall(r'L2-A-\d\d-[WQ]', json.dumps(steps))), 'a clip is missing'

A = lambda n: 'assets/' + n
os.makedirs(os.path.join(out, 'assets'), exist_ok=True)
for n in ('bg', 'arch', 'lens', 'page', 'cover', 'end'):
    shutil.copy(os.path.join(imgs, n + '.webp'), os.path.join(out, 'assets', n + '.webp'))

lesson = open(os.path.join(here, 'lesson_tpl.html'), encoding='utf-8').read()
js = open(os.path.join(here, 'lesson.js'), encoding='utf-8').read()
js = js.replace('__STEPS__', json.dumps(steps, ensure_ascii=False).replace('</', '<\\/')).replace('__AUDIO__', 'audio/')
lesson = lesson.replace('__JS__', js)
for k in ('BG', 'ARCH', 'LENS', 'PAGE', 'COVER', 'END'):
    lesson = lesson.replace('__%s__' % k, A(k.lower() + '.webp'))
open(os.path.join(out, 'lesson.html'), 'w', encoding='utf-8').write(lesson)

# the index: the confirmed chapters first, in the site's order; the rest locked
titles = [c['title'] for c in DATA['chapters']]
rest = ['التفخيم أو الترقيق', 'الحروف المشدّدة', 'الحروف المعرّاة', 'الحروف المنوّنة', 'الأصوات المدّيّة', 'الابتداء']
ch = [{'title': titles[0], 'state': 'now'}]
ch += [{'title': c['title'], 'state': 'soon', 'href': 'classic/#ch-' + c['id']} for c in DATA['chapters'][1:]]
ch += [{'title': t, 'state': 'lock'} for t in rest]
idx = open(os.path.join(here, 'index_tpl.html'), encoding='utf-8').read().replace('__CH__', json.dumps(ch, ensure_ascii=False))
for k in ('BG', 'LENS', 'PAGE', 'COVER'):
    idx = idx.replace('__%s__' % k, A(k.lower() + '.webp'))
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(idx)

# the confirmed page, unchanged except that it now reads the shared audio from one level up
os.makedirs(os.path.join(out, 'classic'), exist_ok=True)
n = page.count("'audio/' +")
assert n == 2, n
open(os.path.join(out, 'classic', 'index.html'), 'w', encoding='utf-8').write(page.replace("'audio/' +", "'../audio/' +"))
for f in ('index.html', 'lesson.html'):
    assert '__' not in re.sub(r'__proto__', '', open(os.path.join(out, f), encoding='utf-8').read().split('<body>')[1]), f
print('built', out, 'steps', len(steps))
