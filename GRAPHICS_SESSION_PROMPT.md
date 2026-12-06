Tilawa: graphics session.

Tilawa is Dr. Ayman's site that teaches Quran recitation from the author's book «السنية في التلاوة العملية». This session works on its graphics.

Read these first, in this order (repo maftayyun/Tilawa, branch claude/brave-hamilton-yp6q1h, or the branch HANDOFF.md names as current):
1. HANDOFF.md: the whole project, how to rebuild and publish, and the rules that never change without Dr. Ayman's yes.
2. GRAPHICS_HANDOFF.md: the look today (scenes, colours, red and gold, dark mode, beads, manuscript bands, fonts), where each part lives, and the rules for images.
3. The project doc's Decision log: https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr

How to work:
- First, ask Dr. Ayman what he wants from the graphics, and agree on the target before building anything:
  - which parts (scenes, icons, the index, the cards, the end screens, something new);
  - a reference he likes;
  - what "done" means.
- Rebuild the live site from the Drive inputs (HANDOFF.md, «How to rebuild») and confirm it matches gh-pages before changing anything.
- New images go on a preview page first. Zoom into each one and reject any with fake script or people. Use Higgsfield `nano_banana_2_1`, and record each job id in site3/make_images.py.
- Keep every rule in HANDOFF.md and GRAPHICS_HANDOFF.md:
  - the focus letter is red, and nothing else is red;
  - images carry no text and no people (the manuscript bands are the only exception);
  - Quranic text is never typed by hand;
  - book text, built pages and audio go on gh-pages only;
  - before publishing, a new backup branch with a new name, and the walk of all nine chapters at 360×640 with «التالي» on screen;
  - record every decision in the Decision log.
- Never put the name «زن الحرف» on Tilawa's pages.
- Dr. Ayman writes Arabic. Answer him briefly in Arabic.
- Do not create a pull request unless he asks.
- When you finish: update HANDOFF.md and GRAPHICS_HANDOFF.md, and push them last.
