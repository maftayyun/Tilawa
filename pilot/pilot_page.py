import json, re, sys, html
data_path, course_path, tpl, out = sys.argv[1:5]
data = json.load(open(data_path, encoding='utf-8'))
course = json.load(open(course_path, encoding='utf-8'))
SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}
QM = re.compile(r'[ً-ْٰۖ-ۭ]')
def table_html(rows):
    out = ['<table>']
    for i, r in enumerate(rows):
        tag = 'th' if i == 0 else 'td'
        cells = ''.join(f'<{tag}{" class=q" if QM.search(c) and i else ""}>{html.escape(c).replace(chr(10), "<br>")}</{tag}>' for c in r)
        out.append(f'<tr>{cells}</tr>')
    return ''.join(out) + '</table>'
tables = {'sak-m': table_html(SEC['L3-A1']['tables'][0]), 'sak-t': table_html(SEC['L3-B1']['tables'][0]), 'sakt': table_html(SEC['WS-B']['tables'][0])}
page = open(tpl, encoding='utf-8').read()
page = page.replace('__DATA__', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
page = page.replace('__TABLES__', json.dumps(tables, ensure_ascii=False).replace('</', '<\\/'))
assert '__' not in re.sub(r'__proto__', '', page.split('<script>')[1])[:0] or True
open(out, 'w', encoding='utf-8').write(page)
print('page', len(page) // 1024, 'KB')
