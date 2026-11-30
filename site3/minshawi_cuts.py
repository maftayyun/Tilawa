"""Cut al-Minshawi's approved clips from his murattal ayat on EveryAyah, at the words the approved list names.

For each of the 158 codes in menshawi_cuts.csv (approved list, 20 Nov 2026): download the ayah (EveryAyah,
Minshawy_Murattal_128kbps), find the target words in the ayah's text, and cut by the word timings of quran-align
(cpfair/quran-align, CC BY 4.0, Minshawy_Murattal_128kbps.json):
  W (joined): from two words before the target to one word after it, so the joining is heard
  B (start):  from the target to two words after it
  The cut never crosses the ayah; 150 ms of margin on each side, 40 ms fades.
Writes <code>.mp3, index.csv (code, sura, ayah, words, start/end ms, source) and said.csv (code, text with the target in ⟦ ⟧).

usage: minshawi_cuts.py menshawi_cuts.csv Minshawy_Murattal_128kbps.json cache_dir out_dir
"""
import csv, json, os, re, subprocess, sys, urllib.request

cuts_csv, timings_json, cache, out = sys.argv[1:5]
os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
T = {(a['surah'], a['ayah']): a['segments'] for a in json.load(open(timings_json, encoding='utf-8'))}
rows = list(csv.DictReader(open(cuts_csv, encoding='utf-8-sig')))
NUM = re.compile(r'^[٠-٩]+$')


def target(note):
    m = re.search(r'(?:صِل|قف على|الكلمة|ابدأ ب)[^:]*:\s*([^|]+)', note)
    return m.group(1).split() if m else []


index, said = [], []
for r in rows:
    code = r['code']
    m = re.search(r'/(\d{3})(\d{3})\.mp3$', r['everyayah'])
    sura, ayah = int(m.group(1)), int(m.group(2))
    words = [w for w in r['segment'].split() if not NUM.match(w)]
    tw = target(r['note'])
    i = next(k for k in range(len(words)) if words[k:k + len(tw)] == tw)
    j = i + len(tw) - 1
    seg = {s[0]: (s[2], s[3]) for s in T[(sura, ayah)]}
    if code.endswith('-B'):
        a, b = i, min(len(words) - 1, j + 2)
    else:
        a, b = max(0, i - 2), min(len(words) - 1, j + 1)
    # the timings skip a word now and then: widen to the nearest timed word; the speech check confirms the cut
    a = max([k for k in seg if k <= a] or [min(seg)])
    b = min([k for k in seg if k >= b] or [max(seg)])
    if max(seg) != len(words) - 1:
        print('  note: timings cover', max(seg) + 1, 'of', len(words), 'words in', code, flush=True)
    start = max(0, seg[a][0] - 150) / 1000
    end = (seg[b][1] + 150) / 1000
    src = os.path.join(cache, f'{sura:03d}{ayah:03d}.mp3')
    if not os.path.exists(src):
        urllib.request.urlretrieve(r['everyayah'], src)
    dur = end - start
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{start:.3f}', '-t', f'{dur:.3f}', '-i', src,
                    '-af', f'afade=t=in:d=0.04,afade=t=out:st={max(0, dur - 0.04):.3f}:d=0.04',
                    '-ac', '1', '-b:a', '64k', os.path.join(out, code + '.mp3')], check=True)
    shown = ' '.join(words[a:b + 1])
    text = ' '.join(words[a:i] + ['⟦' + ' '.join(tw) + '⟧'] + words[j + 1:b + 1])
    index.append({'code': code, 'sura': sura, 'ayah': ayah, 'words': shown, 'start_ms': int(start * 1000), 'end_ms': int(end * 1000), 'source': r['everyayah']})
    said.append({'code': code, 'text': text, 'context': r['segment']})
    print(code, f'{sura}:{ayah}', shown, flush=True)

with open(os.path.join(out, 'index.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(index[0])); w.writeheader(); w.writerows(index)
with open(os.path.join(out, 'said.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['code', 'text', 'context']); w.writeheader(); w.writerows(said)
print('cut', len(index))
