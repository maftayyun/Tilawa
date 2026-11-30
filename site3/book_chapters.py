"""The six chapters after الحروف السّاكنة, built from the book itself (her tables with her red letters, her rules word for word)
and her recordings that passed the speech check.

Reads (none of them are in git):
  course.json      prototype/course_map.py output: chapters, sections, rule paragraphs, tables, recordings per row
  red.json         the book's tables with her red letters (site/red_tables.py on the earlier branch)
  reader_list.csv  the approved reader list: what each recording says, her marked words in ⟦ ⟧
  asr.json         what speech recognition heard in each clip
  audio dir        the cut clips, one MP3 per code
Returns chapter dicts for build.py. Nothing Quranic is typed here: every word comes from the book's tables or the reader list.
"""
import csv, difflib, json, os, re, unicodedata

QMARKS = re.compile(r'[ً-ٰٟۖ-ۭ]')          # harakat, shadda, sukun, Quranic marks
STRIP = re.compile(r'[ً-ٰٟۖ-ۭـ‌-‏⁦-⁩*]')


def norm(s):
    """Letters only, in the spelling speech recognition writes."""
    s = unicodedata.normalize('NFC', (s or '').replace('\u0670', 'ا'))   # the small alif is read as an alif
    s = STRIP.sub('', s)
    for a, b in (('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ة', 'ه'), ('ى', 'ي'), ('ؤ', 'و'), ('ئ', 'ي'), ('ء', '')):
        s = s.replace(a, b)
    return re.sub(r'[^ء-ي ]', '', s)


def partial(target, heard):
    """Best match of target inside heard, 0..1 (spaces ignored, so joined words still match)."""
    t, h = target.replace(' ', ''), heard.replace(' ', '')
    if not t:
        return 0
    if t in h:
        return 1
    best = 0
    for i in range(0, max(1, len(h) - len(t) + 1)):
        best = max(best, difflib.SequenceMatcher(None, t, h[i:i + len(t)]).ratio())
    return best


def has_quran(s):
    return bool(QMARKS.search(s or ''))


def split_cell(html_cell):
    """A cell can hold a form and a note ('ٱلۡحَقۡقۡ     اهتزاز'): Quranic parts and plain notes, in order."""
    html_cell = re.sub(r'<span class="r">\s*\*\s*</span>|\*', '', html_cell)   # her footnote stars
    forms, notes = [], []
    for line in re.split(r'\n|\s/\s', html_cell):      # a line of the cell: the word, then how it is read
        parts = [p.strip() for p in re.split(r'\s{3,}', line) if p.strip()]
        q = [p for p in parts if has_quran(re.sub(r'<[^>]+>', '', p))]
        notes += [re.sub(r'<[^>]+>', '', p) for p in parts if not has_quran(re.sub(r'<[^>]+>', '', p))]
        if q:
            forms.append(' ← '.join(q))
    return forms, [n for n in notes if n not in ('*',)]


ACT = [('وصل', 'صِل', 'W'), ('وقف', 'قِف', 'Q'), ('الابتداء', 'ابدأ', 'B'), ('ابتداء', 'ابدأ', 'B')]


def act_of(header):
    h = re.sub(r'\s+', ' ', header)
    for key, label, mode in ACT:
        if h.startswith(key) or h.startswith('ال' + key):
            return label, mode
    return None, None


# her rule paragraphs: the book puts some of them under the neighbouring section, so a few are chosen by hand
RULES = {
    'TR-A': [('TR-A', 6), ('TR-A', 7)], 'TR-B': [('TR-B', 2), ('TR-B', 3)], 'TR-C': [('TR-C', 0)], 'TR-D': [('TR-D', 1)],
    'TR-E': [('TR-E', 0)], 'TR-F': [('TR-F', 0)], 'TR-G': [('TR-G', 0)], 'TR-H': [('TR-H', 0)], 'TR-I': [('TR-I', 0)],
    'TR-J': [('TR-J', 1), ('TR-J', 2)], 'TR-K': [('TR-K', 1)], 'TR-L': [('TR-L', 3)],
    'L3-C': [('L3-C', 1), ('L3-C', 2), ('L3-C', 3), ('L3-C', 4)], 'L3-D': [('L3-D', 2), ('L3-D', 3)],
    'L4-A': [('L4-A', 6), ('L4-A', 7)], 'L4-B': [('L4-B', 2), ('L4-B', 3)], 'L4-C': [('L4-D', 0), ('L4-D', 1)],
    'L4-D': [('L4-D', 4), ('L4-D', 5), ('L4-D', 6)], 'L4-E': [('L4-E', 2)],
    'L5-A': [('L5-A', 3), ('L5-A', 6), ('L5-A', 7)], 'L5-B': [('L5-B', 3), ('L5-B', 4)], 'L5-C': [('L5-C', 2), ('L5-C', 3)],
    'L5-D': [('L5-D', 1), ('L5-D', 2), ('L5-D', 3)], 'L5-E': [('L5-E', 2), ('L5-E', 5)], 'L5-F': [('L5-F', 2), ('L5-F', 3)],
    'MD-A': [('MD-A', 5), ('MD-A', 6), ('MD-A', 7)], 'MD-B': [('MD-B', 0), ('MD-B', 1)], 'MD-C': [('MD-C', 1)], 'MD-D': [('MD-D', 0)],
    'MD-E': [('MD-E', 0), ('MD-E', 1)], 'MD-F': [('MD-F', 2)], 'MD-G': [('MD-G', 1), ('MD-G', 2)], 'MD-H': [('MD-H', 1)],
    'MD-I': [('MD-I', 3), ('MD-I', 4), ('MD-I', 5), ('MD-J', 0)], 'MD-J': [('MD-J', 1), ('MD-J', 2)], 'MD-K': [('MD-K', 0)], 'MD-L': [('MD-L', 1)],
    'L6-A': [('L6-A', 1), ('L6-A', 2)], 'L6-B': [('L6-B', 1), ('L6-B', 2)], 'L6-C': [('L6-C', 7)],
    'L6-D': [('L6-D', 1), ('L6-D', 2), ('L6-D', 4)], 'L6-E': [('L6-E', 1)], 'L6-F': [('L6-F', 5)], 'L6-G': [('L6-G', 1)],
    'L6-H': [('L6-H', 0)], 'L6-I': [('L6-I', 0), ('L6-I', 1), ('L6-I', 2), ('L6-I', 3), ('L6-I', 4)],
}

# how each chapter opens, its short line on the index, and how it ends; the letters shown are single letters, not Quranic text
CHAPTERS = {
    'TR': {'id': 'tafkhim', 'focus': 'ط', 'desc': 'حروف تُفخّم دائمًا، وحروف تُرقّق دائمًا، وحروف تتغيّر حسب حركتها وحالة التلاوة.',
           'tags': ['انظر واستمع', 'تُفخّم أم تُرقّق؟', 'دورك'], 'sum': [('ص ض ط ظ', 'تُفخّم دائمًا'), ('ق غ خ، ر، ل', 'تتغيّر'), ('سائر الحروف', 'تُرقّق')]},
    'L3D': {'id': 'shadda', 'focus': 'قُّ', 'desc': 'الحرف المشدّد حرفان متماثلان: الأول ساكن، والثاني متحرك.',
            'tags': ['صِل وقِف', 'اسمع وميّز', 'دورك'], 'sum': [('الحرف المشدّد', 'حرفان'), ('نّ، مّ', 'الأول بزمن حركتين')]},
    'L4': {'id': 'muarra', 'focus': 'ن', 'desc': 'الحرف المعرّى: متى لا يُلفظ، ومتى يُلفظ، وبأيّ زمن.',
           'tags': ['صِل وقِف', 'اسمع وميّز', 'دورك'], 'sum': [('بحرف مشدّد', 'لا تُلفظ'), ('وقفًا', 'تُلفظ بالتّسكين')]},
    'L5': {'id': 'tanwin', 'focus': 'بٌ', 'desc': 'التنوين المتتابع والمتراكب: ماذا يُلفظ منه وصلًا، وماذا يُحذف وقفًا.',
           'tags': ['صِل وقِف', 'اسمع وميّز', 'دورك'], 'sum': [('وصلًا', 'حسب ما يليه'), ('وقفًا', 'يُحذف التنوين')]},
    'MD': {'id': 'madd', 'focus': 'آ', 'desc': 'الأصوات المدّيّة: حركتان، أو أربع، أو ست، أو لا تُلفظ، حسب إشارتها.',
           'tags': ['صِل وقِف', 'اسمع وميّز', 'دورك'], 'sum': [('بلا إشارة', 'حركتان'), ('إشارة المدّ', '٤ أو ٦ حركات')]},
    'L6': {'id': 'ibtida', 'focus': 'ٱ', 'desc': 'بأيّ حرف نبدأ اللفظ: متحرك، أو ساكن، أو مشدّد، أو همزة الوصل.',
           'tags': ['صِل وابدأ', 'اسمع وميّز', 'دورك'], 'sum': [('همزة الوصل', 'تُستبدل لفظًا'), ('المشدّد', 'نبدأ بالمتحرك منه')]},
}
# تُفخّم أم تُرقّق؟ only where the section says so plainly
TR_VERDICT = {'TR-A': 1, 'TR-B': 1, 'TR-D': 1, 'TR-E': 1, 'TR-F': 1, 'TR-G': 0, 'TR-K': 0}
MAX_ITEMS = 6


def build(course_json, red_json, reader_csv, asr_json, audio_dir, log=print):
    course = json.load(open(course_json, encoding='utf-8'))
    red = json.load(open(red_json, encoding='utf-8'))
    red_of = {json.dumps(t['plain'], ensure_ascii=False): t['html'] for t in red}
    reader = {r[0]: r[1] for r in csv.reader(open(reader_csv, encoding='utf-8-sig')) if r and r[0] != 'code'}
    heard = json.load(open(asr_json, encoding='utf-8')) if os.path.exists(asr_json) else {}
    SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}

    passed, failed = set(), []

    def check(code):
        """A clip is used only if speech recognition hears her marked words in it, and a stop or start clip ends or begins on them."""
        if code in passed:
            return True
        if not os.path.exists(os.path.join(audio_dir, code + '.mp3')) or code not in heard or code not in reader:
            return False
        marked = ' '.join(re.findall(r'⟦(.*?)⟧', reader[code]))
        h, t = norm(heard[code]), norm(marked)
        ok = partial(t, h) >= 0.8
        words_h, words_t = h.split(), t.split()
        if ok and code.endswith('-Q') and words_h and words_t:
            ok = partial(words_t[-1], ' '.join(words_h[-2:])) >= 0.75
        if ok and code.endswith('-B') and words_h and words_t:
            ok = partial(words_t[0], ' '.join(words_h[:2])) >= 0.75
        (passed.add(code) if ok else failed.append((code, marked, heard[code])))
        return ok

    def said(code):
        t = reader[code]
        if code.endswith('-Q'):
            t = t[:t.index('⟧') + 1]
        if code.endswith('-B'):
            t = t[t.index('⟦'):]
        return re.sub(r'⟦(.*?)⟧', r'<span class="hit">\1</span>', t)

    def quotes(sid):
        out = []
        for s2, k in RULES.get(sid, []):
            p = re.sub(r'^\s*(?:[اب-ده1-9]\s*[-–]|[-–])\s*', '', SEC[s2]['rule'][k]).strip()
            out.append(re.sub(r'\{([^}]*)\}', r'<span class="q">\1</span>', p))
        return out

    chapters = {}
    for ch in course['chapters']:
        if ch['id'] not in CHAPTERS:
            continue
        cfg = CHAPTERS[ch['id']]
        steps = [{'t': 'chapter'}, {'t': 'cover', 'focus': cfg['focus']}]
        hear_items, verdict_items, say = [], [], None
        for s in ch['sections']:
            sid = s['id']
            recs = [r for r in s['recs'] if r['reader'] == 'author' and check(r['code'])]
            items = []
            for ti, plain in enumerate(s['tables']):
                html_t = red_of.get(json.dumps(plain, ensure_ascii=False))
                if not html_t:
                    continue
                head, body = html_t[0], html_t[1:]
                grid = len(head) >= 4 and all(len(re.sub(r'<[^>]+>', '', r[0]).strip()) <= 12 and not has_quran(re.sub(r'<[^>]+>', '', r[0])) for r in body if r)
                for ri, row in enumerate(body, start=1):
                    rr = [r for r in recs if r.get('row') == [ti, ri]]
                    if grid:   # a letter and its words by column: each cell is its own example
                        letter = re.sub(r'<[^>]+>', '', row[0]).strip()
                        for ci, cell in enumerate(row[1:], start=1):
                            forms, notes = split_cell(cell)
                            if not forms:
                                continue
                            code = next((r['code'] for r in rr if any(partial(norm(re.sub(r'<[^>]+>', '', f)), norm(r['segment'] or '')) > .85 for f in forms[:1])), None)
                            acts = [{'label': 'استمع', 'cap': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', head[ci])), 'form': forms[0], 'code': code}]
                            if len(forms) > 1:
                                acts[0]['form'] = forms[0]
                                acts.append({'label': 'قِف', 'cap': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', head[ci])), 'form': '<br>'.join(forms), 'code': None})
                            items.append({'word': forms[0], 'label': f'{letter} · {re.sub(r"<[^>]+>", "", head[0])}', 'acts': acts, 'clips': bool(code), 'sid': sid})
                        continue
                    quran_cells = [(ci, c) for ci, c in enumerate(row) if has_quran(re.sub(r'<[^>]+>', '', c))]
                    if not quran_cells:
                        continue
                    wi, word_cell = quran_cells[0]
                    wforms, wnotes = split_cell(word_cell)
                    if not wforms:
                        continue
                    label = ' '.join(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', c)) for ci, c in enumerate(row) if ci != wi and not has_quran(re.sub(r'<[^>]+>', '', c)) and c.strip())
                    acts = []
                    for ci, cell in quran_cells[1:]:
                        forms, notes = split_cell(cell)
                        if not forms:
                            continue
                        lab, mode = act_of(re.sub(r'<[^>]+>', '', head[ci]) if ci < len(head) else '')
                        code = next((r['code'] for r in rr if mode and r['code'].endswith('-' + mode)), None)
                        acts.append({'label': lab or 'انظر', 'cap': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', head[ci] if ci < len(head) else '')).strip(),
                                     'form': '<br>'.join(forms), 'note': ' '.join(notes), 'code': code})   # her cell, line by line
                    # a recording with no column of its own plays on the word itself
                    rest = [r['code'] for r in rr if r['code'] not in {a['code'] for a in acts}]
                    if rest and not any(a['code'] for a in acts):
                        acts.insert(0, {'label': 'استمع', 'cap': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', head[wi] if wi < len(head) else '')).strip(), 'form': wforms[0], 'code': rest[0]})
                    if not acts:
                        acts = [{'label': 'استمع', 'cap': '', 'form': wforms[0], 'code': rest[0] if rest else None}]
                    items.append({'word': wforms[0], 'label': label, 'acts': acts, 'clips': any(a['code'] for a in acts), 'sid': sid})
            # sections without a table: her recordings with the words she marked
            if not items:
                for r in recs:
                    m = re.search(r'⟦(.*?)⟧', reader[r['code']])
                    if m:
                        items.append({'word': m.group(1), 'label': '', 'sid': sid, 'clips': True,
                                      'acts': [{'label': {'W': 'صِل', 'Q': 'قِف', 'B': 'ابدأ'}[r['code'][-1]], 'cap': '', 'form': m.group(1), 'code': r['code']}]})
            if not items:
                log('  no examples', sid)
                continue
            items.sort(key=lambda it: not it['clips'])
            shown = items[:MAX_ITEMS]
            for it in shown:
                for a in it['acts']:
                    if a.get('code'):
                        a['said'] = said(a['code'])
            title = re.sub(r'^(أولًا|ثانيًا|ثالثًا|رابعًا)\s*:?\s*', '', s['title'])
            title = re.sub(r'\s*\((?:مدّ|عارض|إدغام|إخفاء|إقلاب|إظهار)[^)]*\)', '', title)   # no classical names in our own titles
            title = re.sub(r'^الصلة (?:الصغرى|الكبرى):\s*', '', title)
            title = re.sub(r':\s*التسهيل$', '', title)
            steps.append({'t': 'rows', 'tag': title, 'quote': quotes(sid), 'items': [{k: it[k] for k in ('word', 'label', 'acts')} for it in shown]})
            # material for the questions: two forms of one row, each with her clip
            for it in items:
                with_clip = [a for a in it['acts'] if a.get('code') and a['label'] in ('صِل', 'قِف', 'ابدأ')]
                if len(with_clip) >= 1 and len([a for a in it['acts'] if a['label'] in ('صِل', 'قِف', 'ابدأ')]) >= 2:
                    opts = [a for a in it['acts'] if a['label'] in ('صِل', 'قِف', 'ابدأ')][:3]
                    for a in with_clip:
                        hear_items.append({'code': a['code'], 'options': [o['form'] for o in opts], 'correct': opts.index(a), 'said': said(a['code']), 'sid': sid})
                if sid in TR_VERDICT:
                    for a in it['acts']:
                        if a.get('code'):
                            verdict_items.append({'word': a['form'], 'code': a['code'], 'yes': bool(TR_VERDICT[sid]), 'said': said(a['code']), 'sid': sid})
                if not say:
                    q = next((a for a in it['acts'] if a.get('code') and a['code'][-1] in 'QB'), None)
                    if q:
                        say = {'t': 'say', 'tag': 'دورك: اقرأها كما قرأتها', 'word': q['form'], 'code': q['code']}
        # questions: spread across sections, one each in turn, at most 6
        def spread(pool, n):
            by = {}
            for x in pool:
                by.setdefault(x['sid'], []).append(x)
            out, k = [], 0
            while len(out) < n and any(k < len(v) for v in by.values()):
                for v in by.values():
                    if k < len(v) and len(out) < n:
                        out.append(v[k])
                k += 1
            return out
        if ch['id'] == 'TR' and verdict_items:
            steps.append({'t': 'verdict', 'items': spread(verdict_items, 6)})
        elif hear_items:
            steps.append({'t': 'hear', 'items': spread(hear_items, 6)})
        if say:
            steps.append(say)
        steps.append({'t': 'end'})
        title = re.sub(r'^الدرس \S+:\s*', '', ch['title'])
        title = {'التفخيم (تسمين الحرف) أو الترقيق (تنحيف الحرف)': 'التفخيم أو الترقيق', 'الحروف السّاكنة والمشدّدة': 'الحروف المشدّدة'}.get(title, title)
        chapters[cfg['id']] = {'title': title, 'steps': steps, 'sumText': [{'label': a, 'text': b} for a, b in cfg['sum']],
                               'desc': cfg['desc'], 'tags': cfg['tags'], 'book': ch['id']}
        n_clips = len({a['code'] for st in steps if st['t'] == 'rows' for it in st['items'] for a in it['acts'] if a.get('code')})
        log(f"  {cfg['id']}: {len(steps)} steps, {n_clips} of her clips")
    return chapters, sorted(passed), failed
