"""Two small pages beside the lessons (Dr. Ayman's choices of 5 Dec 2026, ADOPT_PLAN.md P1):

  marks.html  إشارات المصحف: only the marks the book explains, each with her own paragraphs, word for word.
              The paragraphs are chosen by hand (MARKS below, by section and paragraph number in course.json) and each
              pick is checked against the words it must start with, so a rebuild stops if the book data moves.
              The sign itself is taken from her paragraph (the brackets she writes it in), never typed here.
  about.html  عن الموقع: the book and its author, the voices, where the Quranic text comes from, what stays on the phone.
              These are our own sentences about the site (no rule of hers is restated).
"""
import re

from fixes import quran_font

# Quranic marks (harakat, shadda, sukun, small letters, pause marks): a sign is a run of them, or a letter carrying them
MARK = 'ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿ'
SIGN = re.compile(f'([ء-يٱ]?[{MARK}]+|[ء-يٱ][{MARK}]*)')

# (group title, lead paragraph, entries). Each entry: name in her terms, where her sign is written (ref, the text that
# holds it), and her paragraphs (ref, the words each starts with). ref = (section id, paragraph) or ('intro', paragraph).
M = f'[{MARK}]'
MARKS = [
    ('فوق الحروف', ('intro', 2, 'رسمًا: تأتي الحروف'), [
        ('السكون', (('L5-E', 2), rf'(ن{M}+) \(فوقها سكون\)'), [(('L3-A1', 2), 'رسمًا: الحروف التي فوقها سكون')]),
        ('الشدة', (('L3-C', 2), rf'شدة\(\s*({M})\)'), [(('L3-C', 1), 'الحرف الُمشدّد'), (('L3-C', 2), 'رسمًا: هو حرف فوقـه شدة')]),
    ]),
    ('التنوين', None, [
        ('التنوين المتتابع', (('L5-A', 2), r'\(([^()]+)\)\s*$'), [(('L5-A', 3), 'رسمًا: هو حركتان إعرابيتان متلاحقتان')]),
        ('التنوين م (المعرّاة)', (('L5-D', 0), r'\(([^()]+)\)\s*$'), [(('L5-D', 1), 'رسمًا؛ هو حرف فوقه حركة إعرابية')]),
        ('التنوين المتراكب', (('L5-E', 1), rf'\(([^()]*{M}[^()]*)\)'), [(('L5-E', 2), 'رسمًا: هو حركتان متراكبتان')]),
    ]),
    ('فوق الأصوات المدّيّة', ('intro', 7, 'رسمًا: تأتي الأصوات المدّيّة'), [
        ('الصفر المستدير', (('MD-F', 1), rf'\(({M})\s*\)'), [(('MD-F', 1), 'ا- إشارة الصفر المستدير'), (('MD-F', 2), '- لا تُلفظ الأصوات المدّيّة وفوقها الصفر المستدير')]),
        ('الصفر المستطيل', (('MD-G', 0), rf'\((ا{M})\)'), [(('MD-G', 0), 'ب- إشارة الصفر المستطيل'), (('MD-G', 1), '- وصلًا؛ لا تُلفظ الألف'), (('MD-G', 2), 'أما وقفًا؛ تُلفظ الألف')]),
        ('التسهيل', (('MD-I', 0), rf'\((ا{M})\)'), [(('MD-I', 0), 'ج- إشارة'), (('MD-I', 1), '- يلفظ بزمن=حركة؛ صوت بين الهمزة والهاء')]),
        ('إشارة المدّ', (('MD-I', 2), rf'\(({M})\s*\)'), [(('MD-I', 2), 'د- إشارة المدّ'), (('MD-I', 3), '-وصلًا؛ تُلفظ الأصوات المدّيّة فوقها إشارة المدّ'),
                                             (('MD-I', 4), '1- في وسط الكلمة'), (('MD-I', 5), '2- إذا جاءت مرسومة نهاية كلمة'), (('MD-J', 0), '-أمّا وقفًا؛ على أحد الأصوات المدّيّة')]),
    ]),
    ('همزة الوصل', None, [
        ('همزة الوصل', (('intro', 8), r'^همزة الوصل (\S+):'), [(('intro', 8), 'همزة الوصل'), (('intro', 9), 'رسمًا: هي رأس صاد'), (('L6-D', 2), 'ولضرورة البدء لفظًا')]),
    ]),
    ('إشارات الوقف', ('WS-A', 0, 'الوقف: هو إحدى حالات التلاوة'), [
        ('رؤوس الآي', None, [(('WS-A', 1), '١ على رؤوس الآي')]),
        (None, (('WS-A', 3), None), [(('WS-A', 3), None), (('WS-A', 4), 'يجوز الوقف على ـو')]),
        (None, (('WS-A', 5), None), [(('WS-A', 5), None), (('WS-A', 6), 'يجوز الوقف على')]),
        (None, (('WS-A', 7), None), [(('WS-A', 7), None), (('WS-A', 8), 'يجوز الوقف على ألف')]),
        (None, (('WS-A', 9), None), [(('WS-A', 9), None), (('WS-A', 10), 'يجوز للقارئ الوقف')]),
        (None, (('WS-A', 11), None), [(('WS-A', 11), None), (('WS-A', 12), 'يلزم الوقف على لفظ الجلالة')]),
        ('السجود', (('WS-B', 0), None), [(('WS-B', 0), None), (('WS-B', 1), 'الإشارة للدلالة على موضع السجود')]),
        ('الأجزاء والأحزاب', (('WS-B', 2), None), [(('WS-B', 2), None)]),
        ('السّكت', (('WS-B', 3), r'\((س)\)'), [(('WS-B', 4), 'السّكت: هو آلية للوقف'), (('WS-B', 5), 'رسمًا : تظهر إشارة السّكت'), (('WS-B', 6), '-وصلًا؛ فوق موضع السكت')]),
    ]),
]
LEAD = re.compile(r'^\s*(?:[اب-ده1-9١-٩]\s*[-–]|[-–])\s*')


def build_marks(course):
    SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}

    def para(ref):
        sid, k = ref
        return course['intro'][k] if sid == 'intro' else SEC[sid]['rule'][k]

    def show(p):
        """Her paragraph as she wrote it: braces mark Quranic words, words with Quranic marks go in the Quranic font."""
        p = LEAD.sub('', p.strip()) if not SIGN.match(p.strip()) else p.strip()
        return quran_font(re.sub(r'\{([^}]*)\}', r'<span class="q">\1</span>', p))

    def sign_of(ref, holder):
        p = para(ref)
        if holder is None:                       # a pause mark: the sign opens her paragraph
            m = re.match(rf'\s*([{MARK}جس])', p)
            assert m, (ref, p[:30])
            s = m.group(1)
        else:
            m = re.search(holder, p.strip())
            assert m, (ref, holder, p[:60])
            s = ' '.join(x for x in SIGN.findall(m.group(1)) if x.strip())
        assert s.strip(), (ref, holder)
        # a mark alone is drawn on a tatweel, so it shows where it sits on a letter
        return ' '.join(('ـ' + x) if re.fullmatch(f'[{MARK}]+', x) else x for x in s.split())

    groups, n = [], 0
    for gtitle, lead, entries in MARKS:
        g = {'title': gtitle, 'lead': '', 'items': []}
        if lead:
            p = para(lead[:2]); assert p.startswith(lead[2]), (lead, p[:40]); g['lead'] = show(p)
        for name, sref, prefs in entries:
            paras = []
            for ref, start in prefs:
                p = para(ref)
                assert start is None or p.strip().startswith(start), (ref, start, p[:50])
                paras.append(show(p))
            sign = sign_of(*sref) if sref else ''
            g['items'].append({'name': quran_font(name) if name else '', 'sign': sign, 'paras': paras})
            n += 1
        groups.append(g)
    return groups, n


def marks_html(groups):
    out = []
    for g in groups:
        out.append(f'<section><h2>{g["title"]}</h2>' + (f'<p class="lead">{g["lead"]}</p>' if g['lead'] else ''))
        for it in g['items']:
            out.append(f'<article>{"<div class=sign><span class=q>" + it["sign"] + "</span></div>" if it["sign"] else ""}'
                       f'<div>{"<h3>" + it["name"] + "</h3>" if it["name"] else ""}{"".join("<p>" + p + "</p>" for p in it["paras"])}</div></article>')
        out.append('</section>')
    return ''.join(out)


ABOUT = """
<section><h2>الكتاب</h2>
<p>«السنية في التلاوة العملية» لسناء صبحي الحطاب. أبوابه التسعة هنا بترتيب الكتاب، وقواعده بنصّ المؤلّفة كما كتبتها، وأمثلته من جداولها.</p></section>
<section><h2>الأصوات</h2>
<p>التسجيلات بصوت المؤلّفة. وحيث تقول البطاقة «بصوت المنشاوي» فهو ترتيل الشيخ محمد صدّيق المنشاوي، مقطوعًا من تلاوته للآية عند الكلمات المطلوبة، ومن تلاوته تُسمع الآية كاملة.</p>
<p>مصدر ترتيل المنشاوي: نسخة Quran.com.</p></section>
<section><h2>النص القرآني</h2>
<p>كل كلمة قرآنية في الموقع مأخوذة من جداول الكتاب أو من قائمة تسجيل القارئة، والآيات كاملةً من نص المصحف العثماني برواية حفص عن عاصم (من حزمة quran-json، عن موسوعة القرآن الكريم quranenc.com)، ولا يُكتب شيء منها باليد.</p>
<p>ويُرسم بخط مجمّع الملك فهد لطباعة المصحف الشريف (KFGQPC HAFS Uthmanic Script)، كما هو دون أي تعديل، وبرخصته التي تسمح باستعماله ونشره مجانًا. وسائر النص بخطّي IBM Plex Sans Arabic وNoto Kufi Arabic.</p></section>
<section><h2>على جهازك</h2>
<p>بلا حساب ولا إعلانات. تقدّمك وتسجيل صوتك يبقيان على هاتفك، ولا يُرسل منهما شيء. قياس طول قراءتك يجري على الهاتف نفسه.</p>
<p>بعد أول فتح تُحفظ الدورة على الهاتف وتعمل دون إنترنت. أمّا تلاوة الآيات كاملة فتُحفظ كلُّ آية بعد أن تسمعها أول مرة.</p>
<p>المراجعة وتقدّمك محفوظان على هذا الهاتف وحده.</p></section>
<section><h2>الفاحص</h2>
<p>بعد «دورك» يمكن أن يسمع الفاحص قراءتك ويقارنها بقراءتها. هو نموذج كلام يعمل على هاتفك، ولا يُرسل تسجيلك إلى أي مكان، ويُنزَّل مرة واحدة بعد موافقتك. وهو آلي قد يخطئ، ولا يغني عن معلّم، وما يقوله ليس حكمًا على قراءة أحد.</p>
<p>النموذج zipformer_p-arabic-v3 من Quran Lab، برخصة Quran-Lab No-Profit License 1.3: مجاني، لا يُباع ولا يُؤخذ على ما يعمل به مال. ويعمل في المتصفح بمكتبة ONNX Runtime Web (رخصة MIT).</p></section>
<section><h2>الصور</h2>
<p>صور المصاحف القديمة في أول كل باب: أوراق من مصاحف كوفية في متحف كليفلاند للفنون، ملكية عامة (CC0). وسائر الصور صُنعت للموقع، بلا كتابة.</p></section>
"""


def page(tpl, title, body, back='./'):
    # the open double damma is written U+065E in the source; the Quranic font draws it only as U+08F1 (as in lesson.html)
    return tpl.replace('__TITLE__', title).replace('__BODY__', body).replace('__BACK__', back).replace('\u065e', '\u08f1')


# ---- terms.html «كلمات مفتاحيّة» (ADOPT_PLAN P5, batch 2; Dr. Ayman, 5 Dec: a link on the index, the empty brackets
# dropped, «المد لغة...» left out until the author decides on the lesson map). Her paragraphs from course.json intro,
# chosen by number and checked by the words each starts with. The term names are hers: the words she defines.
# «ما المصطلح؟» shows the part of her paragraph after the term (the term itself taken off) and offers three of her terms.
TERMS = [
    ('الحرف', [(1, '«صوت» يعتمد على مخرج معين'), (2, 'رسمًا: تأتي الحروف')], (1, None)),
    ('حرف المدّ', [(3, '(حرف المدّ)'), (4, 'و «لجميع الحروف مخرج محقق')], (3, '(حرف المدّ)')),
    ('الأصوات المدّيّة', [(6, 'الأصوات المدّيّة(حروف المدّ)هي'), (7, 'رسمًا: تأتي الأصوات المدّيّة')], None),
    ('همزة الوصل', [(8, 'همزة الوصل'), (9, 'رسمًا: هي رأس صاد')], (8, 'همزة الوصل ٱ:')),
    ('زمن اللفظ', [(10, 'زمن اللفظ:')], None),   # her definition names the term and «الحركة»: no question
    ('الحركة', [(11, 'الحركة:'), (12, 'الحركة الواحدة=')], (11, 'الحركة:')),
]


def terms(course):
    intro = course['intro']
    assert intro[0].startswith('كلمات مفتاحيّة'), intro[0]

    def clean(p):   # the empty brackets are her footnote marks, dropped (Dr. Ayman, 5 Dec)
        p = re.sub(r'\s*\(\s*\)', '', p)
        # a mark alone in brackets is drawn on a tatweel, so it shows where it sits on a letter (as on marks.html)
        p = re.sub(rf'\(\s*([{MARK}]+)\s*\)', lambda m: '(<span class="q">ـ' + m.group(1) + '</span>)', p)
        return re.sub(r'\s{2,}', ' ', p).strip()

    cards, quiz = [], []
    for name, paras, q in TERMS:
        ps = []
        for k, start in paras:
            assert intro[k].strip().startswith(start), (k, start, intro[k][:40])
            t = clean(intro[k])
            if k == paras[0][0] and t.startswith('(' + name + ')'):   # the term is the card's title already
                t = t[len(name) + 2:].strip()
            ps.append(t)
        cards.append({'name': name, 'paras': ps})
        if q:
            k, cut = q
            t = clean(intro[k])
            if cut:
                assert t.startswith(cut), (k, cut); t = t[len(cut):].strip()
            assert name not in t, (name, t)
            quiz.append({'def': t, 'ans': name})
    return cards, quiz


def terms_html(cards, quiz):
    import json as _j
    out = ['<section><h2>كلمات مفتاحيّة</h2>']
    for c in cards:
        out.append(f'<article><div><h3>{c["name"]}</h3>{"".join("<p>" + quran_font(p) + "</p>" for p in c["paras"])}</div></article>')
    out.append('</section><section class="quiz" id="quiz"></section>')
    names = [c['name'] for c in cards]
    js = '''<script>
const Q = __Q__, NAMES = __N__, AR = (n) => String(n).replace(/\\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
const box = document.getElementById('quiz'); let k = 0, score = 0, first = true;
function opts(a) {   // the answer and two other terms, in a fixed shuffle so a reload asks the same
  const o = NAMES.filter((n) => n !== a); const s = (a.length + k) % o.length;
  const two = [o[s], o[(s + 1) % o.length]]; const at = k % 3; two.splice(at, 0, a); return two;
}
function show() {
  if (k >= Q.length) { box.innerHTML = `<h2>ما المصطلح؟</h2><p class="lead">أصبت ${AR(score)} من ${AR(Q.length)} من أول محاولة.</p><button class="opt" id="again">أعد</button>`;
    document.getElementById('again').onclick = () => { k = 0; score = 0; first = true; show(); }; return; }
  const q = Q[k];
  box.innerHTML = `<h2>ما المصطلح؟ <small>${AR(k + 1)} من ${AR(Q.length)}</small></h2><p class="lead def">${q.def}</p>
    <div class="opts">${opts(q.ans).map((o) => `<button class="opt">${o}</button>`).join('')}</div><p class="said" id="said"></p>`;
  box.querySelectorAll('.opt').forEach((b) => b.onclick = () => {
    const ok = b.textContent === q.ans;
    if (ok && first) score++;
    first = false; b.classList.add(ok ? 'yes' : 'no');
    document.getElementById('said').innerHTML = ok ? `أحسنت: ${q.ans}. <button class="opt next" id="nxq">التالي</button>` : 'حاول مرة أخرى';
    if (ok) { box.querySelectorAll('.opt:not(.next)').forEach((x) => x.disabled = true); document.getElementById('nxq').onclick = () => { k++; first = true; show(); }; }
  });
}
show();
</script>'''
    css = '''<style>
.quiz h2 small{font-size:13px;color:var(--soft);font-weight:500}
.quiz .def{font-size:16px;line-height:1.9;background:#F1E3C2;border-radius:10px;padding:10px 12px}
.opts{display:flex;flex-direction:column;gap:8px;margin:12px 0 6px}
.opt{min-height:48px;border-radius:24px;border:1px solid var(--line);background:#fff8ea;color:var(--ink);font:600 16px 'Readex Pro';cursor:pointer;padding:6px 16px}
.opt.yes{background:#CDEBD6;border-color:#2E7D5B}
.opt.no{background:#EADCC0;opacity:.6}
.opt.next{min-height:40px;background:var(--saffron);color:#2B2118;border:0;margin-inline-start:8px}
.said{min-height:44px;font-size:15px;color:var(--soft);display:flex;align-items:center;flex-wrap:wrap;gap:6px}
@media (prefers-color-scheme:dark){.quiz .def{background:#352D1F}.opt{background:#3A3122;color:#EADCC0}.opt.yes{background:#24493A;border-color:#7FE0B5}.opt.no{background:#2B2519}.opt.next{color:#2B2118}}
</style>'''
    return css + ''.join(out) + js.replace('__Q__', _j.dumps(quiz, ensure_ascii=False)).replace('__N__', _j.dumps(names, ensure_ascii=False))
