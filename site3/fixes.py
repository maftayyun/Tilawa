"""Fixes from the author's second review (her notes in the review PDF's form fields), approved by Dr. Ayman on 2 Dec 2026.

Runs on the built chapters, after book_chapters.py and the hand-built chapters. Each fix asserts that it found what it
changes, so a rebuild stops if the data moves. Her sentences are read from her notes (her_notes.json: the PDF's form
fields, name -> text, not in git) and quoted word for word; nothing Quranic is typed here.
"""
import json, re, unicodedata


def clean(t):
    """Her note as she typed it, minus the form's line breaks and the stray «ز» (the «.» key on an Arabic keyboard)."""
    t = re.sub(r'[\r\n]+', '\n', t or '').strip()
    return re.sub(r'\s*ز\s*(?=\n|$)', '', t).strip()


def between_dashes(t):
    """The sentence she put between dashes: «... -واو المدية في قدروا لا تلفظ إذا اتصلت بهمزة الوصل-»."""
    m = re.search(r'-\s*([^-]+?)\s*-\s*$', t.strip())
    assert m, t
    return m.group(1).strip()


# The UI font (Readex Pro) has no glyphs for these Quranic marks (e.g. «ۡ», «ۛ», «ࣱ»), so a word that carries one, in a
# label, caption, tag, note or quoted rule, draws as empty boxes unless it is in the Quranic font (.q, Amiri Quran).
QMARK = re.compile('[ؐ-ؚٗ-ٟۖ-ۭ࣓-ࣿ]')
QWORD = re.compile('[ؐ-ؚء-غـ-ٰٟ-ۓە-ۭ࣓-ࣿ]+')
UI_KEYS = {'cap', 'label', 'note', 'quote', 'tag', 'why', 'text', 'title'}


def quran_font(h):
    """Each word with such a mark, outside an existing <span class="q">, goes into <span class="q">; the text is unchanged."""
    out, depth = [], 0
    for tok in re.split(r'(<[^>]+>)', h):
        if tok.startswith('<'):
            if tok.startswith('<span') and (depth or re.search(r'class="[^"]*\bq\b', tok)):
                depth += 1
            elif tok == '</span>' and depth:
                depth -= 1
            out.append(tok)
        elif depth:
            out.append(tok)
        else:
            out.append(QWORD.sub(lambda m: f'<span class="q">{m.group(0)}</span>' if QMARK.search(m.group(0)) else m.group(0), tok))
    return ''.join(out)


def quran_font_all(chapters):
    n = 0

    def walk(o, key):
        nonlocal n
        items = o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()
        for k, v in list(items):
            kk = k if isinstance(o, dict) else key
            if isinstance(v, str):
                if kk in UI_KEYS:
                    w = quran_font(v)
                    if w != v:
                        o[k] = w; n += 1
            else:
                walk(v, kk)
    walk(chapters, None)
    return n


def apply(chapters, notes, log=print, course=None):
    N = {k: clean(v) for k, v in notes.items()}
    done = []

    def strings(obj, fn):
        """Apply fn to every string in obj (in place); return how many changed."""
        n = 0
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, str):
                    w = fn(v, k)
                    if w != v:
                        obj[k] = w; n += 1
                else:
                    n += strings(v, fn)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                if isinstance(v, str):
                    w = fn(v, None)
                    if w != v:
                        obj[i] = w; n += 1
                else:
                    n += strings(v, fn)
        return n

    def sub(ch_ids, pattern, repl, expect=None, keys=None):
        n = 0
        for c in ch_ids:
            n += strings(chapters[c]['steps'], lambda v, k: re.sub(pattern, repl, v) if (keys is None or k in keys) else v)
        assert n and (expect is None or n == expect), (pattern, n, expect)
        return n

    def step(ch, pred):
        found = [st for st in chapters[ch]['steps'] if pred(st)]
        assert len(found) == 1, (ch, len(found))
        return found[0]

    def plain(h):
        return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h or '')).strip()

    def card(st, code):
        found = [it for it in st['items'] if any(a.get('code') == code or a.get('code') == 'MN-' + code for a in it.get('acts', []))]
        assert len(found) == 1, (code, len(found))
        return found[0]

    def act(it, code):
        return next(a for a in it['acts'] if a.get('code') in (code, 'MN-' + code))

    def rows_of(ch, sid_codes):
        return step(ch, lambda st: st['t'] == 'rows' and any((a.get('code') or '') and a['code'].replace('MN-', '').startswith(sid_codes)
                                                             for it in st['items'] for a in it.get('acts', [])))

    # ---- across the chapters ----
    # her row 387: «قم بإلغاء (كما سبقت الإشارة) هنا وأينما وردت في التمارين كلها»
    done.append(('row 387', sub(chapters, r'،?\s*كما سبقت الإشارة', '')))
    # her rows 828-834: «احذف جملة (قولا واحدا)»
    done.append(('rows 828-834', sub(['ibtida'], r'\s*قولً?ا\s*واحدً?ا', '')))
    # her row 32: «احذف كلمة -واحدة- من قاعدة الاجابة لتصبح -حركة + بعض حركة-», applied wherever the phrase appears
    done.append(('row 32', sub(chapters, r'حركة واحدة\s*\+\s*بعض حركة', 'حركة + بعض حركة')))
    # her rows 465 on: «في الجواب قم بحذف (تلفظ ا) ... (تضاف ا) من هذا المثال وباقي الأمثلة المتشابهة في الباب»
    done.append(('rows 465-541', sub(['tanwin'], r'(?:←\s*)?(?:تُ?لفظ|تضاف)\s+(?:<span class="r">)?ا(?:</span>)?\s+(?=بزمن)', '')))
    # Dr. Ayman, 2 Dec: remove every asterisk (her footnote marks) from captions and rules
    done.append(('asterisks', sub(chapters, r'\s*\*\s*', ' ')))
    strings({c: chapters[c]['steps'] for c in chapters}, lambda v, k: re.sub(r' {2,}', ' ', v).replace(' :', ':').strip() if k in ('quote', 'cap', 'label', 'note', None) else v)

    # ---- التفخيم أو الترقيق ----
    tj = step('tafkhim', lambda st: st['t'] == 'rows' and any(a.get('code') == 'TR-J-02-B' for it in st['items'] for a in it['acts']))
    # her row 175: «تفخم أوترقق هو الراجح في رواية حفص»
    ti = rows_of('tafkhim', 'TR-I')
    a = act(card(ti, 'TR-I-03a-Q'), 'TR-I-03a-Q')
    words = N['note_175'].replace('أوترقق', 'أو ترقق').split(' هو ')[0]
    assert a['cap'].startswith('تفخّم(ر)'), a['cap']
    a['cap'] = words; done.append(('row 175', 1))
    # her row 181: «عند الابتداء»: the card already carries it, as its condition line
    assert card(tj, 'TR-J-02-B')['label'] == N['note_181']
    # her rows 185 and 187: a sentence added to the answer
    for code, note in (('TR-J-06-W', 'note_185'), ('TR-J-08-W', 'note_187')):
        a = act(card(tj, code), code)
        a['note'] = ((a.get('note') or '') + ' ' + between_dashes(N[note])).strip(); done.append((note, 1))
    # her row 188: keep five examples of the letters that are always thin, delete the rest, and add her rule
    tk = step('tafkhim', lambda st: st['t'] == 'rows' and any((a.get('code') or '').replace('MN-', '').startswith('TR-K') for it in st['items'] for a in it['acts']))
    keep = [it for it in tk['items'] if any(a.get('code') for a in it['acts'])]
    assert len(keep) == 5, len(keep)
    tk['items'] = keep
    tk['quote'] = tk['quote'] + [between_dashes(N['note_188'])]; done.append(('row 188', 1))

    # ---- الحروف المشدّدة ----
    # her row 321: «أكمل السؤال والقاعدة ب : عدا الميم والنون المشددتان»
    sh = step('shadda', lambda st: st['t'] == 'rows' and any(q.startswith('وقفًا على الحرف المشدد') for q in st.get('quote', [])))
    k = next(i for i, q in enumerate(sh['quote']) if q.startswith('وقفًا على الحرف المشدد'))
    add = N['note_321'].split(':', 1)[1].strip()
    sh['quote'][k] = re.sub(r'\s*:\s*$', '', sh['quote'][k]) + '، ' + add + ':'; done.append(('row 321', 1))

    # ---- الحروف المعرّاة ----
    # one card holds three examples in one book row: keep only its own (the first line of each answer)
    ma = rows_of('muarra', 'L4-A')
    multi = [it for it in ma['items'] if any('<br>' in (a.get('form') or '') for a in it['acts'])]
    assert len(multi) == 1, len(multi)
    for a in multi[0]['acts']:
        a['form'] = a['form'].split('<br>')[0]
    done.append(('three examples', 1))
    # her row 449: «قم بإضافة (معرّاة) في نهاية العنوان الرئيسي»: the book's title, with her word
    # (the site's title already says المعرّاة; nothing to add)

    # ---- الحروف المنوّنة ----
    # her row 502: «احذف (=ا) من الإجابة»
    tw = rows_of('tanwin', 'L5-C')
    a = act(card(tw, 'L5-C-04-Q'), 'L5-C-04-Q')
    a['form'], n = re.subn(r'\s*=\s*(?:<span class="r">)?ا(?:</span>)?\s*$', '', a['form'])
    assert n == 1, a['form']; done.append(('row 502', 1))

    # ---- الأصوات المدّيّة ----
    # her row 626: before rule 5, her wasl rule; then her waqf rule in place of the book's
    md = rows_of('madd', 'MD-D')
    b = N['add_b_626'].split('\n')
    wasl = re.sub(r'^.*?القاعدة:\s*-?\s*', '', b[0]).strip()
    waqf = re.sub(r'^.*?تليها:\s*', '', b[1]).strip()
    assert wasl.startswith('وصلًا') and waqf.startswith('وقفا'), (wasl, waqf)
    assert len(md['quote']) == 1 and md['quote'][0].startswith('يلفظ الحرف(واو)'), md['quote']
    md['quote'] = [wasl, re.sub(r'\s*:\s*$', ':', waqf)]; done.append(('row 626', 1))
    # Dr. Ayman, 2 Dec: الصلة الكبرى right after الصلة الصغرى
    st = chapters['madd']['steps']
    small = next(i for i, s in enumerate(st) if s['t'] == 'rows' and any('الصغرى' in q for q in s.get('quote', [])))
    big = next(i for i, s in enumerate(st) if s['t'] == 'rows' and any('كبرى' in q for q in s.get('quote', [])))
    assert big > small + 1, (small, big)
    st.insert(small + 1, st.pop(big)); done.append(('الكبرى after الصغرى', 1))

    # ---- الابتداء ----
    # her row 798: the four verbs' rule, changed from the book
    four = N['note_798'].split('\n')
    rule = next(l for l in four if l.startswith('تُستبدل'))
    v4 = step('ibtida', lambda st: st['t'] == 'rows' and any(q.startswith('تُستبدل همزة الوصل(ٱ)في هذه الأفعال') for q in st.get('quote', [])))
    k = next(i for i, q in enumerate(v4['quote']) if q.startswith('تُستبدل همزة الوصل(ٱ)في هذه الأفعال'))
    # her row 794: «قاعدة وصلاً، همزة الوصل لا تلفظ في الأفعال الأربعة (...)», which fell out of the book
    w4 = re.sub(r'^قاعدة\s*', '', N['note_794'].split('\n')[0]).strip()
    v4['quote'][k:k + 1] = [rule + ':', w4 + '.']
    n = 0
    for it in v4['items']:
        for a in it['acts']:
            if a.get('mode') == 'W':
                a['cap'] = w4 + (' · بصوت المنشاوي' if 'المنشاوي' in (a.get('cap') or '') else ''); n += 1
    assert n, 'no wasl cards for the four verbs'
    done.append(('rows 794-801', n))
    # her row 802: «استبدل القاعدة ب قاعدة: وصلاً، همزة الوصل لا تلفظ» on the wasl cards of the next two sections
    w = N['note_802'].split('قاعدة:')[-1].strip()
    n = 0
    for st in chapters['ibtida']['steps']:
        if st['t'] == 'rows' and any((a.get('code') or '').replace('MN-', '')[:4] in ('L6-G', 'L6-H') for it in st['items'] for a in it['acts']):
            for it in st['items']:
                for a in it['acts']:
                    if a.get('mode') == 'W':
                        a['cap'] = w + (' · بصوت المنشاوي' if 'المنشاوي' in (a.get('cap') or '') else ''); n += 1
    assert n >= 2, n; done.append(('rows 802-815', n))
    # a card with the book's wording, not the mushaf's: its example is the coded card beside it (List v3)
    h = rows_of('ibtida', 'L6-H')
    coded = [[w for w in plain(it['word']).split()] for it in h['items'] if any(a.get('code') for a in it['acts'])]
    drop = [it for it in h['items'] if not any(a.get('code') for a in it['acts'])
            and any(len(c) == len(plain(it['word']).split()) and c[:-1] == plain(it['word']).split()[:-1] and c[-1].startswith(plain(it['word']).split()[-1]) for c in coded)]
    assert len(drop) == 1, len(drop)
    h['items'].remove(drop[0]); done.append(('book wording', 1))
    # the rule line of the start cards: the missing space after «وتُلفظ»
    done.append(('space', sub(['ibtida'], r'وتُلفظ(?=[^\s])', 'وتُلفظ ', keys=('quote', None))))

    if course:
        third_review(chapters, N, course, done, step, card, act, rows_of, plain)

    # ---- independent review of 6 Dec (Dr. Ayman: «موافق على هذا») ----
    # MD-C-02: the card's word comes from the book's row (al-Qalam 15) with that ayah's number «١٥» at its end, but its
    # clips are from al-An'am 25. Only the number goes: the word stays as the data has it, nothing is retyped.
    it = card(rows_of('madd', 'MD-C'), 'MD-C-02-W')
    num = re.compile(r'\s*[٠-٩]+$')
    n = 0
    for o, k in [(it, 'word')] + [(a, 'form') for a in it['acts']]:
        new, hit = num.subn('', o.get(k) or '')
        if hit:
            o[k] = new; n += 1
    assert n == 2 and not num.search(plain(it['word'])), (n, it['word'])   # the word and its joined form
    heard = re.search(r'<span class="hit">(.*?)</span>', act(it, 'MD-C-02-W')['said']).group(1)
    assert plain(it['word']) == plain(heard), (it['word'], heard)       # now exactly the words of its clip
    done.append(('MD-C-02 ayah number', n))
    done.append(('Quranic marks in the Quranic font', quran_font_all(chapters)))
    for what, n in done:
        log(f'  fix {what}: {n}')
    return done


def third_review(chapters, N, course, done, step, card, act, rows_of, plain):
    """Third review (Dec 2026): the review page's fixes that the book's own tables answer. Every word comes from the
    book (course.json) or her notes; nothing Quranic is typed here."""
    secs = {s['id']: s for ch in course['chapters'] for s in ch.get('sections', [])}
    flat = lambda t: unicodedata.normalize('NFD', re.sub(r'[\s*ـ]', '', plain(t)))   # NFD: shadda and kasra in one order
    voice = lambda a: ' · بصوت المنشاوي' if 'المنشاوي' in (a.get('cap') or '') else ''

    # lam of Allah: her verdict words «تُفخّم» / «تُرقّق» and the book's condition on every card (review rows 180-187)
    tj = rows_of('tafkhim', 'TR-J')
    verdict = {}
    for tb in secs['TR-J']['tables']:
        v = 'تُفخّم' if tb[0][1].startswith('يفخّم') else 'تُرقّق'
        for cond, w in tb[1:]:
            verdict[flat(w)] = (v, re.sub(r'^-\s*', '', cond).strip())
    loose = [it for it in tj['items'] if not any(a.get('code') for a in it['acts'])]
    n = 0
    for it in list(tj['items']):
        coded = [a for a in it['acts'] if a.get('code')]
        if not coded:
            continue
        key = flat(it['word'])
        if key not in verdict:   # the start card: the book's row is the loose card whose first word is this one
            m = [x for x in loose if flat(x['word']).startswith(key)]
            assert len(m) == 1, (it['word'], len(m))
            key = flat(m[0]['word']); it['word'] = m[0]['word']; tj['items'].remove(m[0])
        v, cond = verdict[key]
        it['label'] = it.get('label') or cond
        for a in coded:
            a['cap'] = v + voice(a); n += 1
            if a['mode'] == 'W':
                a['label'] = 'استمع'   # as on the other lam cards
    assert n >= 7, n
    done.append(('lam verdicts', n))

    # heavy letters: the condition line on the three cards that lack it (rows 128, 129, 133)
    ta = rows_of('tafkhim', 'TR-A')
    tbl = secs['TR-A']['tables'][0]
    where = {flat(cell): (row[0], tbl[0][j]) for row in tbl[1:] for j, cell in enumerate(row) if j}
    recs = {r['code']: r for r in secs['TR-A']['recs']}
    sib = next(a for it in ta['items'] for a in it['acts'] if a.get('mode') == 'W' and a['label'] != 'صِل')
    n = 0
    for it in ta['items']:
        if it.get('label'):
            continue
        a = next(a for a in it['acts'] if a.get('code'))
        was = re.search(r'بدل\s+(\S+)\s+\(', recs[a['code'].replace('MN-', '')].get('note', ''))
        letter, col = where[flat(was.group(1) if was else it['word'])]
        it['label'] = f'{letter} · {tbl[0][0]}'
        a['label'] = sib['label']; a['cap'] = col + voice(a); n += 1
    assert n == 3, n
    done.append(('heavy-letter conditions', n))

    # stop cards with no stop form: the word and its stop form from the book's cell (TR-B-06, TR-B-07, TR-I-08)
    n = 0
    for ch_step, sid in (('TR-B', 'TR-B'), ('TR-I', 'TR-I')):
        st = rows_of('tafkhim', sid)
        lines = {}
        for tb in secs[sid]['tables']:
            for row in tb[1:]:
                for cell in row:
                    for ln in cell.split('\n'):
                        p = [x for x in re.split(r'\s{2,}', ln.strip()) if x]
                        if len(p) >= 2:
                            lines[flat(p[0])] = (p[0], p[1], row[0])
        for it in st['items']:
            a = next((a for a in it['acts'] if a.get('code') and a['mode'] == 'Q'), None)
            if not a or '←' in it['word'] or flat(it['word']) not in lines:
                continue
            w, stop, head = lines[flat(it['word'])]
            like = next(x for x in st['items'] if '←' in x['word'] and (x.get('label') == head or x['label'].startswith(head)))
            la = next(b for b in like['acts'] if b.get('code'))
            it['word'] = f"{it['word']} ← {stop}"; a['form'] = it['word']
            it['label'] = it.get('label') or like['label']; a['label'] = la['label']; a['cap'] = re.sub(r' · بصوت المنشاوي$', '', la['cap']) + voice(a)
            n += 1
    assert n == 3, n
    done.append(('stop forms', n))

    # sakin: her answer for بِٱلۡحَجِّ (row 60)
    pk = step('sakin', lambda st: st['t'] == 'pick')
    it = next(x for x in pk['items'] if x['code'] == 'L3-A2-05-Q')
    it['form'] = N['note_60'].split(':', 1)[1].strip(); done.append(('row 60', 1))

    # tanwin: one card for جَزَآءً ٱلۡحُسۡنَى (rows 610-611), the recorded one with the book's answers
    tf = rows_of('tanwin', 'L5-F')
    w_it = card(tf, 'L5-F-04-W'); q_it = card(tf, 'L5-F-04-Q')
    book_it = next(x for x in tf['items'] if not any(a.get('code') for a in x['acts']) and flat(x['word']) and flat(w_it['word']).startswith(flat(x['word'])))
    w_a = act(w_it, 'L5-F-04-W'); b_a = book_it['acts'][0]
    w_a['form'] = b_a['form']; w_a['cap'] = b_a['cap'] + voice(w_a)
    w_it['label'] = book_it['label']; w_it['acts'] = [act(q_it, 'L5-F-04-Q'), w_a]
    tf['items'] = [x for x in tf['items'] if x is not q_it and x is not book_it]
    done.append(('rows 610-611', 1))

    # tanwin: the joined answer for غُزّٗى لَّوۡ (row 464; «كانوا» already dropped)
    ta2 = rows_of('tanwin', 'L5-A')
    it = card(ta2, 'L5-A-10-W')
    row = next(r for tb in secs['L5-A']['tables'] for r in tb if flat(r[0]).endswith(flat(it['word'])))
    look = next(a for x in ta2['items'] for a in x['acts'] if a['label'] == 'انظر' and a.get('cap'))
    it['acts'].append({'label': 'انظر', 'mode': None, 'cap': look['cap'], 'form': row[1].strip(), 'note': '', 'code': None})
    done.append(('row 464', 1))

    # ibtida L6-B: each answer on its card, from the book's own rule lines (rows 823-825). L6-B-04/05 stay as they are:
    # her clips start at «وَ», so the book's word (from «لۡ») needs a new recording (RC-L6-B-04-B, RC-L6-B-05-B).
    lb = rows_of('ibtida', 'L6-B')
    answers = []
    for q in lb['quote']:
        m = re.search(r'وتُ?لفظ\s+(.+?)\.*$', plain(q))
        answers += [x.strip() for x in re.split(r'\s*[-–]\s*', m.group(1)) if x.strip()]
    n = 0
    for it in lb['items']:
        a = next(a for a in it['acts'] if a.get('code'))
        w = plain(it['word'])
        hit = [x for x in answers if x[2:] == w or (x[0] == w[0] and x[2:] == w[2:])]
        if len(hit) == 1:
            a['form'] = hit[0]; a['cap'] = 'الابتداء' + voice(a); n += 1
    assert n == 4, n
    done.append(('rows 823-825', n))
    for q_i, q in enumerate(lb['quote']):
        lb['quote'][q_i] = re.sub(r'(?<=\S)(مبتدئةً)', r' \1', q)
