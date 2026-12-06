# Graphics handoff: Tilawa's look (6 Dec 2026)

**Read HANDOFF.md first.** It is the whole project: how to rebuild, how to publish, and the rules that never change without Dr. Ayman's yes. This file covers one piece of work: the site's graphics. It sums up what the look is today, where each part lives, and the rules that apply to images.

- **Code branch:** `claude/brave-hamilton-yp6q1h`, or the branch HANDOFF.md names as current.
- **Site:** https://maftayyun.github.io/Tilawa/ (branch `gh-pages`).
- **Project doc** (Documentation and Decision log): https://claude.ai/artifact/STyEPaJAhWHr2oojkj78tr

## Where things stand

The three batches of features chosen from the Zin al-Harf review are live:
- **Batch 1:** home, marks page, about page, «في آيتها», dark mode.
- **Batch 2:** the key-terms page.
- **Batch 3:**
  - review and progress;
  - the manuscript band at each chapter's opening;
  - the checker after «دورك».

The new fonts went live on 6 Dec (Dr. Ayman: «الخطوط تمام»; gh-pages `9b1ba63`). Three fixes from the independent review of 6 Dec went live the same day (gh-pages `2561d56`, Dr. Ayman: «موافق على هذا»): the last reds outside the focus letter became gold, MD-C-02 lost an ayah number, and the browser titles name the page.

Waiting on the author: the lesson-map PDF on Drive, and the P3 preview of التفخيم (`lesson-p3.html`).

## The look today

**Scenes (2 Dec, Dr. Ayman's choice).**
- Realistic, warm images of an old mosque by lamplight.
- Made with Higgsfield Nano Banana 2.1, in Dr. Ayman's Higgsfield workspace.
- Nine files in `assets/`:

| File | Where it is used |
|---|---|
| `bg.webp` | lesson background |
| `bgplain.webp` | the index and the small pages (marks, about, terms) |
| `arch.webp` | lesson steps |
| `cover.webp` | chapter sheet on the index; chapter cover |
| `end.webp`, `end2.webp` | end screens (`end2` for الحروف السّاكنة) |
| `lens.webp` | the brass magnifier (also the app icons, made by build.py) |
| `page.webp` | the index's chapter sheet |
| `paper.webp` | handmade paper with deckled edges under all writing (CSS `border-image`, so the edges keep their size) |

- **Remaking them:**
  - `site3/make_images.py` remakes all nine from the Higgsfield originals (their CDN names and job ids are in it), byte-exact.
  - Copies are on Drive, in «Tilawa/site-v4 (2 Dec 2026)/images».

**Colours.**
- Warm dark olive and brown with gold, taken from the images.
- Tokens are at the top of `site3/lesson_tpl.html`, `index_tpl.html` and `page_tpl.html`:
  - `--teal` #2E2A1A, `--cream` #F6EAD0, `--paper` #FBF3E2, `--ink` #2B2118;
  - `--red` #A8231D (the focus letter only);
  - `--saffron` #C9A24A, `--gold` #D9A441.

**Red and gold.**
- Nothing is red but the focus letter: `.r`, the magnifier's glass and `.glyphs` (with #EE6A5C on dark paper).
- Gold on light paper: #7A5512 for small text (5.4:1 on the paper texture), #8A6416 for large text (4:1 or more); #D9A441 on dark (6.9:1).
- 5 Dec: the index medals' numbers, the chapter sheet's tags and the end summary's labels became gold.
- 6 Dec (Dr. Ayman: «موافق على هذا»): the answer labels «يهتزّ/يثبت», «وصلت/وقفت», «تُفخّم/تُرقّق» (`.tile .lab`, #7A5512; the tiles stay light in dark mode), the «ق/ع» circle (`.mini`, #8A6416), the stop-mark boxes `.mk`/`.mkbig` (#8A6416, #D9A441 dark), the marked word's tint in its ayah (`.ayah .mkw`), and a right answer's sparks (`COLORS` in lesson.js: #F0B12E, #D9A441, #C9A24A, #E8CF8E).

**Dark mode** follows the phone:
- the paper turns dark brown (#2A2418);
- the focus letter turns #EE6A5C, which is 5:1 on that paper;
- the magnifier's glass stays light, with the usual red.

**Time beads.**
- One gold bead per haraka, half a bead for «بعض حركة», a crossed bead for «لا تلفظ».
- They mean time only: never use beads for anything else (score, progress).
- Code: `TIMES`, `cardBeads` and `beads` in `site3/lesson.js`, with CSS `.bead` in lesson_tpl.html.

**Manuscript bands (live 5 Dec).**
- A band from an old Kufic leaf at the top of each chapter's opening screen.
- Ten leaves from the Cleveland Museum of Art, public domain (CC0), in `assets/ms-*.jpg`.
- Code: `MS` and `LIVE_MS` in build.py, `.msband` in lesson_tpl.html; the book dir holds `ms/`.
- They are Dr. Ayman's one exception to two image rules: they show Quranic script and red dots («هذه استثناء», 5 Dec).

**Fonts.**
- Live since 6 Dec (before: Readex Pro for text, Amiri Quran for Quranic words):
  - IBM Plex Sans Arabic for text;
  - Noto Kufi Arabic for headings;
  - KFGQPC Hafs (UthmanicHafs1Ver18.ttf, in `assets/` and the offline download) for Quranic words (`.q`), at `size-adjust: 115%`.
- The KFGQPC file is used on Dr. Ayman's responsibility. Its terms allow use and copying but forbid modification, so ship it unchanged: no subsetting, no renaming.
- Code: `site3/type_preview.py` (`retype`).
- The open double damma U+065E breaks the Quranic font, so it is drawn as U+08F1.

**Pages and their templates.**

| Page | Built from |
|---|---|
| index | `index_tpl.html` |
| lessons | `lesson_tpl.html` + `lesson.js` |
| marks, about | `page_tpl.html` + `pages.py` |
| terms | `pages.py` and batch 2's code |
| review, progress | `review.py` |

All are built by `site3/build.py`. Phone width 360–460 px; the button bar is sticky at the bottom.

## Rules for graphics work (from HANDOFF.md, and Dr. Ayman's own)

- **Agree on the target first:**
  - a reference he likes;
  - what "done" means.

  Ten earlier attempts missed by building first.
- **New images go on a preview page first** (an unlinked page on gh-pages). Show samples before replacing anything on the site.
- **Zoom into every new image.** AI carving, bindings and book covers often grow fake script; reject those.
- **Images carry no text and no people.** The manuscript bands are the only exception.
- **The focus letter is red, and nothing else is red.** A new red in an image or the UI needs his yes.
- **Higgsfield:**
  - ask for model `nano_banana_2_1`; the id `nano_banana_2` ran as Nano Banana Flash;
  - record each image's job id and CDN name in `site3/make_images.py`, so the site's images can be remade exactly;
  - save the final files on Drive with the build.
- **Quranic text is never typed by hand,** and never drawn into an image as text.
- **Before publishing:**
  - a new backup branch of gh-pages, with a new name (eleven exist: `gh-pages-backup-2026-12-05`, `-b2`, `-b2-terms`, `-b3`, `-b3-type`, `-b3-ms`, `-b3-checker`, `-b3-live`, `gh-pages-backup-2026-12-06-b3-fonts` and `gh-pages-backup-2026-12-06-fixes`, plus any made since);
  - the walk of all nine chapters at 360×640 with «التالي» on screen (HANDOFF.md, «How to rebuild», step 4).
- **Book text, built pages and audio go on gh-pages only,** never on the code branch.
- **Never put the name «زن الحرف» on Tilawa's pages.**
- **Record every decision in the Decision log,** with his words.
- **Backups of the whole site** are also on Drive, «Tilawa/site-backups (5 Dec 2026, read-only copies)». They are split zips of the site before batch 1 and after it.
