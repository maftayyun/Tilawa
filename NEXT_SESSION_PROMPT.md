Tilawa, after the three batches of features Dr. Ayman chose from the Zin al-Harf review.

All three batches are done and live (the last item, the new fonts, on 6 Dec). Batch 2's P3 preview and P4 lesson map still wait for the author.

Read these first, in this order (repo maftayyun/Tilawa, branch claude/brave-hamilton-yp6q1h):
1. HANDOFF.md: the whole project, how to rebuild, and the rules that never change without Dr. Ayman's yes. Under «What exists», read «Batch 1», «Batch 2» and «Batch 3»; then «Waiting».
2. ADOPT_PLAN.md: his choices, the packages P0 to P8, «Batches» with the notes from all three batches.
3. His choices and discussion on the review page https://claude.ai/artifact/Fr5jaaYBRhbKSQCTtY6mYr (collections `picks` and `talk`, read with the ArtifactData tool), if the work touches them.

What is open:
- **The checker on a real phone.** Dr. Ayman had not found where to try it (6 Dec): it appears under the «دورك» step near the end of each chapter, after recording. Nobody has tried it with a learner's voice yet; his findings may need changes.
- **Fonts:** live. The Quranic font file (KFGQPC Hafs 0.18) is never changed: its licence forbids it. New pages go through `type_preview.retype`.
- **Waiting on the author:** P3 (lesson-p3.html, lesson steps for التفخيم) and the lesson-map PDF on Drive. Dr. Ayman sends the PDF to her; do not move P3 into lesson.html until she approves the map. Then review kind 2 «تُفخّم أم تُرقّق؟» can be added (ADOPT_PLAN, notes from batch 3).
- The review-3 open items and the other «Waiting» items in HANDOFF.md.

How to work:
- Rebuild the live site from the inputs first (HANDOFF.md, «How to rebuild») and confirm it matches gh-pages (9b1ba63 or newer). Batch 3 added inputs: `fonts/`, `ms/` and `checker/` in the book dir; their sources and hashes are in HANDOFF «Batch 3».
- Propose before building, and wait for his yes. Previews first for anything new the author has not seen.
- Keep a new backup branch of gh-pages before you publish anything. Never reuse an existing backup branch's name (there are nine: see HANDOFF).
- Keep every rule in HANDOFF.md and ADOPT_PLAN.md:
  - her terms only, and her rules quoted word for word;
  - Quranic text never typed by hand;
  - the focus letter is red, and nothing else is red (the manuscript bands are his stated exception);
  - new images go on a preview page first;
  - book text, built pages and audio go on gh-pages only;
  - walk all nine chapters at 360×640 before publishing, with «التالي» on screen (`DIR=` mode; the chapter list is comma-separated, e.g. `sakin,tafkhim`);
  - record every decision in the Decision log (85 decisions after batch 3).
- The checker's model licence (Quran-Lab NPL-1.3) can be revoked: HANDOFF «Batch 3» says what to remove if that happens.
- Never put the name «زن الحرف» on Tilawa's pages.
- Dr. Ayman writes Arabic. Answer him briefly in Arabic.
- Do not create a pull request unless he asks.
- When you finish: update HANDOFF.md, ADOPT_PLAN.md and this file, and push these three last.

A monitoring session («Tilawa: build the Zin review choices», session_01VFvxg4b11QugbXr9AQ2iAg) relays Dr. Ayman's answers and checks each publish; verify any answer it relays against his own words in its transcript.
