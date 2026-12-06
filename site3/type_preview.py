"""P8 «type» (batch 3): the new fonts, live since 6 Dec (Dr. Ayman: «الخطوط تمام»). Dr. Ayman, 5 Dec (Q4): «ابحث في Quran.com او منصة فنار او غيرها إذا
لم تجد استعمل خط مجمع الملك فهد على مسؤوليتي». No open-licensed Hafs font was found, so the Quranic words use the
King Fahd Complex's «KFGQPC HAFS Uthmanic Script» version 0.18 (UthmanicHafs1Ver18.ttf, Quran.com's copy at
verses.quran.foundation/fonts/quran/hafs/uthmanic_hafs/), shipped as it is: its licence allows use, copy and
distribution free of cost and forbids any change (no subsetting, no conversion, no renaming). Text in IBM Plex Sans
Arabic, headings in Noto Kufi Arabic (both SIL OFL, from Google Fonts).
The Complex's font draws its letters about 10-25% smaller than Amiri Quran at the same font size (measured on card words
without marks), so its @font-face carries size-adjust: 115% (the drawing is scaled; the font file stays as it is).

retype(html) turns a built page into the new fonts. The Complex's font draws the open double damma as U+065E (the
book's own code point); Amiri Quran needs U+08F1, so today's build converts it, and retype converts it back.
Nothing else in the text changes.
"""
import hashlib
import re

FONT_FILE = 'UthmanicHafs1Ver18.ttf'
FONT_SHA256 = 'a0636e68e375af9552470d67773936f54d536e6586ce2608311b2fe7f9cbec3a'
GOOGLE = ('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700'
          '&family=Noto+Kufi+Arabic:wght@500;600;700&display=swap')
CSS = ("@font-face{font-family:'KFGQPC Hafs';src:url(type/%s) format('truetype');font-display:block;size-adjust:115%%}"
       "h1,h2,.title,.head h1,.top h1{font-family:'Noto Kufi Arabic',sans-serif!important}" % FONT_FILE)


def check_font(path):
    assert hashlib.sha256(open(path, 'rb').read()).hexdigest() == FONT_SHA256, 'the Complex font file changed: ' + path


def retype(html, folder='type/'):
    # folder: where the page finds the font (assets/ once live, so it joins the offline download)
    html = re.sub(r'https://fonts\.googleapis\.com/css2\?family=Readex\+Pro[^"]*', GOOGLE.replace('&', '&amp;') if '&amp;' in html else GOOGLE, html, count=1)
    html = html.replace("'Readex Pro'", "'IBM Plex Sans Arabic'")
    html = html.replace("'Amiri Quran','Amiri',serif", "'KFGQPC Hafs',serif").replace("'Amiri Quran',serif", "'KFGQPC Hafs',serif")
    assert 'Readex' not in html and 'Amiri Quran' not in html.split('<script')[0], 'a font was left unchanged'
    html = html.replace('<style>', '<style>' + CSS.replace('url(type/', 'url(' + folder), 1)
    return html.replace('ࣱ', 'ٞ')


def samples_page(tpl, chapters, terms_html):
    """Today's fonts beside the new ones, on text taken from the built pages (nothing typed here)."""
    def word(cid, k=0):
        for st in chapters[cid]['steps']:
            if st['t'] == 'rows':
                its = st['items']
                if len(its) > k:
                    return its[k]['word']
        raise SystemExit('type preview: no card word in ' + cid)
    rule = re.search(r'<article><div><h3>الحركة</h3>(<p>.*?</p>)', terms_html).group(1)
    words = [word('tafkhim'), word('madd'), word('tanwin', 1), word('ibtida')]
    def pair(lbl, body):
        return ('<section><h2>%s</h2><div class="cmpt"><div><small>اليوم</small><div class="old">%s</div></div>'
                '<div><small>المقترح</small><div class="new">%s</div></div></div></section>' % (lbl, body.replace(chr(0x65e), chr(0x8f1)), body.replace('ࣱ', 'ٞ')))
    body = ('<style>' + CSS + '.cmpt{display:grid;gap:10px}.cmpt small{color:#8a6a2a;font-size:12px}'
            '.cmpt>div{border-top:1px solid var(--line);padding-top:6px}'
            ".old{font-family:'Readex Pro'}.old .q,.old.q{font-family:'Amiri Quran',serif}"
            ".old h3{font-family:'Readex Pro'}.new h3{font-family:'Noto Kufi Arabic'}"
            ".new{font-family:'IBM Plex Sans Arabic'}.new .q,.new.q{font-family:'KFGQPC Hafs',serif}"
            '.w{font-size:34px;line-height:1.9;text-align:center}.r{color:#A8231D}</style>'
            '<link rel="stylesheet" href="%s">' % GOOGLE.replace('&', '&amp;') +
            '<section><p class="lead">صفحة معاينة: الخطوط الحالية فوق، والمقترحة تحتها. النص من الكتاب كما هو.</p>'
            '<p><a class="back" href="lesson-type.html#tafkhim">جرّب باب التفخيم بالخطوط المقترحة</a></p></section>' +
            pair('عنوان ونص من الكتاب', '<h3 style="font-size:20px">الحركة</h3>' + rule) +
            ''.join(pair('كلمة من بطاقة', '<div class="w q">%s</div>' % w) for w in words))
    return tpl.replace('__TITLE__', 'معاينة الخطوط').replace('__BODY__', body).replace('__BACK__', './')
