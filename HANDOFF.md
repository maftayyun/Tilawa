# Handoff — start here in a new session

Read this file, then the project doc (Documentation and Decision log tabs):
https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr

## Rules that do not change without Dr. Ayman's yes

- Do not open, use or mention anything built for «زن الحرف». In the Drive file `readme.xlsx`, read only the book tables, the reviewed recordings and the al-Minshawi cuts.
- Use the author's terms only, and quote her rules word for word from the book.
- Lessons follow the learner flow: تعلّم ← أمثلة ← جرّب ← في الآية, then the chapter review and the checkpoint.
- The focus letter is red, as the book prints it. No clicks or vibration until the author answers.
- New work goes to staging. The stable link changes only after Dr. Ayman approves. Record every decision in the Decision log.
- Keep the book text and audio out of the code branch. Only `gh-pages` holds them.
- Reply to Dr. Ayman in Arabic, briefly.

## Where things are

| What | Where |
|---|---|
| Staging site (all 9 chapters, 51 parts) | https://maftayyun.github.io/Tilawa/ — branch `gh-pages` (`index.html` with the data inside, `audio/` with 307 MP3s of her voice) |
| Build code | branch `claude/prototype-and-timing-study`: `site/` (full course), `pilot/` (template and the first two chapters), `prototype/course_map.py` |
| Stable prototype (old, unchanged) | https://claude.ai/artifact/6qcmqQYddTF9ckiTmszKcM |
| Old pilot inside the Claude app (no longer updated) | https://claude.ai/artifact/4yrz5V51ghP2qwsV6sXHdi |
| Sources | Drive folder «Tilawa»: the book (docx), the approved zip `approved-2026-11-20` (reader list, al-Minshawi cuts, list v3), the folder of 307 WAVs named by code |
| Daily doc update | Scheduled task «Tilawa daily docs update», 22:08 Amman |

## Rebuilding the workspace (a new session starts empty)

1. Clone the repo (both branches). `npm pack quran-json@3.1.2` and unpack it to `qsrc/pkg/package`. `pip install python-docx`.
2. From Drive, get the book docx and the approved zip.
3. Run `prototype/course_map.py` to build `course.json`, then `site/red_tables.py` to read the book's tables with her red letters.
4. Audio:
   - The cut MP3s are already on `gh-pages/audio`, so you only need the WAVs to change a cut.
   - Drive downloads save as unnamed blobs. Match each blob to its code by exact byte size.
   - Five pairs share a size: L4-D-01-Q/L5-C-01-Q, L5-A-07-Q/L5-C-03-Q, MD-B-01-Q/MD-I-06-Q, TR-B-07-Q/TR-H-01-Q, L6-E-23-B/WS-B-05-Q. Match these by the file name shown in the tool result.
   - Then run `chunks_all.py`, `plan_all.py` and `pilot/cut.sh`.
5. Al-Minshawi:
   - Get the GitHub release asset `quran-align-data-2016-11-24.zip` (cpfair/quran-align) and turn `Minshawy_Murattal_128kbps.json` into the per-ayah segments file.
   - Run `site/minsh_plan.py`. The page plays his clips from EveryAyah in the learner's browser; this workspace cannot download them.
6. Run `pilot/pilot_build.py`, then `site/chapters_build.py`, then `site/site_page.py`.
7. Before publishing, run `site/walk.py` (the flow at phone width) and `site/audit.py` (each recording against its row and ayah). Look at screenshots.

The scripts use absolute paths under `/home/claude/`.

## Open issues

- Audio cuts are automatic (pauses in her takes) and were not checked by ear.
- Al-Minshawi's 157 clips come from automatic word timings and were not heard. L5-E-03-W has no timings. EveryAyah's terms of use are not checked.
- For the author to review:
  - The «في الآية» answers are her column headings and notes, but the wording of the ابتداء options is a paraphrase.
  - L6-H-02: the approved list reads «قُلِ ٱدۡعُواْ», while the book row has «قُلِ ٱدۡعُ».
  - Eight recordings replace book examples (author review). They show as «مثال أضافته المؤلّفة».
- Rule quotes per section are chosen by hand in `QUOTE` (in `chapters_build.py`), because `course.json` misplaces some prose between sections.
- MD-H and MD-L have no questions; they show «استمع ثم اقرأ».
- Still open: how the 9 chapters fit 6 sessions, the app stack (Proposed), and the VM tasks (never confirmed started).
- Dr. Ayman has visual notes he hasn't sent yet.

## Lesson from this session

Walking the pages proved the flow, not the content. A recording was put on the wrong row because short words matched inside longer ones, and it went out unchecked. Always run `audit.py` and look at examples before publishing.
