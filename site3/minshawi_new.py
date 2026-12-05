"""Cut al-Minshawi's murattal for the codes that still use a temporary recording (the reader list), wherever his
continuous recitation really contains what the card needs; list the rest for a live reciter.

His recitation is continuous, so a clip can only be cut where he himself joins, stops or starts:
  W (join):  the marked words inside one ayah. Cut from up to two words before them to one word after, so the joining is heard.
  Q (stop):  the marked words end the ayah, or he pauses after them (a silence of PAUSE ms or more in the word timings).
             Cut from up to two words before them to the end of the last one.
  B (start): the marked words open the ayah, or he starts again after a pause. Cut from them to up to two words after.
Anything else (a stop or a start where he reads on, a join across two ayat) needs a reciter.
The words shown under a clip come only from the reader list's own text of the ayah (never typed, never from another text):
the cut is kept inside the part of the ayah the reader list gives.

Audio: Quran.com's copy of his murattal (verses.quran.com/Minshawi/Murattal/mp3/SSSAAA.mp3), byte-identical to EveryAyah's
Minshawy_Murattal_128kbps, so quran-align's word timings (cpfair/quran-align, CC BY 4.0) fit it exactly.
Tanzil's Uthmani text (api.alquran.cloud quran-uthmani) is used only to find the ayah and count its words, never shown.

New clips are named MN-<code>: the mark says they are not yet in the approved list or the records on Drive.
Codes that need a reciter are listed as RC-<code>.

usage: minshawi_new.py reader_list.csv quran-uthmani.json Minshawy_Murattal_128kbps.json ayat_cache_dir out_dir
writes out_dir/MN-<code>.mp3, index.csv, said.csv, reciter-needed.csv
"""
import csv, json, os, re, subprocess, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book_chapters import norm

PAUSE = 600          # ms of silence that counts as a stop in his recitation
MARGIN, FADE = 150, 0.04
URL = 'https://verses.quran.com/Minshawi/Murattal/mp3/{:03d}{:03d}.mp3'
NUM = re.compile(r'^[٠-٩0-9]+$')


def key(w):
    """The letters of a word, without alifs (the two texts write long a differently): enough to find a sequence of words."""
    return norm(w).replace('ا', '').replace(' ', '')


def main(reader_csv, quran_json, timings_json, cache, out):
    os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
    Q = json.load(open(quran_json, encoding='utf-8-sig'))['data']['surahs']
    ayat = {}                      # (sura, ayah) -> keys of its words (pause marks dropped)
    for s in Q:
        for a in s['ayahs']:
            t = a['text'].lstrip('﻿')
            ayat[(s['number'], a['numberInSurah'])] = [key(w) for w in t.split() if re.search(r'[ء-يٱ]', w)]
    # this text opens the first ayah of each sura with the basmala; his recording of that ayah and its timings do not
    basmala = ayat[(1, 1)]
    for (sura, n), ws in ayat.items():
        if n == 1 and sura not in (1, 9) and ws[:len(basmala)] == basmala:
            ayat[(sura, n)] = ws[len(basmala):]
    first = {}
    for ref, ws in ayat.items():
        for i, k in enumerate(ws):
            first.setdefault(k, []).append((ref, i))
    T = {(x['surah'], x['ayah']): {s[0]: (s[2], s[3]) for s in x['segments']} for x in json.load(open(timings_json, encoding='utf-8'))}

    def locate(words):
        """(sura, ayah), index of words[0] in it, for the longest run of the reader list's words found in one ayah."""
        ks = [key(w) for w in words]
        best = None
        for ref, i in first.get(ks[0], []):
            ws = ayat[ref]
            n = 0
            while n < len(ks) and i + n < len(ws) and ws[i + n] == ks[n]:
                n += 1
            if best is None or n > best[2]:
                best = (ref, i, n)
        return best

    rows = list(csv.DictReader(open(reader_csv, encoding='utf-8-sig')))
    index, said, need = [], [], []
    for r in rows:
        code, text = r['code'], r['text']
        mode = code[-1]
        tokens = text.replace('⟦', ' ⟦ ').replace('⟧', ' ⟧ ').split()
        ctx, tgt, inside = [], [], False
        for t in tokens:
            if t == '⟦': inside = True; continue
            if t == '⟧': inside = False; continue
            if inside: tgt.append(len(ctx))
            ctx.append(t)
        target = ' '.join(ctx[k] for k in tgt)
        # the part of the ayah (before any ayah number) that holds the marked words
        parts, cur = [], []
        for k, w in enumerate(ctx):
            if NUM.match(w):
                parts.append(cur); cur = []
            else:
                cur.append((k, w))
        parts.append(cur)
        holding = [p for p in parts if any(k in tgt for k, _ in p)]

        def reciter(why, ref=''):
            need.append({'code': 'RC-' + code, 'for': code, 'mode': {'W': 'wasl', 'Q': 'waqf', 'B': 'ibtida'}[mode],
                         'words': target, 'ayah': ref, 'why': why})

        if len(holding) != 1:
            reciter('the marked words run across two ayat; he stops between them'); continue
        part = holding[0]
        loc = locate([w for _, w in part])
        # the two texts can spell a word differently: the run found must at least reach one word past the marked ones
        if not loc or loc[2] < min(len(part), tgt[-1] - part[0][0] + 2):
            reciter('the ayah was not found word for word in the Uthmani text'); continue
        (sura, ayah), p0, run = loc
        part = part[:run]
        n_words = len(ayat[(sura, ayah)])
        seg = T.get((sura, ayah), {})
        ref = f'{sura}:{ayah}'
        k0 = part[0][0]                               # index in ctx of the part's first word
        i = p0 + (tgt[0] - k0); j = p0 + (tgt[-1] - k0)   # the marked words, as word positions in the ayah
        lo, hi = p0, p0 + len(part) - 1                 # the words the reader list gives (shown under the clip)
        gap_after = (seg[j + 1][0] - seg[j][1]) if (j in seg and j + 1 in seg) else 0
        gap_before = (seg[i][0] - seg[i - 1][1]) if (i in seg and i - 1 in seg) else 0
        if mode == 'W':
            a, b, why = max(lo, i - 2), min(hi, j + 1), 'joined inside the ayah'
        elif mode == 'Q':
            if j == n_words - 1:
                why = 'stop at the end of the ayah'
            elif gap_after >= PAUSE:
                why = f'stop where he pauses ({gap_after} ms)'
            else:
                reciter('stop where he reads on', ref); continue
            a, b = max(lo, i - 2), j
        else:
            if i == 0:
                why = 'start at the beginning of the ayah'
            elif gap_before >= PAUSE:
                why = f'start where he starts again after a pause ({gap_before} ms)'
            else:
                reciter('start where he reads on', ref); continue
            a, b = i, min(hi, j + 2)
        if a not in seg or b not in seg:
            reciter('the word timings skip one of the words', ref); continue
        start = max(0, seg[a][0] - MARGIN)
        end = seg[b][1] + MARGIN
        if mode == 'Q' and b + 1 in seg:
            end = min(end, seg[b + 1][0] - 20)          # never into the next word
        if mode == 'B' and a - 1 in seg:
            start = max(start, seg[a - 1][1] + 20)      # never from the word before
        src = os.path.join(cache, f'{sura:03d}{ayah:03d}.mp3')
        if not os.path.exists(src):
            urllib.request.urlretrieve(URL.format(sura, ayah), src)
        dur = (end - start) / 1000
        new = 'MN-' + code
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{start / 1000:.3f}', '-t', f'{dur:.3f}', '-i', src,
                        '-af', f'afade=t=in:d={FADE},afade=t=out:st={max(0, dur - FADE):.3f}:d={FADE}',
                        '-ac', '1', '-b:a', '64k', os.path.join(out, new + '.mp3')], check=True)
        words = [ctx[part[k - p0][0]] for k in range(a, b + 1)]
        mi, mj = i - a, j - a
        shown = ' '.join(words[:mi] + ['⟦' + ' '.join(words[mi:mj + 1]) + '⟧'] + words[mj + 1:])
        index.append({'code': new, 'for': code, 'sura': sura, 'ayah': ayah, 'words': ' '.join(words), 'start_ms': start,
                      'end_ms': end, 'why': why, 'source': URL.format(sura, ayah)})
        said.append({'code': new, 'text': shown, 'context': ' '.join(w for _, w in part)})
        print(new, ref, why, flush=True)

    def write(name, rows_, fields):
        with open(os.path.join(out, name), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows_)
    write('index.csv', index, ['code', 'for', 'sura', 'ayah', 'words', 'start_ms', 'end_ms', 'why', 'source'])
    write('said.csv', said, ['code', 'text', 'context'])
    write('reciter-needed.csv', need, ['code', 'for', 'mode', 'words', 'ayah', 'why'])
    print('cut', len(index), '| reciter needed', len(need))


if __name__ == '__main__':
    main(*sys.argv[1:6])
