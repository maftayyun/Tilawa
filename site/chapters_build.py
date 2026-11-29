"""Build the remaining seven chapters in the same learner flow as the pilot (learn, examples, try, in the ayah,
chapter review, checkpoint). Every rule line is the book's own paragraph, quoted whole; every example is a cell of the
book's own tables with the author's red letters; every answer is the book's own column heading or cell note.
Merges with the pilot's two chapters into one data.json, in the book's order."""
import csv, json, re, sys, unicodedata, hashlib, os, html

course = json.load(open('/home/claude/drive/course.json', encoding='utf-8'))
red = json.load(open('/home/claude/drive/red_tables.json', encoding='utf-8'))
plan = json.load(open('/home/claude/audio/plan_all.json', encoding='utf-8'))
MP = json.load(open('/home/claude/audio/minsh_plan.json', encoding='utf-8')) if os.path.exists('/home/claude/audio/minsh_plan.json') else {}
corpus = json.load(open('/home/claude/qsrc/pkg/package/dist/quran.json', encoding='utf-8'))
pilot = json.load(open(sys.argv[1], encoding='utf-8'))
audio_dir, out = sys.argv[2], sys.argv[3]
have = {f[:-4] for f in os.listdir(audio_dir) if f.endswith('.mp3')}
SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}

QM = re.compile(r'[ً-ْٰۖ-ۭ]')
def norm(s):
    s = unicodedata.normalize('NFD', re.sub(r'<[^>]+>', '', s or ''))
    s = re.sub(r'[ً-ٰٟۖ-ۭـ*‌-‏٠-٩0-9()\[\]{}«»]', '', s)
    s = s.replace('ٱ', 'ا').replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()
def nospace(s): return norm(s).replace(' ', '')
def clean(h): return re.sub(r'\s+', ' ', (h or '').replace('\n', ' ')).strip()

def rich(tbl_plain):
    for t in red:
        if t['plain'] == tbl_plain:
            return t['html']
    raise SystemExit('table not found')

def show(cell_html):
    """A table cell for display: forms separated by wide gaps get an arrow; notes (no marks) in the interface font."""
    h = cell_html.replace('<span class="r">*</span>', '').replace('*', '')
    lines = []
    for line in h.split('\n'):
        parts = [p.strip() for p in re.split(r'\s{3,}|\s+-\s+', line) if p.strip()]
        segs = []
        for p in parts:
            segs.append(f'<span class="q">{p}</span>' if QM.search(re.sub(r'<[^>]+>', '', p)) else f'<span class="cn">{p}</span>')
        lines.append(' <span class="arr">←</span> '.join(segs))
    return '<br>'.join(lines)

def form_for(cell_html, tg):
    """The form in a cell that holds the target word (cells may list two words: «مَا - فـِي»)."""
    h = cell_html.replace('<span class="r">*</span>', '').replace('*', '')
    parts = [p.strip() for line in h.split('\n') for p in re.split(r'\s{3,}|\s+-\s+', line.strip()) if p.strip()]
    if not parts:
        return ''
    sc = [word_match(tg, re.sub(r'<[^>]+>', '', p)) for p in parts]
    return parts[sc.index(max(sc))] if max(sc) else parts[0]

def first_form(cell_html):
    h = cell_html.replace('<span class="r">*</span>', '').replace('*', '').split('\n')[0]
    return re.split(r'\s{3,}|\s+-\s+', h.strip())[0].strip()

CL = re.compile(r'([ء-يٱ])([ً-ٰٟۖ-ۭـ]*)')
def mark_last(word):
    """The stop letter in red: the last pronounced letter (skip a silent alef)."""
    ms = [m for m in CL.finditer(word) if '۟' not in m.group(2)]
    if not ms:
        return word
    m = ms[-1]
    if m.group(1) == 'ا' and not m.group(2) and len(ms) > 1:
        m = ms[-2]
    return word[:m.start()] + '<span class="r">' + m.group(0) + '</span>' + word[m.end():]

def target(rec):
    if rec['segment']:
        return rec['segment']
    m = re.search(r':\s*([^|]+)', rec['note'])
    return m.group(1).strip() if m else ''

def said(code):
    p = plan.get(code)
    if not p:
        return ''
    t = html.escape(p.get('marked') or p['text'])
    return t.replace('⟦', '<span class="hit">').replace('⟧', '</span>')

LAB = {'W': 'استمع وصلًا', 'Q': 'استمع وقفًا', 'B': 'استمع ابتداءً'}
def minsh(a):
    """Al-Minshawi: his ayah file on EveryAyah, played from the start to the end of the phrase."""
    p = MP.get(a['code'])
    if a['reader'] == 'minshawi' and p:
        a.update({'ok': True, 'src': p['src'], 'start': p['start'], 'end': p['end'],
                  'said': html.escape(p['marked']).replace('⟦', '<span class="hit">').replace('⟧', '</span>') if a.get('said', '') != '' or True else ''})
    return a

def audio(rec):
    c = rec['code']; mode = c.split('-')[-1]
    return minsh({'code': c, 'label': LAB.get(mode, 'استمع'), 'ok': rec['reader'] == 'author' and c in have,
            'reader': rec['reader'], 'said': said(c)})

# ---------- time signature of a heading or note, to keep answer options distinct ----------
TOK = re.compile(r'(2\s*أو\s*4\s*أو\s*6)|(6\s*حركات|=\s*6)|(4\s*حركات|=\s*4)|(حركتان\s*\+\s*حركة)|(حركتان)|(حركة\s*(?:واحدة)?\s*\+\s*بعض\s*حركة)|(حركة)')
TOKN = ['246', '6', '4', '2+1', '2', '+1', '1']
def sig(t):
    t = clean(t)
    x = 'x' if re.search(r'لا\s*تُ?لفظ', t) else ''
    times = [TOKN[[i for i, g in enumerate(m.groups()) if g][0]] for m in TOK.finditer(t)]
    return x + (','.join(times) if times else norm(t)[:24])
def strip_mode(t):
    s = re.sub(r'(وصلًا|وقفًا)\s*[؛:]?\s*', '', clean(t)).strip(' -–؛:')
    return s or clean(t)

def pick(code, correct, pool, n=4, by=None):
    """correct + distinct others (by time signature, or by text), in a stable order seeded by the code."""
    by = by or sig
    seen, opts = {by(correct)}, [correct]
    for p in pool:
        if len(opts) >= n:
            break
        if p and by(p) not in seen and strip_mode(p) != strip_mode(correct):
            seen.add(by(p)); opts.append(p)
    k = int(hashlib.md5(code.encode()).hexdigest(), 16) % len(opts)
    opts = opts[k:] + opts[:k]
    return opts, opts.index(correct)

# ---------- the book's paragraphs, chosen per section (source section, paragraph numbers) ----------
QUOTE = {
    'L2-A': [('L2-A', [2, 3, 4])],
    'TR-A': [('TR-A', [6, 7])], 'TR-B': [('TR-B', [1, 2, 3])], 'TR-C': [('TR-C', [0])], 'TR-D': [('TR-D', [0, 1])],
    'TR-E': [('TR-E', [0])], 'TR-F': [('TR-F', [0])], 'TR-G': [('TR-G', [0])], 'TR-H': [('TR-H', [0])],
    'TR-I': [('TR-I', [0])], 'TR-J': [('TR-J', [1, 2])], 'TR-K': [('TR-K', [1])], 'TR-L': [('TR-L', [3])],
    'L3-C': [('L3-C', [1, 2, 3, 4]), ('L3-D', [0])], 'L3-D': [('L3-D', [2, 3])],
    'L4-A': [('L4-A', [6, 7])], 'L4-B': [('L4-B', [2, 3])], 'L4-C': [('L4-D', [0, 1, 2])], 'L4-D': [('L4-D', [4, 5, 6])],
    'L4-E': [('L4-E', [1, 2])],
    'L5-A': [('L5-A', [3, 6, 7, 0, 1])], 'L5-B': [('L5-B', [3, 4])], 'L5-C': [('L5-C', [2, 3])],
    'L5-D': [('L5-D', [1, 2, 3]), ('L5-E', [0])], 'L5-E': [('L5-E', [2, 5]), ('L5-F', [0])], 'L5-F': [('L5-F', [2, 3])],
    'MD-A': [('MD-A', [5, 6, 7])], 'MD-B': [('MD-B', [0, 1])], 'MD-C': [('MD-C', [1])], 'MD-D': [('MD-D', [0])],
    'MD-E': [('MD-E', [0, 1])], 'MD-F': [('MD-F', [1, 2])], 'MD-G': [('MD-G', [1, 2])], 'MD-H': [('MD-H', [1])],
    'MD-I': [('MD-I', [3, 4, 5]), ('MD-J', [0])], 'MD-J': [('MD-J', [1, 2])], 'MD-K': [('MD-K', [0])], 'MD-L': [('MD-L', [1, 0])],
    'L6-A': [('L6-A', [1, 2])], 'L6-B': [('L6-B', [1, 2])], 'L6-C': [('L6-C', [7])], 'L6-D': [('L6-D', [1, 2, 4])],
    'L6-E': [('L6-E', [1])], 'L6-F': [('L6-F', [4, 5])], 'L6-G': [('L6-G', [0, 1])], 'L6-H': [('L6-H', [0])],
    'L6-I': [('L6-I', [0, 1, 2, 3, 4, 5, 6, 7, 8])],
}
def quote(sid):
    return [SEC[src]['rule'][i] for src, idx in QUOTE[sid] for i in idx]

PLACED = {}
MATRIX = {'TR-A', 'TR-B', 'TR-C', 'TR-K'}
COND = {'TR-D', 'TR-F', 'TR-G', 'TR-H', 'TR-I', 'TR-J'}
CELLS = {'TR-E', 'MD-A', 'MD-F', 'MD-I', 'MD-K', 'L4-E'}
TR_VERDICT = {'TR-A': ['تُفخّم'], 'TR-B': ['تُفخّم'], 'TR-C': ['تفخيم نسبي'], 'TR-D': ['تُفخّم'], 'TR-E': ['تُفخّم'],
              'TR-F': ['تُفخّم'], 'TR-G': ['تُرقّق'], 'TR-H': ['تُفخّم', 'تُرقّق'], 'TR-I': ['تُفخّم', 'تُرقّق'],
              'TR-J': ['تُفخّم', 'تُرقّق'], 'TR-K': ['تُرقّق']}
HEAD_OVR = {('MD-I', 0, 2): 'وقفًا تُلغى إشارة المدّ، وتُلفظ الأصوات المدّيّة خالية بزمن= حركتان'}
L3D_LAB = {'L3-C': ['الكلمة', 'الحرف المشدد', 'وصلًا: الأول، بزمن= حركة + بعض حركة', 'وصلًا: الثاني، بزمن= حركة', 'وقفًا: الثاني بالتّسكين، بزمن= حركة + بعض حركة'],
           'L3-D': ['الكلمة', 'الحرف المشدد', 'وصلًا: الأول، بزمن= حركتان', 'وصلًا: الثاني، بزمن= حركة', 'وقفًا: الثاني بالتّسكين، بزمن= حركة + بعض حركة']}

def heads(sid, ti, t, raw=False):
    hs = [clean(x) for x in t[0]]
    if sid in L3D_LAB and not raw:
        return L3D_LAB[sid]
    for (s, i, c), v in HEAD_OVR.items():
        if s == sid and i == ti:
            hs[c] = v
    return hs

def parts_of(cell):
    """The forms written in one cell: lines, then forms set apart by wide gaps or a dash."""
    out = []
    for line in (cell or '').replace('*', '').split('\n'):
        out += [p.strip() for p in re.split(r'\s{3,}|\s+-\s+', line) if p.strip()]
    return out

def word_match(tg, part):
    """2 = the same words; 1 = the target's words appear whole, in order, inside the form; 0 = no."""
    T, P = norm(tg).split(), norm(part).split()
    if not T or not P:
        return 0
    if ''.join(T) == ''.join(P):
        return 2
    goal = ''.join(T)
    sk = lambda x: x.replace('ا', '')
    if len(sk(goal)) >= 3 and sk(goal) == sk(''.join(P)):
        return 2
    for i in range(len(P)):
        acc = ''
        for j in range(i, len(P)):
            acc += P[j]
            if acc == goal or (len(sk(goal)) >= 3 and sk(acc) == sk(goal)):
                return 1
            if len(acc) >= len(goal):
                break
    return 0

def place(recs, tabs):
    """Each recording on the book row that holds its words as whole words. A stop or start take goes with
    the joined take of the same number when that one is placed."""
    num = lambda c: c.rsplit('-', 1)[0]
    found = {}
    for r in recs:
        tg = target(r)
        best = []
        for ti, t in enumerate(tabs):
            for ri in range(1, len(t)):
                sc = max((word_match(tg, p) for c in t[ri] for p in parts_of(c)), default=0)
                if sc:
                    best.append((sc, ti, ri))
        found[r['code']] = best
    rows = {}
    for r in recs:
        cands = found[r['code']]
        if not cands:
            rows[r['code']] = None
            continue
        top = max(c[0] for c in cands)
        cands = [c for c in cands if c[0] == top]
        rows[r['code']] = (cands[0][1], cands[0][2]) if len(cands) == 1 else cands
    # a take whose words differ a little from the book's row (ٱدۡعُواْ / ٱدۡعُ): the row of its own number,
    # when a word there begins the same way
    for r in recs:
        if rows[r['code']] is None and tabs:
            m = re.search(r'-(\d+)[a-z]?-[WQB]$', r['code'])
            n = int(m.group(1)) if m else 0
            T = norm(target(r)).split()
            if T and 0 < n < len(tabs[0]):
                toks = [w for c in tabs[0][n] for w in norm(c).split()]
                if any(len(w) >= 2 and (w.startswith(T[0]) or T[0].startswith(w)) for w in toks):
                    rows[r['code']] = (0, n)
    for r in recs:  # ties: follow the paired take, else the first
        v = rows[r['code']]
        if isinstance(v, list):
            mate = next((rows[x['code']] for x in recs if x is not r and num(x['code']) == num(r['code']) and isinstance(rows.get(x['code']), tuple)), None)
            rows[r['code']] = mate if mate and any((c[1], c[2]) == mate for c in v) else (v[0][1], v[0][2])
    return rows

def find_col(row_plain, tg):
    """Column whose cell holds the target words."""
    scores = [max((word_match(tg, p) for p in parts_of(c)), default=0) for c in row_plain]
    return scores.index(max(scores)) if scores and max(scores) else None

def annotation(cell_plain):
    """A note the book writes after the stop form, such as «تُلفظ ا بزمن= حركتان»."""
    parts = [p.strip() for p in re.split(r'\s{3,}', cell_plain.replace('*', '')) if p.strip()]
    notes = [p for p in parts[1:] if 'بزمن' in p]
    return clean(notes[-1]) if notes else ''

L6_ABC = ['تبدأ بالحرف المتحرك كما هو', 'يضاف حرف الهمزة مع الفتحة', 'تتحول حركة الحرف الساكن إلى الكسرة', 'تبدأ بالحرف المتحرك من الحرف المشدد']
L6_HAMZA = ['تُستبدل همزة الوصل بحرف الهمزة + فتحة', 'تُستبدل همزة الوصل بحرف الهمزة + كسرة', 'تُستبدل همزة الوصل بحرف الهمزة + ضمة']
TR_OPTS = ['تُفخّم', 'تُرقّق', 'تفخيم نسبي']

def build_unit(chid, s):
    sid = s['id']
    tabs = s['tables']
    rts = [rich(t) for t in tabs]
    recs_on = {}
    loose = []
    placed = place(s['recs'], tabs) if tabs else {}
    for r in s['recs']:
        row = placed.get(r['code'])
        PLACED[r['code']] = row
        if row:
            recs_on.setdefault(tuple(row), []).append(r)
        else:
            loose.append(r)
    examples, items = [], []
    # ----- examples and the quiz items tied to them -----
    for ti, (t, rt) in enumerate(zip(tabs, rts)):
        hs = heads(sid, ti, t)
        hq = heads(sid, ti, t, raw=True)
        wasl_c = next((i for i, x in enumerate(hs) if 'وصل' in x), None)
        waqf_c = next((i for i, x in enumerate(hs) if 'وقف' in x), None)
        for ri in range(1, len(t)):
            row, rrow = t[ri], rt[ri]
            if not any(c.strip() for c in row) or (ri > 1 and row == t[ri - 1]):
                continue
            rs = recs_on.get((ti, ri), [])
            if sid in MATRIX or sid in CELLS:
                start = 1 if sid in MATRIX else 0
                for ci in range(start, len(row)):
                    if not row[ci].strip() or row[ci].strip('- ') == '':
                        continue
                    mine = [r for r in rs if find_col(row, target(r)) == ci]
                    if sid in MATRIX and not mine and len(t) > 8:
                        continue  # the long table: only cells she or al-Minshawi recorded
                    label = hs[ci] if ci < len(hs) else ''
                    if sid in MATRIX:
                        cells = [{'label': 'الحرف', 'html': show(rrow[0])}, {'label': 'الموضع', 'html': f'<span class="cn">{html.escape(clean(label))}</span>'}]
                    else:
                        cells = [{'label': 'في جدول الكتاب', 'html': f'<span class="cn">{html.escape(clean(label))}</span>'}] if clean(label) else []
                    ex = {'kind': 'row', 'label': 'من جدول الكتاب', 'word': show(rrow[ci]),
                          'cells': cells, 'audio': [audio(r) for r in mine]}
                    if sid in TR_VERDICT:
                        ex['verdict'] = TR_VERDICT[sid][min(ti, len(TR_VERDICT[sid]) - 1)]
                    examples.append(ex)
                    for r in mine:
                        items.append((r, rrow, ci, hq, ti, row))
                continue
            if sid in COND:
                wi = next(i for i, c in enumerate(row) if QM.search(c))
                ci = 1 - wi if len(row) > 1 else None
                ex = {'kind': 'row', 'label': 'من جدول الكتاب', 'word': show(rrow[wi]),
                      'cells': [{'label': 'متى', 'html': f'<span class="cn">{html.escape(clean(row[ci]))}</span>'}] if ci is not None and row[ci].strip() else [],
                      'verdict': TR_VERDICT[sid][min(ti, len(TR_VERDICT[sid]) - 1)], 'audio': [audio(r) for r in rs]}
                examples.append(ex)
                for r in rs:
                    items.append((r, rrow, wi, hq, ti, row))
                continue
            # a row: the written word, then each column as the book heads it
            cells = []
            for ci in range(1, len(row)):
                if row[ci].strip():
                    cells.append({'label': hs[ci] if ci < len(hs) else '', 'html': show(rrow[ci])})
            ex = {'kind': 'row', 'label': 'من جدول الكتاب', 'word': show(rrow[0]), 'cells': cells, 'audio': [audio(r) for r in rs]}
            if sid == 'TR-L':
                ex['label'] = 'الرّسم'
            examples.append(ex)
            for r in rs:
                items.append((r, rrow, 0, hq, ti, row))
    if tabs:
        hq0 = heads(sid, 0, tabs[0], raw=True)
        for r in loose:
            tg = target(r)
            ex = {'kind': 'row', 'label': 'مثال أضافته المؤلّفة', 'word': f'<span class="q">{html.escape(tg)}</span>', 'cells': [], 'audio': [audio(r)]}
            if sid in TR_VERDICT:
                ex['verdict'] = TR_VERDICT[sid][0]
            examples.append(ex)
            items.append((r, [html.escape(tg)], 0, hq0, 0, [tg]))
    if not tabs:  # sections the book gives as prose: her recordings are the examples
        for r in s['recs']:
            tg = target(r)
            ex = {'kind': 'row', 'label': 'من الكتاب', 'word': f'<span class="q">{html.escape(tg)}</span>', 'cells': [], 'audio': [audio(r)]}
            examples.append(ex)
            items.append((r, [html.escape(tg)], 0, [], 0, [tg]))
    # ----- the questions -----
    quiz = []
    pool_w = CH_POOL[chid]['W']; pool_q = CH_POOL[chid]['Q']; pool_n = CH_POOL[chid]['N']
    for r, rrow, ci, hs, ti, row in items:
        code = r['code']; mode = code.split('-')[-1]
        word = show(form_for(rrow[ci], target(r))) if rrow and rrow[ci] else html.escape(target(r))
        explain_html = ''
        if mode == 'Q' and chid not in ('TR', 'L6'):
            wc = waqf_col(hs)
            if wc is not None and len(row) > len(hs):
                wc = len(row) - (len(hs) - wc)   # merged heading over two cells (المشدد)
            if wc is not None and wc < len(row) and row[wc].strip() and 'لا وقف' not in row[wc]:
                w = form_for(rrow[wc], target(r))
                if 'class="r"' not in w:
                    w = mark_last(w)
                word = show(w); explain_html = show(rrow[wc])
        a = audio(r)
        q = None
        if chid == 'TR':
            if sid == 'TR-L':
                opts = [clean(row[1]), clean(row[0])]
                k = int(hashlib.md5(code.encode()).hexdigest(), 16) % 2
                opts = opts[k:] + opts[:k]
                q = {'q': 'كيف تُلفظ هذه الكلمة؟', 'options': opts, 'correct': opts.index(clean(row[1])), 'explain': quote(sid)[0], 'quran_opts': True}
            else:
                v = TR_VERDICT[sid][min(ti, len(TR_VERDICT[sid]) - 1)]
                base = TR_OPTS if sid in ('TR-A', 'TR-B', 'TR-C', 'TR-K') else TR_OPTS[:2]
                cond = clean(row[1 - ci]) if sid in COND and len(row) > 1 else ''
                q = {'q': 'هل يُفخّم الحرف الأحمر أم يُرقّق؟', 'options': base, 'correct': base.index(v),
                     'explain': (v + (' (ر): ' + cond if cond else '')) if cond else quote(sid)[-1]}
        elif chid == 'L6':
            tg = target(r)
            word = f'<span class="q">{html.escape(tg)}</span>'
            if sid in ('L6-A', 'L6-B', 'L6-C'):
                c = 0 if sid == 'L6-A' else 3 if sid == 'L6-C' else (1 if 'لۡـَٔ' in tg or 'لۡـٔ' in tg else 2)
                q = {'q': 'كيف تبدأ بهذه الكلمة؟', 'options': L6_ABC, 'correct': c, 'explain': quote(sid)[-1] if sid != 'L6-B' else quote(sid)[0 if c == 1 else 1]}
            else:
                c = {'L6-D': 0, 'L6-E': 1, 'L6-F': 1, 'L6-G': 1, 'L6-H': 2}.get(sid, 2 if 'ؤ' in tg else 1)
                if mode == 'W':
                    continue
                q = {'q': 'تبدأ بهذه الكلمة. بماذا تُستبدل همزة الوصل؟', 'options': L6_HAMZA, 'correct': c, 'explain': quote(sid)[-1]}
        else:
            if mode == 'Q':
                col = waqf_col(hs)
                note = annotation(row[col]) if col is not None and col < len(row) else ''
                if note:
                    correct, pool, qq = note, pool_n, 'تقف على الكلمة. كيف تلفظ آخرها؟'
                else:
                    correct = hs[col] if col is not None else ''
                    pool = [hs[wasl_col(hs)]] if wasl_col(hs) is not None else []
                    pool += pool_w
                    qq = 'تقف على الكلمة. كيف تلفظ الحرف الأحمر؟'
            else:
                col = ci if (hs and ci < len(hs) and hs[ci] and sid in CELLS) else wasl_col(hs)
                correct = hs[col] if col is not None and col < len(hs) else ''
                pool = ([hs[waqf_col(hs)]] if waqf_col(hs) is not None else []) + pool_w + pool_q
                qq = 'تصل الكلمة بما بعدها. كيف تلفظ الحرف الأحمر؟' if mode == 'W' else 'كيف تلفظ الحرف الأحمر؟'
            if not correct or 'لا وقف وسط' in correct:
                continue
            opts, ci2 = pick(code, correct, pool, by=(clean if correct in pool_n else None))
            if len(opts) < 2:
                continue
            q = {'q': qq, 'options': [strip_mode(o).replace('*', '').strip() for o in opts], 'correct': ci2, 'explain': correct.replace('*', '')}
            if explain_html:
                q['explain_html'] = explain_html
        if q:
            q.update({'word': word, 'ctx': a['said'], 'audio': dict(a, said='')})
            quiz.append(q)
    return {'id': sid, 'chapter': chid, 'title': s['title'], 'quote': quote(sid), 'examples': examples, 'quiz': quiz}

def wasl_col(hs):
    return next((i for i, x in enumerate(hs) if 'وصل' in x), None)
def waqf_col(hs):
    return next((i for i, x in enumerate(hs) if 'وقف' in x and 'لا وقف' not in x), None)

CHAPTERS = {
    'L2': {'title': 'الحروف المتحرّكة', 'mix': 'الحرف المتحرك وصلًا ووقفًا', 'check': (112, 1, 2, 'سورة الإخلاص، الآيتان ١ و٢'),
           'listen': 'زمن الحرف المتحرك وصلًا، وتسكينه وقفًا', 'try': 'وقفتَ على الحرف بحركته ولم تسكّنه'},
    'TR': {'title': 'التفخيم أو الترقيق', 'mix': 'ميّز المفخّم من المرقّق', 'check': (103, 1, 3, 'سورة العصر، الآيات ١ إلى ٣'),
           'listen': 'تسمين الحرف أو تنحيفه', 'try': 'رقّقتَ حرفًا يُفخّم'},
    'L3D': {'title': 'الحروف المشدّدة', 'mix': 'المشدّد، ونّ ومّ', 'check': (114, 1, 3, 'سورة الناس، الآيات ١ إلى ٣'),
            'listen': 'الحرف الأول من المشدّد وزمنه، ثم الثاني', 'try': 'لفظتَ المشدّد حرفًا واحدًا'},
    'L4': {'title': 'الحروف المعرّاة', 'mix': 'متى تُلفظ المعرّاة، وبأي زمن', 'check': (113, 3, 4, 'سورة الفلق، الآيتان ٣ و٤'),
           'listen': 'هل يُلفظ الحرف المعرّى، وبأي زمن', 'try': 'لفظتَ الحرف المعرّى وهو لا يُلفظ'},
    'L5': {'title': 'الحروف المنوّنة', 'mix': 'التنوين وصلًا ووقفًا', 'check': (104, 1, 2, 'سورة الهمزة، الآيتان ١ و٢'),
           'listen': 'ماذا يحدث لنون التنوين، وبأي زمن', 'try': 'لفظتَ ن التنوين وهي لا تُلفظ'},
    'MD': {'title': 'الأصوات المدّيّة', 'mix': 'زمن الصوت المدّيّ', 'check': (1, 2, 4, 'سورة الفاتحة، الآيات ٢ إلى ٤'),
           'listen': 'زمن الصوت المدّيّ', 'try': 'قصّرتَ الصوت المدّيّ عن زمنه'},
    'L6': {'title': 'الابتداء', 'mix': 'كيف تبدأ', 'check': (96, 1, 3, 'سورة العلق، الآيات ١ إلى ٣'),
           'listen': 'كيف تبدأ الكلمة', 'try': 'بدأتَ بهمزة الوصل بغير حركتها'},
}
ORDER = ['L2', 'sakin', 'TR', 'L3D', 'L4', 'L5', 'MD', 'waqf', 'L6']

# answer pools per chapter: every wasl heading, every waqf heading, every waqf note, as the book writes them
CH_POOL = {}
for ch in course['chapters']:
    if ch['id'] not in CHAPTERS:
        continue
    W, Q, N = [], [], []
    for s in ch['sections']:
        for ti, t in enumerate(s['tables']):
            hs = heads(s['id'], ti, t, raw=True)
            for i, x in enumerate(hs):
                if 'وصل' in x and x not in W: W.append(x)
                if 'وقف' in x and 'لا وقف' not in x and x not in Q: Q.append(x)
            c = waqf_col(hs)
            if c is not None:
                for row in t[1:]:
                    if c < len(row):
                        n = annotation(row[c])
                        if n and all(sig(n) != sig(m) for m in N): N.append(n)
    CH_POOL[ch['id']] = {'W': W, 'Q': Q, 'N': N}

def ayat(s, a1, a2):
    ch = next(c for c in corpus if c['id'] == s)
    d = '٠١٢٣٤٥٦٧٨٩'
    return ' '.join(v['text'] + ' ' + ''.join(d[int(x)] for x in str(v['id'])) for v in ch['verses'][a1 - 1:a2])

units, chapters = [], []
for ch in course['chapters']:
    if ch['id'] not in CHAPTERS:
        continue
    cfg = CHAPTERS[ch['id']]
    ids = []
    for s in ch['sections']:
        u = build_unit(ch['id'], s)
        q = u.pop('quiz')
        ex = u['examples']
        tryi = next((i for i, e in enumerate(ex) if any(a['ok'] for a in e['audio'])), 0)
        u['learn'] = {'quote': u.pop('quote'), 'key': {'cols': [{'label': c['label'], 'html': c['html']} for c in ex[0]['cells']] if ex and ex[0]['cells'] else [],
                                                    'word': ex[0]['word'] if ex else '', 'verdict': ex[0].get('verdict', '') if ex else ''}}
        u['try'] = {'example': tryi, 'note': cfg['try'], 'book': u['learn']['quote'][-1]}
        u['listen_for'] = cfg['listen']
        withaudio = [x for x in q if x['audio']['ok']]
        rest = [x for x in q if not x['audio']['ok']]
        ordered = withaudio + rest
        u['ayah'] = ordered[:6]
        u['review'] = ordered[6:] or ordered[:3]
        u['n_quiz'] = len(q)
        units.append(u); ids.append(u['id'])
    s_, a1, a2, ref = cfg['check']
    chapters.append({'id': ch['id'], 'title': cfg['title'], 'units': ids, 'mix': cfg['mix'], 'check': {'ref': ref, 'text': ayat(s_, a1, a2)}})

for u in pilot['units']:
    for e in u['examples']:
        for a in e['audio']:
            minsh(a)
    for it in u['quiz'] + u.get('ayah', []) + u.get('review', []):
        for k in ('audio', 'audio2'):
            if k in it:
                minsh(it[k])
# an example row holding several phrases: name the words on each button
RECS = {r['code']: r for ch in course['chapters'] for s_ in ch['sections'] for r in s_['recs']}
for u in units:
    for e in u['examples']:
        if len(e['audio']) > 2:
            for a in e['audio']:
                w = ' '.join(target(RECS[a['code']]).split()[:2])
                a['label'] = a['label'] + ': ' + w
allch = {c['id']: c for c in chapters + pilot['chapters']}
data = {'chapters': [allch[i] for i in ORDER], 'units': pilot['units'] + units}
json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({k: v for k, v in PLACED.items()}, open('/home/claude/pilot/placed.json', 'w'))
for u in units:
    print(f"{u['id']:6} ex {len(u['examples']):3} audio {sum(1 for e in u['examples'] for a in e['audio'] if a['ok']):3}  quiz {u['n_quiz']:3}")
