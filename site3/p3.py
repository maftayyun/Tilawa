"""P3 of ADOPT_PLAN (batch 2): lesson steps inside a chapter, built first for التفخيم on a preview page.

Each section of the chapter gets, around its cards (which stay as the author reviewed them):
  guess  «خمّن أولًا»: one of her examples, no red, «تُفخّم أم تُرقّق؟»; the answer comes after her rule, no score.
  worked «مثال محلول»: the same example; first press lights the focus letter red, second shows her rule word for word
         (the section's quote, chosen by hand in book_chapters.RULES) and the answer.
  the section's cards, unchanged.
  lookhere «انظر هنا»: two questions on two other cards of the section, the focus letter red.
  alone «وحدك»: the same question with no red («كما في المصحف»), and «مثال آخر» from her other examples.
The six «اسمع: تُفخّم أم تُرقّق؟» questions at the chapter's end go (Dr. Ayman, 5 Dec: «تحل محلها»).
TR-C «تفخيم نسبي» keeps the worked example only (Dr. Ayman, 5 Dec: «موافق»): the book never asks to choose among three.
TR-L (the upper drawing) has no verdict, so no new steps.

Every word and verdict comes from the built cards: the word from the card, the verdict from her caption on the card
(«تُفخّم ...» or «ترقق ...»; a caption with both, as «تفخم أو ترقق», gives none), the focus letter from the card's label
(«ص · تُفخّم», «سين · تُرقق») or the section's letter. Where the letter occurs more than once in a word the build stops
unless FOCUS names the occurrence by hand.
"""
import re

MARKS = 'ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ'   # haraka, Quranic marks, tatweel
CLUSTER = re.compile('([^\\s%s])([%s]*)' % (MARKS, MARKS))
NAMES = {'سين': 'س', 'عين': 'ع', 'كاف': 'ك', 'ميم': 'م', 'واو': 'و'}
SECTION_LETTER = {'TR-A': 'صضطظ', 'TR-B': 'قغخ', 'TR-C': 'قغخ', 'TR-D': 'ر', 'TR-E': 'ر', 'TR-F': 'ر', 'TR-G': 'ر',
                  'TR-H': 'ر', 'TR-I': 'ر', 'TR-J': 'ل', 'TR-K': ''}
NO_QUESTIONS = {'TR-C', 'TR-L'}
NO_WORKED = {'TR-L'}
# hand-picked occurrence (0-based, counting the section's letter in the word) where the letter repeats
FOCUS = {
    'TR-K-96-W': 0,   # وُجُوهࣱ: the first waw (the card: «واو · تُرقق», «متحرك بالضمة»)
}

YES = re.compile(r'تُ?فخّ?م|يُ?فخّ?م')
NO = re.compile(r'تُ?رقّ?ق|يُ?رقّ?ق')


def plain(h):
    return re.sub(r'<[^>]+>', '', h)


def verdict(it):
    """1 تُفخّم, 0 تُرقّق, None: from her caption and label on the card."""
    txt = ' '.join([plain(it.get('label', ''))] + [plain(a.get('cap', '')) for a in it['acts']])
    y, n = bool(YES.search(txt)), bool(NO.search(txt))
    return None if y == n else int(y)


def letters_for(sid, it):
    lab = plain(it.get('label', '')).split('·')[0].strip()
    if lab in NAMES:
        return NAMES[lab]
    if len(lab) == 1:
        return lab
    return SECTION_LETTER.get(sid, '')


def redden(word, sid, it, code):
    """The word with the focus letter (and its marks) in <span class="r">, in each part of «word ← stop form»."""
    want = letters_for(sid, it)
    if not want:
        raise SystemExit('p3: no focus letter for ' + code)
    parts = word.split('←')
    out = []
    for part in parts:
        hits = [m for m in CLUSTER.finditer(part) if m.group(1) in want]
        if sid == 'TR-J':   # the lam of the name of Allah: the doubled lam (لّ)
            hits = [m for m in hits if 'ّ' in m.group(2)]
        if len(hits) > 1:
            if code not in FOCUS:
                raise SystemExit('p3: %s occurs %d times in %s (%s): name the occurrence in FOCUS' % (want, len(hits), plain(part), code))
            hits = [hits[FOCUS[code]]]
        if not hits:
            raise SystemExit('p3: %s not found in %s (%s)' % (want, plain(part), code))
        m = hits[0]
        out.append(part[:m.start()] + '<span class="r">' + m.group(0) + '</span>' + part[m.end():])
    return '←'.join(out)


def sid_of(st):
    for it in st['items']:
        for a in it['acts']:
            if a.get('code'):
                return re.sub(r'^MN-', '', a['code'])[:4]
    return None


def card(it, sid):
    """A question card: the card's word, its clip, her verdict, the focus letter red."""
    a = next((a for a in it['acts'] if a.get('code')), None)
    v = verdict(it)
    if a is None or v is None:
        return None
    return {'word': it['word'], 'red': redden(it['word'], sid, it, a['code']), 'code': a['code'], 'said': a.get('said', ''), 'yes': bool(v)}


def build(chapter, course_chapter):
    """Returns a copy of the chapter's steps with P3's steps; the cards themselves are untouched."""
    titles = {s['id']: s['title'] for s in course_chapter['sections']}
    steps, summary, log = [], [], []
    for st in chapter['steps']:
        if st['t'] == 'verdict':
            continue
        if st['t'] != 'rows':
            steps.append(st)
            continue
        sid = sid_of(st)
        cards = [c for c in (card(it, sid) for it in st['items']) if c]
        first = cards[0] if cards else None
        if first and sid not in NO_WORKED:
            if sid not in NO_QUESTIONS:
                steps.append({'t': 'guess', 'word': first['word'], 'code': first['code']})
            steps.append({'t': 'worked', 'tag': st['tag'], 'word': first['word'], 'red': first['red'], 'quote': st['quote'],
                          'yes': first['yes'], 'code': first['code'], 'said': first['said'], 'guess': sid not in NO_QUESTIONS})
        steps.append(st)
        if first and sid not in NO_QUESTIONS:
            rest = cards[1:]
            # two look-here cards; in a section with both verdicts, one of each
            look = rest[:2]
            if len({c['yes'] for c in cards}) > 1:
                y = [c for c in rest if c['yes']][:1]
                n = [c for c in rest if not c['yes']][:1]
                look = (y + n) if len(y + n) == 2 else rest[:2]
            others = [c for c in rest if c not in look] or [first] + look
            steps.append({'t': 'judge', 'kind': 'look', 'items': [dict(c, word=c['red']) for c in look]})
            steps.append({'t': 'judge', 'kind': 'alone', 'items': [others[0]], 'more': others[1:] + [c for c in cards if c not in others]})
            log.append('%s: guess/worked %s, look %s, alone %s (+%d more)' % (sid, plain(first['word']), ' / '.join(plain(c['word']) for c in look), plain(others[0]['word']), len(cards) - 1))
        if sid:
            ex = (first or {'word': st['items'][0]['word']})['word'].split('←')[0].strip()
            summary.append({'label': st['tag'], 'ex': ex})
    return steps, summary, log
