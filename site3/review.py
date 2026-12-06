"""P6 of ADOPT_PLAN (batch 3): spaced review «مراجعة اليوم» and «تقدّمي».

Dr. Ayman, 5 Dec (through the monitoring session, «الباقي مثل ما اقترحت انت»):
  - question kinds 1 and 3 now; kind 2 «تُفخّم أم تُرقّق؟» (P3's judge step) waits until the author approves the lesson map;
  - 10 cards a day, at most 5 of them new.

The pool is built from the live chapters' cards, nothing new is written:
  time   «كم زمن لفظ الأحمر؟»: a card's action (صِل / قِف / ابدأ) whose caption states one time («بزمن=»), answered in
         beads (beads mean time, as on the cards). The answer comes from her caption, read by the same rule as lesson.js TIMES.
  hear   «اسمع: أيّها قرأت؟»: the chapters' own «hear» questions (her clip; the forms on the card).
  listen «اسمع: وصلت أم وقفت؟»: الحروف المتحرّكة's own questions.
A card joins the learner's pool once its chapter is finished (tilawa-done). It comes back after 1, 3, 7, 14 and 30 days;
a mistake comes back the next day, ahead of the others; a card is mastered when answered right, first time, on two days.
Everything stays in localStorage («tilawa-review»).
"""
import json
import re

INT = [1, 3, 7, 14, 30]
PER_DAY, NEW_PER_DAY = 10, 5
STEPS = [1, 1.5, 2, 4, 6]   # the times her captions state, in harakat


def plain(h):
    return re.sub(r'<[^>]+>', '', h or '')


def times(t):
    """The same reading as lesson.js TIMES: the harakat each «بزمن=» states, and whether «لا تلفظ» appears."""
    txt, n = plain(t), []
    for m in re.finditer(r'بزمن\s*=\s*((?:(?!بزمن)[^،.:؛·])*)', txt):
        p = m.group(1).strip()
        d = re.match(r'^([0-9٠-٩]+)\s*حركات', p)
        k = (int(d.group(1).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))) if d else
             2 if re.match(r'^حركتان', p) else
             1.5 if re.match(r'^حركة\s*(واحدة)?\s*(\+|و)\s*بعض\s*حركة', p) else
             1 if re.match(r'^حركة', p) else 0)
        if k:
            n.append(k)
    return n, bool(re.search(r'لا\s?تُ?لفظ', txt))


def options(k):
    """The answer and the two times nearest to it, in order."""
    others = sorted((x for x in STEPS if x != k), key=lambda x: (abs(x - k), x))[:2]
    return sorted([k] + others)


def build(chapters, order):
    pool, seen, log = [], set(), {}
    for cid in order:
        ch = chapters.get(cid)
        if not ch:
            continue
        for st in ch['steps']:
            if st['t'] == 'rows':
                for it in st['items']:
                    for a in it['acts']:
                        if not a.get('code'):
                            continue
                        n, x = times(' '.join([a.get('cap', ''), a.get('note', ''), a.get('form', '')]))
                        # one stated time, nothing «لا تلفظ», and one red part on the form: the question is unambiguous
                        if len(n) != 1 or x or a.get('form', '').count('class="r"') != 1 or n[0] not in STEPS:
                            continue
                        qid = a['code'] + '~t'
                        if qid in seen:
                            continue
                        seen.add(qid)
                        pool.append({'id': qid, 'ch': cid, 'k': 'time', 'act': plain(a['label']).strip(), 'word': a['form'],
                                     'code': a['code'], 'n': n[0], 'opts': options(n[0]),
                                     'cap': a.get('cap', ''), 'said': a.get('said', '')})
            elif st['t'] in ('hear', 'listen'):
                for it in st['items']:
                    qid = it['code'] + ('~h' if st['t'] == 'hear' else '~l')
                    if qid in seen:
                        continue
                    seen.add(qid)
                    pool.append(dict(it, id=qid, ch=cid, k=st['t']))
    # new cards are met in turn across chapters and kinds, so two questions on one word do not follow each other
    groups = {}
    for q in pool:
        groups.setdefault((q['ch'], q['k']), []).append(q)
    mixed, lists = [], list(groups.values())
    while any(lists):
        for g in lists:
            if g:
                mixed.append(g.pop(0))
    pool = mixed
    for q in pool:
        log.setdefault(q['ch'], {}).setdefault(q['k'], 0)
        log[q['ch']][q['k']] += 1
    return pool, log


# The schedule, shared by progress.html and review.html (lesson.js runs review.html with ALL = tilawaReview()).
SRS_JS = r'''
const POOL = __POOL__;
const SRS = (() => {
  const KEY = 'tilawa-review', INT = __INT__, MAX = __MAX__, NEW = __NEW__;
  const day = (d) => { d = d || new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  const add = (t, n) => { const [y, m, d] = t.split('-').map(Number); return day(new Date(y, m - 1, d + n)); };
  const get = (k, z) => { try { return JSON.parse(localStorage.getItem(k) || z); } catch (e) { return JSON.parse(z); } };
  function today() {
    const st = get(KEY, '{}'), t = day(), done = get('tilawa-done', '{}');
    const open = POOL.filter((q) => done[q.ch]);
    const due = open.filter((q) => st[q.id] && st[q.id].due <= t && st[q.id].last !== t)
      .sort((a, b) => (st[b.id].w || 0) - (st[a.id].w || 0) || (st[a.id].due < st[b.id].due ? -1 : st[a.id].due > st[b.id].due ? 1 : 0));
    const fresh = open.filter((q) => !st[q.id]);
    // the day's limits hold across visits: cards answered today, and new cards first met today, count against them
    const seenToday = Object.values(st).filter((c) => c.last === t).length, newToday = Object.values(st).filter((c) => c.first === t).length;
    const room = Math.max(0, MAX - seenToday), take = due.slice(0, room);
    const queue = take.concat(fresh.slice(0, Math.max(0, Math.min(NEW - newToday, room - take.length))));
    const mastered = open.filter((q) => st[q.id] && (st[q.id].days || []).length >= 2).length;
    return { queue, due: due.length, fresh: fresh.length, open: open.length, mastered, done };
  }
  function answer(id, right) {   // the first answer of the day counts; a replay the same day changes nothing
    const st = get(KEY, '{}'), t = day(), c = st[id] || { b: 0, days: [], first: t };
    if (c.last === t) return;
    c.last = t;
    if (right) { c.b = Math.min(c.b + 1, INT.length); c.due = add(t, INT[c.b - 1]); c.w = 0; if (!c.days.includes(t)) c.days.push(t); }
    else { c.b = 0; c.due = add(t, 1); c.w = 1; c.days = []; }
    st[id] = c;
    try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {}
  }
  return { today, answer };
})();
function tilawaReview() {
  const { queue } = SRS.today();
  if (!queue.length) { location.replace('progress.html'); return { review: { title: 'مراجعة اليوم', steps: [{ t: 'end' }], sumText: [] } }; }
  const steps = queue.map((q) => ({ t: q.k, items: [q] })).concat([{ t: 'end' }]);
  return { review: { title: 'مراجعة اليوم', isReview: true, onAnswer: (q, right) => SRS.answer(q.id, right), steps,
    sumText: [{ label: 'راجعت', text: (queue.length === 1 ? 'بطاقة واحدة' : queue.length === 2 ? 'بطاقتين' : String(queue.length).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]) + ' بطاقات') }] } };
}
'''


def srs_js(pool):
    return (SRS_JS.replace('__POOL__', json.dumps(pool, ensure_ascii=False).replace('</', '<\\/'))
            .replace('__INT__', json.dumps(INT)).replace('__MAX__', str(PER_DAY)).replace('__NEW__', str(NEW_PER_DAY)))


# «تقدّمي»: chapters finished, cards due today, cards mastered. Our own sentences; no exported copy.
def progress_body(pool, titles):
    return '''<section id="today"><h2>اليوم</h2><p class="lead" id="due"></p><p id="go"></p></section>
<section><h2>الأبواب</h2><p class="lead" id="nch"></p><div id="chs"></div></section>
<section><h2>البطاقات</h2><p class="lead" id="mst"></p>
<p>تعود البطاقة بعد يوم، ثم ٣ أيام، ثم ٧، ثم ١٤، ثم ٣٠ يومًا. وما أخطأت فيه يعود في اليوم التالي، قبل غيره.</p>
<p>كل شيء محفوظ على هذا الهاتف وحده.</p></section>
<style>.chk{display:flex;justify-content:space-between;border-top:1px solid var(--line);padding:7px 0;font-size:15px;color:var(--soft)}
.chk b{color:var(--ink);font-weight:500}.chk i{font-style:normal;color:#8a6a2a}
.go{display:inline-block;background:#3B2E17;color:var(--cream);border-radius:99px;padding:10px 26px;text-decoration:none;font:600 16px 'Readex Pro'}</style>
<script>''' + srs_js(pool) + '''
const TITLES = ''' + json.dumps(titles, ensure_ascii=False) + ''';
const AR = (n) => String(n).replace(/\\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
const r = SRS.today(), nd = Object.keys(TITLES).filter((k) => r.done[k]).length;
const n = r.queue.length, cards = n === 1 ? 'بطاقة واحدة' : n === 2 ? 'بطاقتان' : AR(n) + ' بطاقات';
document.getElementById('due').textContent = !nd ? 'تبدأ المراجعة بعد أن تُتمّ بابًا.' : n ? 'للمراجعة اليوم: ' + cards : 'لا بطاقات للمراجعة اليوم.';
document.getElementById('go').innerHTML = r.queue.length ? '<a class="go" href="review.html">ابدأ المراجعة</a>' : '';
document.getElementById('nch').textContent = 'أتممت ' + AR(nd) + ' من ' + AR(Object.keys(TITLES).length) + ' أبواب';
document.getElementById('chs').innerHTML = Object.entries(TITLES).map(([k, t]) => `<div class="chk"><b>${t}</b><i>${r.done[k] ? '<svg style="vertical-align:-3px" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M5.5 12.5l4 4L18.5 7.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg> أتممته' : ''}</i></div>`).join('');
document.getElementById('mst').textContent = r.open ? 'أتقنت ' + AR(r.mastered) + ' من ' + AR(r.open) + ' بطاقة (أصبت فيها من أول مرة في يومين مختلفين)' : 'لا بطاقات بعد.';
</script>'''
