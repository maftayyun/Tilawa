"""Write the lesson page: data + the book's tables (with her red letters) for the 'as in the book' panel."""
import json, re, sys, html
data_path, course_path, red_path, tpl, out = sys.argv[1:6]
data = json.load(open(data_path, encoding='utf-8'))
course = json.load(open(course_path, encoding='utf-8'))
red = json.load(open(red_path, encoding='utf-8'))
SEC = {s['id']: s for ch in course['chapters'] for s in ch['sections']}
QM = re.compile(r'[ً-ْٰۖ-ۭ]')
def rich_of(plain):
    return next(t['html'] for t in red if t['plain'] == plain)
def table_html(plain):
    rows = rich_of(plain)
    out = ['<table>']
    for i, r in enumerate(rows):
        tag = 'th' if i == 0 else 'td'
        cells = ''.join(f'<{tag}{" class=q" if QM.search(re.sub(r"<[^>]+>", "", c)) and i else ""}>{c.replace(chr(10), "<br>")}</{tag}>' for c in r)
        out.append(f'<tr>{cells}</tr>')
    return ''.join(out) + '</table>'
tables = {'sak-m': table_html(SEC['L3-A1']['tables'][0]), 'sak-t': table_html(SEC['L3-B1']['tables'][0]), 'sakt': table_html(SEC['WS-B']['tables'][0])}
for u in data['units']:
    if u['id'] in SEC and SEC[u['id']]['tables']:
        tables[u['id']] = ''.join(table_html(t) for t in SEC[u['id']]['tables'])
page = open(tpl, encoding='utf-8').read()
page = page.replace('__DATA__', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
page = page.replace('__TABLES__', json.dumps(tables, ensure_ascii=False).replace('</', '<\\/'))
open(out, 'w', encoding='utf-8').write(page)
print('page', len(page) // 1024, 'KB,', len(data['chapters']), 'chapters,', len(data['units']), 'units')
