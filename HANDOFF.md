# Handoff — start here in a new session

This branch (`claude/baseline-pilot`) is the last state Dr. Ayman confirmed works. Start from here.
Read this file, then the project doc (Documentation and Decision log tabs):
https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr

## The working state (the baseline)

- **Pilot:** two chapters in the full learner flow, الحروف السّاكنة and الوقف والسّكت, with 46 of her recordings.
- **What Dr. Ayman confirmed on his phone, on the public site:** her audio plays, the microphone records, and he can listen back.
- **Site:** branch `gh-pages` at `41da666`, whose content is exactly the baseline `51985c8` (put back on 2026-11-29 with Dr. Ayman's yes); also pushed as branch `claude/baseline-pilot-site`.
- **Code:** commit `12fda67`, which is this branch.
- **Agreed next step:** bring the same flow to the seven other chapters, in the book's order: الحروف المتحرّكة، التفخيم أو الترقيق، الحروف المشدّدة، الحروف المعرّاة، الحروف المنوّنة، الأصوات المدّيّة، الابتداء. The course covers every lesson of the book, not only the slides.

## Rules that do not change without Dr. Ayman's yes

- Do not open, use or mention anything built for «زن الحرف». In the Drive file `readme.xlsx`, read only the book tables, the reviewed recordings and the al-Minshawi cuts.
- Use the author's terms only, with no classical tajweed names. Quote her rules word for word from the book.
- **Learner flow:** تعلّم ← أمثلة ← جرّب ← في الآية, then the chapter review and the checkpoint.
  - In the ayah, three layers: know before reciting, listen and compare, the chapter checkpoint.
- The focus letter is red, as the book prints it. No clicks or vibration until the author answers. The audience is adult Arabic speakers.
- New work goes to staging. The stable link changes only after Dr. Ayman approves. Record every decision in the Decision log.
- Keep the book text, the built page and the audio out of the code branch. Only `gh-pages` holds them, published with the author's agreement.
- Reply to Dr. Ayman in Arabic, briefly.

## Where things are

| What | Where |
|---|---|
| Site (staging) | https://maftayyun.github.io/Tilawa/, served from `gh-pages`. Pages is already set up. |
| Stable prototype (old) | https://claude.ai/artifact/6qcmqQYddTF9ckiTmszKcM |
| Sources | Drive folder «Tilawa»: the book (docx), the approved zip `approved-2026-11-20` (reader list, al-Minshawi cuts, list v3), a folder of 307 WAVs of her voice named by code. |
| Pilot build | `pilot/pilot_build.py` (data), `pilot/pilot_page.py` (page), `pilot/template.html`, `pilot/plan_cuts.py`, `pilot/cut.sh` |
| Course map | `prototype/course_map.py`, which builds `course.json` from the book and list v3 |
| Daily doc update | Scheduled task «Tilawa daily docs update», 22:08 Amman |

Pages inside the Claude app cannot play audio or use the microphone on his phone. Test on the GitHub Pages site.

## What we learned, so we do not repeat it

1. **Match each recording to its book row by whole words, then check.**
   - Before publishing, check every example: its recording's words must be in its row and in the ayah shown under it.
   - Comparing letters without marks as substrings fails: «إِذ» matched inside «ٱذۡهَب», and «وَدَّت» inside «رَٰوَدتُّنَّ».
   - Some takes carry a pause mark, or a slightly different spelling, and then find no row at all.
2. **Choose each section's rule quote by hand.** `course.json` puts some prose under the wrong section.
3. **Under each clip, show the text she marked in the reader list** (⟦ ⟧), not the first matching word in the ayah.
4. **Name Drive downloads by size.** Drive saves them as unnamed blobs, so match each one to its code by exact byte size.
   - Five pairs share a size: L4-D-01-Q/L5-C-01-Q, L5-A-07-Q/L5-C-03-Q, MD-B-01-Q/MD-I-06-Q, TR-B-07-Q/TR-H-01-Q, L6-E-23-B/WS-B-05-Q.
   - Match these by the file name shown in the tool result.
5. **Show Dr. Ayman one chapter first,** then roll out. Do not publish many chapters before he has looked at one.

## Since the baseline (2026-11-29, awaiting Dr. Ayman's look)

- **Chapter الحروف المتحرّكة added** to the site, first in the list (book order): `gh-pages` commit `db08e7e`. Built by `pilot/add_haraka.py` on top of the baseline page, so the two confirmed chapters are unchanged.
  - 7 of her recordings: book rows 1 and 2 (وصل and وقف), and the author's November replacements for rows 3 and 4 (al-Baqarah 3). L2-A-07-W is al-Minshawi's and is left out.
  - Rows 5 and 6 have no recordings; they stay in the reference table. Checkpoint: آل عمران ١١٠, the ayah of rows 4–6.
  - **Each clip was checked with speech recognition** (faster-whisper `medium`): the words she says match the words shown. Hugging Face downloads work in this workspace now.
- Do not start the next chapter (التفخيم أو الترقيق) until Dr. Ayman has looked at this one.

## After the baseline (not approved — do not build on it as is)

A first attempt at all nine chapters was made on 2026-11-29: code commits `5a77f8d`, `5b64252` and `69708f8` on `claude/prototype-and-timing-study`, and the `gh-pages` commits after `51985c8`.

**Why it is not approved:** it went out with recordings on the wrong rows (point 1 above). The fix that followed was not reviewed.

These parts may be reused, after checking:
- **`site/red_tables.py`** reads the book's tables with her red letters.
- **307 cut MP3s of her voice** are on `gh-pages/audio`. The cuts were automatic and nobody has listened to them.
- **Word timings for al-Minshawi's murattal:** GitHub release asset `quran-align-data-2016-11-24.zip` from cpfair/quran-align (CC BY 4.0). With them his phrases can play from EveryAyah in the learner's browser; this workspace cannot download audio from audio sites. Not heard, and EveryAyah's terms are not checked.

## Open questions

- **For the author:**
  - Count the haraka aloud?
  - Is «بعض حركة» a fixed amount?
  - Clicks or vibration?
  - Confirm the length rules.
  - Digital rights agreement.
- **Still open:** how the 9 chapters fit 6 sessions, and the app stack (Proposed).
- **VM tasks:** the Minshawi timing study and the audio batch were never confirmed started.
- **Visual notes:** Dr. Ayman has some he hasn't sent yet.
