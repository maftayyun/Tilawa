"""Sample chapter in the new lesson pattern: الحروف السّاكنة (16 Dec 2026).

One unlinked preview page, built only from the confirmed page's data (classic/index.html on gh-pages) and her own
checked recordings (audio/<code>.mp3, the 307 of approved list v3; the 2 Dec al-Minshawi swap is NOT used here).
Nothing Quranic is typed in this file: every word, form, phrase and rule comes from that page's DATA.

Pattern, one screen per step, «التالي» to go on:
  see the letter in red and hear her  ->  her rule, word for word  ->  hear the difference  ->  worked examples
  ->  guess first, then hear her  ->  find it in an ayah  ->  say it yourself  ->  3 phrases not seen before.

usage: python3 -I site3/sample_sakin.py <gh-pages dir> <out html>
The out file goes on gh-pages only (book text and built pages never go on code branches).
"""
import json, os, re, sys

site, out = sys.argv[1:3]
page = open(os.path.join(site, 'classic', 'index.html'), encoding='utf-8').read()
DATA = json.loads(re.search(r'const DATA = (\{.*?\});\n', page).group(1).replace('<\\/', '</'))
U = {u['id']: u for u in DATA['units']}
plain = lambda s: re.sub(r'<[^>]+>', '', s)
MARKS = 'ً-ْٰۖ-ۭ'
SUK = 'ۡ'                      # the sukun of the Madani script
SHAKE = 'قطبجد'
CL = re.compile(r'([ء-يٱ][' + MARKS + r']*)$')

EX = {}
for uid in ('sak-m', 'sak-t'):
    for e in U[uid]['examples']:
        a = e['audio'][0]
        EX[a['code']] = dict(e, uid=uid, a=a)

def her(code):
    """one of her own checked recordings, the file unchanged since the checked set"""
    e = EX[code]; a = e['a']
    assert a['reader'] == 'author' and a['ok'], code
    assert os.path.exists(os.path.join(site, 'audio', code + '.mp3')), code
    assert 'span class="r"' in e['word'] and a['said'], code
    return e

def red_last(form):
    m = CL.search(form)
    return form[:m.start()] + '<span class="r">' + m.group(1) + '</span>'

def red_letter(word):
    return re.search(r'<span class="r">([ء-يٱ])', word).group(1)

def item(code):
    e = her(code)
    stop = code.endswith('-Q')
    shakes = e['uid'] == 'sak-m'
    L = red_letter(e['word'])
    assert (L in SHAKE) == shakes, code
    if stop:
        assert e['form'], code
    return {'code': code, 'word': e['word'], 'form': red_last(e['form']) if stop else '', 'stop': stop,
            'shakes': shakes, 'letter': L, 'said': e['a']['said'], 'how': e['label']}

def phrase_with_red(code):
    """her phrase, with the red letter of the book's word inside it"""
    e = her(code); said = e['a']['said']
    m = re.search(r'<span class="hit">(.*?)</span>', said)
    assert plain(m.group(1)) == plain(e['word']), code
    return said[:m.start()] + '<span class="hit">' + e['word'] + '</span>' + said[m.end():]

def find_item(code):
    """a phrase in which exactly one word has a shaking letter that is sakin (sukun mark, or stopped at the end)"""
    e = her(code); words = plain(e['a']['said']).split()
    sk = re.compile('[' + SHAKE + '][' + MARKS + ']*' + SUK)
    good = [i for i, w in enumerate(words) if sk.search(w)]
    if code.endswith('-Q'):
        last = re.search(r'([ء-يٱ])[' + MARKS + r']*$', words[-1]).group(1)
        if last in SHAKE and len(words) - 1 not in good:
            good.append(len(words) - 1)
    assert len(good) == 1, (code, good)
    w = words[good[0]]
    m = sk.search(w)
    by_stop = not m
    letter = m.group(0)[0] if m else re.search(r'([ء-يٱ])[' + MARKS + r']*$', w).group(1)
    return {'code': code, 'words': words, 'answer': good[0], 'stop': code.endswith('-Q'), 'letter': letter, 'byStop': by_stop}

q_rasm = U['sak-m']['learn']['quote'][0]
q_shake = U['sak-m']['learn']['quote'][1]
q_still = U['sak-t']['learn']['quote'][0]
km, kt = U['sak-m']['learn']['key'], U['sak-t']['learn']['key']
assert q_rasm.startswith('رسمًا') and 'المهتزّة' in q_shake and 'الثابتة' in q_still

steps = [
    {'t': 'intro'},
    {'t': 'see', 'quote': q_rasm, 'items': [item('L3-B1-01-W'), item('L3-B2-03-Q')]},
    {'t': 'kind', 'quote': q_shake, 'glyphs': km['glyphs'], 'say': km['say'], 'items': [item('L3-A1-01-W'), item('L3-A2-01-Q')]},
    {'t': 'diff', 'quote': q_still, 'say': kt['say'], 'a': item('L3-A2-01-Q'), 'b': item('L3-B2-03-Q')},
    {'t': 'worked', 'it': item('L3-A2-04-Q')},
    {'t': 'worked', 'it': item('L3-B2-12-Q')},
    *[{'t': 'guess', 'it': item(c)} for c in ('L3-A2-02-Q', 'L3-B1-02-W', 'L3-A2-05-Q', 'L3-B2-06-Q', 'L3-A1-05-W', 'L3-B1-08-W')],
    {'t': 'find', 'it': find_item('L3-B2-09-Q')},
    {'t': 'find', 'it': find_item('L3-B1-09-W')},
    {'t': 'say', 'it': item('L3-A2-01-Q')},
    *[{'t': 'check', 'it': item(c), 'phrase': phrase_with_red(c)} for c in ('L3-A2-03-Q', 'L3-B2-11-Q', 'L3-B1-10-W')],
    {'t': 'end'},
]
glyphs_shake = km['glyphs']
opts = U['sak-m']['quiz'][0]['options']          # her answer words: يهتزّ في مخرجه / يثبت في مخرجه
o_shake, o_still = opts[0].split('،')[0], opts[1].split('،')[0]
assert o_shake.startswith('يهتزّ') and o_still.startswith('يثبت')

# no word is taught twice in the guess and check steps, and nothing in the check was seen before
seen = set()
for st in steps:
    it = st.get('it')
    if st['t'] in ('guess', 'check'):
        assert it['code'] not in seen, it['code']
    for x in [it] + st.get('items', []) + [st.get('a'), st.get('b')]:
        if x and 'code' in x: seen.add(x['code'])
codes = sorted({x for x in re.findall(r"'code': '([^']+)'", repr(steps))})
assert all(c.startswith('L3-') for c in codes)

tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sample_tpl.html'), encoding='utf-8').read()
html = tpl.replace('__STEPS__', json.dumps(steps, ensure_ascii=False).replace('</', '<\\/')) \
          .replace('__SHAKE__', json.dumps(glyphs_shake, ensure_ascii=False)) \
          .replace('__SAYSHAKE__', json.dumps(km['say'], ensure_ascii=False)) \
          .replace('__SAYSTILL__', json.dumps(kt['say'], ensure_ascii=False)) \
          .replace('__OSHAKE__', json.dumps(o_shake, ensure_ascii=False)) \
          .replace('__OSTILL__', json.dumps(o_still, ensure_ascii=False))
open(out, 'w', encoding='utf-8').write(html)
print(f'{out}: {len(steps)} steps, {len(codes)} of her checked clips: {" ".join(codes)}')
