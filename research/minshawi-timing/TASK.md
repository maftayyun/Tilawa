# Task: measure the method's time units in al-Minshawi's recitation

For the agent on the VM. Work on a branch, commit code and results here, and stop to ask before anything that costs money.

## Why

The course (السنية في التلاوة العملية, Sanaa Subhi Al-Hattab) gives every sound a time:

- `1` = حركة
- `+1` = حركة + بعض حركة
- `2` = حركتان

The book defines the unit: «الحركة الواحدة = زمن نطق حرف واحد متحرك بالفتح، أو الضمّ، أو الكسر» (one haraka is the time it takes to say one letter carrying fatha, damma or kasra: the consonant and its vowel together). It does not say how long «بعض حركة» is. Before the app shows lengths or judges a learner, we need to know what these units look like in a master reciter's murattal. This study also tests our measuring pipeline on clean audio before it ever meets a learner.

## Data

- Audio: Mohamed Siddiq al-Minshawi, murattal, one file per ayah from EveryAyah (`https://everyayah.com/data/`). Check the folder name there; it should be `Minshawy_Murattal_128kbps`, files named `SSSAAA.mp3` (e.g. `073001.mp3`).
- Text: Uthmani Hafs, the same text as the prototype (`quran-json@3.1.2` on npm, from the Noble Qur'an Encyclopedia). Never edit the text.
- Scope, first pass: Surat al-Muzzammil (73), then Juz' 'Amma (78 to 114). Al-Ma'ida (5) and al-An'am (6) after that, as they are the book's practice surahs.

Note the licence terms of the audio before keeping any of it in the repo. Keep audio out of git; commit only scripts, timings and summaries.

## Method

1. **Positions.** From the text, tag every letter with its category. Only the categories below for now:
   - `shadda` — any مشدّد letter except نّ and مّ, middle of a word (wasl). Expected: first part `+1`, second part `1`.
   - `shadda_nm` — نّ or مّ. Expected: first part `2`, second part `1`.
   - `sakin_thabit` — a letter with sukun (U+06E1 in this text), not ق ط ب ج د. Expected `+1`.
   - `sakin_muhtazz` — ق ط ب ج د with sukun. Expected `+1`.
   - `haraka` — a letter with fatha, damma or kasra followed by another moving letter. Expected `1`.
   - `madd_tabii` — anchor only: a natural madd (fatha+alef, damma+waw sakin, kasra+ya sakin) with no hamza, sukun or shadda after it and not at a stop. Assumed 2 harakat.
2. **Alignment.** Force-align each ayah's audio to its known text at phoneme (or letter) level. Prefer a Quran-trained CTC model with `torchaudio.functional.forced_align`; check each model's licence and say which you used. Plain open transcription is not good enough here: we know the text, so align to it.
3. **Unit.** For each ayah compute the reciter's haraka two ways: (a) the book's definition, the median duration of a whole moving letter (consonant + its short vowel) in the `haraka` category; (b) half the median `madd_tabii` duration. Report both, with (a) as the main one. Express every measured duration in harakat, per ayah, so tempo changes cancel out.
4. **Gemination.** For `shadda` and `shadda_nm`, measure the consonant hold (first part) and the vowel after it (second part) separately.

## Second output: the 158 al-Minshawi cuts

The approved recording list (v3, reviewed by the author) fills 158 codes with al-Minshawi's murattal. `content/recordings.csv` lists them (`reader = minshawi`): code, surah, ayah, the EveryAyah link, and a note saying where to cut (`الكلمة: …` = the word, `صِل: …` = read these words joined, `قف على: …` = stop on this word). Use the same alignment to find each cut, and write `cuts.csv`: code, start ms, end ms, the words included. Keep the audio out of git.

## Sanity checks before trusting any number

- Natural madd comes out near 2 harakat by method (a).
- A long madd before a sukun (لازم) in Juz' 'Amma comes out clearly longer, near 6.
- Listen to at least 20 aligned segments chosen at random and note any that are cut in the wrong place.

If these fail, fix the alignment before going on.

## Output

- `positions.csv` — surah, ayah, word index, letter, category, expected units.
- `timings.csv` — the same rows with start, end, duration in ms and in harakat (both units).
- `SUMMARY.md` — per category: count, median, interquartile range, in harakat; the sanity checks; what the numbers say about «بعض حركة» (is `+1` near 1.5? is it stable?); and the alignment model and its limits.

## Not in scope

Judging any learner, training a model, or any claim about how the book should be read. This study describes one reciter; the author decides what the method means.
