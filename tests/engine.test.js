// The gate of the feedback engine (https://sdk.quranlab.ai/docs/engine, "Prove it: the vectors"): for every case with
// heads, the engine's numbers must match Quran Lab's within the file's tolerance, and every flag exactly, at every set
// the case carries. A failure is a fault in assets/engine.js, never in the vectors. Run: node tests/engine.test.js
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const engine = require('../assets/engine.js');

const dir = path.join(__dirname, 'fixtures');
const files = fs.readdirSync(dir).filter((f) => /^engine-vectors-[0-9a-f]{64}\.json$/.test(f));
let failures = 0, checked = 0;
const fail = (id, what) => { failures++; if (failures <= 40) console.log(`FAIL ${id}: ${what}`); };

function decodeHeads(h) {
  const out = {};
  for (const [name, x] of Object.entries(h)) {
    const buf = Buffer.from(x.float32le_base64, 'base64');
    const values = new Float32Array(x.frames * x.classes);
    for (let k = 0; k < values.length; k++) values[k] = buf.readFloatLE(k * 4);
    out[name] = { frames: x.frames, classes: x.classes, values };
  }
  return out;
}
function setPath(obj, dotted, value) {
  const ks = dotted.split('.'); let o = obj;
  for (const k of ks.slice(0, -1)) o = o[k];
  o[ks[ks.length - 1]] = value;
}
const near = (a, b, tol) => (a === null || b === null) ? a === b : Math.abs(a - b) <= tol;
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

for (const f of files) {
  const file = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  const calSha = crypto.createHash('sha256').update(file.calibration, 'utf8').digest('hex');
  if (calSha !== file.model.calibration_sha256) fail(f, `calibration sha256 ${calSha}`);
  const tol = file.tolerance, byId = new Map(file.cases.map((c) => [c.id, c]));
  for (const c of file.cases) {
    const src = c.heads ? c : (c.heads_from ? byId.get(c.heads_from) : null);
    if (!src || !src.heads) continue;   // no heads: for the live check only
    const cal = JSON.parse(file.calibration);
    for (const [k, v] of Object.entries(c.calibration_changes || {})) setPath(cal, k, v);
    const got = engine.run({ heads: decodeHeads(src.heads), calibration: cal, context: c.context, units: c.input.units,
      words: c.input.words, lengthening: c.input.lengthening, geminate: c.input.geminate, optIn: c.opt_in || [] });
    checked++;
    const id = `${f.slice(15, 23)} ${c.id}`;
    if (!same(got.path, c.path) || !same(got.path_word, c.path_word)) fail(id, 'path');
    if (!same(got.spans, c.spans)) fail(id, 'spans');
    c.sites.forEach((s, k) => {
      const g = got.sites[k];
      if (!g || g.i !== s.i || !same(g.window, s.window) || g.word !== s.word) return fail(id, `site ${s.i}`);
      for (const [cls, x] of Object.entries(s.classes)) {
        const y = g.classes[cls];
        if (!y) return fail(id, `site ${s.i} ${cls} missing`);
        if (!same(y.alternative, x.alternative)) fail(id, `site ${s.i} ${cls} alternative ${y.alternative} vs ${x.alternative}`);
        if (!near(y.fused, x.fused, tol.llr)) fail(id, `site ${s.i} ${cls} fused ${y.fused} vs ${x.fused}`);
        const cl = (v) => Math.min(30, Math.max(-30, v));
        if (!near(cl(y.llrA), x.llr_log_probs, tol.llr) || !near(cl(y.llrB), x.llr_inter1, tol.llr)) fail(id, `site ${s.i} ${cls} llr`);
      }
      if (Object.keys(g.classes).length !== Object.keys(s.classes).length) fail(id, `site ${s.i} class count`);
      for (const set of Object.keys(s.flagged)) if (!same(g.flagged[set], s.flagged[set])) fail(id, `site ${s.i} flagged ${set} ${JSON.stringify(g.flagged[set])} vs ${JSON.stringify(s.flagged[set])}`);
    });
    if (got.sites.length !== c.sites.length) fail(id, 'site count');
    (c.words || []).forEach((w, k) => {
      const g = got.words[k];
      if (!g || !near(g.fused, w.fused, tol.llr) || g.class !== w.class) return fail(id, `word ${w.word} ${g && g.fused} ${g && g.class} vs ${w.fused} ${w.class}`);
      for (const set of Object.keys(w.flagged)) if (g.flagged[set] !== w.flagged[set]) fail(id, `word ${w.word} flagged ${set}`);
    });
    const m = c.madd, gm = got.madd;
    if (!near(gm.short_vowel_median_frames, m.short_vowel_median_frames, 0)) fail(id, 'madd median');
    if (gm.items.length !== m.items.length) fail(id, `madd items ${gm.items.length} vs ${m.items.length}`);
    m.items.forEach((x, k) => {
      const y = gm.items[k];
      if (!y || y.i !== x.i || y.class !== x.class || !same(y.scoring, x.scoring) || y.aared_at_stop !== x.aared_at_stop) return fail(id, `madd item ${x.i}`);
      if (!near(y.ratio, x.ratio, tol.ratio)) fail(id, `madd ratio ${x.i} ${y.ratio} vs ${x.ratio}`);
      for (const set of Object.keys(x.flagged)) if (y.flagged[set] !== x.flagged[set] || y.count[set] !== x.count[set]) fail(id, `madd ${x.i} ${set}`);
    });
    const list = (a, b, key, name) => {
      if (a.length !== b.length) return fail(id, `${name} count ${a.length} vs ${b.length}`);
      b.forEach((x, k) => {
        const y = a[k];
        if (y.i !== x.i || !near(y[key], x[key], tol.probability)) fail(id, `${name} ${x.i} ${y[key]} vs ${x[key]}`);
        for (const set of Object.keys(x.flagged)) if (y.flagged[set] !== x.flagged[set]) fail(id, `${name} ${x.i} flagged ${set}`);
      });
    };
    list(got.qalqalah, c.qalqalah, 'p_burst', 'qalqalah');
    list(got.gemination, c.gemination, 'p_held', 'gemination');
    for (const set of Object.keys(c.must_flag)) if (!same(got.must_flag[set], c.must_flag[set])) fail(id, `must_flag ${set}`);
  }
}
console.log(`${checked} cases with heads checked in ${files.length} vector files; ${failures} failures`);
process.exit(failures || !checked ? 1 : 0);
