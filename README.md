# Tilawa

A teaching app for «السنية في التلاوة العملية» by Sanaa Subhi Al-Hattab: a 6-lesson course that teaches recitation from the marks of the Madinah mushaf (Hafs), with a time for every sound.

## In this repo

- `prototype/` — the clickable phone prototype. It covers every lesson of the book (9 chapters, 53 sections): each section shows the book's rule, the book's table with the recordings on their rows, and practice in the ayah. Lesson 3's doubled letters also have the full interactive flow (learn, examples, try a word, al-Muzzammil 1–4, checkpoint). The course map is built from the book by `course_map.py`; the book's text is not in git, so the page is built locally from the docx. `index.html` is built from `template.html` by `gen.py`, which takes the Quranic text from the Uthmani text in `quran-json@3.1.2` so that no ayah is typed by hand:

  ```
  npm pack quran-json@3.1.2 && tar -xzf quran-json-3.1.2.tgz
  python3 -I prototype/course_map.py <book.docx> <sunniya_reader_menshawi_v3.xlsx> content/recordings.csv course.json
  python3 -I prototype/gen.py package/dist/quran.json prototype/template.html prototype/index.html content/recordings.csv course.json
  ```

  The author's recordings play from `prototype/audio/<code>.mp3`. They are not in git: they come from the Drive folder (Sunniyarecordingfinalist), cut at her pauses to the phrase that holds the word.

- `content/recordings.csv` — the approved recording list (v3): 307 codes in the author's voice and 158 al-Minshawi cuts, with the phrase, the reading mode and where each cut goes.

- `research/audio-batch/` — cut all 465 approved recordings to the phrase that holds the word, as MP3, for the agent on the VM.
- `research/minshawi-timing/` — a study to measure the course's time units (1, +1, 2) in al-Minshawi's murattal, as a task for the agent on the VM.

## Open questions for the author

1. How does she count a haraka aloud in class? (The book defines one haraka as the time of one letter with fatha, damma or kasra.)
2. Is «بعض حركة» a fixed amount? (The book gives no number.)
3. Would clicks or vibration help her students, or work against the method?

## Full course (site/)

`site/` builds the whole book in the learner flow, published on the `gh-pages` branch:

1. `chunks_all.py` finds the speech chunks in each of her 307 takes; `plan_all.py` plans each cut (W: the phrase, Q: up to the stop, B: from the start word); `pilot/cut.sh` cuts them to MP3.
2. `red_tables.py` reads the book's tables with her red letters kept.
3. `chapters_build.py` builds the seven remaining chapters (every rule line, example and answer is the book's own wording) and merges them with the pilot's two.
4. `site_page.py` writes the page; `walk.py` walks every unit at phone width and reports errors.

Inputs (book, recordings, course map) stay out of this repo.
