Sources of the two unlinked preview pages on gh-pages (16 Dec 2026): sample-haraka-1.html (beads, join vs stop) and
sample-haraka-2.html (steady beat, press and hold). Each page = the <head> and CSS of gh-pages sample-sakin-2.html
(title changed) + extra.css, then pN.js + common.js + "render();" in one <script>. The service worker caches pages by
name, so a change goes out under a new file name (sample-haraka-3.html, ...).
