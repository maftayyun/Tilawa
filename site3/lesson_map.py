"""P4 (batch 2): the lesson map of one chapter, for the author's approval, as a PDF she can fill in.

usage: python3 -I site3/lesson_map.py <out dir of build.py> <pdf path> <book dir>

One PDF for the whole book, so the author reviews it once (Dr. Ayman, 5 Dec): the key-terms page, then each chapter
that has lesson steps. Today: التفخيم.

Reads the built preview (lesson-p3.html: the chapter's cards, her rule quotes and the P3 roles), and writes:
  - site3/lesson_map.json: the map by reference only (section ids, the codes each lesson uses, the P3 roles). No book text,
    so it can live on the code branch.
  - the PDF (book text inside, so it stays off the code branch): one page per lesson, with her title, her rule word for
    word, the table rows by code, Claude's opinion and suggestion, options to tick and room for her edits (form fields).
Dr. Ayman, 5 Dec: «اعمل بي دي أف وفيه مكان للتعديل مع رأيك ومقترحك وخيارات».
"""
import json, os, re, subprocess, sys

import pymupdf

CH = 'tafkhim'
# one lesson per section: each section is one of her rules (ADOPT_PLAN P4). Claude's opinion and the options per lesson
# are our own words, in her terms.
LESSONS = [
    ('TR-A', 'هذا القسم أطول أقسام الباب: ١٩ مثالًا لأربعة حروف. أقترح أن يبقى درسًا واحدًا لأن القاعدة واحدة للحروف الأربعة.',
     ['يبقى درسًا واحدًا', 'يُقسم درسين: (ص، ض) ثم (ط، ظ)']),
    ('TR-B', 'أقترح درسًا مستقلًّا لحالات التفخيم الأربع في (ق، غ، خ).',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي «تفخيم نسبي»']),
    ('TR-C', 'درس قصير بالمثال المحلول وحده، بلا أسئلة، لأن الكتاب لا يسأل عن «تفخيم نسبي» حكمًا ثالثًا (قرار د. أيمن).',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    ('TR-D', 'أقترح درسًا مستقلًّا: (ر) تُفخّم وصلًا بالفتحة والضمة، وفوقها سكون بعد مفتوح أو مضموم أو همزة الوصل.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (رۡ قبل ص، ط، ق)']),
    ('TR-E', 'قاعدة قصيرة بأربعة أمثلة. أقترح أن تبقى درسًا مستقلًّا لأن شرطها (اتصال ص، ط، ق) يختلف عن الدرس السابق.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس السابق']),
    ('TR-F', 'أقترح درسًا مستقلًّا للوقف على (ر) بالتسكين بعد مفتوح أو مضموم أو ألف أو واو.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع درس «ر: تُفخّم»']),
    ('TR-G', 'أقترح درسًا مستقلًّا لترقيق (ر). فيه ثلاثة أمثلة مسجّلة فقط، فيتكرّر مثال «خمّن» في سؤال «وحدك».',
     ['يبقى درسًا مستقلًّا', 'تُضاف أمثلة من الكتاب لها تسجيل']),
    ('TR-H', 'ثلاثة أمثلة: الحكم فيها بحركة الحرف قبل الساكن. أقترح أن يبقى درسًا مستقلًّا قبل حالات رواية حفص.',
     ['يبقى درسًا مستقلًّا', 'يُدمج مع الدرس التالي (حالات رواية حفص)']),
    ('TR-I', 'ثمانية أمثلة مختلفة الحكم. مثال «فِرۡقٖ» (تفخم أو ترقق) لا يدخل الأسئلة لأن حكمه ليس واحدًا.',
     ['يبقى درسًا مستقلًّا', 'يُقسم: ما يُفخّم، ثم ما يُرقّق']),
    ('TR-J', 'أقترح درسًا مستقلًّا للام في لفظ الجلالة: تُفخّم في خمس حالات وتُرقّق في حالتين.',
     ['يبقى درسًا مستقلًّا', 'يُقسم: التفخيم، ثم الترقيق']),
    ('TR-K', 'أقترح درسًا مستقلًّا. ويمكن أن يأتي بعد الدرس الأول (ص، ض، ط، ظ) ليقابل ما يُفخّم دائمًا بما يُرقّق دائمًا.',
     ['يبقى في مكانه', 'يُنقل بعد الدرس الأول']),
    ('TR-L', 'هذه القاعدة عن الرسم لا عن التفخيم، فليس فيها سؤال «تُفخّم أم تُرقّق؟». أقترح أن تبقى آخر الباب.',
     ['تبقى آخر الباب', 'تُنقل إلى باب آخر: ____']),
]
ROLE = {'guess': 'خمّن أولًا، ثم المثال المحلول', 'look': 'انظر هنا (الحرف أحمر)', 'alone': 'وحدك (كما في المصحف)'}


def load(out):
    h = open(os.path.join(out, 'lesson-p3.html'), encoding='utf-8').read()
    m = re.search(r'const ALL = (\{.*?\});\n', h, re.S)
    return json.loads(m.group(1).replace('<\\/', '</'))[CH]


def sections(ch):
    """sid -> {tag, quote, cards: [(code, word)], nocl: [words], roles: {guess: (code, word), look: [...], alone: [...]}}"""
    out, cur, pending = {}, None, {}
    for st in ch['steps']:
        if st['t'] in ('guess', 'worked') and 'guess' not in pending:
            pending['guess'] = (st['code'], st['word'])
        elif st['t'] == 'rows':
            codes = [(a['code'], it['word']) for it in st['items'] for a in it['acts'] if a.get('code')]
            sid = re.sub(r'^MN-', '', codes[0][0])[:4]
            cur = out[sid] = {'tag': st['tag'], 'quote': st['quote'], 'cards': codes, 'roles': dict(pending),
                              'nocl': [it['word'] for it in st['items'] if not any(a.get('code') for a in it['acts'])]}
            pending = {}
        elif st['t'] == 'judge':
            if st['kind'] == 'look':
                cur['roles']['look'] = [(c['code'], re.sub(r'<[^>]+>', '', c['word'])) for c in st['items']]
            else:
                cur['roles']['alone'] = [(c['code'], c['word']) for c in st['items'] + st['more']]
    return out


def page_html(ch, secs, terms):
    css = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:'Readex Pro',sans-serif;color:#2B2118;background:#fff}
.page{width:794px;height:1123px;padding:48px 52px;position:relative;overflow:hidden;page-break-after:always;direction:rtl}
.q{font-family:'Amiri Quran',serif;font-size:1.25em;line-height:1.9}
h1{font-size:26px;margin:0 0 6px;color:#2E2A1A}
h2{font-size:20px;margin:0 0 4px;color:#2E2A1A}
.n{color:#8A6416;font-size:14px;font-weight:600}
.sec{margin:12px 0 0}
.sec b.h{display:block;font-size:13px;color:#8A6416;margin-bottom:4px}
.rule{background:#FBF3E2;border-right:4px solid #C9A24A;padding:8px 12px;font-size:14px;line-height:1.9}
.cards{font-size:13px;columns:2;column-gap:20px}
.cards div{break-inside:avoid;display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid #eee}
.cards code{font-size:11px;color:#666;direction:ltr}
.mine{background:#F3F6F0;border:1px dashed #9BB08A;padding:8px 12px;font-size:13.5px;line-height:1.8}
.opt{display:flex;align-items:center;gap:10px;font-size:14px;margin:6px 0}
.box{width:16px;height:16px;border:1.5px solid #2B2118;border-radius:3px;flex:none}
.field{border:1px solid #bbb;border-radius:6px;background:#fcfcfc}
.small{font-size:12px;color:#666}
.roles div{font-size:13px;display:flex;gap:8px;align-items:baseline}
.roles span.l{color:#8A6416;min-width:170px}
"""
    fonts = '<link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@400;600;700&family=Amiri+Quran&display=swap" rel="stylesheet">'
    pages = [f"""<div class="page"><div class="n">السنية في التلاوة العملية · خريطة الدروس</div>
<h1>خريطة الدروس للمراجعة</h1>
<p style="font-size:15px;line-height:2">في هذا الملف: صفحة «كلمات مفتاحيّة»، ثم باب «{ch['title']}». وتُضاف إليه الأبواب الأخرى حين تُبنى دروسها، فتراجعينه مرة واحدة.</p>
<p style="font-size:15px;line-height:2">نقترح أن يُقسم الباب على الموقع دروسًا قصيرة، لكل درس قاعدة واحدة من قواعدك، فيتوقف المتعلّم بعد درس ويعود إلى ما يليه.
لا يُقسم شيء قبل موافقتك على هذه الخريطة.</p>
<p style="font-size:15px;line-height:2">في كل صفحة درس واحد: عنوانه، وقاعدته بنصّها من الكتاب، والأمثلة التي يستعملها (برموز قائمة القارئة)، وأيّ مثال يكون «خمّن أولًا» و«انظر هنا» و«وحدك».
وتحتها رأينا واقتراحنا، وخيارات تضعين عليها علامة، ومكان لتعديلك.</p>
<p style="font-size:15px;line-height:2">الحقول قابلة للكتابة في برامج قراءة PDF (مثل Adobe Acrobat Reader، أو «المعاينة» على Mac). ويمكن أيضًا طباعتها والكتابة عليها.</p>
<div class="sec"><b class="h">ملاحظات عامة على الخريطة</b><div class="field" data-f="general" style="height:300px"></div></div>
</div>"""]
    pages.append(terms_page(terms))
    for k, (sid, opinion, opts) in enumerate(LESSONS, 1):
        s = secs[sid]
        cards = ''.join(f'<div><span class="q">{w}</span><code>{c}</code></div>' for c, w in s['cards'])
        nocl = (f'<div class="small">وأمثلة من الكتاب بلا تسجيل: <span class="q">{"، ".join(s["nocl"])}</span></div>' if s['nocl'] else '')
        r = s['roles']
        roles = ''
        if 'guess' in r:
            roles += f'<div><span class="l">{ROLE["guess"] if "look" in r else "المثال المحلول"}</span><span class="q">{r["guess"][1]}</span></div>'
        if 'look' in r:
            roles += f'<div><span class="l">{ROLE["look"]}</span><span class="q">{"، ".join(w for _, w in r["look"])}</span></div>'
        if 'alone' in r:
            roles += f'<div><span class="l">{ROLE["alone"]}</span><span class="q">{r["alone"][0][1]}</span><span class="small">ثم «مثال آخر» من بقية الأمثلة</span></div>'
        roles = roles or '<div class="small">لا أسئلة في هذا الدرس.</div>'
        opt = ''.join(f'<div class="opt"><span class="box" data-c="{sid}-o{j}"></span>{o}</div>' for j, o in enumerate(opts + ['غير ذلك (اكتبيه في التعديل)']))
        pages.append(f"""<div class="page"><div class="n">باب «{ch['title']}» · الدرس {k} من {len(LESSONS)} · <span style="direction:ltr;display:inline-block">{sid}</span></div>
<h2>{s['tag']}</h2>
<div class="sec"><b class="h">القاعدة بنصّها من الكتاب</b><div class="rule">{'<br>'.join(s['quote'])}</div></div>
<div class="sec"><b class="h">الأمثلة المسجّلة ({len(s['cards'])})</b><div class="cards">{cards}</div>{nocl}</div>
<div class="sec roles"><b class="h">أدوار الأمثلة في الدرس</b>{roles}</div>
<div class="sec"><b class="h">رأينا ومقترحنا</b><div class="mine">{opinion}</div></div>
<div class="sec"><b class="h">خياركِ</b>{opt}</div>
<div class="sec"><b class="h">عنوان آخر للدرس (إن أردتِ)</b><div class="field" data-f="{sid}-title" style="height:34px"></div></div>
<div class="sec" style="flex:1"><b class="h">تعديلكِ أو ملاحظتكِ</b><div class="field" data-f="{sid}-note" data-fill="1" style="height:60px"></div></div>
</div>""")
    return f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">{fonts}<style>{css}</style></head><body>{"".join(pages)}</body></html>'


def terms_page(t):
    """The key-terms page as on the site (terms.html), and the question Dr. Ayman left to her: «المد لغة...» (5 Dec)."""
    cards, mad = t
    rows = ''.join(f'<div style="margin-bottom:6px"><b>{c["name"]}</b>: {" ".join(c["paras"])}</div>' for c in cards)
    opts = ['تُضاف إلى بطاقة «حرف المدّ»', 'تبقى خارج الموقع', 'غير ذلك (اكتبيه في التعديل)']
    opt = ''.join(f'<div class="opt"><span class="box" data-c="terms-o{j}"></span>{o}</div>' for j, o in enumerate(opts))
    return f"""<div class="page"><div class="n">قبل أن تبدأ · رابط في الفهرس</div>
<h2>كلمات مفتاحيّة</h2>
<div class="sec"><b class="h">كما هي على الموقع الآن (بنصّك من المقدّمة، والأقواس الفارغة محذوفة)</b><div class="rule" style="font-size:12.5px;line-height:1.85">{rows}</div>
<div class="small">وبعدها سؤال «ما المصطلح؟»: يظهر التعريف، ويختار المتعلّم المصطلح من ثلاثة (الحرف، حرف المدّ، همزة الوصل، الحركة).</div></div>
<div class="sec"><b class="h">سؤال لكِ: هذه الفقرة من المقدّمة ليست على الموقع بعد</b><div class="rule">{mad}</div></div>
<div class="sec"><b class="h">رأينا ومقترحنا</b><div class="mine">الفقرة منقولة (بين علامتي تنصيص) وطويلة. لم نضعها حتى تختاري. إن أُضيفت فمكانها بطاقة «حرف المدّ».</div></div>
<div class="sec"><b class="h">خياركِ</b>{opt}</div>
<div class="sec"><b class="h">تعديلكِ أو ملاحظتكِ على الصفحة</b><div class="field" data-f="terms-note" data-fill="1" style="height:60px"></div></div>
</div>"""


def main(out, pdf, book):
    import pages
    course = json.load(open(os.path.join(book, 'course.json'), encoding='utf-8'))
    mad = course['intro'][5]
    assert mad.startswith('والمد لغة'), mad[:20]
    terms = (pages.terms(course)[0], re.sub(r'\s*\(\s*\)', '', mad).strip())
    ch = load(out)
    secs = sections(ch)
    ref = [{'lesson': k, 'sections': [sid], 'rule': 'book_chapters.RULES[%r]' % sid, 'codes': [c for c, _ in secs[sid]['cards']],
            'roles': {k2: ([c for c, _ in v] if isinstance(v, list) else v[0]) for k2, v in secs[sid]['roles'].items()}}
           for k, (sid, _, _) in enumerate(LESSONS, 1)]
    json.dump({'chapter': CH, 'status': 'proposal, for the author (5 Dec 2026)', 'lessons': ref},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lesson_map.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    src = os.path.join(out, 'lesson-map.html')
    open(src, 'w', encoding='utf-8').write(page_html(ch, secs, terms))
    # Chromium draws the Arabic and the Quranic text; the node Playwright that comes with it prints the PDF and the field boxes
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, pdf] = process.argv.slice(1);
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 794, height: 1123 } });
  await pg.goto('file://' + src); await pg.waitForTimeout(2500);
  await pg.evaluate(() => document.querySelectorAll('[data-fill]').forEach((f) => { const p = f.closest('.page').getBoundingClientRect(); const r = f.getBoundingClientRect(); f.style.height = Math.max(60, p.bottom - r.top - 48) + 'px'; }));
  const boxes = await pg.evaluate(() => [...document.querySelectorAll('[data-f],[data-c]')].map((e) => { const r = e.getBoundingClientRect(); const P = e.closest('.page'); const pr = P.getBoundingClientRect();
    return { name: e.dataset.f || e.dataset.c, check: !!e.dataset.c, page: [...document.querySelectorAll('.page')].indexOf(P), x: r.left - pr.left, y: r.top - pr.top, w: r.width, h: r.height }; }));
  await pg.pdf({ path: pdf, width: '794px', height: '1123px', printBackground: true, margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  console.log(JSON.stringify(boxes)); await b.close();
})();"""
    env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    boxes = json.loads(subprocess.run(['node', '-e', js, os.path.abspath(src), os.path.abspath(pdf)], capture_output=True, text=True, env=env, check=True).stdout)
    doc = pymupdf.open(pdf)
    f = 72 / 96
    for bx in boxes:
        page = doc[bx['page']]
        w = pymupdf.Widget()
        w.field_name = bx['name']
        w.rect = pymupdf.Rect(bx['x'] * f, bx['y'] * f, (bx['x'] + bx['w']) * f, (bx['y'] + bx['h']) * f)
        if bx['check']:
            w.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
        else:
            w.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
            w.field_flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE if bx['h'] > 40 else 0
            w.text_fontsize = 11
        page.add_widget(w)
    doc.save(pdf + '.tmp', garbage=3, deflate=True); doc.close(); os.replace(pdf + '.tmp', pdf)
    print('lesson map:', len(LESSONS), 'lessons,', sum(1 for b in boxes if b['check']), 'tick boxes,', sum(1 for b in boxes if not b['check']), 'text fields ->', pdf)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main(*sys.argv[1:4])
