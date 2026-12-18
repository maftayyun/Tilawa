/* Tilawa's feedback engine: Quran Lab's documented engine (https://sdk.quranlab.ai/docs/engine), step by step.
   The SDK hears and reports what it heard; this file is the site's own work on that output. It reads the take's heads
   (after the take has ended, never live chunks), the loaded model's calibration (every threshold, cut and weight comes
   from it: none is written here), and the ayah's expected units from model.reference. It says what was heard against
   what the ayah has; it is no ruling on anyone's recitation.
   Proven by tests/engine.test.js on Quran Lab's engine vectors (tests/fixtures). Browser: window.TilawaEngine; Node: require. */
(function (root) {
  'use strict';

  const BLANK = 0, BAR = 1;
  const isCons = (id) => id >= 2 && id <= 29;          // the 28 consonants
  const isConsOrNasal = (id) => id >= 2 && id <= 30;   // with the ikhfa nasal
  const isVowel = (id) => id >= 31 && id <= 36;
  const isShort = (id) => id >= 31 && id <= 33;
  const QALQALAH = [3, 6, 9, 17, 22];
  const SAME_VOWEL_OTHER_LENGTH = { 31: 34, 32: 35, 33: 36, 34: 31, 35: 32, 36: 33 };

  // ---- heads ----
  function headRows(h) {   // {frames, classes, values} -> its numbers as doubles, row major
    const v = new Float64Array(h.frames * h.classes);
    for (let k = 0; k < v.length; k++) v[k] = h.values[k];
    return { frames: h.frames, classes: h.classes, v };
  }
  function probs(h, foldBar) {   // a CTC head's log-probabilities as probabilities; foldBar: the word bar folded into blank
    const out = new Float64Array(h.frames * h.classes);
    for (let t = 0; t < h.frames; t++) {
      const o = t * h.classes;
      for (let c = 0; c < h.classes; c++) out[o + c] = Math.exp(h.v[o + c]);
      if (foldBar) { out[o + BLANK] += out[o + BAR]; out[o + BAR] = 0; }   // blank = log(exp(blank) + exp(bar)), bar = -inf
    }
    return { frames: h.frames, classes: h.classes, p: out };
  }

  // ---- step 3: the full-sequence CTC forward log-likelihood, scaled per frame (exact, in double precision) ----
  function ctcLL(Y, S) {
    const T = Y.frames, C = Y.classes, p = Y.p, L = 2 * S.length + 1;
    if (!T) return -Infinity;
    const lab = new Int32Array(L), skip = new Uint8Array(L);
    for (let s = 0; s < L; s++) lab[s] = s % 2 ? S[(s - 1) >> 1] : BLANK;
    for (let s = 3; s < L; s += 2) skip[s] = lab[s] !== lab[s - 2] ? 1 : 0;
    let a = new Float64Array(L), b = new Float64Array(L), ll = 0;
    a[0] = p[lab[0]];
    if (L > 1) a[1] = p[lab[1]];
    let z = 0; for (let s = 0; s < L; s++) z += a[s];
    if (!(z > 0)) return -Infinity;
    for (let s = 0; s < L; s++) a[s] /= z;
    ll += Math.log(z);
    for (let t = 1; t < T; t++) {
      const o = t * C; z = 0;
      const lo = Math.max(0, L - 2 * (T - t));   // states that can still reach the end
      for (let s = 0; s < lo; s++) b[s] = 0;
      for (let s = lo; s < L; s++) {
        let x = a[s];
        if (s >= 1) x += a[s - 1];
        if (skip[s]) x += a[s - 2];
        x *= p[o + lab[s]];
        b[s] = x; z += x;
      }
      if (!(z > 0)) return -Infinity;
      for (let s = lo; s < L; s++) b[s] /= z;
      ll += Math.log(z);
      const tmp = a; a = b; b = tmp;
    }
    const end = a[L - 1] + (L > 1 ? a[L - 2] : 0);
    return end > 0 ? ll + Math.log(end) : -Infinity;
  }

  // ---- steps 5 and 6: the alternatives of a window, in order, each with its class ----
  function alternatives(win, dropEmpty) {
    const out = [];
    for (let k = 0; k < win.length; k++) {
      const u = win[k];
      const lo = isVowel(u) ? 31 : 2, hi = isVowel(u) ? 36 : 30;
      for (let id = lo; id <= hi; id++) {
        if (id === u) continue;
        const w = win.slice(); w[k] = id;
        let cls;
        if (isVowel(u)) cls = SAME_VOWEL_OTHER_LENGTH[u] === id ? (isShort(u) ? 'short_to_long' : 'long_to_short') : 'vowel_sub';
        else cls = 'cons_sub';
        out.push({ w, cls, label: `sub${k}:${id}` });
      }
      const d = win.slice(0, k).concat(win.slice(k + 1));
      if (!(dropEmpty && d.length === 0)) out.push({ w: d, cls: isVowel(u) ? 'vowel_del' : 'cons_del', label: `del${k}` });
      if (isConsOrNasal(u) && !(k + 1 < win.length && isVowel(win[k + 1])))
        for (let v = 31; v <= 36; v++) out.push({ w: win.slice(0, k + 1).concat([v], win.slice(k + 1)), cls: 'vowel_ins', label: `ins${k}:${v}` });
    }
    return out;
  }

  // ---- step 7: the evidence of one alternative ----
  function fuse(fusion, cls, llrA, llrB) {
    const a = fusion.a[cls] !== undefined ? fusion.a[cls] : fusion.a.default;
    let f = a * llrA + (1 - a) * llrB;
    if (Number.isNaN(f)) f = -30;
    return Math.min(fusion.clip[1], Math.max(fusion.clip[0], f));
  }

  // what may show: validated by default; experimental or unverified only when chosen; off never
  function shows(status, name, optIn) {
    if (status === 'validated') return true;
    if (status === 'experimental' || status === 'unverified') return optIn.includes(name);
    return false;
  }

  // ---- step 10: the spans, a Viterbi alignment on timing_log_probs (20 ms frames) ----
  function spans(H, path, pathWord) {
    const T = H.frames, C = H.classes, v = H.v;
    const st = [], unitAt = [];   // states: blank, the first word's units, blank, ..., blank
    st.push(BLANK); unitAt.push(-1);
    for (let i = 0; i < path.length; i++) {
      if (i > 0 && pathWord[i] !== pathWord[i - 1]) { st.push(BLANK); unitAt.push(-1); }
      st.push(path[i]); unitAt.push(i);
    }
    st.push(BLANK); unitAt.push(-1);
    const N = st.length, NEG = -Infinity;
    const score = new Float64Array(N).fill(NEG), back = new Int8Array(T * N);   // 0 stay, 1 move, 2 jump
    score[0] = v[st[0]]; if (N > 1) score[1] = v[st[1]];
    const isBlank = (s) => unitAt[s] < 0;
    for (let t = 1; t < T; t++) {
      const nx = new Float64Array(N).fill(NEG), o = t * C;
      for (let s = 0; s < N; s++) {
        let best = score[s], how = 0;
        if (s >= 1 && score[s - 1] > best) { best = score[s - 1]; how = 1; }
        if (s >= 2 && isBlank(s - 1) && !isBlank(s) && score[s - 2] > best) { best = score[s - 2]; how = 2; }
        if (best === NEG) continue;
        nx[s] = best + v[o + st[s]]; back[t * N + s] = how;
      }
      score.set(nx);
    }
    let s = N - 1;
    if (N > 1 && score[N - 2] > score[N - 1]) s = N - 2;   // of the two ends, the last blank wins a tie
    const first = new Int32Array(path.length).fill(-1), last = new Int32Array(path.length).fill(-1);
    for (let t = T - 1; t >= 0; t--) {
      const u = unitAt[s];
      if (u >= 0) { if (last[u] < 0) last[u] = t; first[u] = t; }
      if (t > 0) s -= [0, 1, 2][back[t * N + s]];
    }
    return path.map((_, i) => [i, first[i], last[i] + 1]);
  }

  const median = (xs) => {
    const a = xs.slice().sort((x, y) => x - y), n = a.length;
    return n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2;
  };
  const get = (o, ...ks) => ks.reduce((x, k) => (x == null ? undefined : x[k]), o);

  /* The one entry. input: {
       heads: { log_probs, inter1_log_probs, timing_log_probs, attr_qalqalah, gem } (each {frames, classes, values}),
       calibration: the calibration's parsed JSON, context: the take's context,
       units, words: model.reference.units(surah, ayah) (word bars included),
       lengthening: [{unit, class, scoring}], geminate: [unit] (positions in the units without word bars),
       optIn: checks chosen beyond validated (default none) }
     Returns every value and, per set, what shows. */
  function run(input) {
    const cal = input.calibration, ctx = cal.contexts[input.context];
    if (!ctx) throw new Error('no calibration for context ' + input.context);
    const optIn = input.optIn || [];
    const sitePresets = Object.keys(cal.presets);

    // step 1: the path, and the word of each unit
    const path = [], pathWord = [];
    input.units.forEach((u, k) => { if (u !== BAR) { path.push(u); pathWord.push(input.words[k]); } });

    // step 2: the two heads
    const A = probs(headRows(input.heads.log_probs), false);
    const B = probs(headRows(input.heads.inter1_log_probs), true);
    const llP = [ctcLL(A, path), ctcLL(B, path)];
    const cache = new Map();
    const evidence = (S, cls) => {
      const key = S.join(',');
      let ll = cache.get(key);
      if (!ll) { ll = [ctcLL(A, S), ctcLL(B, S)]; cache.set(key, ll); }
      const llrA = ll[0] - llP[0], llrB = ll[1] - llP[1];
      return { llrA, llrB, fused: fuse(ctx.fusion, cls, llrA, llrB) };
    };
    const withWindow = (i, j, w) => path.slice(0, i).concat(w, path.slice(j));

    // steps 4 to 9: the sites
    const sites = [];
    for (let i = 0; i < path.length; i++) {
      if (!isCons(path[i])) continue;
      const j = i + 1 < path.length && isVowel(path[i + 1]) ? i + 2 : i + 1;
      const win = path.slice(i, j), best = {};
      for (const alt of alternatives(win, false)) {
        const e = evidence(withWindow(i, j, alt.w), alt.cls);
        if (!best[alt.cls] || e.fused > best[alt.cls].fused) best[alt.cls] = Object.assign({ alternative: alt.w, label: alt.label }, e);
      }
      const flagged = {};
      for (const set of sitePresets) {
        const classes = cal.classes.filter((c) => best[c] && shows(get(ctx, 'sites', c, 'status'), c, optIn) &&
          best[c].fused > get(ctx, 'sites', c, 'thresholds', set));
        let site = null;
        for (const c of classes) if (site === null || best[c].fused > best[site].fused) site = c;
        flagged[set] = { classes, site_class: site };
      }
      sites.push({ i, window: win, word: pathWord[i], classes: best, flagged });
    }

    // step 14: the per-word readout
    const words = [];
    if (ctx.word) {
      const wordSets = Object.keys(ctx.word.presets);
      const show = shows(ctx.word.status, 'word', optIn);
      const nWords = pathWord.length ? pathWord[pathWord.length - 1] + 1 : 0;
      for (let w = 0; w < nWords; w++) {
        const i = pathWord.indexOf(w); if (i < 0) continue;
        let j = i; while (j < path.length && pathWord[j] === w) j++;
        let best = null;
        for (const alt of alternatives(path.slice(i, j), true)) {
          const e = evidence(withWindow(i, j, alt.w), alt.cls);
          if (!best || e.fused > best.fused) best = { fused: e.fused, label: alt.label, class: alt.cls, alternative: alt.w };
        }
        const flagged = {};
        for (const set of wordSets) flagged[set] = !!best && show && best.fused >= Math.max(ctx.word.presets[set].tau, ctx.word.floor);
        words.push({ word: w, fused: best ? best.fused : null, label: best && best.label, class: best && best.class, alternative: best && best.alternative, flagged });
      }
    }

    // step 10: the spans
    const H = headRows(input.heads.timing_log_probs);
    const sp = spans(H, path, pathWord);
    const len = (i) => sp[i][2] - sp[i][1];
    const lengthSets = Object.keys(ctx.madd.preset_cuts || {}).length ? Object.keys(ctx.madd.preset_cuts) : sitePresets;

    // step 11: lengthening
    const shortSpans = []; path.forEach((u, i) => { if (isShort(u)) shortSpans.push(len(i)); });
    const enough = shortSpans.length >= ctx.madd.min_short_vowels;
    const med = enough ? median(shortSpans) : null;
    const lastWord = pathWord.length ? pathWord[pathWord.length - 1] : -1;
    const byUnit = new Map(); (input.lengthening || []).forEach((e) => byUnit.set(e.unit, e));
    const items = [];
    for (let i = 0; i < path.length; i++) {
      const e = byUnit.get(i);
      let cls = e ? e.class : null, scoring = e ? e.scoring : null, aared = false;
      if (pathWord[i] === lastWord && isVowel(path[i]) && path[i] >= 34 && i === path.length - 2 && isCons(path[i + 1]) &&
          (!e || e.class === 'fixed2')) { cls = 'free'; scoring = [2, 4, 6]; aared = true; }
      if (!cls) continue;
      const ratio = enough ? len(i) / med : null;
      const count = {}, flagged = {};
      for (const set of lengthSets) {
        if (ratio === null) { count[set] = null; flagged[set] = false; continue; }
        const cuts = get(ctx.madd, 'preset_cuts', set, cls) || get(ctx.madd, 'cuts', cls) ||
          get(ctx.madd, 'preset_cuts', set, 'free') || get(ctx.madd, 'cuts', 'free');
        const c24 = cuts['2|4'], c46 = cuts['4|6'] > c24 ? cuts['4|6'] : c24;
        const n = ratio < c24 ? 2 : ratio < c46 ? 4 : 6;
        count[set] = n;
        let show = shows(ctx.madd.status, 'madd', optIn);
        if (cls === 'lazim') show = show && shows(get(ctx.madd, 'cuts', 'lazim', 'status') || ctx.madd.status, 'lazim', optIn);
        flagged[set] = show && !scoring.includes(n);
      }
      items.push({ i, class: cls, scoring, aared_at_stop: aared, ratio, count, flagged });
    }

    // step 12: qalqalah
    const Q = headRows(input.heads.attr_qalqalah), qalqalah = [];
    for (let i = 0; i < path.length; i++) {
      if (!QALQALAH.includes(path[i]) || (i + 1 < path.length && isVowel(path[i + 1]))) continue;
      const e = sp[i][2], from = e + 2, to = Math.min(e + 13, Q.frames - 1);
      let p = null;
      if (from < Q.frames) {
        let s = 0; for (let f = from; f <= to; f++) s += Q.v[f * Q.classes + 1] + Q.v[f * Q.classes + 2];
        p = s / (to - from + 1);
      }
      const flagged = {};
      for (const set of lengthSets) {
        const tau = get(ctx.qalqalah, 'preset_tau', set) !== undefined ? ctx.qalqalah.preset_tau[set] : ctx.qalqalah.tau;
        flagged[set] = p !== null && shows(ctx.qalqalah.status, 'qalqalah', optIn) && p < tau;
      }
      qalqalah.push({ i, p_burst: p, flagged });
    }

    // step 13: gemination
    const G = headRows(input.heads.gem), gemination = [];
    for (const i of input.geminate || []) {
      const a = sp[i][1], b = Math.max(sp[i][2], a + 1);
      let s = 0; for (let f = a; f < b; f++) s += G.v[f * G.classes + 1];
      const p = s / (b - a), flagged = {};
      for (const set of lengthSets) {
        const tau = get(ctx.gemination, 'preset_tau', set) !== undefined ? ctx.gemination.preset_tau[set] : ctx.gemination.tau;
        flagged[set] = shows(ctx.gemination.status, 'gemination', optIn) && p < tau;
      }
      gemination.push({ i, p_held: p, flagged });
    }

    const must_flag = {};
    for (const set of sitePresets) must_flag[set] = sites.filter((s) => s.flagged[set].site_class).map((s) => [s.i, s.flagged[set].site_class]);
    return { path, path_word: pathWord, sites, words, spans: sp, madd: { short_vowel_median_frames: med, items }, qalqalah, gemination, must_flag };
  }

  const api = { run, ctcLL, alternatives };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.TilawaEngine = api;
})(typeof window !== 'undefined' ? window : this);
