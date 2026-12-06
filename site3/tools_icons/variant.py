"""Make a local copy of the built site with one icon style, for screenshots only (never published).
usage: python3 variant.py <out dir> <variant dir> <style> <repo site3 dir>"""
import base64, os, re, shutil, sys
out, dst, style, s3 = sys.argv[1:5]
sys.path.insert(0, s3)
import icons
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(out, dst, ignore=shutil.ignore_patterns('audio', 'checker'))
os.symlink(os.path.join(out, 'audio'), os.path.join(dst, 'audio'))
for page in ('lesson.html', 'lesson-p3.html', 'review.html'):
    p = os.path.join(dst, page)
    t = open(p, encoding='utf-8').read()
    for k in ('PLAY', 'STOP', 'MIC'):
        new = "const %s = '%s';" % (k, icons.svg(style, k.lower(), icons.SIZE[style][k.lower()]))
        t, n = re.subn(r"const %s = '<svg[^\n]*?</svg>';" % k, lambda m: new, t)
        assert n == 1, (page, k)
    if style != 'line':   # the chapter bar's arrows (preview only today)
        t = t.replace('`<a class="pill" href="#${prev}">→ ', '`<a class="pill" href="#${prev}">' + icons.svg(style, 'prev', 18) + ' ')
        t = t.replace('${ALL[nxt].title} ←</a>', '${ALL[nxt].title} ' + icons.svg(style, 'next', 18) + '</a>')
    else:
        t = t.replace('`<a class="pill" href="#${prev}">→ ', '`<a class="pill" href="#${prev}">' + icons.svg(style, 'prev', 18) + ' ')
        t = t.replace('${ALL[nxt].title} ←</a>', '${ALL[nxt].title} ' + icons.svg(style, 'next', 18) + '</a>')
    open(p, 'w', encoding='utf-8').write(t)
p = os.path.join(dst, 'index.html')
t = open(p, encoding='utf-8').read()
old = "lock ? '🔒︎' : c.state === 'done' ? '✓'"
assert old in t
t = t.replace(old, "lock ? '%s' : c.state === 'done' ? '%s'" % (icons.svg(style, 'lock', 30), icons.svg(style, 'check', 34)))
t = t.replace('.path svg{', '.path>svg{')
t = t.replace('.node b{position:relative;', '.node b{position:relative;display:grid;place-items:center;')
open(p, 'w', encoding='utf-8').write(t)
print('variant', style, dst)
