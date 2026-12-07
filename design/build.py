"""Build the two self-contained design pages for Tilawa.

    python3 -I design/build.py <quran.json> <fonts-dir>

<quran.json> is package/dist/quran.json from quran-json@3.1.2 (the same
Uthmani text the prototype uses), so no ayah is typed by hand.
<fonts-dir> holds the woff2 files named in README.md.

Placeholders in design/src/*.src.html:
  {{AYAH:s:a}}      the text of ayah a of sura s
  {{WORD:s:a:n}}    word n (from 1) of that ayah
  {{FONT:file}}     a woff2 from <fonts-dir>, inlined
  {{IMG:file}}      a jpg from design/refs, inlined
"""
import base64
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main(quran_path, fonts_dir):
    quran = {c['id']: c for c in json.load(open(quran_path, encoding='utf-8'))}
    fonts = pathlib.Path(fonts_dir)

    def ayah(s, a):
        return quran[int(s)]['verses'][int(a) - 1]['text']

    def sub(m):
        kind, arg = m.group(1), m.group(2)
        if kind == 'AYAH':
            return ayah(*arg.split(':'))
        if kind == 'WORD':
            s, a, n = arg.split(':')
            return ayah(s, a).split(' ')[int(n) - 1]
        if kind == 'FONT':
            data = (fonts / arg).read_bytes()
            return 'data:font/woff2;base64,' + base64.b64encode(data).decode()
        if kind == 'IMG':
            data = (HERE / 'refs' / arg).read_bytes()
            return 'data:image/jpeg;base64,' + base64.b64encode(data).decode()
        raise ValueError(m.group(0))

    for src in sorted((HERE / 'src').glob('*.src.html')):
        html = re.sub(r'\{\{(AYAH|WORD|FONT|IMG):([^}]+)\}\}', sub, src.read_text(encoding='utf-8'))
        out = HERE / src.name.replace('.src', '')
        out.write_text(html, encoding='utf-8')
        print(out.relative_to(HERE.parent), f'{len(html) // 1024} KB')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
