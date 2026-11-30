// Download the whole course once, so it works without internet. Shown on the index as a small status line.
(function () {
  const FILES = __FILES__, VERSION = '__VERSION__', CACHE = 'tilawa-' + VERSION, KEY = 'tilawa-offline';
  const AR = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
  if (!('serviceWorker' in navigator) || !window.caches) return;
  navigator.serviceWorker.register('sw.js').catch(() => {});
  const box = document.getElementById('offline');
  const say = (t, cls) => { if (box) { box.textContent = t; box.className = 'offline ' + (cls || ''); box.hidden = false; } };
  let done = null; try { done = localStorage.getItem(KEY); } catch (e) {}
  if (done === VERSION) { say('✓ الدورة محفوظة على جهازك، وتعمل دون إنترنت', 'ok'); return; }
  if (!box) return;   // the download runs from the index page
  (async () => {
    const cache = await caches.open(CACHE);
    // the fonts: their stylesheet names the font files this browser needs
    const fontCss = [...document.querySelectorAll('link[href*="fonts.googleapis.com/css"]')].map((l) => l.href);
    const list = FILES.slice();
    for (const u of fontCss) {
      try {
        const r = await fetch(u); const t = await r.clone().text(); await cache.put(u, r);
        (t.match(/url\((https:[^)]+)\)/g) || []).forEach((m) => list.push(m.slice(4, -1)));
      } catch (e) {}
    }
    let n = 0, failed = 0;
    const one = async (u) => {
      try {
        if (!(await cache.match(u))) { const r = await fetch(u, { cache: 'no-cache' }); if (!r.ok) throw 0; await cache.put(u, r); }
      } catch (e) { failed++; }
      n++; say('يُحمّل الدورة لتعمل دون إنترنت… ' + AR(Math.round(n / list.length * 100)) + '٪');
    };
    // four at a time
    let k = 0;
    await Promise.all([0, 1, 2, 3].map(async () => { while (k < list.length) await one(list[k++]); }));
    if (failed) { say('لم يكتمل التحميل (' + AR(failed) + ' ملفًا)، يُكمَل عند فتح الموقع مع اتصال', 'warn'); return; }
    try { localStorage.setItem(KEY, VERSION); } catch (e) {}
    say('✓ الدورة محفوظة على جهازك، وتعمل دون إنترنت', 'ok');
  })();
})();
