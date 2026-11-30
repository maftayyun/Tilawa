# Handoff — start here in a new session

**Code branch:** `claude/amazing-cerf-1z47gd`. It is the confirmed baseline `claude/baseline-pilot` plus one new chapter.

Read this file first. Then read the project doc, its Documentation and Decision log tabs: https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr

Reply to Dr. Ayman in Arabic, briefly.

## State on 2026-11-29 (evening)

**Site (staging):** https://maftayyun.github.io/Tilawa/, branch `gh-pages` at `db08e7e`.
- **Three chapters**, in the book's order:
  - **الحروف المتحرّكة** — new, waiting for Dr. Ayman's look.
  - **الحروف السّاكنة** — confirmed by Dr. Ayman.
  - **الوقف والسّكت** — confirmed by Dr. Ayman.
- **The nine-chapter attempt is off the site**, with Dr. Ayman's yes. Commit `41da666` put the site back to exactly the baseline `51985c8`; the attempt is still in history.
- Branch `claude/baseline-pilot-site` still points to the baseline site.

**The new chapter (الحروف المتحرّكة):**
- One section, one book table of 6 rows.
- **Her 7 recordings:**
  - Rows 1 and 2, joined and stopped.
  - The author's November replacements for rows 3 and 4 (al-Baqarah 3): L2-A-08-W, L2-A-07-Q, L2-A-08-Q.
- **Not included:** L2-A-07-W is al-Minshawi's, so it is left out. Rows 5 and 6 have no recordings and stay in the reference table.
- **Checkpoint:** آل عمران ١١٠, the ayah of the book's rows 4–6.
- **How it was built:** `pilot/add_haraka.py` reads the baseline page's data and adds the chapter. The two confirmed chapters are untouched.
  - The template still reproduces the baseline byte for byte.
  - The script asserts that every clip's marked words are the words shown and sit in the ayah under it.
- **How the clips were checked:** each clip was checked with speech recognition (`pilot/asr_check.py`, faster-whisper `medium`). The words she says match the words shown, and each stop clip ends on the marked word.
- **Not yet heard by a person.**

**Sources** are in the Drive folder «Tilawa»:
- The book, as a docx.
- `approved-recording-2026-11-20.zip`: the reader list, list v3 and the al-Minshawi cuts.
- `Sunniyarecordingfinalist`: 307 WAVs. Drive gives the file name in the tool result, so check sizes too.
- To rebuild `course.json`, run `prototype/course_map.py book.docx sunniya_reader_menshawi_v3.xlsx content/recordings.csv course.json`.
- The Uthmani text is from `npm pack quran-json@3.1.2`, file `dist/quran.json`.

**New in this workspace:** Hugging Face model downloads work now. faster-whisper ran here. The doc was updated to say so.

## Version 2 test page (2026-11-29, late)

Dr. Ayman approved fixing the three chapters, including the two confirmed ones. Built on a test link only; the confirmed site at the root of `gh-pages` is not touched.

- **Build:** `python3 -I pilot/polish_v2.py <gh-pages index.html> pilot/template_v2.html pilot/app_v2.js ../audio/ v2/index.html`. It reads the data inside the current built page, so no Drive inputs are needed.
- **Where:** `gh-pages/v2/index.html`, i.e. https://maftayyun.github.io/Tilawa/v2/ once pushed. Audio is shared from `../audio/`.
- **Fixed:** answers no longer always in the same place; the red on the silent alif of فَتَمَنَّوُاْ; stop and pause marks now show red inside the ayah; the ة footnote with ٱلصَّلَوٰةَ; her column headers as the answers in الحروف المتحرّكة; «١ أجزاء» and «الآيتين»; the fake feedback note removed (the learner compares with her clip and the book's words); the fake «أُرسلت» removed (the recording can be saved on the phone); the microphone closes when leaving a screen and records the raw voice; play/stop shown on audio buttons; «قارن بقراءتها» plays hers then the learner's; the chapter drill covers every part and starts with last time's mistakes; the place is remembered («تابع من حيث توقّفت»).
- **Checked:** every screen walked at 360 and 390 px, light and dark, no errors; the Quranic text and every clip are identical to the confirmed page.
- **Not done (needs her raw takes or Dr. Ayman):** clipped endings in some الوقف والسّكت clips (WS-B-05-Q, WS-B-04-W, WS-B-02-W …), a possibly repeated word in WS-B-02-W, the end of L2-A-01-Q, «كـَلَّا» with a tatweel, noindex or a password until the rights are written.

## Site v3 (2026-11-30): live at the root

Dr. Ayman approved the new look and asked for it on the site, with the deferred items working.

- **Build:** `python3 -I site3/build.py <confirmed index.html> <images dir> <out dir>`; the images dir holds his six Higgsfield images as webp (bg, arch, lens, page, cover, end). They are on `gh-pages/assets/`.
- **On the site:** `index.html` (the path of chapters) and `lesson.html#haraka`, `#sakin`, `#waqf`: all three chapters in the new look, her voice only (28 clips, each checked to exist). `classic/` keeps the confirmed page, unchanged except for the audio path. Build from `classic/index.html` now: `python3 -I site3/build.py <gh-pages>/classic/index.html <images dir> <out dir>`.
- **Deferred items now running as trials:**
  - al-Minshawi: the whole ayah (Aal Imran 101) from EveryAyah on the join steps. EveryAyah's terms are still not checked.
  - Automatic check: after «دورك» the page compares how long the learner's reading lasts with hers. It does not judge pronunciation.
  - Clicks and vibration: a switch on the index, off by default (the author has not answered). Vibration does not work on iPhone.
- **Not built:** chapters 4 to 9, the 9-into-6 sessions decision, the app stack.
- **To confirm:** the order of chapters 4 to 9 on the path, and which lesson number الحروف المتحرّكة is in the book (the data says lesson 2).

## All nine chapters (2026-11-30, live on the main site)

Dr. Ayman asked to build every chapter, then have the author review them all. He chose the main site for the review; it went live at gh-pages 5b5b7b6, and a walk through all nine chapters on the live site found no errors.

- **Order:** the book's, from the course map: الحروف المتحرّكة، الحروف السّاكنة، التفخيم أو الترقيق، الحروف المشدّدة، الحروف المعرّاة، الحروف المنوّنة، الأصوات المدّيّة، الوقف والسّكت، الابتداء. Decided: the path follows the book (الوقف والسّكت moves from 3rd to 8th).
- **Build:** `python3 -I site3/build.py <gh-pages>/classic/index.html <images dir> <out dir> <book dir>`. The book dir holds course.json (prototype/course_map.py from the book docx and the v3 list), red.json (her tables with her red letters), sunniya_reader_list.csv, asr.json and audio/ (the 307 automatic cuts, from gh-pages commit 4ce27d2).
- **The six new chapters** (site3/book_chapters.py): one step per book section: her rule word for word (chosen by hand per section, see RULES), then her table rows. Tapping صِل، قِف or ابدأ turns the word into her written form and plays her clip; the column header, in her words, is shown above. A listening question at the end of each chapter (which form did she read; for التفخيم أو الترقيق: تُفخّم أم تُرقّق), then دورك.
- **Clip check:** every clip was heard by speech recognition (faster-whisper medium, greedy). A clip is used only if her marked words are heard in it, and a stop or start clip ends or begins on them. 173 used; 26 left out (listed in clip-check.txt next to the build): TR-B-11-W TR-B-13-Q TR-B-18-Q TR-C-06-Q TR-I-03-Q TR-I-07-Q TR-L-01-W L4-A-02-Q L4-A-04-W L4-A-04-Q L4-A-11-W L4-C-01-Q L5-A-10-Q L5-E-01-W L5-E-05-Q L5-F-03-W MD-A-03-Q MD-F-01-W L6-E-03-B L6-E-06-B L6-E-12-B L6-E-20-B L6-F-03-B L6-H-01-B L6-I-01-B L6-I-02-B. Nobody has listened to the 173 yet.
- **Not used:** al-Minshawi's 158 approved cuts (no audio files here); sections MD-H and L6-I had no usable example.
- **Display fixes:** the lesson page now scrolls and keeps the button bar in reach; the open double damma (U+065E in the source) is drawn as U+08F1, the same mark, because the Quranic font cannot draw U+065E. The confirmed page under classic/ still has 2 of them.
- **Wording to review with the author:** section titles come from the approved list, with classical names removed; the chapters' one-line descriptions and end summaries are mine.

## Start here (as of 2026-11-30)

- **Site:** https://maftayyun.github.io/Tilawa/ (gh-pages): the index and all nine chapters in lesson.html; the earlier confirmed page at /classic/.
- **Code:** this branch, `claude/site-design-approach-c0cay3`, folder `site3/` (build.py, book_chapters.py, lesson.js, lesson_tpl.html, index_tpl.html).
- **Drive, folder «Tilawa» → «site-v3 (30 Nov 2026)»:**
  - `images/`: the eight images the site uses (bg, bgplain, arch, lens, page, cover, end, end2), from Dr. Ayman's Higgsfield generations. The originals are in his Higgsfield workspace.
  - `site-build-inputs-2026-11-30.zip`: course.json, red.json, asr.json, clip-check.txt and a README. With the book's clips (gh-pages audio/, all 307 at commit 4ce27d2) they rebuild the site.
  - `HANDOFF.md`: a copy of this file.
- **Rebuild:** download the zip and the images; put the images in one folder and the zip's files plus `audio/` (the 307 clips) in another; run `python3 -I site3/build.py <gh-pages>/classic/index.html <images dir> <out dir> <book dir>`; copy index.html, lesson.html and new audio to gh-pages.
- **Checks to run before publishing:** the build stops if a clip is missing; walk every chapter at 360×640 with Playwright and confirm the «التالي» button stays on screen (the walker used is described in the session notes: click every action, answer every question, record with a fake microphone).
- **Waiting on the author's review:** all nine chapters, my wording (chapter descriptions, end summaries, short guiding lines), the 26 clips left out, and her open questions in the project doc.

## Waiting on Dr. Ayman

1. **His look at الحروف المتحرّكة on his phone.** No new chapter until then.
2. **Yes or no on the five fixes below.** They are not applied yet; he was asked.
3. **Whether to put the overall assessment (below) into the doc as a planning page.** He was asked.

## Counsel review of the new chapter: five fixes, NOT applied yet

Three read-only reviewers looked at the chapter: method fidelity, content correctness and rollout.
- **Correct:** the words in every clip, the red letters, the stop and joined forms, the quiz answers, and the checkpoint text.
- **To fix:**
  1. **The quiz gives its answer away.** «تصل…» always means option 0 and «إذا وقفت…» always means option 1.
     - Let the learner choose between the table's two forms, e.g. وَكَيۡفَتَكۡفُرُونَ or وَكَيۡفۡ.
     - Word the options exactly as her column headers: «يُلفظ الحرف مع حركته بزمن= حركة واحدة» and «بالتّسكين للحرف بزمن= حركة + بعض حركة».
  2. **Some wording is mine, not hers.** Replace «كما رُسمت», «دون توقّف» in listen_for, and the «جرّب» note with her words.
  3. **The stop example ٱلصَّلَوٰةَ needs her footnote.** Show it on that example: «تُلفظ(التا المربوطة)(ها) بالتّسكين عند الوقف عليها».
  4. **Counts and the chapter drill.**
     - The template writes «١ أجزاء»; use «جزء واحد».
     - The chapter drill has only 3 items, all repeats; draw it from all the examples.
  5. **The start of L2-A-01-Q (وَكَيۡفَ) may be clipped.** Widen the cut slightly.

Two images of the review were sent to Dr. Ayman: the findings with screenshots, and the deferred items. They are not in git because they hold book and Quran text.

## Deferred (recorded in the Decision log, 2026-11-29)

| Deferred | Comes back when |
|---|---|
| al-Minshawi's clips | Someone has listened to them, EveryAyah's terms are checked, and only where she has no recording |
| Automatic correction of the learner | After the timing study and a test on real recordings; until then the note stays a sample |
| Clicks or vibration | When the author says they help |
| The app stack | When the learner flow holds across several chapters |
| Fitting 9 chapters into 6 sessions | When all chapters are built, or on a decision by Dr. Ayman and the author |
| The 7 remaining chapters | One a week, after he approves الحروف المتحرّكة. Next is التفخيم أو الترقيق, with one generic builder that checks itself |

**Proposed and not yet approved:** speech recognition as a gate before publishing any chapter.

## Overall assessment given to Dr. Ayman (his answer is pending)

**The direction is right:**
- The book is the authority.
- Her words and her voice are used.
- Staging comes before approval.
- One chapter at a time.

**The drift that has started:** we keep building chapter pages while deferring what makes it a product, the trustworthy feedback. Without it the course is an audiobook with quizzes.

**Missed so far:**
1. **No real learner has tried it.**
2. **No feedback check has been tested.** It can be tried here now that Hugging Face works.
3. **The author's review capacity at checkpoints.** How many learners can she review a week?
4. **Recordings are missing for some rows.** Send her one gap list to record in one session.
5. **The digital rights are not written down.** The site is public on her verbal agreement.
6. **The Ministry of Awqaf has not been asked.**
7. **The doc drifted from reality.** It claimed nine chapters on the site. The nightly update must check before it writes.

**Proposed order before the next chapter:**
1. The five fixes.
2. A small test with 3–5 adult learners.
3. A recording gap list for the author, with her open questions and the written agreement.
4. A small trial of one automatic check here.

## Rules that do not change without Dr. Ayman's yes

- **زن الحرف:** do not open, use or mention anything built for it. In the Drive file `readme.xlsx`, read only the book tables, the reviewed recordings and the al-Minshawi cuts.
- **Her terms only:** no classical tajweed names. Quote her rules word for word from the book.
- **Learner flow:** تعلّم ← أمثلة ← جرّب ← في الآية, then the chapter review and the checkpoint.
  - The ayah step has three layers: know before reciting, listen and compare, the chapter checkpoint.
- **Design:**
  - The focus letter is red.
  - No clicks or vibration until the author answers.
  - The audience is adult Arabic speakers.
- **How work goes out:**
  - New work goes to staging. The stable link changes only after he approves.
  - Record every decision in the Decision log.
- **Keep content out of the code branch:** the book text, the built page and the audio. Only `gh-pages` holds them, published with the author's agreement.

## What we learned, so we do not repeat it

1. **Match each recording to its book row by whole words, then check.**
   - The words she says must be the words shown. Use `pilot/asr_check.py` on every clip.
   - `course.json`'s row matching is not reliable on its own. It put L2-A-02-Q on row 1 when it belongs on row 2.
2. **Choose each section's rule quote by hand.** `course.json` puts some prose under the wrong section; for example, the ة footnote belongs to lesson 2.
3. **Under each clip, show the text she marked in the reader list** (⟦ ⟧). For a stop clip, cut that text at the marked word.
4. **Drive downloads.** Name each file by the file name in the tool result and check its exact byte size.
   - These pairs share a size: L4-D-01-Q/L5-C-01-Q, L5-A-07-Q/L5-C-03-Q, MD-B-01-Q/MD-I-06-Q, TR-B-07-Q/TR-H-01-Q, L6-E-23-B/WS-B-05-Q.
5. **Show Dr. Ayman one chapter first,** then roll out.
6. **Check the doc against the repo before trusting it.**

## Where things are

| What | Where |
|---|---|
| Site (staging) | https://maftayyun.github.io/Tilawa/ (`gh-pages`) |
| Stable prototype (old) | https://claude.ai/artifact/6qcmqQYddTF9ckiTmszKcM |
| Pilot build | `pilot/pilot_build.py`, `pilot/pilot_page.py`, `pilot/template.html`, `pilot/cut.sh`, `pilot/plan_cuts.py` |
| New chapter | `pilot/add_haraka.py` (on top of the baseline page) |
| Clip check | `pilot/asr_check.py` |
| Course map | `prototype/course_map.py` |
| Daily doc update | Scheduled task «Tilawa daily docs update», 22:08 Amman |
| Earlier, unapproved nine-chapter attempt | Branch `claude/prototype-and-timing-study` (`site/red_tables.py`, quran-align notes). Reuse only after checking. |

Pages inside the Claude app cannot play audio or use the microphone on his phone. Test on the GitHub Pages site.
