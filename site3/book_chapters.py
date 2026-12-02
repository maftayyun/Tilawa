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


def is_quran(s):
    """Quranic text carries marks on many of its letters; a label in her table has none or one (a shadda in «المديّ»)."""
    letters = len(re.findall(r'[\u0621-\u064a\u0671]', s or ''))
    marks = len(re.findall(r'[\u064b-\u0652\u0670\u06e1]', s or ''))
    return letters > 0 and marks >= max(1, letters * 0.3)


def has_quran(s):
    return bool(QMARKS.search(s or ''))


def split_cell(html_cell):
    """A cell can hold a form and a note ('ٱلۡحَقۡقۡ     اهتزاز'): Quranic parts and plain notes, in order."""
    html_cell = re.sub(r'<span class="r">\s*\*\s*</span>|\*', '', html_cell)   # her footnote stars
    forms, notes = [], []
    for line in re.split(r'\n|\s/\s', html_cell):      # a line of the cell: the word, then how it is read
        parts = []
        for p in (p.strip() for p in re.split(r'\s{3,}', line) if p.strip()):
            sub = [x.strip() for x in re.split(r'\s{2}', p) if x.strip()]
            # 'تَنقُصُ  تَنقُصۡ': the word and its stop form, two spaces apart
            parts += sub if len(sub) == 2 and norm(re.sub(r'<[^>]+>', '', sub[0])) == norm(re.sub(r'<[^>]+>', '', sub[1])) else [p]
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
MAX_ITEMS = 8
NUMS = re.compile(r'[٠-٩\d]+')


def words_of(html):
    """Normalized words of a form, without ayah numbers or arrows."""
    t = re.sub(r'<[^>]+>', '', html).replace('←', ' ')   # the book writes the red letter as its own span, inside the word
    return [w for w in norm(NUMS.sub(' ', t)).split() if w]


def contains(seq, sub):
    return bool(sub) and any(seq[i:i + len(sub)] == sub for i in range(len(seq) - len(sub) + 1))


def build(course_json, red_json, reader_csv, asr_json, audio_dir, minsh_said=None, minsh_asr=None, minsh_dir=None, log=print, minsh_pass=None,
          new_said=None, new_asr=None, new_dir=None, new_pass=None):
    course = json.load(open(course_json, encoding='utf-8'))
    red = json.load(open(red_json, encoding='utf-8'))
    red_of = {json.dumps(t['plain'], ensure_ascii=False): t['html'] for t in red}
    # every clip's text: her reader list, or the words cut from al-Minshawi's ayah; the target in ⟦ ⟧
    text = {r[0]: r[1] for r in csv.reader(open(reader_csv, encoding='utf-8-sig')) if r and r[0] != 'code'}
    ayah = {c: re.sub(r'[⟦⟧]', '', t) for c, t in text.items()}
    who = {c: 'author' for c in text}
    heard = json.load(open(asr_json, encoding='utf-8')) if os.path.exists(asr_json) else {}
    folder = {c: audio_dir for c in text}
    if minsh_said and os.path.exists(minsh_said):
        for r in csv.DictReader(open(minsh_said, encoding='utf-8')):
            text[r['code']], ayah[r['code']], who[r['code']], folder[r['code']] = r['text'], r['context'], 'minshawi', minsh_dir
        heard.update(json.load(open(minsh_asr, encoding='utf-8')) if minsh_asr and os.path.exists(minsh_asr) else {})
    # al-Minshawi's new cuts (site3/minshawi_new.py) for codes that still use a temporary recording: MN-<code>.
    # A card takes MN-<code> when it passes the speech check, and keeps the temporary recording otherwise.
    if new_said and os.path.exists(new_said):
        for r in csv.DictReader(open(new_said, encoding='utf-8')):
            text[r['code']], ayah[r['code']], who[r['code']], folder[r['code']] = r['text'], r['context'], 'minshawi', new_dir
        heard.update(json.load(open(new_asr, encoding='utf-8')) if new_asr and os.path.exists(new_asr) else {})
    SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}

    passed, failed = set(), []
    # al-Minshawi's verdicts as recorded on 30 Nov (one code per line): speech recognition does not give exactly the same
    # result twice, so a rebuild keeps the cards the author is reviewing. Without the file, his clips are checked afresh.
    pinned = set(open(minsh_pass, encoding='utf-8').read().split()) if minsh_pass and os.path.exists(minsh_pass) else None
    pinned_new = set(open(new_pass, encoding='utf-8').read().split()) if new_pass and os.path.exists(new_pass) else None

    def check(code):
        """Used only if speech recognition hears the target words in the clip; a stop clip must end on them, a start clip begin on them."""
        if code in passed:
            return True
        if code not in text or not os.path.exists(os.path.join(folder[code], code + '.mp3')) or code not in heard:
            return False
        pin = pinned_new if code.startswith('MN-') else pinned
        if pin is not None and who.get(code) == 'minshawi':
            ok = code in pin
            (passed.add(code) if ok else failed.append((code, ' '.join(re.findall(r'⟦(.*?)⟧', text[code])), heard[code])))
            return ok
        marked = ' '.join(re.findall(r'⟦(.*?)⟧', text[code]))
        h, t = norm(heard[code]), norm(marked)
        ok = partial(t, h) >= 0.8
        wh, wt = h.split(), t.split()
        if ok and code.endswith('-Q') and wh and wt:
            ok = partial(wt[-1], ' '.join(wh[-2:])) >= 0.75
        if ok and code.endswith('-B') and wh and wt:
            ok = partial(wt[0], ' '.join(wh[:2])) >= 0.75
        (passed.add(code) if ok else failed.append((code, marked, heard[code])))
        return ok

    def said(code):
        t = text[code]
        if who[code] == 'author':
            if code.endswith('-Q'):
                t = t[:t.index('⟧') + 1]
            if code.endswith('-B'):
                t = t[t.index('⟦'):]
        return re.sub(r'⟦(.*?)⟧', r'<span class="hit">\1</span>', t)

    def marked(code):
        return ' '.join(re.findall(r'⟦(.*?)⟧', text[code]))

    def quotes(sid):
        out = []
        for s2, k in RULES.get(sid, []):
            p = re.sub(r'^\s*(?:[اب-ده1-9]\s*[-–]|[-–])\s*', '', SEC[s2]['rule'][k]).strip()
            out.append(re.sub(r'\{([^}]*)\}', r'<span class="q">\1</span>', p))
        return out

    def plain(h):
        return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h or '')).strip()

    def candidates(s):
        """Every example the book's tables give for this section: the word as written, and her written forms by column."""
        out = []
        for plain_t in s['tables']:
            html_t = red_of.get(json.dumps(plain_t, ensure_ascii=False))
            if not html_t:
                continue
            head, body = html_t[0], html_t[1:]
            grid = len(head) >= 4 and all(len(plain(r[0])) <= 12 and not has_quran(plain(r[0])) for r in body if r)
            for row in body:
                if grid:
                    letter = plain(row[0])
                    for ci, cell in enumerate(row[1:], start=1):
                        forms, notes = split_cell(cell)
                        if forms:
                            out.append({'word': forms[0], 'label': f'{letter} · {plain(head[0])}', 'cols': [], 'cap': plain(head[ci])})
                    continue
                # the word is the first cell that holds Quranic text; label cells are plain text (a shadda alone does not make text Quranic)
                qc = [(ci, c) for ci, c in enumerate(row) if is_quran(plain(c))]
                if not qc:
                    continue
                wi, wcell = qc[0]
                hd = lambda ci: plain(head[ci]) if ci < len(head) else ''
                if act_of(hd(wi))[1] and any(act_of(hd(ci))[1] for ci, _ in qc[1:]):
                    continue    # each column holds its own example (وصلًا في نفس الكلمة | مع الكلمة التالية | وقفًا): not one word's forms
                wforms, wnotes = split_cell(wcell)
                if not wforms:
                    continue
                flat = lambda h: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()   # the red letter is a span inside its word
                label = ' '.join(flat(c) for ci, c in enumerate(row) if ci != wi and c.strip() and ci not in dict(qc))
                cols = []
                for ci, cell in qc[1:]:
                    forms, notes = split_cell(cell)
                    if forms:
                        lab, mode = act_of(plain(head[ci]) if ci < len(head) else '')
                        cols.append({'label': lab or 'انظر', 'mode': mode, 'cap': plain(head[ci]) if ci < len(head) else '', 'form': '<br>'.join(forms), 'note': ' '.join(notes)})
                out.append({'word': wforms[0], 'label': label, 'cols': cols, 'cap': plain(head[wi]) if wi < len(head) else ''})
        return out

    def fits(code, cand):
        """The card's word is exactly the clip's target words (a stop may name the first of them, a start the last), in the clip's ayah."""
        m, c, ctx = words_of(marked(code)), words_of(cand['word'].split('←')[0]), words_of(ayah[code])
        same = m == c or (code.endswith('-Q') and c[:len(m)] == m) or (code.endswith('-B') and c[-len(m):] == m)
        # a stop card's cell can hold the stop form after the word ('تنقص  تنقصۡ'): then only the word itself must be in the ayah
        dup = code.endswith('-Q') and c == m + m
        return same and contains(ctx, m if dup else c)

    chapters = {}
    for ch in course['chapters']:
        if ch['id'] not in CHAPTERS:
            continue
        cfg = CHAPTERS[ch['id']]
        steps = [{'t': 'chapter'}, {'t': 'cover', 'focus': cfg['focus']}]
        hear_items, verdict_items, say = [], [], None
        for s in ch['sections']:
            sid = s['id']
            cands = candidates(s)
            items, used = [], {}
            for code in s['codes']:
                code = 'MN-' + code if check('MN-' + code) else code
                if not check(code):
                    continue
                mode = code[-1]
                by = ' · بصوت المنشاوي' if who[code] == 'minshawi' else ''
                cand = next((k for k, c in enumerate(cands) if fits(code, c)), None)
                if cand is not None:
                    if cand not in used:
                        c = cands[cand]
                        acts = [dict(a, code=None) for a in c['cols']]
                        used[cand] = len(items)
                        items.append({'word': c['word'], 'label': c['label'], 'acts': acts, 'sid': sid, 'wcap': c['cap']})
                    it = items[used[cand]]
                    slot = next((a for a in it['acts'] if a['mode'] == mode and not a['code']), None)
                    if slot:
                        slot['code'], slot['said'], slot['cap'] = code, said(code), slot['cap'] + by
                    else:   # her clip of the word itself
                        lab = {'W': 'صِل', 'Q': 'قِف', 'B': 'ابدأ'}[mode] if any(a['mode'] for a in it['acts']) else 'استمع'
                        it['acts'].insert(0, {'label': lab, 'mode': mode, 'cap': (it['wcap'] or '') + by, 'form': it['word'], 'note': '', 'code': code, 'said': said(code)})
                else:       # no table row for this example: her marked words and their ayah, as the approved list gives them
                    m = marked(code)
                    if os.environ.get('TILAWA_DEBUG'):
                        near = sorted(((difflib.SequenceMatcher(None, ' '.join(words_of(m)), ' '.join(words_of(c['word'].split('←')[0]))).ratio(), k) for k, c in enumerate(cands)), reverse=True)[:2]
                        log('  NOROW', sid, code, '|', m, '|', ' || '.join(f"{r:.2f} {plain(cands[k]['word'])} [{len(cands[k]['cols'])} cols]" for r, k in near), '| ctx ok:', [contains(words_of(ayah[code]), words_of(cands[k]['word'].split('←')[0])) for _, k in near])
                    items.append({'word': m, 'label': '', 'sid': sid, 'wcap': '',
                                  'acts': [{'label': {'W': 'صِل', 'Q': 'قِف', 'B': 'ابدأ'}[mode], 'mode': mode, 'cap': by.strip(' ·'), 'form': m, 'note': '', 'code': code, 'said': said(code)}]})
            # the book's examples without a recording, after those with one
            for k, c in enumerate(cands):
                if k not in used and len(items) < MAX_ITEMS:
                    items.append({'word': c['word'], 'label': c['label'], 'sid': sid, 'wcap': c['cap'],
                                  'acts': [dict(a, code=None) for a in c['cols']] or [{'label': 'انظر', 'mode': None, 'cap': c['cap'], 'form': c['word'], 'note': '', 'code': None}]})
            if not items:
                log('  no examples', sid)
                continue
            with_clip = [it for it in items if any(a.get('code') for a in it['acts'])]
            shown = with_clip + [it for it in items if it not in with_clip][:max(0, MAX_ITEMS - len(with_clip))]   # every card with a clip is shown
            title = re.sub(r'^(أولًا|ثانيًا|ثالثًا|رابعًا)\s*:?\s*', '', s['title'])
            title = re.sub(r'\s*\((?:مدّ|عارض|إدغام|إخفاء|إقلاب|إظهار)[^)]*\)', '', title)   # no classical names in our own titles
            title = re.sub(r'^الصلة (?:الصغرى|الكبرى):\s*', '', title)
            title = re.sub(r':\s*التسهيل$', '', title)
            steps.append({'t': 'rows', 'tag': title, 'quote': quotes(sid), 'items': [{k: it[k] for k in ('word', 'label', 'acts')} for it in shown]})
            for it in shown:
                labeled = [a for a in it['acts'] if a.get('mode') and a['label'] in ('صِل', 'قِف', 'ابدأ')]
                if len({a['mode'] for a in labeled}) >= 2:
                    for a in labeled:
                        if a.get('code'):
                            hear_items.append({'code': a['code'], 'options': [o['form'] for o in labeled], 'correct': labeled.index(a), 'said': a['said'], 'sid': sid})
                if sid in TR_VERDICT:
                    for a in it['acts']:
                        if a.get('code'):
                            verdict_items.append({'word': it['word'], 'code': a['code'], 'yes': bool(TR_VERDICT[sid]), 'said': a['said'], 'sid': sid})
                if not say:
                    q = next((a for a in it['acts'] if a.get('code') and a['code'][-1] in 'QB' and who[a['code']] == 'author'), None)
                    if q:
                        say = {'t': 'say', 'tag': 'دورك: اقرأها كما قرأتها', 'word': q['form'].split('←')[0].strip(), 'code': q['code']}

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
        used_codes = {a['code'] for st in steps if st['t'] == 'rows' for it in st['items'] for a in it['acts'] if a.get('code')}
        log(f"  {cfg['id']}: {len(steps)} steps, {sum(who[c] == 'author' for c in used_codes)} of her clips, {sum(who[c] == 'minshawi' for c in used_codes)} of al-Minshawi's")

    # al-Minshawi's clips in the first three chapters are placed by build.py; check them here too
    for ch in course['chapters']:
        if ch['id'] not in CHAPTERS:
            for sec in ch['sections']:
                for code in sec['codes']:
                    if who.get(code) == 'minshawi':
                        check(code)
                    if 'MN-' + code in text:
                        check('MN-' + code)

    # the gate: every card with a clip shows exactly the clip's words, from the clip's ayah
    bad = []
    for cid, c in chapters.items():
        for st in c['steps']:
            for it in st.get('items', []):
                for a in it.get('acts', []):
                    if a.get('code') and not (fits(a['code'], {'word': it['word']}) or words_of(it['word']) == words_of(marked(a['code']))):
                        bad.append((cid, a['code'], plain(it['word']), marked(a['code'])))
    if bad:
        raise SystemExit('cards that do not match their clip:\n' + '\n'.join(map(str, bad)))
    return chapters, sorted(passed), failed, folder, who
