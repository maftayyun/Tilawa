// usage: node site3/walk_chapters.js <site url ending in /> [chapter,chapter,...]   (serve the out dir locally, e.g. python3 -m http.server)
// Walk every chapter at 360x640: press every action until «التالي» shows, check it is on screen, go on until the end screen.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
// DIR=<folder>: serve the site from that folder inside the browser (no local server), at the given base URL
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.mp3': 'audio/mpeg', '.webp': 'image/webp', '.png': 'image/png', '.css': 'text/css' };
async function serveDir(ctx, base) {
  if (!process.env.DIR) return;
  await ctx.route(base + '**', (r) => {
    const rel = decodeURIComponent(new URL(r.request().url()).pathname).replace(/^\/+/, '') || 'index.html';
    const f = path.join(process.env.DIR, rel);
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404, body: '' });
    r.fulfill({ status: 200, body: fs.readFileSync(f), contentType: TYPES[path.extname(f)] || 'application/octet-stream' });
  });
}
(async () => {
  const base = process.argv[2];
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required'] });
  let bad = 0;
  for (const ch of (process.argv[3] || 'haraka,sakin,tafkhim,shadda,muarra,tanwin,madd,waqf,ibtida').split(',')) {
    const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, permissions: ['microphone'] });
    await serveDir(ctx, base);
    const p = await ctx.newPage();
    const fails = []; p.on('response', r => { if (r.status() >= 400) fails.push(r.url()); }); p.on('pageerror', e => fails.push('JS ' + e.message));
    await p.goto(base + (process.env.PAGE || 'lesson.html') + '#' + ch); await p.waitForTimeout(700);
    let steps = 0, off = [], ended = false, stuck = '';
    for (let guard = 0; guard < 250 && !ended; guard++) {
      if (await p.locator('a.next:has-text("إلى الفهرس")').count()) { ended = true; break; }
      const nx = p.locator('#nx.show');
      let tries = 0;
      while (!(await nx.count()) && tries < 40) {
        const btns = p.locator('.layer button:visible:not(#nx):not(.again), .layer .tile:visible');
        const n = await btns.count();
        if (!n) { await p.waitForTimeout(1000); tries++; continue; }
        await btns.nth(tries % n).click({ timeout: 800 }).catch(() => {});
        await p.waitForTimeout(tries % n === n - 1 ? 1500 : 500);
        tries++;
      }
      if (process.env.DBG) console.log('step', steps, 'tries', tries, await p.evaluate(() => document.querySelector('.layer')?.className + ' ' + (document.querySelector('.tag,.cap')?.textContent || '').slice(0,30)));
      if (!(await nx.count())) { stuck = 'step ' + steps; break; }
      const bb = await nx.boundingBox();
      if (!bb || bb.y < 0 || bb.y + bb.height > 640) off.push(steps);
      await nx.click(); await p.waitForTimeout(700); steps++;
    }
    const ok = ended && !off.length && !fails.length;
    if (!ok) bad++;
    console.log(ch.padEnd(8), ok ? 'OK ' : 'BAD', 'steps', steps, ended ? 'reached end' : 'stuck at ' + stuck, off.length ? 'next off-screen at ' + off : '', fails.slice(0, 3).join(' '));
    await ctx.close();
  }
  await b.close(); process.exit(bad ? 1 : 0);
})();
