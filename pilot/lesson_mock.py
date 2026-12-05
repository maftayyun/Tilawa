"""A sample lesson in the new shape: one ayah, one idea, a before-and-after recording.

Lesson: الحروف السّاكنة المهتزّة, around «قُلۡ أَعُوذُ بِرَبِّ ٱلۡفَلَقِ» (al-Falaq 1) in her voice.
Every Quranic word, rule and clip comes from the data inside the built page (checked there); nothing is typed here.

usage: lesson_mock.py built.html lesson_template.html audio_prefix out.html
"""
import json, re, sys

built, tpl, audio_prefix, out = sys.argv[1:5]
page = open(built, encoding='utf-8').read()
DATA = json.loads(re.search(r'const DATA = (\{.*?\});\n', page).group(1).replace('<\\/', '</'))
U = {u['id']: u for u in DATA['units']}
plain = lambda s: re.sub(r'<[^>]+>', '', s)

def example(code):
    for u in DATA['units']:
        for e in u['examples']:
            if e['audio'][0]['code'] == code:
                return u['id'], e
    raise KeyError(code)

# the anchor: her stop on ٱلۡفَلَقِ, the first ayah of al-Falaq
uid, anchor = example('L3-A2-01-Q')
said = plain(anchor['audio'][0]['said'])
red = said.replace(plain(anchor['word']), anchor['word'])
assert red != said and plain(red) == said
check = next(c for c in DATA['chapters'] if c['id'] == 'sakin')['check']['text']
assert check.startswith(said), (check, said)

rule_m = next(p for p in U['sak-m']['learn']['quote'] if p.startswith('الحروف السّاكنة المهتزّة'))
rule_t = next(p for p in U['sak-t']['learn']['quote'] if p.startswith('الحروف السّاكنة الثابتة'))

# practice: her stops, three that vibrate and three that stay steady, alternating
practice = []
for code in ['L3-A2-02-Q', 'L3-B2-03-Q', 'L3-A2-04-Q', 'L3-B2-06-Q', 'L3-A2-05-Q', 'L3-B2-12-Q']:
    u, e = example(code)
    a = e['audio'][0]
    assert a['ok'] and e['form']
    practice.append({'word': e['word'], 'form': e['form'], 'shakes': u == 'sak-m', 'code': code, 'said': a['said']})

lesson = {
    'title': 'الحروف السّاكنة المهتزّة',
    'letters': ['ق', 'ط', 'ب', 'ج', 'د'],
    'anchor': {'code': 'L3-A2-01-Q', 'text': said, 'red': red, 'form': anchor['form'], 'ref': 'سورة الفلق، الآية ١'},
    'rule': rule_m, 'rule_t': rule_t,
    'practice': practice,
    # the course map: the parts already built, in the site's order; only this one opens in the sample
    'map': [{'title': u['title'], 'chapter': next(c['title'] for c in DATA['chapters'] if u['id'] in c['units']), 'here': u['id'] == 'sak-m'} for u in DATA['units']],
}
t = open(tpl, encoding='utf-8').read()
t = t.replace('__LESSON__', json.dumps(lesson, ensure_ascii=False).replace('</', '<\\/')).replace('__AUDIO__', audio_prefix)
open(out, 'w', encoding='utf-8').write(t)
print('written', out, len(t) // 1024, 'KB;', len(practice), 'practice items')
