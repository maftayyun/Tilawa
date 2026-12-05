Tilawa, batch 3 of the features Dr. Ayman chose from the Zin al-Harf review.

You are the third agent of three. Batch 1 is live, and so is batch 2's key-terms page. Batch 2's P3 preview and P4 lesson map wait for the author. Your batch is the last one in ADOPT_PLAN.md, «Batches».

Read these first, in this order (repo maftayyun/Tilawa, branch claude/brave-hamilton-yp6q1h):
1. HANDOFF.md: the whole project, how to rebuild, and the rules that never change without Dr. Ayman's yes. Under «What exists», read «Batch 1» and «Batch 2»; then read «Waiting», which covers the lesson-map PDF.
2. ADOPT_PLAN.md: his choices, the packages P0 to P8, «Batches» with the notes from batches 1 and 2, and the questions Q1 to Q4.
3. His live choices and discussion on the review page https://claude.ai/artifact/Fr5jaaYBRhbKSQCTtY6mYr: the collections `picks` and `talk`, read with the ArtifactData tool. If they differ from ADOPT_PLAN.md, the page wins.

Your batch:
- P6: sessions, qkinds, progress (spaced review). It is big, so propose it before building. Reuse batch 2's «تُفخّم أم تُرقّق؟» judge step (p3.py and lesson.js).
- P7: checker, model. Ask Q2 and Q3 first.
- P8: type (ask Q4 first); msimg (blocked until Q1 is answered).

How to work:
- Start by rebuilding the live site from the Drive inputs (HANDOFF.md, «How to rebuild») and confirm it matches gh-pages (5371a68 or newer).
- Propose each package to Dr. Ayman before building: what changes, which files, and a preview page or screenshot. Wait for his yes.
- Ask the question a package needs (Q1–Q4) before building it.
- Keep a new backup branch of gh-pages before you publish anything. Never reuse an existing backup branch's name; batches 1 and 2 left four.
- The lesson-map PDF on Drive: change it only after asking Dr. Ayman. It is one file for the whole book. He sends it to the author after your round of edits.
- Do not move P3 into the live lesson.html until the author approves the lesson map.
- Keep every rule in HANDOFF.md and ADOPT_PLAN.md:
  - her terms only, and her rules quoted word for word;
  - Quranic text never typed by hand;
  - the focus letter is red, and nothing else is red;
  - new images go on a preview page first;
  - book text, built pages and audio go on gh-pages only;
  - walk all nine chapters at 360×640 before publishing, with «التالي» on screen (`DIR=` mode, see How to rebuild, step 4);
  - record every decision in the Decision log (78 decisions after batch 2).
- Never put the name «زن الحرف» on Tilawa's pages.
- Dr. Ayman writes Arabic. Answer him briefly in Arabic.
- Do not create a pull request unless he asks.
- When your batch is done: update HANDOFF.md, ADOPT_PLAN.md («Batches») and this file, and hand over. Push these three last.
