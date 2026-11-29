"""The book's tables with the author's red letters kept: each cell as plain text and as HTML (<span class="r">)."""
import json, sys, html
import docx
from docx.table import Table
RED = {'FF0000', 'C00000', 'EE0000'}
d = docx.Document(sys.argv[1])
out = []
for el in d.element.body.iterchildren():
    if el.tag.split('}')[1] != 'tbl':
        continue
    tb = Table(el, d)
    plain, rich = [], []
    for r in tb.rows:
        pc, hc, prev = [], [], None
        for c in r.cells:
            if c._tc is prev:
                continue
            prev = c._tc
            paras = []
            for p in c.paragraphs:
                buf = ''
                for run in p.runs:
                    t = run.text
                    if not t:
                        continue
                    col = run.font.color.rgb if run.font.color is not None and run.font.color.type is not None else None
                    red = col is not None and str(col) in RED
                    buf += ('<span class="r">' + html.escape(t) + '</span>') if red and t.strip() else html.escape(t)
                paras.append(buf)
            pc.append(c.text.strip())
            hc.append('\n'.join(paras).strip().replace('</span><span class="r">', ''))
        plain.append(pc); rich.append(hc)
    out.append({'plain': plain, 'html': rich})
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), 'tables;', sum(h.count('class="r"') for t in out for r in t['html'] for h in r), 'red spans')
