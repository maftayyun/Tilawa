# Task: cut all 465 approved recordings for the app

For the agent on the VM. Do this after (or together with) `research/minshawi-timing/TASK.md`: it uses the same alignment.

## Input (Drive folder "Tilawa")

- `Sunniyarecordingfinalist/` — 307 WAV files in the author's voice, named by code (`L3-C-01-W.wav`). Each take starts with about 2 s of room tone.
- `approved-recording-2026-11-20.zip`:
  - `sunniya_reader_list.csv` — the 307 author codes. `text` is the snippet she read; the target words are inside ⟦ ⟧.
  - `menshawi_cuts.csv` — the 158 al-Minshawi codes: sura, ayah, the ayah text, a note on where to cut, and the EveryAyah URL (Minshawy_Murattal_128kbps).

Code = `<group>-<section>-<row>-<mode>`; mode W = وصل, Q = وقف, B = ابتداء.

## What each clip must hold

Align each file to its text, then cut:

- **W (وصل):** the whole phrase that holds the target words: from the pause before it (or the start of the snippet) to the next pause mark (ۖ ۗ ۚ ۛ ۘ ۙ) or the end of the snippet. The target is read joined to what follows, so never cut right after it.
- **Q (وقف):** from the start of the phrase that holds the target to the end of the target, where she stops.
- **B (ابتداء):** from the target to the next pause mark or the end of the snippet.
- **al-Minshawi:** the note says which: `الكلمة: X` → as W around X; `صِل: A …` → from A through the joined words, out to the phrase edges; `قف على: X` → as Q. His recitation does not stop on X, so for a وقف note say so in `issues.csv` instead of cutting mid-word.

Keep 0.15 s before and after, fade 40 ms in and 80 ms out.

## Output

- One MP3 per code, named `<code>.mp3`: mono, 44.1 kHz, 64 kbps, loudness −18 LUFS (true peak −2 dB).
- `cuts.csv`: code, source file, start_ms, end_ms, the words in the clip.
- `issues.csv`: any code where the alignment is doubtful or the cut breaks the rule above, with a reason.
- Zip the MP3s as `audio-mp3-v1.zip` and put it in the Drive folder "Tilawa". Commit `cuts.csv` and `issues.csv` here. Audio never goes in git: the repo is public.

## Check before handing over

- 465 MP3s, every code in the two lists.
- Listen to 30 random clips: the target words are inside, nothing is cut mid-word.
- Note the EveryAyah licence terms for al-Minshawi's audio in `issues.csv`.
