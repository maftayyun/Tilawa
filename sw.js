// Tilawa offline: every page, image, font and clip the course needs is kept on the phone once downloaded.
// The page (index.html) fills the cache with progress shown; this worker answers from the cache first.
const VERSION = '52d59a4251d5';
const CACHE = 'tilawa-' + VERSION;

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('tilawa-') && k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const font = url.host === 'fonts.googleapis.com' || url.host === 'fonts.gstatic.com';
  if (url.origin !== location.origin && !font) return;
  // the checker (batch 3, P7) keeps its own files in its own cache, after consent; they are never part of the course download
  if (url.origin === location.origin && url.pathname.includes('/checker/')) {
    e.respondWith((async () => {
      try { const c = await caches.open('checker-model-v1'); const hit = await c.match(req, { ignoreSearch: true }); if (hit) return hit; } catch (err) {}
      try { return await fetch(req); } catch (err) { return new Response('', { status: 503, statusText: 'offline' }); }
    })());
    return;
  }
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const hit = await cache.match(req, { ignoreSearch: true }) || (url.pathname.endsWith('/') && await cache.match(url.pathname + 'index.html'));
    if (hit) return hit;
    try {
      // whole ayat (al-Minshawi) are not in the first download: each is kept, whole, the first time it is played
      if (url.origin === location.origin && url.pathname.includes('/audio/ayah/')) {
        const full = await fetch(url.href);
        if (full.ok) cache.put(url.href, full.clone());
        return full;
      }
      const res = await fetch(req);
      if (res.ok && (font || url.origin === location.origin) && !req.headers.has('range')) cache.put(req, res.clone());
      return res;
    } catch (err) {
      return new Response('', { status: 503, statusText: 'offline' });
    }
  })());
});
