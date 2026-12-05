"""Site v3: the index (a path of the book's chapters) and the first chapter in the new look.

The chapters already confirmed stay available in their earlier form under classic/.
Every Quranic word, form, rule and clip comes from the data inside the confirmed page; nothing Quranic is typed here.

usage: build.py <confirmed index.html> <images dir> <out dir> [<book dir>]
  book dir (optional) builds the six other chapters: course.json, red.json, sunniya_reader_list.csv, asr.json, audio/,
  minshawi/ (clips + said.csv), asr_minsh.json, minsh_pass.txt (al-Minshawi's verdicts of 30 Nov; see book_chapters.py)
  images dir holds bg.webp bgplain.webp arch.webp lens.webp page.webp paper.webp cover.webp end.webp end2.webp
  (Dr. Ayman's Higgsfield images, realistic set of 2 Dec 2026; see Drive «Tilawa/site-v4 (2 Dec 2026)/images»)
  out dir receives index.html, lesson.html, assets/, classic/index.html
"""
import csv, json, os, re, shutil, sys

src, imgs, out = sys.argv[1:4]
bookdir = sys.argv[4] if len(sys.argv) > 4 else None
here = os.path.dirname(os.path.abspath(__file__))
page = open(src, encoding='utf-8').read().replace("'../audio/' +", "'audio/' +")  # the confirmed page, at the root or under classic/
AUD = next(d for d in (os.path.join(os.path.dirname(src), 'audio'), os.path.join(os.path.dirname(src), '..', 'audio')) if os.path.isdir(d))
DATA = json.loads(re.search(r'const DATA = (\{.*?\});\n', page).group(1).replace('<\\/', '</'))
h = next(u for u in DATA['units'] if u['id'] == 'haraka')
EX = {e['audio'][0]['code']: e for e in h['examples']}
plain = lambda s: re.sub(r'<[^>]+>', '', s)
CL = re.compile(r'([ء-يٱ][ً-ٰٟۖ-ۭ]*)$')

def red_last(word):
    m = CL.search(word)
    return word[:m.start()] + '<span class="r">' + m.group(1) + '</span>'

# al-Minshawi's murattal of the whole ayah (Aal Imran 101, the ayah of the book's rows 1-3). Kept on the site so it plays
# offline: <book dir>/minshawi-ayat/003101.mp3 is Quran.com's copy (verses.quran.com/Minshawi/Murattal/mp3/), byte-identical
# to EveryAyah's Minshawy_Murattal_128kbps file; Drive «Tilawa/menshawi-cuts (approved codes)» keeps it with the other whole ayat.
AYAH = '003101'
MINSH = f'audio/minshawi-ayah-{AYAH}.mp3'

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
haraka = [
    {'t': 'chapter'},
    {'t': 'cover', 'focus': re.search(r'<span class="r">(.*?)</span>', p1['first']).group(1)},
    {'t': 'learn', 'tag': 'حرف عليه حركة', 'glyphs': '   '.join('ف' + m for m in ('َ', 'ُ', 'ِ')), 'names': ['فتحة', 'ضمة', 'كسرة'], 'quote': q_def},
    dict(p1, t='join'), dict(p1, t='stop'),
    dict(p2, t='join'), dict(p2, t='stop'),
    {'t': 'listen', 'items': [
        {'word': salat, 'code': 'L2-A-08-Q', 'yes': True, 'why': 'وقفت عليها: سكّنت آخرها', 'said': EX['L2-A-08-Q']['audio'][0]['said'], 'note': q_ta},
        {'word': salat, 'code': 'L2-A-08-W', 'yes': False, 'why': 'وصلتها بما بعدها: بحركتها', 'said': EX['L2-A-08-W']['audio'][0]['said']},
        {'word': EX['L2-A-07-Q']['word'], 'code': 'L2-A-07-Q', 'yes': True, 'why': 'وقفت عليها: سكّنت آخرها', 'said': EX['L2-A-07-Q']['audio'][0]['said']},
    ]},
    {'t': 'say', 'tag': 'دورك: قِف عليها كما وقفت', 'word': p1['first'], 'code': 'L2-A-01-Q'},
    {'t': 'end'},
]

# ---------- الحروف السّاكنة ----------
UN = {u['id']: u for u in DATA['units']}
ALL_EX = {e['audio'][0]['code']: (u['id'], e) for u in DATA['units'] for e in u['examples']}
have = lambda c: os.path.exists(os.path.join(AUD, c + '.mp3'))
ALIF = re.compile(r'([ء-يٱ][ً-ٰٟۖ-ۭ]*)<span class="r">(ا[ً-ٰٟۖ-ۭ]*)</span>')
fix_alif = lambda w: ALIF.sub(r'<span class="r">\1</span>\2', w)
MARK = re.compile(r'([^\s<>]*?)([ء-يٱ][ً-ٰٟۖ-ۭ]*?)<span class="r">([ۖ-ۜ])</span>')
fix_mark = lambda w: MARK.sub(r'<span class="mkw">\1<span class="r">\2\3</span></span>', w)
red_letter = lambda w: re.search(r'<span class="r">([ء-يٱ])', w).group(1)
km, kt = UN['sak-m']['learn']['key'], UN['sak-t']['learn']['key']

def shake(code):
    uid, e = ALL_EX[code]; assert have(code) and e['form'], code
    return {'t': 'shake', 'word': fix_alif(e['word']), 'stopRed': red_last(e['form']), 'shakes': uid == 'sak-m', 'code': code,
            'say': km['say'] if uid == 'sak-m' else kt['say']}

def pick(code):
    uid, e = ALL_EX[code]; assert have(code), code
    yes = uid == 'sak-m'; L = red_letter(e['word'])
    return {'word': fix_alif(e['word']), 'code': code, 'yes': yes, 'form': e['form'],
            'why': f'«{L}» من ق ط ب ج د: يهتزّ في مخرجه' if yes else f'«{L}» ليس من ق ط ب ج د: يثبت في مخرجه'}

anchor = shake('L3-A2-01-Q')
sakin = [
    {'t': 'chapter'},
    {'t': 'cover', 'focus': re.search(r'<span class="r">(.*?)</span>', anchor['word']).group(1)},
    {'t': 'letters', 'shake': km['glyphs'], 'sayShake': km['say'], 'rest': kt['glyphs'], 'sayRest': kt['say'], 'quote': UN['sak-m']['learn']['quote'][0]},
    anchor, shake('L3-B2-03-Q'), shake('L3-A2-02-Q'),
    {'t': 'pick', 'items': [pick(c) for c in ('L3-A2-05-Q', 'L3-B2-06-Q', 'L3-A1-01-W', 'L3-B2-12-Q', 'L3-A2-04-Q', 'L3-B1-01-W')]},
    {'t': 'say', 'tag': 'دورك: قِف عليها كما وقفت', 'word': anchor['word'], 'code': 'L3-A2-01-Q'},
    {'t': 'end'},
]

# ---------- الوقف والسّكت ----------
MODE = lambda code: code[-1]   # W joined, Q stopped, B starting again
def split_mark(w):
    w = fix_mark(w); k = w.index('</span></span>') + len('</span></span>')
    return w[:k], w[k:]
rulings = {m['mark'].replace('ـ', ''): m['ruling'] for m in UN['waqf']['learn']['key']['marks']}
marks = []
for e in UN['waqf']['examples']:
    pre, post = split_mark(e['word'])
    clips = [{'code': a['code'], 'label': a['label'], 'mode': MODE(a['code'])} for a in e['audio'] if have(a['code'])]
    assert clips, e['mark']
    m = e['mark'].replace('ـ', '')
    marks.append({'t': 'mark', 'mark': m, 'ruling': rulings[m], 'pre': pre, 'post': post, 'clips': clips, 'note': e['ruling']})
sk = UN['sakt']
sk_item = next(q for q in sk['quiz'] if 'مَالِيَهۡ' in q['word'])
spre, spost = split_mark(sk_item['word'])
sakt = {'t': 'sakt', 'pre': spre, 'post': spost, 'quote': next(p for p in sk['learn']['quote'] if p.startswith('-وصلًا')),
        'clips': [{'code': c, 'label': l, 'mode': MODE(c)} for c, l in (('WS-B-01-W', 'وصلًا بسكتة'), ('WS-B-01-Q', 'وقفًا')) if have(c)]}
mq = [dict(q, word=fix_mark(q['word'])) for q in UN['waqf']['quiz'] if re.search('[ۖۗۘ]</span>', q['word'])][:3] + [dict(sk_item, word=fix_mark(sk_item['word']))]
for q in mq:
    assert 0 <= q['correct'] < len(q['options'])
say_pre = marks[1]['pre']
waqf = [
    {'t': 'chapter'},
    {'t': 'cover', 'focus': marks[1]['mark'], 'mark': True},
    {'t': 'marks', 'marks': [{'mark': m, 'ruling': r} for m, r in rulings.items()], 'quote': UN['waqf']['learn']['quote'][0]},
    *marks, sakt,
    {'t': 'mq', 'items': [{k: q[k] for k in ('word', 'q', 'options', 'correct', 'explain')} for q in mq]},
    {'t': 'say', 'tag': 'دورك: قِف عند الإشارة كما وقفت', 'word': say_pre, 'code': marks[1]['clips'][-1]['code'], 'long': True},
    {'t': 'end'},
]
assert marks[1]['clips'][-1]['mode'] == 'Q'

chapters = {
    'haraka': {'title': 'الحروف المتحرّكة', 'steps': haraka, 'sum': [{'label': 'وصلًا', 'beads': 1}, {'label': 'وقفًا', 'beads': 1.5}]},
    'sakin': {'title': 'الحروف السّاكنة', 'endImg': 'assets/end2.webp', 'steps': sakin, 'sum': [{'label': 'تهتزّ', 'beads': 1.5}, {'label': 'تثبت', 'beads': 1.5}]},
    'waqf': {'title': 'الوقف والسّكت', 'steps': waqf, 'sum': [{'label': 'السّكت', 'beads': 2}]},
}
# her rules put Quranic words in braces; show them in the Quranic font, as the confirmed page did
QB = lambda t: re.sub(r'\{([^}]*)\}', r'<span class="q">\1</span>', t) if isinstance(t, str) else t
for st in haraka + sakin + waqf:
    for k in ('quote', 'note'):
        if k in st: st[k] = QB(st[k])
    for it in st.get('items', []):
        for k in ('explain', 'note'):
            if k in it: it[k] = QB(it[k])
assert '{' not in json.dumps([st.get('note', '') + st.get('quote', '') for st in waqf], ensure_ascii=False)
codes = set(re.findall(r'"(?:code|wasl|waqf)": "([A-Z0-9a-z-]+)"', json.dumps(chapters)))
assert all(have(c) for c in codes), [c for c in codes if not have(c)]
print('clips used', len(codes))

# the six other chapters, in the book's order around the three above
ORDER = ['haraka', 'sakin', 'tafkhim', 'shadda', 'muarra', 'tanwin', 'madd', 'waqf', 'ibtida']
more = {}
if bookdir:
    sys.path.insert(0, here)
    import book_chapters
    more, passed, failed, folder, who = book_chapters.build(*(os.path.join(bookdir, n) for n in (
        'course.json', 'red.json', 'sunniya_reader_list.csv', 'asr.json', 'audio', 'minshawi/said.csv', 'asr_minsh.json', 'minshawi')),
        minsh_pass=os.path.join(bookdir, 'minsh_pass.txt'), new_said=os.path.join(bookdir, 'minshawi-new', 'said.csv'),
        new_asr=os.path.join(bookdir, 'asr_minsh_new.json'), new_dir=os.path.join(bookdir, 'minshawi-new'),
        new_pass=os.path.join(bookdir, 'minsh_new_pass.txt'))
    new_codes = set(re.findall(r'"code": "([A-Z0-9a-z-]+)"', json.dumps(more)))
    os.makedirs(os.path.join(out, 'audio'), exist_ok=True)
    for c in new_codes:
        shutil.copy(os.path.join(folder[c], c + '.mp3'), os.path.join(out, 'audio', c + '.mp3'))
    with open(os.path.join(out, 'clip-check.txt'), 'w', encoding='utf-8') as fh:   # for whoever listens next
        fh.write('Clips left out: the words heard did not match the words she marked\n')
        for c, want, got in failed:
            fh.write(f'{c}\twant: {want}\theard: {got}\n')
    print('new chapters:', {k: len(v['steps']) for k, v in more.items()}, '| clips used', len(new_codes),
          '(al-Minshawi', sum(who[c] == 'minshawi' for c in new_codes), ') | left out', len(failed))
    # al-Minshawi's approved clips in the first three chapters, where the list puts them and the speech check passes
    msaid = {r['code']: r['text'] for r in csv.DictReader(open(os.path.join(bookdir, 'minshawi', 'said.csv'), encoding='utf-8'))}
    def m_said(c):
        return re.sub(r'⟦(.*?)⟧', r'<span class="hit">\1</span>', msaid[c])
    def m_ok(c):
        return c in passed and c in ALL_EX and who.get(c) == 'minshawi'
    extra = []
    for c in ('L3-A1-02-W', 'L3-A1-03-W', 'L3-A1-04-W', 'L3-B1-03-W', 'L3-B1-04-W', 'L3-B1-11-W', 'L3-B1-12-W'):
        if m_ok(c):
            uid, e = ALL_EX[c]
            yes = uid == 'sak-m'; L = red_letter(e['word'])
            extra.append({'word': fix_alif(e['word']), 'code': c, 'yes': yes, 'form': '', 'said': m_said(c),
                          'why': (f'«{L}» من ق ط ب ج د: يهتزّ في مخرجه' if yes else f'«{L}» ليس من ق ط ب ج د: يثبت في مخرجه') + '. بصوت المنشاوي'})
    pk = next(st for st in sakin if st['t'] == 'pick')
    pk['items'] += extra[:3]
    if m_ok('L2-A-07-W'):
        ls = next(st for st in haraka if st['t'] == 'listen')
        ls['items'].append({'word': EX['L2-A-07-Q']['word'], 'code': 'L2-A-07-W', 'yes': False, 'why': 'وصلتها بما بعدها: بحركتها. بصوت المنشاوي', 'said': m_said('L2-A-07-W')})
    for c in [x['code'] for x in extra[:3]] + (['L2-A-07-W'] if m_ok('L2-A-07-W') else []):
        shutil.copy(os.path.join(folder[c], c + '.mp3'), os.path.join(out, 'audio', c + '.mp3'))
    print('al-Minshawi in the first chapters:', len(extra[:3]) + m_ok('L2-A-07-W'))
    # al-Minshawi's new cuts (MN-<code>) in place of her temporary recordings, where they passed the speech check.
    # «دورك» keeps her recording: the timing check measures the learner against it.
    nsaid = {}
    if os.path.exists(os.path.join(bookdir, 'minshawi-new', 'said.csv')):
        nsaid = {r['code']: re.sub(r'⟦(.*?)⟧', r'<span class="hit">\1</span>', r['text'])
                 for r in csv.DictReader(open(os.path.join(bookdir, 'minshawi-new', 'said.csv'), encoding='utf-8'))}
    mn = lambda c: ('MN-' + c) if ('MN-' + c) in passed and ('MN-' + c) in nsaid else None
    first_mn = set()
    for st in haraka + sakin + waqf:
        if st['t'] == 'say':
            continue
        for k in ('wasl', 'waqf', 'code'):
            if k in st and mn(st[k]):
                st[k] = mn(st[k]); first_mn.add(st[k])
        for it in st.get('items', []) + st.get('clips', []):
            if mn(it.get('code', '')):
                it['code'] = mn(it['code']); first_mn.add(it['code'])
                it['said'] = nsaid[it['code']]
                if 'why' in it:
                    it['why'] += '. بصوت المنشاوي'
                if 'label' in it:
                    it['label'] += ' · بصوت المنشاوي'
    for c in first_mn:
        shutil.copy(os.path.join(folder[c], c + '.mp3'), os.path.join(out, 'audio', c + '.mp3'))
    print('al-Minshawi new cuts in the first chapters:', len(first_mn), '| in the other chapters:', sum(c.startswith('MN-') for c in new_codes))
    with open(os.path.join(out, 'minsh_new_pass.txt'), 'w', encoding='utf-8') as fh:   # pin these verdicts for the next build
        fh.write('\n'.join(sorted(c for c in passed if c.startswith('MN-'))) + '\n')
chapters.update(more)
chapters = {k: chapters[k] for k in ORDER if k in chapters}
# the author's second review, as Dr. Ayman approved it on 2 Dec 2026 (site3/fixes.py; her notes from the review's form fields)
if bookdir and os.path.exists(os.path.join(bookdir, 'her_notes.json')):
    import fixes
    fixes.apply(chapters, json.load(open(os.path.join(bookdir, 'her_notes.json'), encoding='utf-8')),
                course=json.load(open(os.path.join(bookdir, 'course.json'), encoding='utf-8')))

# sameword (kept from the review, ADOPT_PLAN P1): every answer choice is a form of the card's own word. A «hear» choice must
# be the word or one of the forms on the very card whose clip it plays; otherwise the build stops.
def same_word_check(chapters):
    n, bad = 0, []
    for cid, c in chapters.items():
        cards = [it for st in c['steps'] if st['t'] == 'rows' for it in st['items']]
        for st in c['steps']:
            if st['t'] != 'hear':
                continue
            for q in st['items']:
                card = next((it for it in cards if any(a.get('code') == q['code'] for a in it['acts'])), None)
                ws = lambda s: re.sub(r'\s+', ' ', s).strip()
                forms = {ws(card['word'])} | {ws(a['form']) for a in card['acts']} if card else set()
                for o in q['options']:
                    n += 1
                    if ws(o) not in forms:
                        bad.append((cid, q['code'], re.sub('<[^>]+>', '', o)))
    if bad:
        raise SystemExit('answer choices that are not a form of their card\'s word:\n' + '\n'.join(map(str, bad)))
    print('same-word check:', n, 'answer choices, all forms of their card\'s word')
same_word_check(chapters)

# the word in its ayah, al-Minshawi's whole ayah, and the same rule in another ayah (ADOPT_PLAN P2; site3/ayat.py)
AYAT, AYAH_AUDIO = {}, []
if bookdir and os.path.exists(os.path.join(bookdir, 'quran.json')):
    import ayat
    AYAT, AYAH_AUDIO, nc, ns = ayat.add(chapters, bookdir, out, special={AYAH: MINSH})
    print('ayah view:', nc, 'cards,', ns, 'with their words marked,', len(AYAT), 'ayat of text,', len(AYAH_AUDIO), 'whole-ayah recordings')

A = lambda n: 'assets/' + n
os.makedirs(os.path.join(out, 'assets'), exist_ok=True)
for n in ('bg', 'bgplain', 'arch', 'lens', 'page', 'paper', 'cover', 'end', 'end2'):
    shutil.copy(os.path.join(imgs, n + '.webp'), os.path.join(out, 'assets', n + '.webp'))

def lesson_page(chs, pre=''):
    # pre: a script run before the engine; with chs=None, ALL is what tilawaReview() (in pre) returns (P6 review.html)
    lesson = open(os.path.join(here, 'lesson_tpl.html'), encoding='utf-8').read()
    js = open(os.path.join(here, 'lesson.js'), encoding='utf-8').read()
    js = pre + js.replace('__CHAPTERS__', 'tilawaReview()' if chs is None else json.dumps(chs, ensure_ascii=False).replace('</', '<\\/')).replace('__AUDIO__', 'audio/').replace('__AYAT__', json.dumps(AYAT, ensure_ascii=False))
    lesson = lesson.replace('__JS__', js)
    for k in ('BG', 'ARCH', 'LENS', 'PAGE', 'PAPER', 'COVER', 'END'):
        lesson = lesson.replace('__%s__' % k, A(k.lower() + '.webp'))
    # the open double damma is written U+065E in the source text; the Quranic font draws it only as U+08F1, the same mark
    return lesson.replace('\u065e', '\u08f1')
open(os.path.join(out, 'lesson.html'), 'w', encoding='utf-8').write(lesson_page(chapters))

# P3 (batch 2), a preview only: التفخيم with guess, worked example, look here, alone, summary and the chapter bar.
# lesson-p3.html is not linked from the site and not in the offline list; the live lesson.html is unchanged.
if bookdir and 'tafkhim' in chapters:
    import copy, p3
    pc = copy.deepcopy(chapters)
    trc = next(c for c in json.load(open(os.path.join(bookdir, 'course.json'), encoding='utf-8'))['chapters'] if c['id'] == 'TR')
    pc['tafkhim']['steps'], pc['tafkhim']['sumP3'], plog = p3.build(pc['tafkhim'], trc)
    open(os.path.join(out, 'lesson-p3.html'), 'w', encoding='utf-8').write(lesson_page(pc))
    print('P3 preview (lesson-p3.html#tafkhim):', len(pc['tafkhim']['steps']), 'steps'); [print('  ' + x) for x in plog]

# the index: the confirmed chapters first, in the site's order; the rest locked
titles = [c['title'] for c in DATA['chapters']]
rest = ['التفخيم أو الترقيق', 'الحروف المشدّدة', 'الحروف المعرّاة', 'الحروف المنوّنة', 'الأصوات المدّيّة', 'الابتداء']
DESC = {'haraka': ('حرف عليه فتحة أو ضمة أو كسرة: كيف تقرؤه إذا وصلت، وكيف تقرؤه إذا وقفت.', ['صِل وقِف', 'اسمع وميّز', 'دورك']),
        'sakin': ('حرف فوقه سكون: خمسة حروف تهتزّ في مخرجها، وسائرها يثبت.', ['قِف وانظر', 'يهتزّ أم يثبت؟', 'دورك']),
        'waqf': ('إشارات الوقف الخمس في آياتها، والسّكت: سكتة دون نفس.', ['الإشارات', 'السّكت', 'دورك'])}
assert titles == [chapters[c['id']]['title'] for c in DATA['chapters']]
for k, v in more.items():
    DESC[k] = (v['desc'], v['tags'])
ch = [{'id': k, 'title': chapters[k]['title'] if k in chapters else t, 'href': 'lesson.html#' + k, 'desc': DESC[k][0], 'tags': DESC[k][1]} if k in chapters else {'title': t, 'lock': True}
      for k, t in zip(ORDER, ['الحروف المتحرّكة', 'الحروف السّاكنة', 'التفخيم أو الترقيق', 'الحروف المشدّدة', 'الحروف المعرّاة', 'الحروف المنوّنة', 'الأصوات المدّيّة', 'الوقف والسّكت', 'الابتداء'])]
idx = open(os.path.join(here, 'index_tpl.html'), encoding='utf-8').read().replace('__CH__', json.dumps(ch, ensure_ascii=False))
idx = idx.replace('__BG__', A('bgplain.webp'))  # the index: a dark arcade, so the title reads clearly
for k in ('LENS', 'PAGE', 'COVER'):
    idx = idx.replace('__%s__' % k, A(k.lower() + '.webp'))
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(idx)

# two small pages beside the lessons (ADOPT_PLAN P1): the mushaf marks the book explains, in her words; and about the site
sys.path.insert(0, here); import pages
ptpl = open(os.path.join(here, 'page_tpl.html'), encoding='utf-8').read().replace('__BG__', A('bgplain.webp'))
PAGES = ['about.html']
open(os.path.join(out, 'about.html'), 'w', encoding='utf-8').write(pages.page(ptpl, 'عن الموقع', pages.ABOUT))
if bookdir:
    mgroups, nmarks = pages.build_marks(json.load(open(os.path.join(bookdir, 'course.json'), encoding='utf-8')))
    open(os.path.join(out, 'marks.html'), 'w', encoding='utf-8').write(pages.page(ptpl, 'إشارات المصحف', pages.marks_html(mgroups)))
    PAGES.append('marks.html')
    print('marks page:', nmarks, 'marks')
    tcards, tquiz = pages.terms(json.load(open(os.path.join(bookdir, 'course.json'), encoding='utf-8')))
    open(os.path.join(out, 'terms.html'), 'w', encoding='utf-8').write(pages.page(ptpl, 'كلمات مفتاحيّة', pages.terms_html(tcards, tquiz)))
    PAGES.append('terms.html')
    print('terms page:', len(tcards), 'terms,', len(tquiz), 'questions')

# P6 (batch 3), a preview first: review.html «مراجعة اليوم» and progress.html «تقدّمي», built from the live chapters' cards.
# Not linked and not in the offline list until Dr. Ayman's yes (REVIEW_LIVE).
REVIEW_LIVE = False
import review
rpool, rlog = review.build(chapters, ORDER)
open(os.path.join(out, 'review.html'), 'w', encoding='utf-8').write(lesson_page(None, review.srs_js(rpool)))
open(os.path.join(out, 'progress.html'), 'w', encoding='utf-8').write(
    pages.page(ptpl, 'تقدّمي', review.progress_body(rpool, {k: chapters[k]['title'] for k in ORDER if k in chapters})))
if REVIEW_LIVE:
    PAGES += ['progress.html', 'review.html']
print('review pool:', len(rpool), 'cards', json.dumps(rlog, ensure_ascii=False))

# P8 «type» (batch 3), a preview first: lesson-type.html (the lessons in the new fonts) and type-preview.html (today's
# fonts beside the new ones). Not linked, not offline. The Complex's font file comes from <book dir>/fonts/, unchanged.
if bookdir and os.path.exists(os.path.join(bookdir, 'fonts', 'UthmanicHafs1Ver18.ttf')):
    import type_preview
    fsrc = os.path.join(bookdir, 'fonts', type_preview.FONT_FILE)
    type_preview.check_font(fsrc)
    os.makedirs(os.path.join(out, 'type'), exist_ok=True)   # its own folder: not in the offline list until it goes live
    shutil.copy(fsrc, os.path.join(out, 'type', type_preview.FONT_FILE))
    open(os.path.join(out, 'lesson-type.html'), 'w', encoding='utf-8').write(type_preview.retype(open(os.path.join(out, 'lesson.html'), encoding='utf-8').read()))
    open(os.path.join(out, 'type-preview.html'), 'w', encoding='utf-8').write(
        type_preview.samples_page(ptpl, chapters, open(os.path.join(out, 'terms.html'), encoding='utf-8').read()))
    print('type preview: lesson-type.html, type-preview.html')

# msimg (batch 3), a preview first: lesson-ms.html, each chapter's opening with a band from an old Kufic leaf (Cleveland
# Museum of Art, public domain CC0). Dr. Ayman, 5 Dec (Q1): «هذه استثناء» to «no script in images» and «red only on the
# focus letter». Images from <book dir>/ms/ms-<chapter>.jpg; not linked, not offline.
MS = {'haraka': 'haraka', 'sakin': 'sukun', 'tafkhim': 'tafkhim', 'shadda': 'shadda', 'muarra': 'muarra', 'tanwin': 'tanween',
      'madd': 'madd', 'waqf': 'waqf', 'ibtida': 'ibtida'}
if bookdir and os.path.isdir(os.path.join(bookdir, 'ms')):
    import copy
    mc = copy.deepcopy(chapters)
    os.makedirs(os.path.join(out, 'ms'), exist_ok=True)
    for k, n in MS.items():
        shutil.copy(os.path.join(bookdir, 'ms', 'ms-%s.jpg' % n), os.path.join(out, 'ms', 'ms-%s.jpg' % n))
        if k in mc:
            mc[k]['ms'] = 'ms/ms-%s.jpg' % n
    shutil.copy(os.path.join(bookdir, 'ms', 'ms-terms.jpg'), os.path.join(out, 'ms', 'ms-terms.jpg'))
    open(os.path.join(out, 'lesson-ms.html'), 'w', encoding='utf-8').write(lesson_page(mc))
    print('msimg preview: lesson-ms.html')

# P7 (batch 3), a preview first: lesson-checker.html, the checker after «دورك» on الأصوات المدّيّة. Dr. Ayman, 5 Dec:
# «موافق على الفاحص». The model files (Hugging Face Quran-Lab/zipformer_p-arabic-v3, NPL-1.3) and onnxruntime-web 1.31.1
# (MIT) come from <book dir>/checker/ and go to checker/ unchanged; zf-manifest.json is read from the model itself.
# Not linked, not offline (the checker keeps its own cache after consent). If Quran Lab revokes the licence: delete
# checker/ from gh-pages and the book dir, and set C.checker nowhere (HANDOFF, «Batch 3»).
CK = os.path.join(bookdir or '', 'checker')
if bookdir and os.path.exists(os.path.join(CK, 'zipformer_p_arabic_v3.1.int8.onnx')):
    import copy, checker_files
    checker_files.copy(CK, os.path.join(out, 'checker'))
    kc = copy.deepcopy(chapters)
    kc['madd']['checker'] = True
    tags = '<script src="checker/zf.js"></script><script src="checker/checker.js"></script>'
    open(os.path.join(out, 'lesson-checker.html'), 'w', encoding='utf-8').write(lesson_page(kc).replace('</body>', tags + '</body>', 1))
    for f in ('zf.js', 'checker.js'):
        shutil.copy(os.path.join(here, f), os.path.join(out, 'checker', f))
    print('checker preview: lesson-checker.html#madd')

# the confirmed page, unchanged except that it now reads the shared audio from one level up
os.makedirs(os.path.join(out, 'classic'), exist_ok=True)
n = page.count("'audio/' +")
assert n == 2, n
open(os.path.join(out, 'classic', 'index.html'), 'w', encoding='utf-8').write(page.replace("'audio/' +", "'../audio/' +"))
# ---- works without internet once downloaded: manifest, icons, service worker, and the list of every file to keep ----
import hashlib
from PIL import Image
for size in (192, 512):
    icon = Image.new('RGB', (size, size), (46, 42, 26))
    lens = Image.open(os.path.join(imgs, 'lens.webp')).convert('RGBA')
    lens.thumbnail((int(size * .8), int(size * .8)))
    icon.paste(lens, ((size - lens.width) // 2, (size - lens.height) // 2), lens)
    icon.save(os.path.join(out, 'assets', f'icon-{size}.png'))
json.dump({'name': 'السنية في التلاوة العملية', 'short_name': 'تلاوة', 'lang': 'ar', 'dir': 'rtl', 'start_url': './', 'scope': './',
           'display': 'standalone', 'background_color': '#2E2A1A', 'theme_color': '#2E2A1A',
           'icons': [{'src': f'assets/icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png'} for n in (192, 512)]},
          open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False)
lesson_text = open(os.path.join(out, 'lesson.html'), encoding='utf-8').read()
clips = sorted(set(re.findall(r'"(?:code|wasl|waqf)": "([A-Za-z0-9-]+)"', lesson_text)))
for c in clips:   # every clip the lessons name must exist, in this build or already on the site
    assert os.path.exists(os.path.join(out, 'audio', c + '.mp3')) or os.path.exists(os.path.join(AUD, c + '.mp3')), c
os.makedirs(os.path.join(out, 'audio'), exist_ok=True)
ayah_src = os.path.join(bookdir or '', 'minshawi-ayat', AYAH + '.mp3')
assert os.path.exists(ayah_src), 'the whole ayah is missing: ' + ayah_src
shutil.copy(ayah_src, os.path.join(out, MINSH))
assert 'everyayah' not in lesson_text.lower()
files = ['./', 'index.html', 'lesson.html', 'manifest.json'] + PAGES + sorted('assets/' + n for n in os.listdir(os.path.join(out, 'assets'))) + ['audio/' + c + '.mp3' for c in clips] + [MINSH]
version = hashlib.sha256((lesson_text + ''.join(open(os.path.join(out, f), encoding='utf-8').read() for f in ['index.html'] + PAGES) + ' '.join(files)).encode()).hexdigest()[:12]
open(os.path.join(out, 'sw.js'), 'w', encoding='utf-8').write(open(os.path.join(here, 'sw.js'), encoding='utf-8').read().replace('__VERSION__', version))
offline = open(os.path.join(here, 'offline.js'), encoding='utf-8').read().replace('__FILES__', json.dumps(files)).replace('__VERSION__', version)
HEAD = ('<link rel="manifest" href="manifest.json"><meta name="theme-color" content="#2E2A1A">'
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="تلاوة"><link rel="apple-touch-icon" href="assets/icon-192.png">')
for f in ('index.html', 'lesson.html'):
    t = open(os.path.join(out, f), encoding='utf-8').read()
    t = t.replace('</head>', HEAD + '</head>', 1).replace('</body>', '<script>' + offline + '</script></body>', 1)
    open(os.path.join(out, f), 'w', encoding='utf-8').write(t)
print('offline:', len(files), 'files, version', version)

for f in ['index.html', 'lesson.html'] + PAGES:
    assert '__' not in re.sub(r'__proto__', '', open(os.path.join(out, f), encoding='utf-8').read().split('<body>')[1]), f
print('built', out, {k: len(v['steps']) for k, v in chapters.items()})
