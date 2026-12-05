"""preview_beads.py <build dir>: make preview-beads.html from the built lesson.html, with the time beads on (window.CARD_BEADS) and no offline script."""
import re, sys, os
d = sys.argv[1]
h = open(os.path.join(d, 'lesson.html'), encoding='utf-8').read()
h, n = re.subn(r'<script>// Download the whole course once.*?</script>', '', h, flags=re.S); assert n == 1
h, n = re.subn(r'<head>', '<head>\n<script>window.CARD_BEADS = 1;</script>', h, count=1); assert n == 1
h, n = re.subn(r'<title>[^<]*</title>', '<title>معاينة: خرز الزمن</title>', h, count=1); assert n == 1
assert 'serviceWorker' not in h
open(os.path.join(d, 'preview-beads.html'), 'w', encoding='utf-8').write(h)
print('ok', len(h))
