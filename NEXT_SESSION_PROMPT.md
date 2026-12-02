Tilawa: continue from where the last session stopped.

Start by reading HANDOFF.md on branch claude/exciting-carson-legjvu (repo maftayyun/Tilawa).
Then read the project doc (Documentation and Decision log tabs): https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr
Do not start from any older branch or older handoff file.

Where things stand:
- Live site: https://maftayyun.github.io/Tilawa/ (gh-pages). All nine chapters of «السنية في التلاوة العملية» are live, in the book's order, for the author's review.
- Since 2 Dec the site has a new look: realistic, warm images of an old mosque by lamplight (Higgsfield Nano Banana 2.1), warm olive and gold colours, a brass magnifier, and all writing on handmade paper with deckled edges. The chapter content did not change: the rebuild matches the 30 Nov content exactly.
- It works offline: the course downloads once (about 31 MB, 403 files) on first opening the index.
- The code is in site3/: build.py, book_chapters.py, make_images.py, minshawi_cuts.py, lesson.js, lesson_tpl.html, index_tpl.html, sw.js, offline.js.
- Every card starts from its code in the approved list. The build stops if a card's words differ from its clip's words.
- 132 of al-Minshawi's 158 clips are on the site. Their verdicts are fixed in minsh_pass.txt, so a rebuild keeps the cards under review.
- Rebuild inputs are on Drive, folder «Tilawa»:
  - site-v4 (2 Dec 2026)/: images/ (the 9 images), site-build-inputs-2026-12-02.zip, HANDOFF.md
  - menshawi-cuts (approved codes)/: his clips by code, the full ayat, word timings, README
  Do not download from EveryAyah again. site3/make_images.py remakes the images from the Higgsfield originals.

Waiting on:
- The author's review of all nine chapters, including our own wording.
- Her open questions (listed in HANDOFF.md).
- My decision: whether the labels «يهتزّ/يثبت» and the circle behind the letters in the answer choices stay red.
- Me: the timing study's location, EveryAyah's terms, and the Ministry of Awqaf.

Rules that don't change without my yes:
- Never open, use or mention anything built for «زن الحرف».
- Her terms only, and her rules quoted word for word.
- The focus letter is red, and nothing else is red.
- Images have no text and no people. Zoom into every new image: AI carving and bindings often grow fake script.
- Never type Quranic text by hand.
- The book text, built pages and audio go only on gh-pages, never on the code branch.
- Before publishing, walk every chapter at 360×640 and check that «التالي» stays on screen.
- Show new images on a preview page before they replace the site's look.
- Record every decision in the Decision log.

How to work with me:
- Answer briefly, in the language I used.
- Show me before you build anything big.
- Don't create a PR unless I ask.

First task: wait for my instruction. If I bring the author's review notes, sort them by chapter and propose the fixes before you change anything.
