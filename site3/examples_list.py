"""«الأمثلة المتاحة»: a companion list to the lesson maps (Dr. Ayman, 6 Dec: «قائمة تابعة لخرائط الدروس لكل درس الايات
المسجلة والكودات التابعة لها سمي الملف الأمثلة المتاحة واجعل المثال المستخدم في الموقع بلون معين»).

usage: python3 -I site3/examples_list.py <dir with the built lesson.html> <out dir> <book dir>
       (the book dir needs course.json, clip-check.txt, minsh_pass.txt, review-3_minshawi-new-cuts.csv, quran.json,
        sunniya_reader_list.csv; pip install pymupdf)

Every recorded clip, one row per code, by chapter and lesson in the maps' order (lesson_map.chapter_lessons):
  - her clips and al-Minshawi's approved cuts: course.json recs (the approved list v3);
  - the MN- cuts (review-3): review-3_minshawi-new-cuts.csv.
Columns: code, reader, mode, ayah (sura and ayah, the text from quran.json with the recorded words underlined), the speech
check (the build's verdicts: clip-check.txt for both readers' approved clips, which agrees with minsh_pass.txt for his;
the csv's speech_check for MN- cuts), and whether the live lesson.html uses the code. Rows used on the site are light green
(never red: red is only the focus letter). Writes <out dir>/الأمثلة المتاحة.pdf and .csv; nothing here goes in git but code.
"""
import csv, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lesson_map as M

MODE = {'W': 'صِل', 'Q': 'قِف', 'B': 'ابدأ'}
GREEN = '#E4EFE0'


def main(site, out, book):
    import review
    os.makedirs(out, exist_ok=True)
    course = json.load(open(os.path.join(book, 'course.json'), encoding='utf-8'))
    live = M.load(site, 'lesson.html')
    pool = review.build(live, M.ORDER)[0]
    html = open(os.path.join(site, 'lesson.html'), encoding='utf-8').read()
    used = set(re.findall(r'"(?:code|wasl|waqf)": ?"((?:MN-)?[A-Z0-9]+-[A-Z]\d?-\d+[a-z]?-[WQB])"', html))
    failed = {l.split('\t')[0] for l in open(os.path.join(book, 'clip-check.txt'), encoding='utf-8') if '\t' in l}
    A = M.Ayat(book)
    rows = []   # (code, reader, mode, keys, span, check, used)
    for ch in course['chapters']:
        for s in ch['sections']:
            for r in s['recs']:
                c = r['code']
                if r['reader'] == 'minshawi' and c not in A.clip:
                    # his approved cuts: the ayah from the list's context, the words from its note («الكلمة: …», «صِل: …»)
                    w = r['note'].split('|')[0].split(':', 1)[-1].strip()
                    A.clip[c] = '⟦%s⟧' % w
                    A.clip[c + '#ctx'] = r['context']
                rows.append([c, 'المنشاوي' if r['reader'] == 'minshawi' else 'المؤلّفة', 'رسب' if c in failed else 'نجح'])
    for r in csv.DictReader(open(os.path.join(book, 'review-3_minshawi-new-cuts.csv'), encoding='utf-8-sig')):
        A.clip[r['code']] = '⟦%s⟧' % r['words']
        A.clip[r['code'] + '#key'] = (int(r['sura']), int(r['ayah']))
        rows.append([r['code'], 'المنشاوي', 'نجح' if r['speech_check'] == 'pass' else 'رسب'])
    by = {}
    for code, who, chk in rows:
        by.setdefault(M.sid_of(code), []).append((code, who, chk))
    # the maps' order and titles
    order = []
    for k, cid in enumerate(M.ORDER, 2):
        ch = live[cid]
        for j, L in enumerate(M.chapter_lessons(cid, ch, course, pool), 1):
            order.append(('%02d' % k, ch['title'], j, L['sid'], M.plain(L['title'])))
    known = {sid for *_, sid, _ in order}
    assert set(by) <= known, set(by) - known
    body, table, n_all, n_used = [], [], 0, 0
    last = None
    for num, cht, j, sid, title in order:
        if num != last:
            body.append('<h2>%s — %s</h2>' % (num, cht))
            last = num
        lst = sorted(by.get(sid, []), key=lambda x: (re.sub(r'^MN-', '', x[0]), x[0]))
        nu = sum(c in used for c, _, _ in lst)
        n_all += len(lst); n_used += nu
        body.append('<h3>الدرس %d: %s <span class="sid">%s</span> <span class="cnt">متاحة %d · على الموقع %d</span></h3>' % (j, M.q(title), sid, len(lst), nu))
        if not lst:
            body.append('<p class="small">لا أمثلة مسجّلة لهذا القسم.</p>')
            continue
        tr = []
        for code, who, chk in lst:
            base = re.sub(r'^MN-', '', code)
            key = A.clip.get(code + '#key')
            if key:
                keys, span = [key], A.ayat.word_span(code, [key], A.text, A.clip)
            else:
                keys = A.ayat.locate(code, A.text, A.n, A.clip) or A.ayat.locate(base, A.text, A.n, A.clip)
                span = A.ayat.word_span(code, keys, A.text, A.clip) if keys else None
                if keys and not span:
                    span = A.ayat.word_span(base, keys, A.text, A.clip)
            if keys:
                words = ' '.join(A.text[k] for k in keys).split(' ')
                where = 'سورة %s، %d' % (A.sura[keys[0][0]], keys[0][1]) + ('–%d' % keys[-1][1] if len(keys) > 1 else '')
                ay = '<b>%s</b><br><span class="q">%s</span>' % (where, M.underline(words, span))
            else:
                where, ay = '', '<span class="small">لم تُحدَّد الآية</span>'
            u = code in used
            tr.append('<tr%s><td class="code">%s</td><td>%s</td><td>%s</td><td class="ay">%s</td><td>%s</td><td>%s</td></tr>' % (
                ' class="used"' if u else '', code, who, MODE[code[-1]], ay, chk, 'نعم' if u else 'لا'))
            table.append({'الملف': num, 'الباب': cht, 'الدرس': j, 'القسم': sid, 'عنوان الدرس': title, 'الرمز': code, 'القارئ': who,
                          'الحالة': MODE[code[-1]], 'الآية': where, 'فحص الكلام': chk, 'على الموقع': 'نعم' if u else 'لا'})
        body.append('<table><thead><tr><th>الرمز</th><th>القارئ</th><th>الحالة</th><th>الآية (الكلمات المسجّلة تحتها خط)</th><th>فحص الكلام</th><th>على الموقع</th></tr></thead><tbody>%s</tbody></table>' % ''.join(tr))
    css = """@page{size:A4;margin:16mm 12mm}
body{font-family:'Readex Pro',sans-serif;color:#2B2118;direction:rtl;font-size:11px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:18px 0 4px;color:#2E2A1A;break-after:avoid}
h3{font-size:13px;margin:12px 0 4px;color:#8A6416;break-after:avoid}
.sid,.code{direction:ltr;unicode-bidi:isolate;font-family:monospace;font-size:10px;color:#555}
.cnt{font-size:11px;color:#2B2118;font-weight:400;margin-right:8px}
table{width:100%;border-collapse:collapse;margin-bottom:6px}th,td{border:1px solid #DDD3BF;padding:3px 5px;vertical-align:top;text-align:right}
th{background:#FBF3E2;font-size:10.5px}tr{break-inside:avoid}thead{display:table-header-group}
tr.used td{background:""" + GREEN + """}
td.ay{width:52%}.q{font-family:'Amiri Quran',serif;font-size:13px;line-height:1.9}
u{text-decoration-color:#8A6416;text-decoration-thickness:1.5px;text-underline-offset:4px}
.small{color:#666;font-size:10.5px}.legend{display:inline-block;width:28px;height:12px;background:""" + GREEN + """;border:1px solid #9BB08A;vertical-align:middle}"""
    head = ('<h1>الأمثلة المتاحة</h1><p>قائمة تابعة لخرائط الدروس العشر: كل مثال مسجّل لكل درس، برمزه وقارئه وآيته، بترتيب الخرائط. '
            '«كلمات مفتاحيّة» (الملف 01) بلا أمثلة مسجّلة.</p>'
            '<p><span class="legend"></span> المثال المستخدم على الموقع اليوم. وغير الملوّن متاح ولم يُستعمل (لم يجتز فحص الكلام، أو زائد، أو حلّ محلّه تسجيل المنشاوي)، فيمكن اختياره بديلًا.</p>'
            '<p class="small">المصادر: القائمة المعتمدة (تسجيلاتك ومقاطع المنشاوي المعتمدة)، ومقاطع المنشاوي الجديدة (MN-) من المراجعة الثالثة. '
            'فحص الكلام: حكم البناء المحفوظ (clip-check.txt، وminsh_pass.txt، وقائمة MN-). نصّ الآيات من quran-json. '
            'المجموع: %d مثالًا متاحًا، منها %d على الموقع.</p>' % (n_all, n_used))
    page = '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">%s<style>%s</style></head><body>%s%s</body></html>' % (M.FONTS, css, head, ''.join(body))
    page = page.replace('ٞ', 'ࣱ')
    src = os.path.join(out, 'examples.html')
    open(src, 'w', encoding='utf-8').write(page)
    pdf = os.path.join(out, 'الأمثلة المتاحة.pdf')
    js = r"""const { chromium } = require('playwright');
(async () => { const [src, pdf] = process.argv.slice(1); const b = await chromium.launch(); const pg = await b.newPage();
  await pg.goto('file://' + src); await pg.evaluate(() => Promise.all(['16px "Readex Pro"', '16px "Amiri Quran"'].map((f) => document.fonts.load(f, 'اب'))).then(() => document.fonts.ready));
  const ok = await pg.evaluate(() => [document.fonts.check('16px "Readex Pro"'), document.fonts.check('16px "Amiri Quran"', 'اب')]);
  await pg.pdf({ path: pdf, format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#999"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    margin: { top: '14mm', bottom: '16mm', left: '12mm', right: '12mm' } });
  console.log(JSON.stringify(ok)); await b.close(); })();"""
    env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    r = subprocess.run(['node', '-e', js, os.path.abspath(src), os.path.abspath(pdf)], capture_output=True, text=True, env=env, check=True)
    assert all(json.loads(r.stdout)), 'font not loaded: ' + r.stdout
    os.remove(src)
    with open(os.path.join(out, 'الأمثلة المتاحة.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader(); w.writerows(table)
    import pymupdf
    print('examples: %d rows, %d used on the site, %d pages -> %s' % (n_all, n_used, pymupdf.open(pdf).page_count, pdf))


if __name__ == '__main__':
    main(*sys.argv[1:4])
