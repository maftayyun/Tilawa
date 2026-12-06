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

The new fonts went live on 6 Dec (Dr. Ayman: «الخطوط تمام»; gh-pages `9b1ba63`).

Waiting on the author: the lesson-map PDF on Drive, and the P3 preview of التفخيم (`lesson-p3.html`).

## Icons session (6 Dec 2026): style C chosen, built, walked; waiting for his yes to publish

- **Target agreed:** all the icons (app icon; play, stop, microphone; the index medals' ✓, lock and numbers; the chapter-end arrows) in one new style. He asked to see three styles with screenshots of the site before any change; done = a preview, then his approval.
- **His rule for this session:** «لا تغير على الموقع وقم بعمل backup في الدرايف قبل اي شيء». The live site is unchanged. The whole site (gh-pages `9b1ba63`, 1288 files in 17 zips, sha256 manifest, README; without the checker model and its wasm, which are too large and are remade from their sources) is on Drive in «Tilawa/site-backups (5 Dec 2026, read-only copies)/tilawa-site-2026-12-06-9b1ba63 (before graphics session)».
- **Rebuild check:** the rebuild from the Drive inputs (review-3 inputs zip over the 2 Dec zip, clips from `4ce27d2`, al-Minshawi zips, MN cuts, quran.json, ayah48, the font, the ms bands and checker/ from gh-pages, images from `make_images.py` byte-exact) matched gh-pages `9b1ba63` file for file, offline version 33e1ca374853. `make_images.py` needs `pip install scipy`.
- **Preview (private Claude page, not on gh-pages):** https://claude.ai/artifact/BxBwF7CGHz4ZEv9nQ2GVWP. App icon, icon sheet on light and dark, and four screens (index, «دورك», playing, chapter end) today and in each style, light and dark:
  - A **brass** (نحاس منقوش): dark rim, brass body, light edge, engraved inner line; app icon = the lens inside an engraved brass ring.
  - B **geo** (هندسي إسلامي): each glyph inside an eight-pointed star of two squares; app icon = the lens inside a double star.
  - C **line** (بسيط حديث): thin rounded lines in the text colour; app icon = a magnifier drawn in one gold line.
- **Code:** `site3/icons.py` (the three sets as SVG, no gradients or ids; `SIZE` per style; `app_svg`). Not yet used by build.py. `site3/tools_icons/`: `variant.py` (a local copy of the built site with one style, for screenshots only), `shot.js` (the four screens, light and dark), `app.js` (renders the app icons), `find.js` (finds steps with a play button or a mic).
- No new images were generated (all icons are drawn in code), so no Higgsfield job ids.
- **Live today:** the lock never shows (all nine chapters are open), and the arrows show only on the P3 preview end screen. The progress page's «✓ أتممته» (review.py) is a text ✓ too.
- **His choice (6 Dec): «ج», style C (line).** Wired into the code (commit `b675f56`): lesson.js `PLAY`/`STOP`/`MIC` and new `PREV`/`NEXT` for the chapter bar; index_tpl.html ✓ and lock as SVG, `.path>svg` so they are not stretched, `.node b` a grid; review.py's «أتممته» ✓; build.py draws the app icons with `icons.app_png` (PIL, 4x then scaled down). Built and laid over a copy of gh-pages: only index, lesson, lesson-p3, review, progress, sw.js and the two icons change; all nine chapters walked at 360×640, all OK (offline version 25407a017673). **Not published.** To publish after his yes: a new backup branch (e.g. `gh-pages-backup-2026-12-06-icons`), copy those files to gh-pages, then check the live site.
- **Fix (6 Dec, after «عندك مشكلة في المعاينة»):** on the P3 end screen the chapter bar sat behind the sticky bottom bar at 360×640; it now lives inside the bottom bar (`.foot`), above «إلى الفهرس», with 38 px buttons (commit `9c71583`). Nine chapters and `PAGE=lesson-p3.html` walked: all OK; offline version 979eab8e696b. The preview page's style C end screens were replaced with the fixed ones. If he meant a different problem, it is still open.
- **(Before his choice) When he chooses:** wire the chosen set into lesson.js (`PLAY`, `STOP`, `MIC`), index_tpl.html (✓ and lock; change `.path svg` to `.path>svg` so the icons are not stretched), review.py, the chapter bar arrows, and build.py's app icons (`icon-192/512`, rendered from `app_svg` in Chromium or kept as today). Then a new backup branch, the nine-chapter walk at 360×640, and publish only with his yes.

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
- Red is only the focus letter.
- On 5 Dec the index medals' numbers, the chapter sheet's tags and the end summary's labels became gold (#7A5512 / #8A6416 on light paper, #D9A441 on dark).
- Still red and still undecided: the labels «يهتزّ/يثبت» (`.tile .lab`) and the circle behind the letters in the answer choices.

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
  - a new backup branch of gh-pages, with a new name (ten exist: `gh-pages-backup-2026-12-05`, `-b2`, `-b2-terms`, `-b3`, `-b3-type`, `-b3-ms`, `-b3-checker`, `-b3-live`, and `gh-pages-backup-2026-12-06-b3-fonts`, plus any made since);
  - the walk of all nine chapters at 360×640 with «التالي» on screen (HANDOFF.md, «How to rebuild», step 4).
- **Book text, built pages and audio go on gh-pages only,** never on the code branch.
- **Never put the name «زن الحرف» on Tilawa's pages.**
- **Record every decision in the Decision log,** with his words.
- **Backups of the whole site** are also on Drive, «Tilawa/site-backups (5 Dec 2026, read-only copies)». They are split zips of the site before batch 1 and after it.
