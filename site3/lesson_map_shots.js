// P4 lesson map: screenshots of the live site at 360×640 (deviceScaleFactor 2) for the lesson-map PDFs.
// usage: NODE_PATH=$(npm root -g) node site3/lesson_map_shots.js <site url> <out dir>
// One shot per card (each item of a «rows» step), one per other step (its first item), and, for التفخيم, the P3 preview's
// guess, worked and judge steps (lesson-p3.html). Writes <out dir>/shots.json: [{page, ch, i, li, t, file}].
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const [base, out] = process.argv.slice(2);
const ORDER = ['haraka', 'sakin', 'tafkhim', 'shadda', 'muarra', 'tanwin', 'madd', 'waqf', 'ibtida'];
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 2 });
  const list = [];
  const only = (process.env.CH || '').split(',').filter(Boolean);
  const jobs = ORDER.map((ch) => ['lesson.html', ch]).concat([['lesson-p3.html', 'tafkhim']]).filter(([, ch]) => !only.length || only.includes(ch));
  for (const [page, ch] of jobs) {
    await pg.goto(base + page + '#' + ch + '/0', { waitUntil: 'networkidle' });
    await pg.waitForTimeout(800);
    const steps = await pg.evaluate(() => STEPS.map((s) => ({ t: s.t, n: (s.items || []).length })));
    for (let k = 0; k < steps.length; k++) {
      const { t, n } = steps[k];
      if (['chapter', 'cover', 'end'].includes(t)) continue;
      if (page === 'lesson-p3.html' && !['guess', 'worked', 'judge'].includes(t)) continue;
      const items = ['rows', 'listen', 'pick', 'hear', 'verdict'].includes(t) ? n : 1;   // every item: a lesson's card or its own question in the chapter's shared steps
      for (let j = 0; j < items; j++) {
        await pg.evaluate(([k, j]) => { i = k; li = j; more = 0; render(); window.scrollTo(0, 0); }, [k, j]);
        await pg.waitForTimeout(700);
        const file = `${page === 'lesson.html' ? '' : 'p3-'}${ch}-${String(k).padStart(2, '0')}-${String(j).padStart(2, '0')}.jpg`;
        await pg.screenshot({ path: path.join(out, file), type: 'jpeg', quality: 72 });
        list.push({ page, ch, i: k, li: j, t, file });
      }
    }
    console.log(page, ch, list.length);
  }
  const jf = path.join(out, 'shots.json');
  const old = only.length && fs.existsSync(jf) ? JSON.parse(fs.readFileSync(jf)).filter((r) => !only.includes(r.ch)) : [];
  fs.writeFileSync(jf, JSON.stringify(old.concat(list), null, 1));
  await b.close();
})();
