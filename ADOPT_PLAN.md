# Plan — what Tilawa adopts from the Zin al-Harf review (5 Dec 2026)

**Read HANDOFF.md first.** This file covers one piece of work: building into Tilawa the features Dr. Ayman chose on 5 Dec 2026. It holds his choices, the groundwork for each package, and the order to build them in. Another session does the building.

His words (5 Dec): «لا أريدك ان تقوم بالتعديلات فقط قم بوضع أساساتها وأوامرها واعطيها لغيرك سيشن ثانية». ("Don't make the changes yourself. Lay their foundations and instructions, and give them to another session.")

## Where the choices are

- **Review page:** https://claude.ai/artifact/Fr5jaaYBRhbKSQCTtY6mYr. It holds 45 items, each with a snapshot of the other site, Claude's opinion and a discussion box.
- **His choices:** database collection `picks`, one doc per item id: `{choice: add|adjust|leave|null, note}`.
- **The discussion:** collection `talk`: `{item, who: user|claude, text, at}`.
- **Reading and replying:** read both with the ArtifactData tool before starting each package. To reply in a discussion, write a `talk` doc with `who: "claude"` and an id of `<item>-<ms>`.
- **If he changes a choice later, the page wins over this file.**

## Rules for this work (on top of HANDOFF.md's rules)

**The «زن الحرف» rule is lifted only for the items marked Add or Adjust below.**
- You may open the other site and its repos to see how a feature works, and to take the resources named here:
  - the site https://maftayyun.github.io/Zin/, repo `maftayyun/Zin`, public;
  - the source repo `maftayyun/zin-al-harf`, private: attach it with add_repo.
- Never put its name on Tilawa's pages.
- Never copy its wording. Tilawa uses the author's terms only and quotes her rules word for word. The checker's own words need checking against this too (see P7).

**Show Dr. Ayman before building anything big.**
- Each package starts with a short proposal: what changes, which files, and a preview page or a screenshot.
- Then wait for his yes.

**Anything that changes what the author reviewed goes to one chapter first, on a preview page.** That means card order, which example plays which role, or how a rule quote is split. Dr. Ayman sees it, then the author.

**Every publish:**
- Walk all nine chapters at 360×640 with `site3/walk_chapters.js`, and check that «التالي» stays on screen.
- The book's text, built pages and audio go on gh-pages only.
- Quranic text comes from its source (book tables, reader list, quran-json, KFGQPC), never typed by hand.
- The focus letter is red, and nothing else is red.
- New images go on a preview page first. Zoom in to check for fake script.
- Record each decision in the Decision log (see the end of this file).

**Quranic marks in new text:** new label, caption, note or tag text with Quranic marks needs `<span class="q">` (`fixes.quran_font_all`).

**Answer Dr. Ayman briefly, in the language he used.** He has been writing Arabic.

## His choices (5 Dec 2026)

| Choice | Items (id — Arabic name on the review page) |
|---|---|
| **Add** | guess «خمّن أولًا», lookhere «انظر هنا», alone «وحدك», terms «درس الكلمات المفتاحية», sessions «جلسات مراجعة متباعدة», qkinds «أنواع الأسئلة», checker «فاحص على الجهاز», model «ملفات نموذج الفاحص», lessonaudio «الصوت داخل الدرس», minshawi «ملفات آيات المنشاوي», ayahctx «الكلمة في آيتها», about «عن الموقع», type «الخطوط», msimg «صور المخطوطات» (blocked, see Q1), reclist, kfgqpc, sameword (already in Tilawa: keep) |
| **Add after changes** | worked «مثال محلول», summary «الخلاصة», short «دروس قصيرة» (his reply «نفذ ٢»: lesson map first), bottombar «شريط الباب», progress «تقدّمي», marks «إشارات المصحف» (note: «مع اقتراحك»), home «الرئيسة» (note: «اقتراحك»), look «الوضع الداكن» |
| **Leave out** | steps (the seven-step lesson shape), necklace, wijhat, fatiha, wholebook, footnotes, tables, chtext, search, logo, talaqqi, soundpic, fromayah, jamia, recorder, reviews, hfchecker, findnotjudge |
| **Undecided** | sada «صدى» (ask him: Q3). lessonmap: no choice, but his «نفذ ٢» on short lessons asks for it. |

Where his note says «اقتراحك» or «مع اقتراحك», build what Claude suggested on the review page for that item (the «اقتراحي» line). It is quoted in the package below.

**Al-Minshawi's rights:** his note on the minshawi item reads «لا حقوق لها أنسى هذا الامو». Treat the recordings as free to use. HANDOFF.md is updated to match.

## Batches (Dr. Ayman, 5 Dec: «قم بإضافة اول ١٠ إضافات ثم قم بتغير الأجينت ودع الجديد يعمل ال١٠ الثانية»; «موافق قم بالنشر بعد الاحتفاظ ب backup site للحالي»)

One agent per batch. Each batch is split by package, not by count, because some items belong together. Each agent publishes its batch when it is done and checked, then hands over: HANDOFF.md and this file updated, the Decision log row written, the walk passing.

| Batch | Items | Status |
|---|---|---|
| **1** | home, about, marks, sameword (P1); lessonaudio, minshawi, ayahctx, kfgqpc, reclist (P2); look (dark mode, from P8) | **Live 5 Dec.** Backup first: branch `gh-pages-backup-2026-12-05` and /backup-2026-12-05/. Details in HANDOFF.md, «Batch 1». |
| **2** | guess, worked, lookhere, alone, summary, bottombar (P3, on التفخيم first, preview page); short (P4, the lesson map); terms (P5) | **Done 5 Dec.** P5 is live (`terms.html`, linked on the index). P3 stops at the unlinked preview `lesson-p3.html#tafkhim`. P4 stops at the lesson-map PDF on Drive: one file for the whole book, since 6 Dec ten PDFs, key terms and the nine chapters (51 lessons, every point with our view and a field; Drive «Tilawa/خريطة الدروس — للمراجعة (كل الأبواب)»), not sent yet. Both wait for the author. Backups: `gh-pages-backup-2026-12-05-b2`, `gh-pages-backup-2026-12-05-b2-terms`. Details in HANDOFF.md, «Batch 2». |
| **3** | sessions, qkinds, progress (P6); checker, model (P7, Q2 and Q3 first); type (P8, Q4 first); msimg (blocked by Q1) | **Done and live, 5–6 Dec.** Live (gh-pages `6bcca8d`, backup `gh-pages-backup-2026-12-05-b3-live`): review and progress, linked on the index (kinds 1 and 3; kind 2 «تُفخّم أم تُرقّق؟» after the author approves the lesson map; 10 cards a day, at most 5 new); the checker after «دورك» in all nine chapters (NPL-1.3 accepted); the manuscript band at each chapter's opening. Fonts live 6 Dec («الخطوط تمام»; gh-pages `9b1ba63`, backup `gh-pages-backup-2026-12-06-b3-fonts`): IBM Plex Sans Arabic, Noto Kufi Arabic, KFGQPC Hafs at size-adjust 115%. Details in HANDOFF.md, «Batch 3». |

Notes from batch 1 for the next agents:
- kfgqpc and reclist needed no new build: the Quranic text already comes only from its sources (the book's tables, the reader list, and now quran-json for whole ayat), and the site uses the reader list's codes and clips. The about page names both sources.
- lessonaudio was built inside the card's «في آيتها» panel (closed by default, so the walk and the card's height are unchanged): al-Minshawi's whole ayah, then «دورك: اقرأ الآية», then the same rule in another ayah.
- P5's key terms are in course.json `intro` (her «كلمات مفتاحيّة»: الحرف، الصوت المدّي، همزة الوصل، زمن اللفظ، الحركة …).
- The index medals' numbers, the chapter sheet's tags and the end summary's labels are gold since 5 Dec (his yes). «يهتزّ/يثبت» is still red and still his to decide.

Notes from batch 2 for the next agents:
- **Q5 is answered:** the lesson map goes to the author as a PDF with fields for her edits, our opinion and suggestion, and options to tick.
  - It is **one PDF for the whole book**, so she reviews it once.
  - Dr. Ayman sends it after the last agent's round of edits.
  - An agent may change it only after asking him. To add a chapter, extend `site3/lesson_map.py`: today it takes one chapter, plus the key-terms page.
- **P6 «تُفخّم أم تُرقّق»:** the P3 judge step (`p3.py`, the `judge` render in lesson.js) already asks it from the built cards, with her verdict from the card's caption. Reuse it rather than writing a second one.
- **The preview's progress bar for long chapters** (`.thread.bar`) is on the preview only. Ask before using it on the live chapters.
- **Local server:** starting one in the background was refused by the session's permission check. Walk with `DIR=` instead (HANDOFF, «How to rebuild», step 4).

Notes from batch 3 for the next agents:
- **His answers (5 Dec):** Q1 «هذه استثناء» (the manuscript images are an exception to «no text in images» and «red only on the focus letter»); Q2 Tilawa stays free; Q3 no «صدى», the checker after «دورك» only; Q4 «ابحث في Quran.com او منصة فنار او غيرها إذا لم تجد استعمل خط مجمع الملك فهد على مسؤوليتي» (no open Hafs font was found: KFGQPC Hafs 0.18, unchanged); P7 «موافق على الفاحص»; then «موافق فقط لا داعي للمعاينة قم بنقل الفاحص وصور المخطوطات للتسع أبواب».
- **The checker's licence is NPL-1.3 now**, not 1.2: revocable. HANDOFF «Batch 3» says how to remove the model if Quran Lab revokes it. The model is also in gh-pages' git history: removing it there means rewriting that branch's history, with his yes.
- **Her clips hold the words around the card's word.** Anything that compares a reading with her clip must first find the reading inside the clip (`within` in checker.js).
- **Review kind 2** «تُفخّم أم تُرقّق؟» waits for the author's approval of the lesson map: then add `p3.card` items to `review.build`.
- **«دورك: اقرأ الآية»** (the ayah view) has no checker yet; only the chapters' «دورك» steps do.

## Questions to ask Dr. Ayman before the package that needs them

- **Q1 (P8, manuscript images).** Early Kufic manuscript pages carry Quranic script and red dots. Two rules say images carry no text, and nothing but the focus letter is red. He chose Add. Ask whether these images are an exception to both rules, and where they go. Build nothing until he answers.
- **Q2 (P7, checker licence).** The licence is Quran-Lab NPL-1.2: "no charge for it or for anything it powers; what it writes is not a ruling". Confirm that Tilawa stays free with no paid parts. The model is a 70 MB download.
- **Q3 (P7).** «صدى» is undecided. Ask whether to build the echo page (hear the reader, read, hear yourself right after her), or only put the checker after «دورك».
- **Q4 (P8, fonts).** Ask whether Zin's set replaces Readex Pro: IBM Plex Sans Arabic for text, Noto Kufi Arabic for headings, KFGQPC Hafs embedded for Quranic words. Check the KFGQPC font licence first.
- **Q5 (P4). Answered 5 Dec:** a PDF with room for her edits, our opinion and suggestion, and options. One file for the whole book. He sends it after the last round of edits.

## Work packages, in this order

Each package lists the decision, what to build, where, what to watch, and when it is done.

### P0 — Set up
- Rebuild the live site from HANDOFF.md, "How to rebuild" (Drive inputs, clips, the build command), and check that it matches gh-pages.
- Read the review page's `picks` and `talk` in case anything changed.

### P1 — Small, independent pages
**about (Add).**
- A short page: the book and its author, the reader, the KFGQPC text, al-Minshawi, the checker's licence credit (once P7 is in), and what stays on the device.
- Leave out the other site's story of its name.

**home (Adjust).** Claude's suggestion: «سطر واحد وزر «ابدأ» أو «تابع من حيث وقفت»، واقتباس المؤلفة بإذنها فقط.»
- Where: `index_tpl.html`. «تابع» needs the last chapter and step stored in localStorage.

**marks (Adjust).** Claude's suggestion: «الإشارات التي يشرحها الكتاب فقط، بمعناها من نص المؤلفة، وما لا تشرحه لا نضيفه.»
- Each mark's sign comes from KFGQPC text, never typed.

**sameword (keep).**
- Add a build check: every answer choice is a form of the card's own word. Fail the build otherwise.

### P2 — Audio and the ayah
**lessonaudio and minshawi (Add).**
- Under a card's example: al-Minshawi reads the whole ayah, then «دورك», then the reader's clip on the same rule in another ayah.
- Whole-ayah files:
  - Drive «Tilawa/menshawi-cuts (approved codes)» (152 whole ayat, in a subfolder of zips), or the other site's `t/h/mn-S-A.mp3` (198 files; its map is in `v5/reciter.js`, built by `ayat.py` in the source repo).
  - **Never download from EveryAyah again.**
- Only today's Aal Imran 101 file is local now (`audio/minshawi-ayah-003101.mp3`).

**ayahctx (Add).**
- Show the surrounding ayat under the card, with the lesson word underlined (not red).
- The text comes from quran-json/KFGQPC by sura:ayah, never typed.
- Watch: the cards already know their ayah from the approved list (HANDOFF, "Now: every card starts from its code").

### P3 — Lesson steps inside today's chapters (no seven-step reshape: steps = Leave)
This changes what the author reviewed, so build one chapter first (التفخيم) on a preview page.

**guess (Add).**
- One guess step at the start of each section, from her examples.
- The answer shows after her rule. No score.

**worked (Adjust).**
- First press: the focus letter lights red.
- Second press: the ruling in her words, word for word from the section's `RULES` quote. Never use the other site's paraphrase.

**lookhere (Add).**
- Two questions per section, on two new words from her table rows, with the focus letter red.
- Build them from the yes/no tiles (`pick`/`mq` steps).

**alone (Add).** The same question with no red («كما في المصحف»), plus «مثال آخر» from her examples.

**summary (Adjust).**
- The end screen shows her table and the number of right answers.
- No bead: in Tilawa, beads mean time.

**bottombar (Adjust).**
- Previous chapter, next chapter and «تمرّن» go on the chapter's end screen only.
- No fixed bar: it would crowd «التالي».

**Where:**
- `book_chapters.py` (six chapters) and `build.py` (hand-built haraka, sakin, waqf).
- `lesson.js` for any new step type, and `lesson_tpl.html`.
- Every `fixes.py` fix must still assert it found its target.

**Done when:**
- Dr. Ayman approves the one-chapter preview, and the author approves it.
- Then the other chapters are built, and the walk passes.

### P4 — Short lessons, lesson map first (short = Adjust, his «نفذ ٢»)
**The lesson map.** Write it by hand for one chapter first, as a file in `site3/`, e.g. `lesson_map.json`. For each lesson:
- its title in her terms;
- her rule quote, chosen by hand and word for word;
- the table rows it uses, by code.

**Approval.** Send the map to the author (Q5). Split nothing until she approves it.

**Then:**
- Build short lessons from the map. Each lesson is one of her rules, so the learner can stop and resume.
- Progress is stored per lesson.

**Why not split automatically:** the other site's automatic split gave wrong titles (its v14 evaluation).

### P5 — Key terms lesson (terms = Add)
- An opening lesson: her definitions of her key terms, word for word from the book. Examples: الحرف، الصوت المدّي، همزة الوصل، زمن اللفظ، الحركة. Take the list from the book, not from the other site.
- Add a «ما المصطلح؟» matching question built from her examples.

### P6 — Spaced review (sessions, qkinds = Add; progress = Adjust)
This is big: propose it before building.

**Cards.**
- Cards come from her table rows and the reader's clips already on the site.
- They come back after 1, 3, 7, 14 and 30 days. Mistakes come back first.
- A card is mastered when answered right on two different days.
- Everything is stored in localStorage. No account.

**Question kinds:**
- «كم زمنه؟», answered in beads. Use `TIMES` and `cardBeads` in lesson.js: beads already mean time.
- تُفخّم أم تُرقّق.
- How a word is read joined or at a stop.
- All in her terms.

**progress (Adjust).**
- One simple page: chapters finished and cards due today.
- No exported copy.

**Offline:** add the new files to `sw.js` and `offline.js`.

### P7 — The checker (checker, model = Add; findnotjudge = Leave; sada = ask, Q3)
- **The model:** `zipformer_p_arabic_v3.1` (int8 ONNX, 70 MB) on onnxruntime-web 1.31.1, in the browser. The recording is never sent.
- **How the other site does it:** see `v5/zf.js` (and `zf-forms.js`) on the other site:
  - a consent screen, and the download happens once;
  - «بأذني فقط» skips the checker;
  - the screen says it is AI, can be wrong, and is no substitute for a teacher.
- **Licence:** Quran-Lab NPL-1.2 (Q2). Show the licence and its credit on the about page.
- **Wording:** check every word the checker shows against her terms (no classical tajweed names in our own words). The other site's checker names القلقلة; use it only if her book does.
- **Offline:** do not precache the model in `sw.js`. Cache it only after consent.
- **Pages in the Claude app cannot use the microphone on a phone.** Test on GitHub Pages.

### P8 — Look and type
**type (Add, Q4).**
- Show a preview page first: today's look against the new fonts, with Quranic words in KFGQPC Hafs.
- `fixes.quran_font_all`'s `.q` font changes with it.

**look (Adjust).**
- A dark mode that follows the phone. Keep the warm look as it is.
- Check the red focus letter's contrast in the dark mode.

**msimg (Add).** Blocked until Q1 is answered.

## Decision log

Project doc: https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr

**Where the log is:** Decision log node `badebf92-74e9`, table `mzdheghsx79.218`, engine `prose`, container `{kind: "project", id: "STyEPaJAhWHr2oojkj78tr"}`.

**Adding a row:**
- Read the doc to find the table's last row id, then insert a row after it with four cells:
  1. date;
  2. the decision;
  3. Dr. Ayman's words, quoted;
  4. the dropdown `{"type":"dropdown","attrs":{"enum":"ccb86f10-03fc","index":0}}`.
- Each cell is a paragraph, except the last, which holds the dropdown.

**The count:** also replace the text «N decisions» with N+1.
