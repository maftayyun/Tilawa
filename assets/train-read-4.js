/* «اقرأ أنت» on the book's training texts, fourth version (train-*-4.html, 21 Dec 2026; unlinked previews).
   Version 4 (Dr. Ayman: each text placed after its lesson in the book checks that lesson and the lessons before it): the rules
   live in each page (TR.rules, TR.classify); here only the note says so. Version 3 notes follow.
   Third version (train-*-3.html, 21 Dec 2026; unlinked previews).
   Version 3 (Dr. Ayman: «لم يظهر الأخطاء فرادى لكل ما في الاية من كلمات»): every mistake of the ayah gets its own screen, one
   after another: the lesson's first, each with its book rule; then every other one, with the checker's line and its letter red
   only (no teacher box, as he asked on 19 Dec). The ayah underlines every word with a mistake; the one shown has its letter red.
   Version 2 notes follow.
   Second version (train-*-2.html, 21 Dec 2026; unlinked previews).
   Version 2 (Dr. Ayman: «ادخل كل النموذج فاحص كامل كما وضعه quran lab»): besides letters, harakat and madd, every other
   signal Quran Lab's TajweedFormer V4 gives is used: qalqalah (engine, Quran Lab's own threshold), shadda (the engine's
   P(held) against Quran Lab's own strict threshold, which its calibration still marks off), ghunnah and tafkheem (raw heads
   that Quran Lab ships without thresholds: flagged only when not one frame of the expected kind is heard around the letter,
   as in lesson-tafkheem-check-5.html). No «تجريبي» mark, at his word.
   Version 1 notes follow.
   The learner reads the book's training passage ayah by ayah; after each ayah Quran Lab V4 hears the take on the phone and the
   site's own engine (assets/engine.js, Quran Lab's documented engine, strict set, validated checks only) compares it with the
   ayah, as in lesson-tafkheem-check-5.html. Nothing here judges by itself: every mistake shown is one the engine flagged
   (a letter or haraka heard otherwise, a madd length, or the per-word readout of a word heard otherwise).
   Each page (window.TR) says which of those flags fall under its lesson's book rules (TR.classify): those are shown one after
   another with the book's own text of the rule, the letter red and, where the rule depends on the next letter, that letter
   blue. Any other flag shows only as the checker's line with its letter red. What the checker cannot hear for the lesson
   (lengths in حركات, ghunnah, shadda, a letter said that should not be) is said plainly, with al-Minshawi to compare. */
(function () {
'use strict';
const TR = window.TR;
for (const h of ['attr_ghunna', 'attr_tafkheem']) if (window.TilawaQL && !TilawaQL.HEADS.includes(h)) TilawaQL.HEADS.push(h);
const app = document.getElementById('app');
const AR = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
const R = s => `<span class="r">${s}</span>`;
const NX = s => `<span class="nx">${s}</span>`;
const TEST = new URLSearchParams(location.search).get('test');
const AID = '<div class="aid"><small>من المعلّم، للتقريب (ليس من الكتاب)</small>';
const AUDIO_HOST = 'https://everyayah.com/data/Minshawy_Murattal_128kbps/';
const code6 = A => String(A.s).padStart(3, '0') + String(A.a).padStart(3, '0');
// al-Minshawi's murattal ayah: the site's own copy where it has one, otherwise the same recording from everyayah.com
const audioURL = A => (TR.local || []).includes(code6(A)) ? 'audio/ayah/' + code6(A) + '.mp3' : AUDIO_HOST + code6(A) + '.mp3';
// Long ayat are read in parts, each ending at a stop mark of the mushaf (ۖ ۗ ۚ ۘ, or the first of a pair ۛ): no learner reads
// المائدة ٤١ in one breath, and the engine on 400 units ran over two minutes. A part is judged as the reference reads it:
// its first word as begun (ابتداء), its last as stopped on (وقف), from the reference's own forms of each word.
const LONG = TEST && new URLSearchParams(location.search).has('nosplit') ? 1e9 : 16, MINPART = 6, STOPMARK = /[ۖۗۘۚۛ]$/;
function parts(words) {
  if (words.length <= LONG) return [[0, words.length - 1]];
  const out = []; let start = 0, pairSeen = false;
  words.forEach((w, i) => {
    if (i === words.length - 1 || !STOPMARK.test(w)) return;
    if (/ۛ$/.test(w)) { if (pairSeen) { pairSeen = false; return; } pairSeen = true; }   // of a pair, only the first
    if (i - start + 1 >= MINPART && words.length - 1 - i >= 4) { out.push([start, i]); start = i + 1; }
  });
  out.push([start, words.length - 1]);
  return out;
}
const AYAT = [];
TR.ayat.forEach(x => {
  const words = x.text.split(' '), ps = parts(words);
  ps.forEach((r, k) => AYAT.push(Object.assign({}, x, { key: x.s + ':' + x.a + (ps.length > 1 ? '/' + r[0] : ''), ayahKey: x.s + ':' + x.a, words, range: r,
    part: ps.length > 1 ? { k, n: ps.length } : null, src: ps.length > 1 ? `${x.src} · الجزء ${AR(k + 1)} من ${AR(ps.length)}` : x.src })));
});

if (location.hash === '#phone' && window.top === window) {   // for walking the page at 360x640 from a wider browser
  document.body.innerHTML = '<div class="fr"><iframe src="' + location.pathname + location.search + '"></iframe></div>';
  return;
}

// ---- audio ----
const audio = new Audio(), mineAudio = new Audio();
let playing = null;
audio.onended = () => { if (playing) playing.classList.remove('on'); playing = null; };
function play(url, btn) {
  if (playing) playing.classList.remove('on');
  mineAudio.pause(); audio.pause(); audio.src = url; audio.currentTime = 0;
  playing = btn || null; if (btn) btn.classList.add('on');
  audio.play().catch(() => {});
}
const sheikhBtn = (A, label) => `<button class="play" data-url="${audioURL(A)}">${label || (A.part ? 'استمع للآية كاملة' : 'استمع للآية')} · المنشاوي</button>`;
const mineBtn = () => '<button class="play" data-mine="1">اسمع صوتك</button>';
function wire() {
  app.querySelectorAll('.play[data-url]').forEach(b => b.onclick = () => play(b.dataset.url, b));
  app.querySelectorAll('.play[data-mine]').forEach(b => b.onclick = () => { audio.pause(); if (RD.mine) { mineAudio.src = RD.mine; mineAudio.play().catch(() => {}); } });
}

// ---- the ayah's letters (as in lesson-tafkheem-check-5.html) ----
const LETTER = /[ء-يٱۥۦ]/, MARK = /[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]/;
function clusters(word) { const out = []; let cur = null;
  for (const ch of Array.from(word)) { if (LETTER.test(ch)) { cur = { text: ch }; out.push(cur); } else if (cur && MARK.test(ch)) cur.text += ch; else { cur = { text: ch }; out.push(cur); } }
  return out.map(c => c.text); }
const LID = { 'ء': 2, 'أ': 2, 'إ': 2, 'آ': 2, 'ؤ': 2, 'ئ': 2, 'ٱ': 2, 'ب': 3, 'ت': 4, 'ة': 4, 'ث': 5, 'ج': 6, 'ح': 7, 'خ': 8, 'د': 9, 'ذ': 10,
  'ر': 11, 'ز': 12, 'س': 13, 'ش': 14, 'ص': 15, 'ض': 16, 'ط': 17, 'ظ': 18, 'ع': 19, 'غ': 20, 'ف': 21, 'ق': 22, 'ك': 23, 'ل': 24, 'م': 25,
  'ن': 26, 'ه': 27, 'و': 28, 'ي': 29, 'ى': 29 };
const base = c => Array.from(c)[0];
// marks of the written letter
const M = {
  sukun: c => c.includes('ۡ'), shadda: c => c.includes('ّ'),
  tanSeq: c => /[ٖٗٞ]/.test(c),      // التنوين المتتابع (two marks one after the other)
  tanStk: c => /[ًٌٍ]/.test(c),      // التنوين المتراكب
  iqlab: c => /[ۭۢ]/.test(c),         // small م over or under
  haraka: c => /[َُِ]/.test(c),
};
M.bare = c => !M.sukun(c) && !M.shadda(c) && !M.haraka(c) && !M.tanSeq(c) && !M.tanStk(c) && !M.iqlab(c);
window.TRH = { M, base };   // for the page's classify()
// each unit of the engine's path on its written letter. The ikhfa nasal sits on its ن or on the letter with التنوين المتتابع;
// a م turned from ن sits on the letter with the small م; the ن of التنوين المتراكب on the letter that carries it.
function fits(u, c) {
  const id = LID[base(c)];
  if (u === 30) return id === 26 || M.tanSeq(c);
  if (u === 25) return id === 25 || M.iqlab(c);
  if (u === 26) return id === 26 || M.tanStk(c);
  return id === u;
}
function letterMap(W, path, pathWord) {
  const map = []; let w = -1, cl = [], ptr = 0, last = 0;
  for (let i = 0; i < path.length; i++) {
    if (pathWord[i] !== w) { w = pathWord[i]; cl = clusters(W[w] || ''); ptr = 0; last = 0; }
    const u = path[i];
    if (u >= 2 && u <= 30) {
      let k = ptr; while (k < cl.length && !fits(u, cl[k])) k++;
      if (k < cl.length) { last = k; ptr = k + 1; }
    }
    map[i] = [w, last];
  }
  return map;
}
const SILENT = /^[اىۥۦٰ]/;   // a letter written and not said on its own (alif after التنوين, small waw / ya)
function nextLetter(W, wi, ci) {   // the next letter said, for the blue mark
  let w = wi, c = ci + 1;
  for (let n = 0; n < 6; n++) {
    const cl = clusters(W[w] || '');
    if (c < cl.length) { if (!(SILENT.test(cl[c]) && !M.haraka(cl[c]) && !M.shadda(cl[c]))) return [w, c]; c++; continue; }
    w++; c = 0; if (w >= W.length) return null;
  }
  return null;
}
function prevLetter(W, wi, ci) {   // the letter said before, for the idgham rules (the letter not said, or the tanween)
  let w = wi, c = ci - 1;
  for (let n = 0; n < 6; n++) {
    if (c >= 0) { const cl = clusters(W[w] || ''); if (!(SILENT.test(cl[c]) && !M.haraka(cl[c]) && !M.shadda(cl[c]))) return [w, c]; c--; continue; }
    w--; if (w < 0) return null; c = clusters(W[w] || '').length - 1;
  }
  return null;
}
const same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1];
const isRed = (s, wi, ci) => s.red.some(p => same(p, [wi, ci]));
function ayahHTML(A, v) {   // a flagged place red/blue (or its word underlined)
  return A.words.map((w, wi) => {
    if (wi < A.range[0] || wi > A.range[1]) return null;
    const t = clusters(w).map((c, ci) => v && v.spot ? (isRed(v.spot, wi, ci) ? R(c) : same(v.spot.blue, [wi, ci]) ? NX(c) : c) : c).join('');
    const bad = v && ((v.spot ? v.spot.red.some(p => p[0] === wi) || (v.spot.blue && v.spot.blue[0] === wi) : v.at === wi) || (v.words && v.words.has(wi)));
    return bad ? `<span class="badw">${t}</span>` : t;
  }).filter(x => x !== null).join(' ');
}
function ayahPair(A, s) {
  const draw = wi => clusters(A.words[wi]).map((c, ci) => isRed(s, wi, ci) ? R(c) : same(s.blue, [wi, ci]) ? NX(c) : c).join('');
  return Array.from(new Set(s.red.map(p => p[0]).concat(s.blue ? [s.blue[0]] : []))).sort((x, y) => x - y).map(draw).join(' ');
}

// ---- the engine's flags: all of them at the strict set, each with the unit it sits on ----
const U = id => TilawaQL.unitName(id) || '؟';
function engineFlags(r, words, extra) {
  const set = 'strict', W = wi => `«${words[wi] || ''}»`, flags = [];
  for (const s of r.sites) {
    const c = s.flagged[set] && s.flagged[set].site_class;
    if (!c) continue;
    const win = s.window, alt = s.classes[c].alternative, w = W(s.word);
    let why, at = s.i, heard = null;
    if (c === 'cons_sub') { why = `سمع الفاحص ${U(alt[0])} مكان ${U(win[0])} في ${w}.`; heard = alt[0]; }
    else if (c === 'cons_del') why = `لم يسمع الفاحص ${U(win[0])} في ${w}.`;
    else if (c === 'vowel_del') why = `لم يسمع الفاحص ${U(win[1])} على ${U(win[0])} في ${w}.`;
    else if (c === 'vowel_ins') { why = `سمع الفاحص ${U(alt[1])} على ${U(win[0])} في ${w}، وليست في الآية.`; heard = alt[1]; }
    else { why = `سمع الفاحص ${U(alt[1])} مكان ${U(win[1])} على ${U(win[0])} في ${w}.`; heard = alt[1]; }
    flags.push({ i: at, word: s.word, type: 'site', cls: c, heard, why });
  }
  for (const m of r.madd.items) if (m.flagged[set]) {
    const longer = m.count[set] > Math.max(...m.scoring);
    flags.push({ i: m.i, word: r.path_word[m.i], type: 'madd', cls: 'madd', why: `سمع الفاحص ${U(r.path[m.i])} في ${W(r.path_word[m.i])} ${longer ? 'أطول' : 'أقصر'} ممّا في الآية.` });
  }
  // the engine's per-word readout (validated): a word heard otherwise where no letter of it was flagged. Its best alternative
  // names the unit (a letter heard as another, not heard, or a haraka added): that unit is where the mistake is shown.
  const flaggedWords = new Set(flags.map(f => f.word));
  for (const x of r.words) {
    if (!x.flagged.strict || flaggedWords.has(x.word)) continue;
    const i0 = r.path_word.indexOf(x.word), m = /^(sub|del|ins)(\d+)(?::(\d+))?$/.exec(x.label || '');
    let at = i0, heard = null, cls = x.class, why = `سمع الفاحص ${W(x.word)} على غير ما في الآية.`;
    if (m && i0 >= 0) {
      at = i0 + (+m[2]); const u = r.path[at];
      if (m[1] === 'sub') { heard = +m[3]; why = `سمع الفاحص ${U(heard)} مكان ${U(u)} في ${W(x.word)}.`; }
      else if (m[1] === 'del') why = `لم يسمع الفاحص ${U(u)} في ${W(x.word)}.`;
      else { heard = +m[3]; why = `سمع الفاحص ${U(heard)} على ${U(u)} في ${W(x.word)}، وليست في الآية.`; }
    }
    flags.push({ i: at, word: x.word, type: 'word', cls, heard, why });
  }
  const taken = new Set(flags.map(f => f.i)), add = f => { if (!taken.has(f.i)) { taken.add(f.i); flags.push(f); } };
  // qalqalah: the engine's flag (calibration «experimental», asked for with optIn). Not on ط المعرّاة before ت: the book says
  // it is said «دون اهتزاز».
  for (const q of r.qalqalah) if (q.flagged[set] && !(extra && extra.noQalq.has(q.i)))
    add({ i: q.i, word: r.path_word[q.i], type: 'qalqalah', cls: 'qalqalah', why: `لم يسمع الفاحص اهتزاز ${U(r.path[q.i])} في ${W(r.path_word[q.i])}.` });
  // shadda: the engine's P(held) over the geminate letter, against Quran Lab's own threshold for this set (its calibration marks
  // the check off, so the engine does not show it by itself)
  const gcal = extra && extra.ctx && extra.ctx.gemination;
  const gtau = gcal ? (gcal.preset_tau && gcal.preset_tau[set] !== undefined ? gcal.preset_tau[set] : gcal.tau) : null;
  for (const g of r.gemination) if (gtau !== null && g.p_held !== null && g.p_held < gtau)
    add({ i: g.i, word: r.path_word[g.i], type: 'gemination', cls: 'gemination', why: `لم يسمع الفاحص الشدّة على ${U(r.path[g.i])} في ${W(r.path_word[g.i])}.` });
  if (extra) for (const f of extra.ghunna.concat(extra.tafkheem)) add(f);
  return flags;
}
// ---- version 2: ghunnah and tafkheem from Quran Lab's raw heads (attr_ghunna, attr_tafkheem, every 20 ms) ----
// Quran Lab ships no thresholds for either head (its calibration: «no calibrated readout»). A place is flagged only when not
// one frame of what it needs is heard around it.
// ghunnah: the reference marks the letters said with ghunnah (2 نّ مّ, 3 الإخفاء والإقلاب والميم قبل الباء, 4 الإدغام في و ي);
// the head's classes are none, plain, geminate, ikhfa, idgham. Flagged when no frame from the unit before to the unit after
// is of that kind (al-Minshawi: every such place had 4 frames or more of its kind, 4 ayat, 21 Dec).
const GH = { 2: 'geminate', 3: 'ikhfa', 4: 'idgham' };
function argmaxAt(H, f) { let b = 0; for (let c = 1; c < H.classes; c++) if (H.values[f * H.classes + c] > H.values[f * H.classes + b]) b = c; return b; }
function ghunnaFlags(A, r, take) {
  const H = take.heads.get('attr_ghunna'), out = [], G = (r.expected && r.expected.ghunna) || [];
  if (!H || H.classes < 5 || !r.spans) return out;
  const sp = i => r.spans[i] && r.spans[i][1] >= 0 ? r.spans[i] : null;
  for (const { i, g } of G) {
    if (r.path[i] === undefined) continue;
    const a = sp(i - 1) || sp(i), b = sp(i + 1) || sp(i);
    if (!a || !b) continue;
    let n = 0; for (let f = a[1]; f < Math.max(b[2], a[1] + 1) && f < H.frames; f++) if (argmaxAt(H, f) === g) n++;
    if (n) continue;
    const u = r.path[i], w = `«${A.words[r.path_word[i]] || ''}»`;
    const why = g === 2 ? `لم يسمع الفاحص غنّة ${u === 25 ? '«مّ»' : '«نّ»'} في ${w}.`
      : g === 4 ? `لم يسمع الفاحص الغنّة على ${U(u)} في ${w}.`
      : u === 30 ? `لم يسمع الفاحص غنّة الإخفاء في ${w}.` : `لم يسمع الفاحص غنّة ${U(u)} في ${w}.`;
    out.push({ i, word: r.path_word[i], type: 'ghunna', cls: 'ghunna', g, why });
  }
  return out;
}
// tafkheem: as in lesson-tafkheem-check-5.html. What the book expects of each letter (ص ض ط ظ ق غ خ heavy; ر by the book's ر
// rules; ل of لفظ الجلالة by what comes before it; the rest light). A heavy letter is read light when not one frame around it is
// heavy; a light letter is read heavy when every frame of it is heavy and no heavy letter stands within two tokens of it.
const VOW = [31, 32, 33, 34, 35, 36], HEAVY_ID = [15, 16, 17, 18, 22, 20, 8];
const bareW = w => w.replace(/[^ء-ي]/g, '');
function tafExpect(A, r) {
  const P = r.path, PW = r.path_word, out = P.map(() => null), isV = id => VOW.includes(id);
  P.forEach((id, k) => {
    if (isV(id) || id === 30 || id < 2) return;
    const w = A.words[PW[k]] || '';
    if (id === 24 && /لله/.test(bareW(w))) {   // لفظ الجلالة: the ل units right before its ه
      let j = k; while (P[j] === 24 && PW[j] === PW[k]) j++;
      if (isV(P[j]) && P[j + 1] === 27) j++;
      if (P[j] === 27) {
        let f = k; while (f > 0 && P[f - 1] === 24 && PW[f - 1] === PW[k]) f--;
        let pv = null; for (let t = f - 1; t >= 0; t--) if (isV(P[t])) { pv = P[t]; break; } else break;
        const h = f === 0 ? 1 : pv === 31 || pv === 34 || pv === 33 || pv === 36 ? 1 : pv === 32 || pv === 35 ? 0 : null;
        if (h !== null) out[k] = { heavy: !!h, kind: 'jalala' };
        return;
      }
    }
    if (id === 11) {   // ر
      if (P[k + 1] === 11) return;
      const nx = P[k + 1], last = k === P.length - 1;
      let h = null;
      if (isV(nx)) h = nx === 31 || nx === 34 || nx === 33 || nx === 36 ? 1 : nx === 32 || nx === 35 ? 0 : null;
      else {
        const b1 = P[k - 1], sakinBefore = b1 !== undefined && !isV(b1), b = sakinBefore ? P[k - 2] : b1;
        if (last) {
          if (sakinBefore) h = b1 === 29 ? 0 : b === 31 || b === 33 ? 1 : b === 32 ? 0 : null;
          else h = b === 34 || b === 36 || b === 31 || b === 33 ? 1 : b === 35 || b === 32 ? 0 : null;
        } else if (!sakinBefore && PW[k - 1] === PW[k]) {
          if (b === 31 || b === 34 || b === 33 || b === 36) h = 1;
          else if (b === 32) h = [15, 17, 22].includes(nx) && PW[k + 1] === PW[k] ? 1 : 0;
        }
      }
      if (h !== null) out[k] = { heavy: !!h, kind: 'raa' };
      return;
    }
    out[k] = { heavy: HEAVY_ID.includes(id), kind: 'letter' };
  });
  return out;
}
function matchTokens(path, dec) {
  const n = path.length, m = dec.length, L = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = path[i] === dec[j].id ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  const out = new Array(n).fill(null); let i = 0, j = 0;
  while (i < n && j < m) { if (path[i] === dec[j].id) { out[i] = dec[j]; i++; j++; } else if (L[i + 1][j] >= L[i][j + 1]) i++; else j++; }
  return out;
}
function tafkheemFlags(A, r, take) {
  const T = take.heads.get('attr_tafkheem'), out = [];
  if (!T || T.classes < 2) return out;
  const dec = take.decoded.words.flatMap(w => w.tokens), toks = matchTokens(r.path, dec);
  if (toks.filter(Boolean).length < r.path.length * 0.9) return out;
  const E = tafExpect(A, r);
  const span = (a, b) => { const f0 = Math.max(0, Math.floor(a / 20)), f1 = Math.min(T.frames - 1, Math.ceil(b / 20)); let h = 0, n = 0; for (let f = f0; f <= f1; f++) { n++; if (argmaxAt(T, f) !== 0) h++; } return { h, n }; };
  E.forEach((e, k) => {
    if (!e || !toks[k]) return;
    let read = null;
    if (e.heavy) { const sp = span((toks[k - 1] || toks[k]).firstMs, (toks[k + 1] || toks[k]).lastMs); if (sp.h === 0) read = 'light'; }
    else {
      for (let j = k - 2; j <= k + 2; j++) if (j !== k && E[j] && E[j].heavy) return;
      const sp = span(toks[k].firstMs - 60, toks[k].lastMs); if (sp.n >= 2 && sp.h === sp.n) read = 'heavy';
    }
    if (!read) return;
    const nm = e.kind === 'jalala' ? '«ل» في لفظ الجلالة' : U(r.path[k]);
    out.push({ i: k, word: r.path_word[k], type: 'tafkheem', cls: 'tafkheem', read, why: `سمع الفاحص ${nm} ${read === 'light' ? 'مرقّقة' : 'مفخّمة'} في «${A.words[r.path_word[k]] || ''}».` });
  });
  return out;
}
function extrasOf(A, r, take) {
  const m = TilawaQL.model(), ctx = m && m.calibration && m.calibration.json.contexts[take.context];
  const map = letterMap(A.words, r.path, r.path_word), noQalq = new Set();
  r.path.forEach((u, i) => {   // ط المعرّاة (no mark): «دون اهتزاز» in the book
    if (u !== 17 || !map[i]) return; const cl = clusters(A.words[map[i][0]])[map[i][1]] || '';
    if (base(cl) === 'ط' && M.bare(cl)) noQalq.add(i);
  });
  let ghunna = [], tafkheem = [];
  try { ghunna = ghunnaFlags(A, r, take); } catch (e) { try { console.warn('ghunna', e); } catch (x) {} }
  try { tafkheem = tafkheemFlags(A, r, take); } catch (e) { try { console.warn('tafkheem', e); } catch (x) {} }
  return { ctx, noQalq, ghunna, tafkheem };
}
// what a flag sits on, for the page's classify(): the expected unit, its written letter, the letter after it, and more
function contextOf(A, r, f, map) {
  const at = map[f.i], cl = at ? clusters(A.words[at[0]])[at[1]] || '' : '';
  const nx = at ? nextLetter(A.words, at[0], at[1]) : null, pv = at ? prevLetter(A.words, at[0], at[1]) : null;
  return { u: r.path[f.i], cl, letter: base(cl || ' '), next: nx ? clusters(A.words[nx[0]])[nx[1]] : '', at, nxAt: nx,
    prev: pv ? clusters(A.words[pv[0]])[pv[1]] : '', pvAt: pv,
    last: f.i === r.path.length - 1, cls: f.cls, heard: f.heard, type: f.type, g: f.g };
}
function mistakesOf(A, r, extra) {
  const map = letterMap(A.words, r.path, r.path_word);
  return engineFlags(r, A.words, extra).map(f => {
    const cx = contextOf(A, r, f, map), key = TR.classify(f, cx), rule = key ? TR.rules[key] : null;
    // an idgham rule (the letter not said before a shadda, و or ي): the letter not said red, the letter said blue
    const prevRed = rule && rule.redPrev && cx.pvAt;
    const red = prevRed ? [cx.pvAt] : cx.at ? [cx.at] : [];
    const spot = red.length ? { rule: rule ? Object.assign({ key }, rule, { aid: typeof rule.aid === 'function' ? rule.aid(f, cx) : rule.aid }) : null,
      red, blue: prevRed ? cx.at : rule && rule.blue ? cx.nxAt : null } : null;
    return Object.assign({ kind: 'diff' }, f, { spot, at: spot ? undefined : f.word, lesson: !!rule });
  }).sort((a, b) => a.i - b.i);
}

// ---- a part of an ayah: the engine's input from the reference's forms of each word ----
const wordsCache = {};
async function refWords(s, a) {
  const k = s + ':' + a; if (wordsCache[k]) return wordsCache[k];
  const ref = TilawaQL.model().reference; await ref.fetch();
  return (wordsCache[k] = await ref.words(s, a));
}
async function expectedPart(A) {
  const ws = await refWords(A.s, A.a), [w0, w1] = A.range, units = [], words = [], lengthening = [], geminate = [], ghunna = [];
  let n = 0;
  for (let k = w0; k <= w1; k++) {
    const w = ws[k], start = k === w0 ? 'ibtida' : 'wasl', endW = k === w1 ? 'waqf' : 'wasl';
    let u = w.units;
    if (k === w0 || k === w1) {
      const f = w.forms.find(x => x.start === start && x.end === endW && !x.crossAyah && x.mode === (endW === 'waqf' ? 'sukun' : 'plain'));
      if (!f) throw new Error(`no ${start}/${endW} form for word ${k} of ${A.ayahKey}`);
      u = f.units;
    }
    let d = 0; for (let t = 0; t <= 3; t++) if (u[t] === w.units[0] && u[t + 1] === w.units[1]) { d = t; break; }   // a begun word may gain ٱ's hamza and vowel in front
    if (units.length) { units.push(1); words.push(k); }
    u.forEach(id => { units.push(id); words.push(k); });
    w.madd.forEach(e => {
      if (!e.maddLetter) return;
      if (k === w1 && /munfasil/.test(e.maddClass)) return;   // stopped on, the next word's hamza is not joined: not judged
      const j = e.unit + d; if (j < u.length && u[j] >= 34 && u[j] <= 36) lengthening.push({ unit: n + j, class: e.maddClass, scoring: e.accepted.slice() });
    });
    w.flags.forEach((f, i) => {
      if (i + d >= u.length) return;
      if (f.geminate) geminate.push(n + i + d);
      // where this form still says that letter; not on a begun word's first letter (an idgham from the word before it, not read)
      if (GH[f.ghunna] && u[i + d] === w.units[i] && !(k === w0 && i === 0)) ghunna.push({ i: n + i + d, g: f.ghunna, dbg: TEST ? `[k${k} i${i} d${d}]` : '' });
    });
    n += u.length;
  }
  return { units, words, lengthening, geminate, ghunna };
}
async function judgePart(take, A) {   // as TilawaQL.judge, on the part's units
  const m = TilawaQL.model();
  if (!m || !m.calibration || !window.TilawaEngine) return null;
  const x = await expectedPart(A), heads = {};
  for (const nm of TilawaQL.HEADS) { const h = take.heads.get(nm); if (!h) return null; heads[nm] = { frames: h.frames, classes: h.classes, values: h.values }; }
  const out = TilawaEngine.run({ heads, calibration: m.calibration.json, context: take.context, units: x.units, words: x.words,
    lengthening: x.lengthening, geminate: x.geminate, optIn: ['qalqalah'] });
  out.expected = x;
  return out;
}
// version 2: a whole ayah too is judged from the reference's forms (its first word begun, its last stopped on), which equal the
// reference's own units for every ayah here (?test=parts), so that the ghunnah places come with it
const judgeItem = (take, A) => judgePart(take, A);

// ---- kept on this phone ----
const MKEY = 'tilawa-train-' + TR.id + '-missed', LATER = 'tilawa-train-later';
const missed = () => { try { return JSON.parse(localStorage.getItem(MKEY) || '{}'); } catch (e) { return {}; } };
function keepMissed(A, wi) { const m = missed(); m[A.key] = Array.from(new Set((m[A.key] || []).concat([wi]))); try { localStorage.setItem(MKEY, JSON.stringify(m)); } catch (e) {} }
function clearMissed(A) { const m = missed(); delete m[A.key]; try { localStorage.setItem(MKEY, JSON.stringify(m)); } catch (e) {} }

// ---- screens ----
let RD = { k: 0, tries: 0, mine: null, res: {} }, rec = null, onLeave = null;
function shell(tag, inner, foot) {
  if (onLeave) { onLeave(); onLeave = null; }
  app.innerHTML = `<div class="top"><span>${TR.short}</span><span class="bar"><i style="width:${Math.round(RD.k / AYAT.length * 100)}%"></i></span></div>
    <div class="body"><div class="tag">${tag}</div>${inner}</div>${foot ? `<div class="foot">${foot}</div>` : ''}`;
  wire();
}
const ruleList = (xs, cls) => `<ul class="tlist${cls ? ' ' + cls : ''}">${xs.map(x => `<li>${x}</li>`).join('')}</ul>`;
function intro() {
  RD = { k: 0, tries: 0, mine: null, res: {} };
  const m = missed(), rows = AYAT.filter(A => m[A.key]);
  const miss = rows.length ? `<div class="miss"><b>من مرّتك السابقة</b>كلمات لم يسمعها الفاحص كما في الآية:
    <div class="mw">${rows.map(A => m[A.key].map(wi => `<span class="q">${A.words[wi]}</span>`).join(' · ')).join(' · ')}</div></div>` : '';
  shell(TR.lesson, `<h1>اقرأ أنت</h1>
    <p class="lead">${TR.from}</p>
    <p>تقرأ آية آية. بعد كل آية يسمعك الفاحص، فإن وجد خطأ أريتُك موضعه والقاعدة، ثم تعيد الآية أو تتخطّاها.</p>
    <p class="note">يُصحَّح هنا ما يخصّ قواعد هذا الدرس والدروس التي قبله.</p>
    <div class="hd">يصحّحه الفاحص هنا</div>${ruleList(TR.checks)}
    <div class="hd">لا يسمعه الفاحص، فقارن بصوت الشيخ</div>${ruleList(TR.notChecked, 'no')}
    ${miss}
    <div class="links" style="margin-top:4px">${TR.lessons.map(l => `<a class="lk" href="${l.href}" target="_blank" rel="noopener">${l.label}</a>`).join('')}</div>`,
    '<button class="next" id="go">ابدأ</button>');
  document.getElementById('go').onclick = () => { readStep(); scrollTo(0, 0); };
}
function progress() {
  return `<div class="prog">${AYAT.map((A, j) => `<i class="${RD.res[A.key] || ''}${j === RD.k ? ' now' : ''}"></i>`).join('')}</div>`;
}
function readStep() {
  const A = AYAT[RD.k];
  shell(`اقرأ أنت · ${AR(RD.k + 1)} من ${AR(AYAT.length)}`, `${progress()}<p class="note">يُصحَّح هنا ما يخصّ قواعد هذا الدرس والدروس التي قبله.</p>
    <h2>${A.part ? 'اقرأ هذا الجزء من أوله، وقِف عند آخره' : 'اقرأ الآية وصلًا من أولها إلى آخرها'}</h2>
    <div class="ayah tr1">${ayahHTML(A, null)}<span class="src">${A.src}</span></div>
    <div class="rec"><div class="row"><button class="recb" id="rb">سجّل قراءتك</button>${sheikhBtn(A)}</div>
    <p class="note" id="rn">اضغط، اقرأ، ثم اضغط مرة أخرى.</p>${RD.tries ? `<p class="tries">المحاولة ${AR(RD.tries + 1)}</p>` : ''}</div>
    <div id="out"></div>`, `<button class="btn2" id="skipa">${A.part ? 'تخطَّ هذا الجزء' : 'تخطَّ هذه الآية'}</button>`);
  document.getElementById('skipa').onclick = () => skip(A);
  wireRec(A); testButton(A);
}
function wireRec(A) {
  const rb = document.getElementById('rb'), rn = document.getElementById('rn');
  rb.onclick = async () => {
    if (rec && rec.state === 'recording') { rec.stop(); return; }
    try {
      audio.pause();
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const chunks = []; rec = new MediaRecorder(stream);
      rec.ondataavailable = e => chunks.push(e.data);
      rec.onstop = () => { stream.getTracks().forEach(t => t.stop()); if (RD.mine) URL.revokeObjectURL(RD.mine);
        const blob = new Blob(chunks, { type: rec.mimeType }); RD.mine = URL.createObjectURL(blob);
        rb.textContent = 'سجّل مرة أخرى'; rb.classList.remove('live'); rn.textContent = ''; check(A, blob); };
      rec.start(); rb.textContent = 'أوقف التسجيل'; rb.classList.add('live'); rn.textContent = 'يسجّل… اقرأ الآية كلها.';
      setTimeout(() => { if (rec && rec.state === 'recording') rec.stop(); }, 90000);
    } catch (e) { rn.textContent = 'لم يُتح الميكروفون. اقرأ الآية بصوت عالٍ، ثم استمع إلى الشيخ وقارن.'; }
  };
  onLeave = () => { mineAudio.pause(); if (rec && rec.state === 'recording') rec.stop(); };
}
const out = h => { const o = document.getElementById('out'); if (o) o.innerHTML = h; wire(); wireNext(); };
const nextBtn = () => `<div class="acts"><button class="next" id="nxa">${RD.k + 1 < AYAT.length ? 'الآية التالية' : 'إلى النهاية'}</button></div>`;
function wireNext() { const b = document.getElementById('nxa'); if (b) b.onclick = nextAyah; }
function nextAyah() {
  audio.pause(); mineAudio.pause(); RD.tries = 0;
  if (RD.k + 1 < AYAT.length) { RD.k++; readStep(); } else end();
  scrollTo(0, 0);
}
function skip(A) {
  RD.res[A.key] = 'sk';
  try { const l = JSON.parse(localStorage.getItem(LATER) || '[]'); if (!l.includes(A.key)) l.push(A.key); localStorage.setItem(LATER, JSON.stringify(l)); } catch (e) {}
  nextAyah();
}
const ncBox = A => `<div class="nc"><b>لم يُفحص</b>${TR.notChecked.join('، ')}. اسمع صوتك، ثم صوت الشيخ، وقارن.
  <div class="row">${RD.mine ? mineBtn() : ''}${sheikhBtn(A)}</div></div>`;
function check(A, blob) {
  if (!window.TilawaQL || !TilawaQL.available()) { out(`<p class="note">الفاحص غير متاح الآن.</p>${ncBox(A)}${nextBtn()}`); return; }
  if (!TilawaQL.consented()) {
    out(`<div class="consent"><b>الفاحص على هاتفك</b><div>برنامج ذكاء اصطناعي من Quran Lab يسمع قراءتك على هاتفك، ويقارن ما سمعه بما في الآية. قد يخطئ، ولا يغني عن معلّم.</div>
      <div>يُنزَّل مرة واحدة، نحو ٥٦ ميغابايت، والأفضل عبر Wi-Fi.</div>
      <div class="row"><button class="recb" id="ckyes">نزّله وافحص</button> <button class="btn2" id="ckno">ليس الآن</button></div></div>`);
    document.getElementById('ckyes').onclick = () => { TilawaQL.consent(); hear(A, blob); };
    document.getElementById('ckno').onclick = () => out(`<p class="note">لم يُفحص.</p>${ncBox(A)}${nextBtn()}`);
    return;
  }
  hear(A, blob);
}
function sdkWhy(e) {
  const t = [e && e.code, e && e.message].filter(Boolean).join(': ').slice(0, 300).replace(/[<>&]/g, '');
  try { console.warn('checker', e); } catch (x) {}
  return t ? `<p class="dev" dir="ltr">${t}</p>` : '';
}
async function hear(A, blob) {
  out('<p class="note">يُحمَّل الفاحص…</p>');
  const prog = (got, total) => out(`<p class="note">يُنزَّل الفاحص: ${AR(total ? Math.round(got / total * 100) : Math.round(got / 1e6))}${total ? '٪' : ' ميغابايت'}</p>`);
  try { await TilawaQL.open(prog); } catch (e) { out(`<p class="note">تعذّر تنزيل الفاحص. اتصل بالإنترنت وحاول مرة أخرى.</p>${sdkWhy(e)}`); return; }
  out('<p class="note">يسمع…</p>');
  try {
    const take = await TilawaQL.hear(blob);
    if (!take.text.trim()) { out('<div class="fb no"><b>لم يسمع الفاحص قراءة</b>اقرأ الآية كلها من أولها، بصوت واضح، ثم سجّل مرة أخرى.</div>'); return; }
    const r = await judgeItem(take, A);
    if (!r) { take.session.reportRecited(A.s, A.a, A.a); out(`<div class="fb"><b>هذا ما سمعه الفاحص</b><span class="q">${TilawaQL.arabic(take.decoded).replace(/[<>&]/g, '')}</span></div>${ncBox(A)}${nextBtn()}`); return; }
    const all = mistakesOf(A, r, extrasOf(A, r, take));
    take.session.reportRecited(A.s, A.a, A.a, { outcome: all.length ? { correct: false, mistakes: all.length, rules: Array.from(new Set(all.map(m => m.cls))) } : { correct: true } });
    if (TEST) dev(A, take, r, all);
    if (!all.length) pass(A); else showAll(A, all);
  } catch (e) { out(`<p class="note">تعذّر الفحص في هذا المتصفح. حاول لاحقًا.</p>${sdkWhy(e)}`); }
}
function pass(A) {
  const after = RD.tries > 0; clearMissed(A);
  RD.res[A.key] = after ? 're' : 'ok';
  out(`<div class="fb ok"><b>لم يجد الفاحص فرقًا${after ? ' هذه المرة' : ''}</b>لم يسمع في قراءتك حرفًا أو حركة غير ما في الآية. فاحص آلي قد يخطئ، ولا يغني عن المعلّم.</div>
    ${ncBox(A)}${nextBtn()}`);
}
// the ayah's mistakes: the lesson's first, one after another, each with its book rule; any other only as the checker's line
function showAll(A, all) {
  RD.tries++;
  all.forEach(m => keepMissed(A, m.spot ? m.spot.red[0][0] : m.at));
  // every mistake on its own screen: the lesson's first, then the rest, each in the order of the ayah
  const list = all.filter(m => m.lesson).concat(all.filter(m => !m.lesson));
  const words = new Set(list.map(m => m.spot ? m.spot.red[0][0] : m.at).filter(w => w !== undefined));
  list.forEach((m, k) => Object.assign(m, { pos: k, total: list.length, list, words }));
  show(A, list[0]);
}
function show(A, v) {
  const s = v.spot, rl = s && s.rule;
  const rule = rl ? `<div class="rule"><div class="rt">تذكّر · ${rl.tag}</div>
      <div class="rw q">${ayahPair(A, s)}</div>
      ${rl.bk}
      ${rl.aid ? `${AID}${rl.aid}</div>` : ''}
      ${rl.lesson ? `<a class="btn2" style="text-align:center;text-decoration:none" href="${rl.lesson}" target="_blank" rel="noopener">راجع القاعدة في الدرس</a>` : ''}</div>` : '';
  const count = v.total > 1 ? `<p class="more">الخطأ ${AR(v.pos + 1)} من ${AR(v.total)} في هذه الآية.</p>` : '';
  const lines = '';
  shell(`اقرأ أنت · ${AR(RD.k + 1)} من ${AR(AYAT.length)}`, `${v.mock ? `<div class="mock">${v.mock}</div>` : ''}<div class="fb no"><b>${v.why}</b></div>
    <ol class="steps"><li><b>١</b> انظر إلى الحرف الأحمر</li><li><b>٢</b> استمع إلى الشيخ</li><li><b>٣</b> أعد القراءة</li></ol>
    <div class="ayah tr1">${ayahHTML(A, v)}<span class="src">${A.src}</span></div>
    ${rule}${count}${lines}
    <div class="row" style="justify-content:center;display:flex;gap:8px;flex-wrap:wrap">${RD.mine ? mineBtn() : ''}${sheikhBtn(A)}</div>
    <p class="note">لم يُفحص: ${TR.notChecked.join('، ')}.</p>
    ${RD.tries > 1 ? `<p class="tries">المحاولة ${AR(RD.tries)}</p>` : ''}
    <div class="acts">${v.total > v.pos + 1 ? '<button class="next" id="nextm">الخطأ التالي</button><button class="btn2" id="again">أعد القراءة</button>' : '<button class="next" id="again">أعد القراءة</button>'}<button class="btn2" id="skip">تخطَّ الآن، أحتاج إلى تدريب</button></div>`);
  if (!v.pos) { const b = app.querySelector('.body > .row .play[data-url]'); if (b) play(b.dataset.url, b); }
  const nm = document.getElementById('nextm');
  if (nm) nm.onclick = () => { audio.pause(); show(A, v.list[v.pos + 1]); scrollTo(0, 0); };
  document.getElementById('again').onclick = () => { audio.pause(); readStep(); scrollTo(0, 0); };
  document.getElementById('skip').onclick = () => skip(A);
}
function end() {
  const keys = AYAT.map(A => A.key), n = k => keys.filter(x => RD.res[x] === k).length;
  const sk = AYAT.filter(A => RD.res[A.key] === 'sk');
  shell('انتهى التمرين', `<h1>انتهى التمرين</h1>${progress()}
    <div class="endl"><div>بلا فرق من أول قراءة: <b>${AR(n('ok'))}</b></div><div>بلا فرق بعد إعادة: <b>${AR(n('re'))}</b></div><div>تركتها للتدريب: <b>${AR(n('sk'))}</b></div></div>
    ${sk.length ? `<p class="note">الآيات التي تركتها: ${sk.map(A => A.src).join('، ')}</p>` : ''}
    <div class="links">${TR.lessons.map(l => `<a class="lk" href="${l.href}">${l.label}</a>`).join('')}<a class="lk" href="./">إلى الفهرس</a></div>`,
    '<button class="next" id="again">اقرأ النص من أوله</button>');
  document.getElementById('again').onclick = () => { intro(); scrollTo(0, 0); };
}

// ---- test links (not for learners) ----
// ?test=sheikh: al-Minshawi's ayah as the take; ?test=all: every ayah of the text, one line each, for false alarms;
// ?test=text: the ayah texts here against quran.com's KFGQPC Hafs text; ?test=view: a made-up mistake screen of the lesson.
function dev(A, take, r, all) {
  const m = TilawaQL.model(), map = letterMap(A.words, r.path, r.path_word);
  const lines = [`model ${m && m.version} ${A.key} context ${take.context}`, `path ${r.path.join(' ')}`, `letters ${map.map(p => p.join(':')).join(' ')}`,
    `flags ${all.map(f => f.type + ' ' + f.cls + ' i=' + f.i + (f.lesson ? ' LESSON ' + f.spot.rule.key : '')).join(' | ') || 'none'}`];
  setTimeout(() => { app.querySelector('.body').insertAdjacentHTML('beforeend', `<pre class="dev">${lines.join('\n').replace(/[<>&]/g, '')}</pre>`); }, 0);
}
async function sheikhBlob(A) { return (await fetch(audioURL(A))).blob(); }
// test only: a part of the sheikh's ayah, cut halfway between the part's words and the words around them, as heard by the model
const pcm = {};
async function sheikhPart(A, say) {
  if (!pcm[A.ayahKey]) {
    const blob = await sheikhBlob(A), Ctx = window.AudioContext || window.webkitAudioContext, ctx = new Ctx();
    const buf = await ctx.decodeAudioData(await blob.arrayBuffer()); ctx.close && ctx.close();
    const off = new OfflineAudioContext(1, Math.ceil(buf.duration * 16000), 16000), src = off.createBufferSource();
    src.buffer = buf; src.connect(off.destination); src.start();
    const x = (await off.startRendering()).getChannelData(0), take = await TilawaQL.hear(blob), ex = await TilawaQL.expected(A.s, A.a);
    // each word's time from the decoded tokens matched to the ayah's units (longest common subsequence, as in check-5)
    const path = [], pw = []; ex.units.forEach((u, k) => { if (u !== 1) { path.push(u); pw.push(ex.words[k]); } });
    const dec = take.decoded.words.flatMap(w => w.tokens), n = path.length, m = dec.length, L = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = path[i] === dec[j].id ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const tw = A.words.map(() => [null, null]); let i = 0, j = 0, got = 0;
    while (i < n && j < m) { if (path[i] === dec[j].id) { const w = tw[pw[i]]; if (w[0] === null) w[0] = dec[j].firstMs; w[1] = dec[j].lastMs; got++; i++; j++; } else if (L[i + 1][j] >= L[i][j + 1]) i++; else j++; }
    pcm[A.ayahKey] = { x, tw };
    say(`${A.ayahKey}: ${got} of ${n} units placed in time`);
  }
  const { x, tw } = pcm[A.ayahKey], [w0, w1] = A.range;
  const endOf = w => { for (let k = w; k >= 0; k--) if (tw[k][1] !== null) return tw[k][1]; return 0; };
  const startOf = w => { for (let k = w; k < tw.length; k++) if (tw[k][0] !== null) return tw[k][0]; return x.length / 16; };
  const a = w0 === 0 ? 0 : endOf(w0 - 1) + 20, b = w1 >= tw.length - 1 ? x.length / 16 : startOf(w1 + 1) - 20;   // the whole pause on each side
  const seg = x.subarray(Math.max(0, Math.floor(a * 16)), Math.min(x.length, Math.ceil(b * 16)));
  const v = new DataView(new ArrayBuffer(44 + seg.length * 2)), str = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  str(0, 'RIFF'); v.setUint32(4, 36 + seg.length * 2, true); str(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, 16000, true); v.setUint32(28, 32000, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); str(36, 'data'); v.setUint32(40, seg.length * 2, true);
  seg.forEach((y, i) => v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, y)) * 0x7fff, true));
  return new Blob([v], { type: 'audio/wav' });
}
function testButton(A) {
  if (!TEST) return;
  const box = document.querySelector('.rec');
  if (TEST === 'sheikh') {
    box.insertAdjacentHTML('beforeend', '<button class="demo" id="tsh">اختبار: افحص قراءة الشيخ</button>');
    document.getElementById('tsh').onclick = async () => {
      try { const b = A.part ? await sheikhPart(A, () => {}) : await sheikhBlob(A); RD.mine = URL.createObjectURL(b); check(A, b); } catch (e) { out(`<p class="dev">audio fetch failed: ${String(e && e.message).replace(/[<>&]/g, '')}</p>`); }
    };
  } else if (TEST === 'all') {
    box.insertAdjacentHTML('beforeend', '<button class="demo" id="tall">اختبار: افحص قراءة الشيخ في كل الآيات</button><pre class="dev" id="tallout"></pre>');
    document.getElementById('tall').onclick = async () => {
      const o = document.getElementById('tallout'), say = t => { o.textContent += t + '\n'; };
      if (!TilawaQL.consented()) TilawaQL.consent();
      await TilawaQL.open(() => {});
      for (const B of AYAT) {
        try {
          const t0 = Date.now(), take = await TilawaQL.hear(B.part ? await sheikhPart(B, say) : await sheikhBlob(B)), r = await judgeItem(take, B);
          if (!r) { say(B.key + ' no engine result'); continue; }
          const all = mistakesOf(B, r, extrasOf(B, r, take));
          const mn = xs => xs.length ? Math.min(...xs).toFixed(2) : '-';
          say(`   checked: ghunna ${(r.expected.ghunna || []).map(x => x.i + ':' + x.g + U(r.path[x.i]) + '@w' + r.path_word[x.i] + (x.dbg || '')).join(' ')}, shadda ${r.gemination.length} (min ${mn(r.gemination.map(g => g.p_held))}), qalqalah ${r.qalqalah.length} (min ${mn(r.qalqalah.filter(q => q.p_burst !== null).map(q => q.p_burst))})`);
          say(`${B.key} ${((Date.now() - t0) / 1000).toFixed(1)}s ${all.length ? all.map(f => (f.lesson ? '[' + f.spot.rule.key + '] ' : '') + f.type + ' ' + f.cls + ': ' + f.why).join(' | ') : 'none'}`);
        } catch (e) { say(B.key + ' failed ' + (e && (e.code || '') + ' ' + e.message)); }
      }
      say('done');
    };
  } else if (TEST === 'swap') {   // test only: the sheikh's ayah against an altered expectation, to see what the engine flags for a known difference
    box.insertAdjacentHTML('beforeend', '<button class="demo" id="tsw">اختبار: فرق معروف</button><pre class="dev" id="tswout"></pre>');
    document.getElementById('tsw').onclick = async () => {
      const o = document.getElementById('tswout'), say = t => { o.textContent += t + '\n'; };
      if (!TilawaQL.consented()) TilawaQL.consent();
      await TilawaQL.open(() => {});
      const q = new URLSearchParams(location.search), take = await TilawaQL.hear(await sheikhBlob(A)), m = TilawaQL.model();
      for (const spec of (q.get('alt') || '').split(',').filter(Boolean)) {   // K:ID sets path unit K to ID; K:del removes it
        const [k, to] = spec.split(':'), K = +k, x = await TilawaQL.expected(A.s, A.a), pos = [];
        x.units.forEach((u, i) => { if (u !== 1) pos.push(i); });
        const units = x.units.slice(), words = x.words.slice(); let len = x.lengthening.map(e => Object.assign({}, e)), gem = x.geminate.slice();
        const before = TilawaQL.unitName(units[pos[K]]);
        if (to === 'del') { units.splice(pos[K], 1); words.splice(pos[K], 1); len = len.filter(e => e.unit !== K).map(e => Object.assign(e, { unit: e.unit > K ? e.unit - 1 : e.unit })); gem = gem.filter(g => g !== K).map(g => g > K ? g - 1 : g); }
        else units[pos[K]] = +to;
        const heads = {}; for (const nm of TilawaQL.HEADS) { const h = take.heads.get(nm); heads[nm] = { frames: h.frames, classes: h.classes, values: h.values }; }
        const r = TilawaEngine.run({ heads, calibration: m.calibration.json, context: take.context, units, words, lengthening: len, geminate: gem, optIn: [] });
        const map = letterMap(A.words, r.path, r.path_word);
        const fl = engineFlags(r, A.words).map(f => { const cx = contextOf(A, r, f, map); return `${f.type} ${f.cls} i=${f.i} u=${cx.u} heard=${f.heard} letter=${cx.cl} -> ${TR.classify(f, cx) || 'other'}: ${f.why}`; });
        say(`${A.key} unit ${K} (${before}) -> ${to === 'del' ? 'removed' : TilawaQL.unitName(+to)}: ${fl.join(' | ') || 'no flag'}`);
      }
      say('done');
    };
  } else if (TEST === 'parts') {
    box.insertAdjacentHTML('beforeend', '<button class="demo" id="tpt">اختبار: الأجزاء</button><pre class="dev" id="tptout"></pre>');
    document.getElementById('tpt').onclick = async () => {
      const o = document.getElementById('tptout'), say = t => { o.textContent += t + '\n'; };
      if (!TilawaQL.consented()) TilawaQL.consent();
      await TilawaQL.open(() => {});
      for (const B of AYAT.filter(x => !x.part || x.part.k === 0)) {
        const whole = Object.assign({}, B, { range: [0, B.words.length - 1] }), mine = await expectedPart(whole), ref = await TilawaQL.expected(B.s, B.a);
        const same = mine.units.join() === ref.units.join(), sl = mine.lengthening.map(e => e.unit + e.class).join() === ref.lengthening.map(e => e.unit + e.class).join();
        say(`${B.ayahKey} parts ${AYAT.filter(x => x.ayahKey === B.ayahKey).map(x => x.range.join('-')).join(' ')} | whole from forms: units ${same ? 'same' : 'DIFFERENT'}, madd ${sl ? 'same' : 'DIFFERENT'}`);
      }
      say('done');
    };
  } else if (TEST === 'text') {
    box.insertAdjacentHTML('beforeend', '<button class="demo" id="ttx">اختبار: قارن النص</button><pre class="dev" id="ttxout"></pre>');
    document.getElementById('ttx').onclick = async () => {
      const o = document.getElementById('ttxout'), say = t => { o.textContent += t + '\n'; };
      const chs = Array.from(new Set(AYAT.map(A => A.s)));
      for (const ch of chs) {
        const j = await (await fetch(`https://api.quran.com/api/v4/quran/verses/qpc_hafs?chapter_number=${ch}`)).json();
        for (const A of AYAT.filter(x => x.s === ch && (!x.part || x.part.k === 0))) {
          const v = j.verses.find(x => x.verse_key === A.ayahKey), t = v && v.text_qpc_hafs.replace(/^۞\s*/, '').replace(/[\s\u00a0]*[٠-٩]+\s*$/, '').trim();
          let d = 0; while (t && d < t.length && t[d] === A.text[d]) d++;
          const hex = x => Array.from(x || '').map(c => c.codePointAt(0).toString(16)).join(' ');
          if (t !== A.text) say(A.ayahKey + ' api ' + hex(t.slice(Math.max(0, d - 3), d + 12)));
          say(`${A.ayahKey} ${t === A.text ? 'same' : 'DIFFERENT at ' + d + ' api[' + hex(t && t.slice(d, d + 4)) + '] here[' + hex(A.text.slice(d, d + 4)) + '] lens ' + (t && t.length) + '/' + A.text.length}`);
        }
      }
      say('done');
    };
  } else if (TEST === 'view' && TR.mock) {
    box.insertAdjacentHTML('beforeend', '<button class="demo" id="tvw">اختبار: اعرض شاشة الخطأ</button>');
    document.getElementById('tvw').onclick = () => {
      const q = new URLSearchParams(location.search), mk = Object.assign({}, TR.mock);   // &key=6:92&rule=r1&red=3,2&why=… (test only)
      if (q.get('rule')) Object.assign(mk, { key: q.get('key') || mk.key, rule: q.get('rule'), red: q.get('red').split(',').map(Number), why: q.get('why') || mk.why, f: { type: q.get('type') || 'site' } });
      const B = AYAT.find(x => x.ayahKey === mk.key && mk.red[0] >= x.range[0] && mk.red[0] <= x.range[1]); RD.k = AYAT.indexOf(B);
      const rule = TR.rules[mk.rule], all = [
        { mock: 'عرض تجريبي لشاشة الخطأ، وليس فحصًا حقيقيًا', kind: 'diff', why: mk.why, lesson: true,
          spot: { rule: Object.assign({ key: mk.rule }, rule, { aid: typeof rule.aid === 'function' ? rule.aid(mk.f || {}, mk.cx || {}) : rule.aid }), red: [mk.red], blue: rule.blue || rule.redPrev ? nextLetter(B.words, mk.red[0], mk.red[1]) : null } },
        { mock: 'عرض تجريبي', kind: 'diff', why: mk.other, lesson: false, spot: { rule: null, red: [mk.otherRed], blue: null } },
      ];
      readStep(); showAll(B, all);
    };
  }
}
if (TEST) {   // test links may open on one ayah: &ayah=73:3
  const at = new URLSearchParams(location.search).get('ayah'), j = at ? AYAT.findIndex(x => x.ayahKey === at) : -1;
  if (j > 0) RD.k = j;
  readStep();
} else intro();
})();
