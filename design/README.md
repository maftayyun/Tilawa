# Visual design research

- `reference-board.html`: 12 references grouped by screen (course page, session page, verse display, record-and-compare drill, progress), plus what was looked at and rejected. It is self-contained: the screenshots are inlined.
- `visual-directions.html`: three directions (A Waraq, B Layl, C Safaa), each shown as three phone screens (course page, session page, drill), with the recommendation at the top. It is self-contained: the fonts are inlined.
- `refs/`: the screenshot crops used on the board, captured 2026-12-07 at phone width (390 px, Arabic locale) or taken from App Store listings.
- `src/`: the page sources. Rebuild with:

  ```
  npm pack quran-json@3.1.2 && tar -xzf quran-json-3.1.2.tgz
  python3 -I design/build.py package/dist/quran.json <fonts-dir>
  ```

  The Quranic text comes from `quran-json`, like the prototype, so no ayah is typed by hand. `<fonts-dir>` needs these files:
  - `kfgqpc-hafs.woff2`, KFGQPC Uthmanic Script Hafs v18, from `verses.quran.foundation/fonts/quran/hafs/uthmanic_hafs/UthmanicHafs1Ver18.woff2`
  - the Google Fonts woff2 subsets (Arabic and Latin) of Amiri Quran, IBM Plex Sans Arabic (400/500/600), Readex Pro, Noto Kufi Arabic and Noto Sans Arabic, named as in the `{{FONT:…}}` placeholders in `src/visual-directions.src.html`

Session titles in the mockups are placeholders taken from the book’s chapter list. The six-session split still needs the author’s confirmation.
