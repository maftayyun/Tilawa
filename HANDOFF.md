# Handoff — start here in a new session

**As of 6 Dec 2026: all three batches of the features chosen from the Zin al-Harf review are done and live** (on top of «review-3», the third review). **Code branch: `claude/brave-hamilton-yp6q1h`** (batches 2 and 3; it holds all of `claude/ecstatic-cori-7zg6mb`, batch 1, which continues `claude/exciting-carson-legjvu`). Start from `claude/brave-hamilton-yp6q1h`. Earlier states are in git history and in the project doc's Decision log.

**Fixes from the independent review of 6 Dec, live since gh-pages `2561d56`** (Dr. Ayman: «موافق على هذا»; backup `gh-pages-backup-2026-12-06-fixes` = `9b1ba63`; all nine chapters walked at 360×640, «التالي» on screen; Decision log, three rows of 6 Dec):
1. **Nothing is red but the focus letter.** Gold now: the answer labels «يهتزّ/يثبت», «وصلت/وقفت», «تُفخّم/تُرقّق» (`.tile .lab`, #7A5512: 5.4:1 on the tile's paper; the tiles stay light in dark mode), the «ق/ع» circle (`.mini`, #8A6416, large text), the stop-mark boxes `.mk`/`.mkbig` (#8A6416 light, #D9A441 dark) and the marked word's tint `.ayah .mkw`; a right answer's sparks (`COLORS` in lesson.js) are gold and saffron. Still red: `.r`, the magnifier's glass, `.glyphs`. The `--red` token on index_tpl and page_tpl is defined but unused.
2. **MD-C-02:** `fixes.py` strips the ayah number «١٥» (the book's row is al-Qalam 15; the clips are al-An'am 25) from the card's word and its joined form, asserting it found both and that the word then equals the words heard in its clip. Noticed, not changed: MD-C-03's stop form (no clip) also ends «١٨», its own ayah (al-Qalam 18).
3. **Titles:** review.html «تلاوة · مراجعة اليوم»; lesson.html (and lesson-p3.html) set `document.title` to the open chapter's title (`lesson.js`; the static title is the first chapter's, `__TITLE__` in lesson_tpl.html, filled by `build.lesson_page`).
- Before/after screenshots (360×640, light and dark) were taken in that session's scratchpad and are not kept (they show book text, so not in git); the rebuild before the fixes was byte-identical to gh-pages `9b1ba63`. Offline version 9cb9707bd23b, 424 files.
- Not done, waiting on Dr. Ayman: hiding the timing check on long «دورك» clips.

Read this file, then the project doc (Documentation and Decision log tabs): https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr

**Next work (5 Dec):** `ADOPT_PLAN.md`: the features Dr. Ayman chose from the Zin al-Harf review, in packages P0–P8, with the questions to ask him first.
- **His way of working (5 Dec):** one agent per batch, about ten items each, each batch published when done. Batch 1 (10 items) is live. Batch 2 is done: P5 is live, and P3 and P4 stop at a preview page and the lesson map, waiting for the author. Batch 3 is live (see «Batch 3» below): review and progress, the manuscript bands, the checker in all nine chapters, and the new fonts. All three batches are listed in ADOPT_PLAN.md, «Batches».
- **Backup of the site before batch 1:** branch `gh-pages-backup-2026-12-05` (= gh-pages `66f47fb`), and a viewable copy at https://maftayyun.github.io/Tilawa/backup-2026-12-05/ (offline download switched off in that copy). To roll back: push that branch's tree to gh-pages.
- **Backup before the review fixes of 6 Dec:** `gh-pages-backup-2026-12-06-fixes` (= `9b1ba63`).
- **Backups from batch 3:** `gh-pages-backup-2026-12-06-b3-fonts` (= `6bcca8d`, before the fonts went live), `gh-pages-backup-2026-12-05-b3-live` (= `581b47d`, before batch 3 went live), `gh-pages-backup-2026-12-05-b3` (= `5371a68`, before the P6 preview), `-b3-type` (= `257205f`, before the fonts preview), `-b3-ms` (= `d051495`, before the manuscript preview), `-b3-checker` (= `0a8733b`, before the checker preview).
- **Backups from batch 2:** `gh-pages-backup-2026-12-05-b2` (= `2b3acb2`, before the P3 preview) and `gh-pages-backup-2026-12-05-b2-terms` (= `0fb20f1`, before the terms page). Never reuse a backup branch's name: make a new one.

Dr. Ayman writes in Arabic or English; answer in the language he used, briefly.

## What exists

**The site:** https://maftayyun.github.io/Tilawa/ (branch `gh-pages`, latest commit `2561d56` or newer, the review fixes of 6 Dec; offline version 9cb9707bd23b, 424 files).
- `index.html`: the book's 9 chapters as a path, in the book's order: الحروف المتحرّكة، الحروف السّاكنة، التفخيم أو الترقيق، الحروف المشدّدة، الحروف المعرّاة، الحروف المنوّنة، الأصوات المدّيّة، الوقف والسّكت، الابتداء.
- `lesson.html#<id>`: each chapter as short tap steps in the author's voice. Ids: haraka, sakin, tafkhim, shadda, muarra, tanwin, madd, waqf, ibtida.
- `classic/`: the earlier confirmed two-chapter page, unchanged except for its audio path.
- **Batch 1 (live 5 Dec, Dr. Ayman's yes):**
  - The index: one line, then one button: «ابدأ», or «تابع من حيث وقفت» with the chapter and step (lesson.js keeps `tilawa-last` in localStorage; `lesson.html#<id>/<step>` opens a step). Links to the two pages below.
  - `marks.html` «إشارات المصحف»: 19 marks in 5 groups, only those the book explains, each with her paragraphs word for word. The picks are in `site3/pages.py` (`MARKS`, by section and paragraph of course.json), each checked against its first words; each sign is captured from her paragraph by a pattern, never typed.
  - `about.html` «عن الموقع»: the book, the voices, the Quranic text's source, what stays on the phone. Our own sentences (`pages.ABOUT`). Add the checker's licence credit when P7 lands.
  - «في آيتها» under 276 cards (`site3/ayat.py`): the card's ayah only, with its words underlined (not red), from quran-json; two ayat only when the card's words run across two (4 cards; Dr. Ayman, 5 Dec: «لا داعي لوضع ايات قبل او بعد إلا إذا كانت كلمات التمرين في ايتين»); al-Minshawi reads the whole ayah; «دورك: اقرأ الآية» records on the phone; «القاعدة نفسها في آية أخرى» plays another card of the same section from another ayah, her voice first. A clip whose words occur in several places gets no ayah view.
  - Whole ayat: 241 files in `audio/ayah/SSSAAA.mp3` (Quran.com's al-Minshawi murattal, re-encoded 48 kbps mono, 42 MB). Not in the first download: the service worker keeps each one, whole, the first time it is played (a new build version clears them, like the rest of the cache).
  - Same-word check in build.py: every «hear» answer choice is the word or a form on the card whose clip it plays (60 choices).
  - Dark mode that follows the phone: the paper turns dark brown, the focus letter #EE6A5C (5:1 on it); the magnifier's glass stays light with the usual red. Also on the index sheet and the two pages.
- **Batch 2 (5 Dec, Dr. Ayman's yes):**
  - **P5, live:** `terms.html` «كلمات مفتاحيّة», linked on the index as «قبل أن تبدأ: كلمات مفتاحيّة». It has six of her terms from course.json `intro`, word for word: الحرف، حرف المدّ، الأصوات المدّيّة، همزة الوصل، زمن اللفظ، الحركة.
    - Her empty brackets «()» (footnote marks) are dropped, at his choice. A mark alone in brackets is drawn on a tatweel, as on marks.html.
    - Then «ما المصطلح؟» on four definitions, with the term taken off the front. زمن اللفظ has no question, because her definition names the term itself.
    - Her paragraph «والمد لغة...» (intro 5) is left out, at his choice: «لا أعلم، أضفها على ملف مراجعة خطة الدروس». It is a question for the author in the lesson-map PDF.
    - Code: `pages.TERMS`, `pages.terms`, `pages.terms_html`.
  - **P3, preview only:** `lesson-p3.html#tafkhim` is on gh-pages but no page links to it, and it is not in the offline list. It is التفخيم with new steps per section:
    - «خمّن أولًا»: no red, no score;
    - «مثال محلول»: the first press lights the letter red, the second shows her rule word for word and the answer;
    - her cards, unchanged;
    - «انظر هنا»: two questions, letter red, one of each verdict where the section has both;
    - «وحدك»: one question with no red, then «مثال آخر».
    - The end screen has the summary (labels gold), «تمرّن» (`#tafkhim/p`, the questions only) and the chapter bar, previous and next.
    - The six «اسمع: تُفخّم أم تُرقّق؟» questions are replaced: «تحل محلها». TR-C «تفخيم نسبي» keeps the worked example only («موافق»). TR-L has no verdict and gets no new steps.
    - Every verdict comes from her caption on the card. A caption with both verdicts, such as «فِرۡقٖ» (TR-I), gives none.
    - The build stops where the focus letter repeats in a word, unless `p3.FOCUS` names the occurrence by hand.
    - Code: `site3/p3.py`, plus the guess, worked and judge steps in lesson.js. The live `lesson.html` carries the same code but has no such steps, so nothing changed for learners. The progress bar shows only on the preview (`C.sumP3`).
    - **Do not move P3 into the live lesson.html until the author approves the lesson map.**
  - **P4, the lesson map:** see «Waiting», below (all nine chapters since 6 Dec).
- **Batch 3 (5 Dec), live since gh-pages `6bcca8d`** (Dr. Ayman: «موافق فقط لا داعي للمعاينة قم بنقل الفاحص وصور المخطوطات للتسع أبواب»; backup `gh-pages-backup-2026-12-05-b3-live` = `581b47d`; all nine chapters walked at 360×640):
  - **Live:** the index links «تقدّمي ومراجعة اليوم» (progress.html → review.html, both in the offline list); every chapter's opening screen has its manuscript band (`assets/ms-*.jpg`, in the offline list; `MS` and `LIVE_MS` in build.py); every «دورك» step has the checker (`assets/zf.js`, `assets/checker.js` in the offline list; the model in `checker/`, outside it; `LIVE_CK`); the about page credits the checker (Quran Lab, NPL-1.3; ONNX Runtime Web, MIT) and the images (Cleveland Museum of Art, CC0); `sw.js` leaves `checker/` to the checker's own cache. The preview pages lesson-ms.html, lesson-checker.html and `ms/` were removed.
  - **Fonts, live since gh-pages `9b1ba63` (6 Dec, Dr. Ayman: «الخطوط تمام»; backup `gh-pages-backup-2026-12-06-b3-fonts` = `6bcca8d`; nine chapters walked):** text IBM Plex Sans Arabic, headings Noto Kufi Arabic, Quranic words KFGQPC Hafs 0.18 at `size-adjust: 115%` (its letters measured 10–25% smaller than Amiri Quran at the same size; the file is unchanged). build.py runs `type_preview.retype(page, 'assets/')` on index, lesson, lesson-p3 and every page in `PAGES`; the font is `assets/UthmanicHafs1Ver18.ttf`, in the offline download; the about page names the fonts. classic/ keeps its old fonts. The preview pages type-preview.html, lesson-type.html and `type/` were removed. Any new page or text with Quranic words needs the same `retype` (it also turns U+08F1 back into U+065E, which this font draws).
  - The notes below were written while these were previews; where they say «preview», «not linked» or «not offline» for review, the bands or the checker, the line above wins.
  - His answers (5 Dec, through the monitoring session, his own words checked in its transcript): «الباقي مثل ما اقترحت انت» (review kind 2 deferred; 10 cards a day; Tilawa stays free; checker after «دورك» only, no «صدى»); Q4 «ابحث في Quran.com او منصة فنار او غيرها إذا لم تجد استعمل خط مجمع الملك فهد على مسؤوليتي»; Q1 «هذه استثناء». Decision log rows 79–82.
  - **P6 preview:** `progress.html` «تقدّمي» (chapters finished, cards for today, cards mastered) → `review.html` «مراجعة اليوم». Code: `site3/review.py` (the pool and the schedule script), the `time` step in lesson.js, `C.isReview`/`C.onAnswer` hooks, `REVIEW_LIVE` in build.py (False: not linked, not offline).
    - Pool, from the live chapters' cards only: «كم زمن لفظ الأحمر؟» in beads (41 card actions whose caption states one time and whose form has one red part; same reading as `TIMES`), the chapters' «أيّها قرأت؟» (30) and «وصلت أم وقفت؟» (3). Kind 2 «تُفخّم أم تُرقّق؟» is added after the author approves the lesson map (reuse `p3.card`).
    - A chapter's cards join once it is finished (`tilawa-done`). Back after 1, 3, 7, 14, 30 days; a mistake the next day, first; mastered = right first time on two different days; 10 a day, at most 5 new, across visits. `localStorage` key `tilawa-review`. The review never touches `tilawa-last` or `tilawa-done`.
    - Tested over simulated days (`rtest.js`-style: a Date shift per page); «التالي» on screen at 360×640.
  - **P8 type preview:** `type-preview.html` (today's fonts above, the new ones below, text from the built pages) and `lesson-type.html` (every lesson in the new fonts). Code: `site3/type_preview.py` (`retype`). Quranic words: the King Fahd Complex's «KFGQPC HAFS Uthmanic Script» 0.18, `UthmanicHafs1Ver18.ttf` (sha256 a0636e68…, checked by the build), from Quran.com's CDN `verses.quran.foundation/fonts/quran/hafs/uthmanic_hafs/`; its licence (inside the file) allows use, copy and distribution free and forbids any change, so it ships as it is (no subsetting, no woff2). It draws the open double damma as U+065E, so `retype` undoes today's U+065E→U+08F1. Text IBM Plex Sans Arabic, headings Noto Kufi Arabic (Google Fonts). The font sits in `type/` so it stays out of the offline list. Book dir: `fonts/UthmanicHafs1Ver18.ttf`. When it goes live: credit the Complex on the about page, replace «ويُرسم بخط Amiri Quran» there, and move the font into the offline list.
  - **msimg preview:** `lesson-ms.html`: each chapter's opening screen («الباب» + title) with a band from an old Kufic leaf at the top (`.msband`, `C.ms`). Ten leaves from the Cleveland Museum of Art, public domain (CC0), the same crops the other site uses (`img/ms-*.jpg`); book dir `ms/`, site folder `ms/`. `ms-terms.jpg` is for the key-terms page. When it goes live: credit «صور المصاحف القديمة: متحف كليفلاند للفنون، ملكية عامة (CC0)» on the about page.
  - **P7 preview (Dr. Ayman, 5 Dec: «موافق على الفاحص، أوصلها له»; he accepts NPL-1.3):** `lesson-checker.html#madd`: after «دورك» in الأصوات المدّيّة, once the learner has recorded:
    - first time: a consent box (our words: AI on the phone, the recording is not sent, may be wrong, no substitute for a teacher, about 73 MB once, best on Wi-Fi) with «نزّله وافحص» and «بأذني فقط» (`localStorage` `tilawa-checker` = `yes` / `off`; `off` hides it for good);
    - then the model hears her clip and the learner's reading on the phone. Her clips hold the words around the card's word, so the reading is first found inside her clip (a semi-global alignment, `within`), then compared, madd lengths left out. Same → «سمع الفاحص قراءتك مثل قراءتها.»; different → the first differing letter of the card's word underlined in gold (never red) when it can be placed, else «استمع إليهما وقارن»;
    - on الأصوات المدّيّة, when the words match: «زمن لفظ الصوت المدّي» in beads, hers and yours (the model's forced-alignment timing, `maddTime`, rounded to half a haraka; approximate). Identical audio gives identical beads.
    - Code: `site3/checker.js` (Tilawa's screen, words and comparison), `site3/zf.js` (the engine: fbank, chunked zipformer, greedy CTC, `maddTime`; ported from the other project's public `v5/zf.js` without its name or wording; its cache is `checker-model-v1`, never `tilawa-…`, which sw.js clears), `site3/checker_files.py` (copies the files unchanged and writes `zf-manifest.json` from the model's own inputs and metadata; needs `pip install onnx`; checks the model's sha256), the say-step hook in lesson.js (`C.checker`), `.ck*` styles in lesson_tpl.html. `sw.js` (code only, not yet on gh-pages) leaves `checker/` to the checker's cache.
    - Files, in `<book dir>/checker/` and on the site in `checker/`: `zipformer_p_arabic_v3.1.int8.onnx` (72,705,392 bytes, sha256 31755836…, byte-identical to the other site's copy), `tokens.txt`, `LICENSE` (NPL-1.3), from `huggingface.co/Quran-Lab/zipformer_p-arabic-v3` (gated; the session's Hugging Face connection downloads it); `ort/ort.wasm.min.js`, `ort/ort-wasm-simd-threaded.mjs`, `ort/ort-wasm-simd-threaded.wasm` from `npm pack onnxruntime-web@1.31.1` (`dist/`), `ort/LICENSE` (MIT, written from the files' own notice: the package carries no licence file). Not on Drive (too large for the connector); the URLs and hashes above remake them.
    - Tested in headless Chromium with a fake microphone fed by her clip: consent → download → result, «التالي» on screen; first run about 7 s (loading the model), later about 2 s; the madd chapter walk passes on the preview.
    - **If Quran Lab revokes the licence** (NPL-1.3 is revocable, Sections 2, 7, 10): delete `checker/` from gh-pages (and the model from the book dir), remove `C.checker` from every chapter and the two script tags, take its line off the about page, and tell learners nothing is kept: the model sits only in their browser cache `checker-model-v1`; a later build can clear it by adding `caches.delete('checker-model-v1')` to sw.js `activate`. Never train or tune any model on it or its outputs.
    - When it goes live: the about page names Quran Lab's model and its licence (no credit is required, but ADOPT_PLAN asks for it), and publish the new sw.js with the walk.
- `assets/`: the 9 images and the icons; `audio/`: the clips the lessons use.
- **The look (2 Dec, Dr. Ayman's choice):** realistic, warm images of an old mosque by lamplight, made with Higgsfield Nano Banana 2.1. The colours are warm dark olive and brown with gold, taken from the images. All writing sits on handmade paper with deckled edges (`paper.webp`, drawn with CSS border-image so the edges keep their size). The magnifier is a real brass one. Red is only on the focus letter (decorative red became brass and gold; since 6 Dec the answer labels, the «ق/ع» circle, the stop marks and the sparks are gold too).
- **Time beads on the cards (live 5 Dec, Dr. Ayman's yes):** one bead per haraka, half a bead for «بعض حركة», a crossed bead for «لا تلفظ», read from «بزمن=» in a card's label (shown at once) and, when an action is pressed, in its caption (beads appear one by one). Cards without «بزمن=» or «لا تلفظ» show none. Code: `TIMES` and `cardBeads` in `site3/lesson.js`.
- **Status:** all nine chapters went live on 30 Nov at Dr. Ayman's request, for the author's review. The new look went live on 2 Dec, built from this branch's code: the chapter data is identical to 30 Nov's, all nine chapters were walked to their end at 360×640 with «التالي» on screen at every step, and the live site downloads and opens offline (403 course files).

**The code:** folder `site3/`.

| File | What it does |
|---|---|
| `build.py` | Builds index.html, lesson.html, classic/ and copies assets and clips. Hand-built steps for haraka, sakin and waqf. Stops if a clip is missing. |
| `book_chapters.py` | Builds the six other chapters from the book: her rule word for word (chosen by hand per section, `RULES`), her table rows with her red letters, her clips that passed the speech check. |
| `lesson.js`, `lesson_tpl.html` | The lesson engine and its look. Step types: chapter, cover, learn, letters, join, stop, shake, listen, pick, marks, mark, sakt, mq, rows, hear, verdict, say, end. |
| `index_tpl.html` | The path of chapters. |
| `p3.py` | Batch 2, P3: the preview's steps for التفخيم (guess, worked, look here, alone, summary), from the built cards. |
| `lesson_map.py`, `lesson_map_shots.js` | P4: the ten lesson-map PDFs with form fields (Chromium prints them, PyMuPDF adds the fields), and their screenshots of the live site. Writes `lesson_map.json` (references only). |
| `walk_chapters.js` | The walk before publishing (step 4 of How to rebuild). |
| `fixes.py` | The author's review notes applied after the chapters are built (review-2 and review-3 fixes). Each fix asserts it found what it changes; her sentences come from her_notes.json, every other word from course.json. |
| `minshawi_new.py` | Cuts al-Minshawi's recitation for codes that use her temporary recordings, and lists the positions that need a reciter (see «Review-3»). |
| `pages.py`, `page_tpl.html` | The marks page (her paragraphs, picked by hand in `MARKS`), the about page, and the key-terms page (`TERMS`). |
| `ayat.py` | Each card's ayah from quran.json, its words' place in it, the whole-ayah file, and «the same rule in another ayah». |
| `make_images.py` | Makes the 9 images from the Higgsfield originals (their CDN names and job ids are in it): resizes, cuts out the magnifier and the paper. Reproduces the site's images exactly. |

**Files on Drive**, folder «Tilawa»:
- The sources: the book (docx), `approved-recording-2026-11-20.zip` (reader list, list v3, al-Minshawi cuts), `Sunniyarecordingfinalist` (307 WAVs of her voice).
- `site-v4 (2 Dec 2026)/` (current):
  - `images/`: the 9 images the site uses (originals in Dr. Ayman's Higgsfield workspace; `site3/make_images.py` remakes them).
  - `site-build-inputs-2026-12-02.zip`: everything the build reads except the clips: course.json, red.json, asr.json, asr_minsh.json, minsh_pass.txt, sunniya_reader_list.csv, clip-check.txt, README.
  - `HANDOFF.md`: a copy of this file.
- `site-v3 (30 Nov 2026)/`: the earlier look (teal) and its inputs. Its inputs zip lacks asr_minsh.json.

## Works without internet

- On first opening the index, the whole course downloads once (pages, images, fonts and every clip the lessons name: 403 files, about 31 MB), with the progress shown under the vibration switch. After that it works offline.
- `site3/sw.js` (service worker, answers from the cache first) and `site3/offline.js` (the download, four files at a time); build.py writes the file list, a version hash, `manifest.json` and the icons. A new build changes the version, so phones fetch the course again once and the old cache is removed.
- Nothing is online only. Al-Minshawi's whole ayah (Aal Imran 101) is now a local file, `audio/minshawi-ayah-003101.mp3` (Quran.com's copy, byte-identical to EveryAyah's).
- Tested: download, then offline: index, lessons, her clips, his clips, images and both fonts load, on the live site.

## How to rebuild

1. Images dir: the 9 webp files from Drive «site-v4 (2 Dec 2026)/images» (or `python3 -I site3/make_images.py <dir>`).
2. Book dir: the files of `site-build-inputs-2026-12-02.zip`, plus `audio/` = the 307 cut clips (gh-pages commit `4ce27d2`: `git archive 4ce27d2 audio | tar -x`), plus `minshawi/` = the three «menshawi-clips-by-code» zips unzipped together (holds said.csv).
   - To rebuild course.json from scratch: `prototype/course_map.py book.docx sunniya_reader_menshawi_v3.xlsx content/recordings.csv course.json`.
   - red.json: `site/red_tables.py` on branch `claude/prototype-and-timing-study`, run on the book docx.
   - asr.json (hers) and asr_minsh.json (al-Minshawi's): faster-whisper `medium`, greedy decoding, `{code: text}`, on every clip (about 5 s per clip on 4 CPUs). asr_minsh.json was remade on 2 Dec; it was missing from the 30 Nov inputs.
3. `python3 -I site3/build.py <gh-pages>/classic/index.html <images dir> <out dir> <book dir>` (the classic page needs the gh-pages `audio/` folder beside it or one level up).
4. Walk every chapter at 360×640 before publishing: `node site3/walk_chapters.js http://localhost:8000/` on the out dir laid over a copy of gh-pages (the out dir alone lacks clips already on gh-pages, e.g. L2-A-07-Q, so haraka fails there). It presses every action until «التالي» shows, checks the button is on screen, and goes on to each chapter's end screen; every chapter must say OK.
   - Without a local server: `DIR=<site folder> node site3/walk_chapters.js http://localhost:8765/ [chapters]`. The browser answers every request from the folder itself. Use this form here: starting a background web server was refused by the session's permission check on 5 Dec.
   - `PAGE=lesson-p3.html` walks the preview.
   - One walk of all nine chapters takes more than 10 minutes. Run three groups of chapters in parallel, or give the command a long timeout.
5. Copy index.html, lesson.html, about.html, marks.html, terms.html, lesson-p3.html, sw.js, manifest.json, assets/ and any new audio (including `audio/ayah/`) to gh-pages. Batch 3's previews add progress.html, review.html, type-preview.html, lesson-type.html, type/, lesson-ms.html, ms/, lesson-checker.html and checker/.

From batch 1 (5 Dec) the book dir also holds: `quran.json` (quran-json@3.1.2 `dist/quran.json`: `npm pack quran-json@3.1.2`) and `ayah48/` (the whole ayat at 48 kbps: `git archive <gh-pages> audio/ayah | tar -x` and rename the folder, or download `https://verses.quran.com/Minshawi/Murattal/mp3/SSSAAA.mp3` and run `ffmpeg -i in.mp3 -ac 1 -b:a 48k -ar 44100 out.mp3`). Never EveryAyah.

From batch 3 the book dir also holds `fonts/UthmanicHafs1Ver18.ttf`, `ms/ms-*.jpg` and `checker/` (see «Batch 3»); without them the build skips those previews.

From review-3 the book dir also holds: `her_notes.json` (the review PDF's form fields), `minshawi-ayat/003101.mp3`, `minshawi-new/` (the MN- cuts and said.csv) and `asr_minsh_new.json`. All are in the review-3 inputs zip on Drive.

## How each card is built (fixed 30 Nov, after Dr. Ayman found examples that did not match their recording)

- **The cause:** clips were placed on table rows by course.json's automatic row matching, and the check only confirmed that each clip said its own words, not that they were the words on the card. 31 cards were affected.
- **Now:** every card starts from its code in the approved list (her marked words and their ayah, or al-Minshawi's from menshawi_cuts.csv). A book table row lends its joined, stop and start forms only when its word equals the code's words and sits in that ayah.
- **The gate:** site3/book_chapters.py stops the build if any card's word differs from its clip's words or is not in the clip's ayah. An independent check after the build found 0 mismatches in 369 cards with a clip.
- **Al-Minshawi:** site3/minshawi_cuts.py downloads each approved ayah from EveryAyah and cuts it at the listed words by quran-align's word timings. 132 of his 158 clips passed the speech check and are on the site, marked «بصوت المنشاوي». On Drive, «Tilawa/menshawi-cuts (approved codes)/», so nothing is downloaded again: the 158 clips named by code (3 zips), the 152 whole ayat they were cut from (22 zips in a subfolder), quran-align's word timings, the index and a README. Each zip opens on its own; unzip the parts of a set into one folder.

## Review-3 (third review, 2 Dec 2026): codes and lists

Benchmark name for this round: **review-3**. Every file and list from it carries that name.

- **`MN-<code>`**: a new al-Minshawi cut for a code that uses her temporary recording. Not yet in the approved list or the Drive records. Source: Quran.com (`verses.quran.com/Minshawi/Murattal/mp3/SSSAAA.mp3`), cut by quran-align's word timings. 106 cut, 89 passed the speech check, 80 are on the site (the card shows «بصوت المنشاوي»; the «دورك» steps keep her voice). Gate: `minsh_new_pass.txt` fixes the verdicts.
- **`RC-<code>`**: a reciter is needed. Al-Minshawi cannot give it: he reads on where the book stops or starts, the words cross two ayat, or his clip failed the check. 246 positions.
- Lists: `review-3_minshawi-new-cuts.csv` (each cut, check result, on site, records status) and `review-3_reciter-needed.csv` (code, words, ayah, reason). On Drive in «Tilawa/review-3 (2 Dec 2026)».
- **Copyright** of the al-Minshawi recordings: not an issue, per Dr. Ayman (5 Dec, on the review page: «لا حقوق لها أنسى هذا الامو»).

**Review-3 fixes on the site** (`fixes.py`): «كما سبقت الإشارة» and «قولا واحدا» removed; «حركة + بعض حركة»; «تلفظ ا / تضاف ا» removed from the tanwin answers; all asterisks removed; her captions and notes on TR-I-03a, TR-J-06, TR-J-08; always-thin letters: her five examples and her rule; the shadda waqf rule completed; one muarra card held three examples; «= ا» removed; her two madd rules; الصلة الكبرى right after الصغرى; her four-verb rules and wasl captions in ibtida; lam of Allah: «تُفخّم / تُرقّق» and the book's condition on every card; the condition line on three heavy-letter cards; stop forms on TR-B-06, TR-B-07, TR-I-08; her stop answer «بِٱلۡحَجۡجۡ»; one card for جَزَآءً ٱلۡحُسۡنَىٰ; the joined answer for غُزّٗى لَّوۡ; the start answers on L6-B-01 to 03. The book-matching fix in book_chapters.py also put the book's answers on the muarra, shadda «نّ، مّ», madd MD-C/E/I and وَسَارِبُۢ cards.

**Review-3, still open:**
- Haraka: join and stop cards for her replacement examples L2-A-07 (her answer is not in mushaf script; the wasl clip failed) and L2-A-08.
- Haraka and sakin: the book's two haraka rules and two sakin definitions in place of the site's own lines, and the «اهتزاز / ثبات» chips (the «يهتزّ / يثبت» labels are gold since 6 Dec).
- Sakt: her time sentence and the cards for WS-B-02 to WS-B-05.
- Madd: «حمٓ» letter answers; stopped answers as whole word plus chip.
- Tanwin: «عَطَآءً» stop answer missing a fatha in the book's own row.
- Ibtida L6-B-04/05: the book starts at «لۡ», her clips start at «وَ» (RC-L6-B-04-B, RC-L6-B-05-B).
- Whether «delete نبض» also covers the three shake steps (unanswered; they stay).

## How the clips are checked

- Speech recognition hears each clip. A clip is used only if her marked words (⟦ ⟧ in the reader list) are heard in it, and a stop clip ends on them or a start clip begins on them.
- 173 of 254 clips for the six new chapters passed. 26 were left out; clip-check.txt lists each with what was heard.
- **Al-Minshawi's verdicts are fixed:** `minsh_pass.txt` lists his 132 clips that passed on 30 Nov, and the build uses it instead of checking his clips afresh. A fresh speech-recognition run differs in a few short clips (on 2 Dec, greedy decoding moved 11 cards and beam 5 moved 5), which would change cards the author is reviewing. Delete the file to check his clips afresh.
- Nobody has listened to the clips yet. The author's review is the first listen.
- Clips flagged earlier by ear-level measurement: WS-B-05-Q and WS-B-04-W (endings cut), WS-B-02-W (a word may repeat), L2-A-01-Q (the end of وَكَيۡفَ).

## Waiting

**On the author's review:**
- All nine chapters, including my wording: the chapters' one-line descriptions, the end summaries, and the short guiding lines.
- Her open questions: how she counts a haraka aloud; whether «بعض حركة» is a fixed amount; clicks or vibration; the written agreement for the digital version.

**On Dr. Ayman:**
- Hiding the timing check on long «دورك» clips (from the independent review of 6 Dec).
- The review-3 open items above.
- Where the timing study results are. They are not in any branch.
- The Ministry of Awqaf has not been asked.

**The lesson map (P4): ten PDFs for the author's review (6 Dec), not sent:**
- Dr. Ayman, 6 Dec: «Lesson plan - all lessons», «For review»; then «Add ayahs and who read it and all a screen shot of each», «Spilt it», «Leave a place for comment for every point», «Add your opinion and recommendation» (relayed by the monitoring session).
- Drive folder «Tilawa/خريطة الدروس — للمراجعة (كل الأبواب)», https://drive.google.com/drive/folders/1mTwgM9l-UeonNAn3z_8X7Epe5gbIJz3m: «خريطة الدروس 01 — كلمات مفتاحيّة», then 02 الحروف المتحرّكة … 10 الابتداء, in the book's order. Rebuilt 6 Dec 16:07 UTC after the independent review (Dr. Ayman: «موافق على هذا»), from the live site after gh-pages 2561d56: 350 pages; fields: 52 one-choice option groups (156 radio options) and 916 text fields; 17.8 MB in all, the largest 04 التفخيم (98 pages, 5.0 MB). Each rebuild uploads new files with the same names and moves the old ones to the trash (the Drive connector cannot replace content). The earlier single files (5 Dec `12xCYNuRP1Hd-9LPvCvun7Wh9qNykJWNc`, 6 Dec `1LO38MIVWXHazzmxJ-sxM4MB7-69Pgu_e`) are in the trash.
- Each file: its own cover (what to review, how to fill the fields); for a chapter, a page with the live chapter's steps and the proposed lessons (field `NN-chapter-note`); then each lesson. 01 holds the key terms as on the site and the question Dr. Ayman left to the author: whether her paragraph «والمد لغة...» goes on the site.
- One lesson per section of the book: 51 lessons (haraka 1, sakin 2, tafkhim 12, shadda 2, muarra 5, tanwin 6, madd 12, waqf 2, ibtida 9). L3-A1/A2 and L3-B1/B2 are one section each. Madd follows the site's order (الصلة الكبرى right after الصغرى).
- Every point has «رأينا وتوصيتنا» (ours, generated by rule in `lesson_map.py`: `LIVE_VIEW`, `PROP_VIEW`, `card_view`, `rule_view`, `REC`; «لا ملاحظة» where we have none) and a «ملاحظتك» field named `<file>-<section>-<point>`: `-title`, `-rule`, `-cardNN`, `-leftout`, `-stepNN`, `-summary`, `-options` (tick boxes `-oN`), `-newtitle`, `-note`.
  - Title: her section heading as on the site (for the hand-built chapters, course.json's section title).
  - Rule: word for word, `book_chapters.RULES`; for haraka, sakin and waqf, paragraphs of course.json chosen by hand in `lesson_map.HAND` (checked against their first words; to be confirmed by her).
  - Card: the word, each clip's code and who reads it (MN- codes, al-Minshawi's approved cuts and «بصوت المنشاوي» captions are his; no clip: «بلا تسجيل»), its ayah from quran.json (sura name and ayah, the card's words underlined, two ayat when the words cross; `ayat.py`), and a screenshot of the live site.
  - Steps: each live step with its screenshot; proposed steps: P3's shape where the section has a clear verdict (`VERDICT`, `MIX`), else the live chapter's questions in the lesson, time in beads (`TIME_RULE`), and a «دورك» per lesson. التفخيم's proposed steps show the P3 preview's screenshots; the others say «مقترح، لا لقطة».
  - MD-H and L6-I: no usable example; their pages say why and propose no steps.
- Screenshots: `NODE_PATH=$(npm root -g) node site3/lesson_map_shots.js https://maftayyun.github.io/Tilawa/ <shots dir>` (360×640, deviceScaleFactor 2; one per card, one per other step, P3 preview steps; `CH=haraka,sakin` re-shoots some chapters only; about 10 minutes). 406 shots on 6 Dec (after gh-pages 2561d56); the build resizes them to 410 px, JPEG 68.
- Build: `python3 -I site3/lesson_map.py <dir with lesson.html and lesson-p3.html> <out dir> <book dir> <shots dir>` (gh-pages copies of the two pages work; the book dir needs course.json, clip-check.txt, sunniya_reader_list.csv and quran.json; `pip install pymupdf pillow`). The page script lays the blocks out on A4 pages itself, so each field's box is known. The build stops on a block taller than a page, a font that does not load, or a field that cannot be filled, saved and read back (PyMuPDF). It writes `site3/lesson_map.json` (references and field names only, no book text).
- Display fixes for the PDF only (text unchanged): U+065E drawn as U+08F1 for Amiri Quran; a mark alone drawn on a tatweel; words with Quranic marks in our text in the Quranic font.
- Review fixes (6 Dec): each lesson's own item in the chapter's shared questions (`L['shot']` holds (step, item)); TR-D and TR-G (`COND`) quote her table's condition column under the heading; `Ayat` finds an MN- cut's source ayah, al-Minshawi's approved cuts from the list's context and note, and the ayah number ending a context (5 clips still unplaced: MD-D-02 runs into the basmala; MD-F-05-W, al-Baqara 5 or Luqman 5, same words and number; MD-L-01, MD-L-05 open several suras); `CARD_NOTE` flags MD-C-02 (book row «١٥», clips al-An'am 25; the site dropped the number); «(بتعديلك في المراجعة الثالثة)» on the 7 rules changed by her review-3 edits (TR-K, L3-C, L4-A, L4-C, MD-D, L6-E, L6-F; dashes, braces and list numbers do not count); our views in the plural; two ayat «الآيتان 18 و19»; options are radio groups (`make_radio`: PyMuPDF cannot make them itself, so the boxes become kids of one field `<file>-<section>-choice`). `ayat.py` is unchanged, so a site build is unaffected.
- Not checked: pdf.js reading the fields (running a downloaded pdf.js package was refused in this session). Acrobat and Preview were not tried either.
- Noticed, not changed: TR-D's rule quote on the site is only «تفخيم (ر)» and TR-G's only «ترقق (ر)».
- It is not sent. Dr. Ayman sends it to the author himself. Any further edit asks his permission first.
- **Companion list «الأمثلة المتاحة»** (Dr. Ayman, 6 Dec: «قائمة تابعة لخرائط الدروس لكل درس الايات المسجلة والكودات التابعة لها سمي الملف الأمثلة المتاحة واجعل المثال المستخدم في الموقع بلون معين»), in the same folder: a PDF (47 pages, https://drive.google.com/file/d/17nX-dWJo_wf2KoJL7ezxGAG1nbQWqkpV/view) and a Google Sheet «الأمثلة المتاحة (جدول)» (https://docs.google.com/spreadsheets/d/1SyGV0AUiZt3OIaOa79oo2LfhbLw5MaPc8BxLQhqJ0U0/edit). Every recorded clip, one row per code, in the maps' order: code, reader, mode, ayah (quran.json, recorded words underlined), speech check, used on the site. 571 clips (her 307, his 158 approved cuts, 106 MN- cuts); 391 used, in light green. 5 rows have no ayah (see the review fixes above). Built by `python3 -I site3/examples_list.py <dir with lesson.html> <out dir> <book dir>` (the book dir also needs minsh_pass.txt and `review-3_minshawi-new-cuts.csv` from Drive «Tilawa/review-3 (2 Dec 2026)»).

**Not built:**
- The chapter checkpoint (a recitation sent to the author).
- Sections MD-H and L6-I: no usable example.
- Accounts, and the app stack.

## Trials of deferred items, on the site

- **Al-Minshawi:** the whole ayah (Aal Imran 101), a local file, on the join steps of الحروف المتحرّكة.
- **Timing check:** after «دورك», how long the learner's reading lasts against hers. No verdict on pronunciation.
- **Clicks and vibration:** a switch on the index, off by default. Vibration does not work on iPhone.

## Rules that do not change without Dr. Ayman's yes

- **زن الحرف:** do not open, use or mention anything built for it. Lifted on 5 Dec only for the items `ADOPT_PLAN.md` marks Add or Adjust; its name still never goes on Tilawa's pages.
- **Her terms only:** no classical tajweed names in our own words. Her rules are quoted word for word.
- **Design:**
  - The focus letter is red, and nothing else is red.
  - Images carry no text and no people.
  - Every Quranic letter is drawn by the app, from the book's tables, the reader list or quran-json, never typed by hand.
- **Content stays out of the code branch:** the book's text, the built pages and the audio live only on gh-pages, published with the author's agreement.
- **Record every decision** in the Decision log. The daily task «Tilawa daily docs update» (22:08 Amman) also checks the doc against the repo and the site.

## What we learned, so we do not repeat it

1. **Check every clip's words before it goes on a page.** Row matching alone put recordings on wrong rows once.
2. **Choose each section's rule quote by hand.** course.json puts some prose under the neighbouring section.
3. **Under each clip, show the text she marked.** For a stop clip, cut it at the marked word.
4. **Drive downloads:** the tool saves each file under a random name; keep the name from the result and check the byte size.
5. **Test on a small screen.** The lesson page once hid its button off-screen on short phones.
6. **Fonts:** the open double damma U+065E breaks the Quranic font. It is drawn as U+08F1, the same mark.
7. **Agree on the target before building:** a reference he likes, the learner, and what "done" means. Ten earlier attempts missed by building first.
8. **Images:** show samples on a preview page before replacing the site's look. Check every image zoomed in: AI carving and bindings often grow fake script. Ask Higgsfield for `nano_banana_2_1`: the id `nano_banana_2` ran as Nano Banana Flash.
9. **Save every build input on Drive** with the build. The 30 Nov inputs lacked asr_minsh.json, so it had to be remade.
10. **Fonts (5 Dec; Readex Pro and Amiri Quran were replaced on 6 Dec, see «Batch 3»):** the UI font Readex Pro has no Quranic marks (U+0610–061A, U+0657–065F, U+06D6–06ED, U+08D3–08FF, e.g. «ۡ»). A word carrying one in a label, caption, tag, note or quoted rule drew as empty boxes (85 strings, most since before review-3). `fixes.quran_font_all` now puts each such word in `<span class="q">` (the text is unchanged). New text in those fields needs the same.

## Where things are

| What | Where |
|---|---|
| Site | https://maftayyun.github.io/Tilawa/ (`gh-pages`) |
| Code | `site3/` on `claude/brave-hamilton-yp6q1h` |
| Lesson map (ten PDFs, not sent) | Drive «Tilawa/خريطة الدروس — للمراجعة (كل الأبواب)», see «Waiting» |
| Course map builder | `prototype/course_map.py` |
| Project doc | https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr |
| Images | Drive «Tilawa/site-v4 (2 Dec 2026)/images»; originals in Higgsfield (`site3/make_images.py`) |
| Review-3 lists and inputs | Drive «Tilawa/review-3 (2 Dec 2026)» |
| Build inputs | Drive «Tilawa/site-v4 (2 Dec 2026)/site-build-inputs-2026-12-02.zip»; al-Minshawi's clips in «Tilawa/menshawi-cuts (approved codes)» |
| Daily doc update | Scheduled task «Tilawa daily docs update», 22:08 Amman |

Pages inside the Claude app cannot play audio or use the microphone on a phone. Test on the GitHub Pages site.
