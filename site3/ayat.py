"""The word in its ayah, and the ayah in al-Minshawi's voice (ADOPT_PLAN P2: ayahctx, lessonaudio, minshawi; 5 Dec 2026).

For every card (a «rows» item) whose clip has a code:
  - its ayah is found in the Uthmani text (quran-json@3.1.2, dist/quran.json, copied into the book dir as quran.json) from
    the clip's text in the approved reader list (or al-Minshawi's said.csv). Only a unique match is used: a clip whose words
    cross two ayat, or occur in several ayat, gets no ayah view;
  - the card's words (her ⟦ ⟧ in that text) are located among the ayah's words, to be underlined (not red);
  - the ayah before and after are shown with it, dimmed;
  - al-Minshawi reads the whole ayah (Quran.com's copy, re-encoded 48 kbps mono: <book dir>/ayah48/SSSAAA.mp3);
  - «القاعدة نفسها في آية أخرى»: a clip of another card in the same section, from a different ayah, her voice first.
Nothing Quranic is typed here: every ayah is the text of quran.json, every word comes from the reader list.
"""
import csv, json, os, re

from book_chapters import norm


def load(bookdir):
    Q = json.load(open(os.path.join(bookdir, 'quran.json'), encoding='utf-8'))
    text = {(s['id'], v['id']): v['text'] for s in Q for v in s['verses']}
    n = {k: norm(t) for k, t in text.items()}
    clip = {r[0]: r[1] for r in csv.reader(open(os.path.join(bookdir, 'sunniya_reader_list.csv'), encoding='utf-8-sig')) if r and r[0] != 'code'}
    for f in ('minshawi/said.csv', 'minshawi-new/said.csv'):
        p = os.path.join(bookdir, f)
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding='utf-8')):
                clip[r['code']] = r['text'] if '⟦' in r['text'] else r['context']
                clip[r['code'] + '#ctx'] = r['context']
    return text, n, clip


def strip(t):
    return re.sub(r'\s+', ' ', norm(re.sub(r'[⟦⟧٠-٩0-9]', ' ', t))).strip()


def locate(code, text, n, clip):
    """(sura, ayah) of the clip, or None when its words are not in exactly one ayah."""
    t = clip.get(code + '#ctx') or clip.get(code)
    if not t:
        return None
    s = strip(t)
    hits = [k for k, v in n.items() if s and s in v]
    return hits[0] if len(hits) == 1 else None


def word_span(code, key, text, clip):
    """Indexes [i, j) of the ayah's words that are the clip's marked words."""
    marked = ' '.join(re.findall(r'⟦(.*?)⟧', clip.get(code, '')))
    want = [w for w in strip(marked).split() if w]
    words = text[key].split(' ')
    nw = [norm(w).replace(' ', '') for w in words]
    for i in range(len(nw)):
        j, k = i, 0
        while j < len(nw) and k < len(want):
            if not nw[j]:            # a pause mark standing alone
                j += 1; continue
            if nw[j] != want[k]:
                break
            j += 1; k += 1
        if want and k == len(want):
            return [i, j]
    return None


def add(chapters, bookdir, out, special=None):
    """Adds item['ay'] to the cards; returns the ayat texts the page needs and the audio files copied."""
    text, n, clip = load(bookdir)
    special = special or {}
    need, audio, cards, spans = {}, set(), 0, 0
    os.makedirs(os.path.join(out, 'audio', 'ayah'), exist_ok=True)

    def ayah_audio(key):
        name = '%03d%03d' % key
        if name in special:                      # already on the site under its own name (Aal Imran 101)
            return special[name]
        src = os.path.join(bookdir, 'ayah48', name + '.mp3')
        if not os.path.exists(src):
            return None
        dst = os.path.join(out, 'audio', 'ayah', name + '.mp3')
        if not os.path.exists(dst):
            import shutil; shutil.copy(src, dst)
        audio.add('audio/ayah/' + name + '.mp3')
        return 'audio/ayah/' + name + '.mp3'

    for c in chapters.values():
        for st in c['steps']:
            if st['t'] != 'rows':
                continue
            placed = []
            for it in st['items']:
                coded = [a for a in it['acts'] if a.get('code')]
                key = code = None
                for a in coded:
                    key = locate(a['code'], text, n, clip)
                    if key:
                        code = a['code']; break
                if not key:
                    continue
                span = word_span(code, key, text, clip)
                spans += bool(span)
                s, a = key
                for k in ((s, a - 1), key, (s, a + 1)):
                    if k in text:
                        need['%d:%d' % k] = text[k]
                it['ay'] = {'s': s, 'a': a, 'w': span, 'au': ayah_audio(key)}
                placed.append((it, key, coded))
                cards += 1
            # the same rule in another ayah: the next card of this section from a different ayah; her voice first
            for k, (it, key, coded) in enumerate(placed):
                others = placed[k + 1:] + placed[:k]
                pool = [(o, oc) for o, okey, ocs in others if okey != key for oc in ocs]
                his = lambda c: (c + '#ctx') in clip          # al-Minshawi's cuts come from said.csv, hers from the reader list
                pool.sort(key=lambda x: his(x[1]['code']))
                if pool:
                    o, oc = pool[0]
                    it['ay']['alt'] = {'code': oc['code'], 'word': re.sub(r'<[^>]+>', '', o['word'].split('←')[0]).strip(), 'by': 'بصوت المنشاوي' if his(oc['code']) else 'بصوت المؤلّفة'}
    return need, sorted(audio), cards, spans
