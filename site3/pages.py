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
<p>ويُرسم بخط Amiri Quran.</p></section>
<section><h2>على جهازك</h2>
<p>بلا حساب ولا إعلانات. تقدّمك وتسجيل صوتك يبقيان على هاتفك، ولا يُرسل منهما شيء. قياس طول قراءتك يجري على الهاتف نفسه.</p>
<p>بعد أول فتح تُحفظ الدورة على الهاتف وتعمل دون إنترنت. أمّا تلاوة الآيات كاملة فتُحفظ كلُّ آية بعد أن تسمعها أول مرة.</p></section>
"""


def page(tpl, title, body, back='./'):
    # the open double damma is written U+065E in the source; the Quranic font draws it only as U+08F1 (as in lesson.html)
    return tpl.replace('__TITLE__', title).replace('__BODY__', body).replace('__BACK__', back).replace('\u065e', '\u08f1')
