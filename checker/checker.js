/* Tilawa's checker (batch 3, P7; Dr. Ayman, 5 Dec: «موافق على الفاحص»). After «دورك», on the learner's phone:
   Quran Lab's phoneme model (zipformer_p_arabic_v3.1, NPL-1.3) hears her clip and the learner's reading, and the two are
   compared. Nothing is sent anywhere. Our own words only; no tajweed names.
   - consent first: what it is, that it can be wrong and is no teacher, the download (about 73 MB, once); «بأذني فقط» hides it;
   - the files (model, tokens, onnxruntime-web) come from checker/ on this site, unchanged, kept in the cache «checker-model-v1»
     (not in the course download; sw.js leaves checker/ to this cache);
   - the answer: the same as hers, or different, with the letter where it first differs underlined (never red);
     on الأصوات المدّيّة, the time of the first madd sound in beads, hers and yours (the model's own timing, approximate). */
(function () {
  'use strict';
  const BASE = 'checker/', ORT = BASE + 'ort/', KEY = 'tilawa-checker';   // KEY: 'yes' after consent, 'off' after «بأذني فقط»
  const AR = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
  const get = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const put = (v) => { try { localStorage.setItem(KEY, v); } catch (e) {} };
  let rec = null, loading = null;

  function script(src) {
    return new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => no(new Error(src)); document.head.appendChild(s); });
  }
  async function keep(url) {   // onnxruntime's own files, kept beside the model so the checker works offline after the first time
    try { const c = await caches.open('checker-model-v1'); if (!(await c.match(url))) { const r = await fetch(url); if (r.ok) await c.put(url, r); } } catch (e) {}
  }
  function load(progress) {
    if (rec) return Promise.resolve(rec);
    if (loading) return loading;
    loading = (async () => {
      for (const f of ['ort/ort.wasm.min.js', 'ort/ort-wasm-simd-threaded.mjs', 'ort/ort-wasm-simd-threaded.wasm', 'zf-manifest.json', 'tokens.txt'])
        await keep(new URL(BASE + f, location.href).href);
      if (!window.ort) await script(ORT + 'ort.wasm.min.js');
      ort.env.wasm.wasmPaths = new URL(ORT, location.href).href; ort.env.wasm.numThreads = 1;
      rec = await ZF.load(BASE, { progress });
      return rec;
    })();
    loading.catch(() => { loading = null; });
    return loading;
  }

  // ---- comparing two readings: the model's letters, a madd's length left out (its written length is not to be trusted) ----
  const VOW = 'َُِ', MADD = 'اۥۦ';
  function flat(text) {
    const a = Array.from(text.replace(/\s+/g, '')), out = [];
    for (let i = 0; i < a.length;) {
      let j = i; while (j < a.length && a[j] === a[i]) j++;
      const keep = MADD.includes(a[i]) ? 1 : 'وي'.includes(a[i]) ? Math.min(j - i, 2) : j - i;
      for (let k = 0; k < keep; k++) out.push({ c: a[i], at: i + k });
      i = j;
    }
    return out;
  }
  // where the learner's reading b sits inside her clip a (her clip holds the words around the card's word too): a semi-global
  // alignment, free to skip her clip's start and end. Returns {start, end, at, cost}: the part of a that b matches, and the
  // index in a of the first place where b differs (-1: none).
  function within(a, b) {
    const n = a.length, m = b.length, d = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
    for (let j = 0; j <= m; j++) d[0][j] = j;
    for (let i = 1; i <= n; i++) for (let j = 1; j <= m; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1].c !== b[j - 1].c ? 1 : 0));
    let end = 0; for (let i = 1; i <= n; i++) if (d[i][m] < d[end][m]) end = i;
    const cost = d[end][m], steps = [];
    let i = end, j = m;
    while (j) {
      if (i && d[i][j] === d[i - 1][j - 1] + (a[i - 1].c !== b[j - 1].c ? 1 : 0)) { steps.push({ i: i - 1, same: a[i - 1].c === b[j - 1].c }); i--; j--; }
      else if (i && d[i][j] === d[i - 1][j] + 1) { steps.push({ i: i - 1, same: false }); i--; }
      else { steps.push({ i: Math.max(i - 1, 0), same: false }); j--; }
    }
    steps.reverse();
    const s = steps.find((x) => !x.same);
    return { start: i, end, at: s ? s.i : -1, cost };
  }
  // the word's letters as drawn (a letter with its marks), and which of them each heard consonant belongs to
  const LETTER = /[ء-يٱۥۦ]/, MARK = /[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]/;
  function clusters(word) {
    const out = []; let cur = null;
    for (const ch of Array.from(word)) {
      if (LETTER.test(ch)) { cur = { base: ch, text: ch }; out.push(cur); }
      else if (cur && MARK.test(ch)) cur.text += ch;
      else { cur = { base: '', text: ch }; out.push(cur); }
    }
    return out;
  }
  const SAME = { 'ة': 'ته', 'ى': 'اي', 'ٱ': 'ا', 'أ': 'ء', 'إ': 'ء', 'ؤ': 'ء', 'ئ': 'ء', 'آ': 'ءا', 'ۥ': 'و', 'ۦ': 'ي' };
  const like = (w, p) => w === p || (SAME[w] || '').includes(p);
  function place(word, heard, at) {   // the cluster of `word` that heard[at] (a flat index) belongs to, or -1
    const cs = clusters(word), owner = []; let k = 0;
    for (let i = 0; i < heard.length; i++) {
      const c = heard[i].c;
      if (VOW.includes(c) || !LETTER.test(c)) { owner.push(owner.length ? owner[owner.length - 1] : 0); continue; }
      let hit = -1;
      for (let t = k; t < Math.min(cs.length, k + 3); t++) if (like(cs[t].base, c)) { hit = t; break; }
      if (hit < 0 && k > 0 && like(cs[k - 1].base, c)) hit = k - 1;   // a doubled letter: the same written letter
      if (hit < 0) { owner.push(-1); continue; }
      owner.push(hit); k = hit + 1;
    }
    return { cs, at: at >= 0 && at < owner.length ? owner[at] : -1 };
  }
  const beadsHTML = (n) => { let h = ''; for (let k = 0; k < Math.floor(n); k++) h += '<span class="bead in"></span>'; if (n % 1) h += '<span class="bead half in"></span>'; return `<span class="beads">${h}</span>`; };
  const half = (x) => Math.max(0.5, Math.min(8, Math.round(x * 2) / 2));

  async function check(box, step, herURL, mine, isMadd) {
    const say = (h) => { box.querySelector('.ckout').innerHTML = h; };
    say('<div class="mrow">يُحمَّل الفاحص…</div>');
    let r;
    try {
      r = await load((got, total) => say(`<div class="mrow">يُنزَّل الفاحص: ${AR(total ? Math.round(got / total * 100) : Math.round(got / 1e6))}${total ? '٪' : ' ميغابايت'}</div>`));
    } catch (e) { say('<div class="mrow">تعذّر تنزيل الفاحص. حاول مرة أخرى وأنت متصل بالإنترنت.</div>'); return; }
    say('<div class="mrow">يسمع…</div>');
    try {
      const [ha, hb] = [await r.hear(await ZF.samples(await (await fetch(herURL)).blob())), await r.hear(await ZF.samples(await (await fetch(mine)).blob()))];
      if (!hb.text.replace(/\s/g, '')) { say('<div class="mrow">لم يسمع الفاحص قراءة. أعد التسجيل.</div>'); return; }
      const A = flat(ha.text), B = flat(hb.text), w = within(A, B), at = w.at;
      let h;
      if (at < 0) h = '<div class="mverdict">سمع الفاحص قراءتك مثل قراءتها.</div>';
      else {
        const p = w.cost <= Math.max(2, B.length / 3) ? place(step.plain, A.slice(w.start), at - w.start) : { at: -1 };
        h = p.at >= 0
          ? `<div class="mverdict">سمع الفاحص قراءتك تختلف عن قراءتها عند الخط:</div><div class="ckw q">${p.cs.map((c, i) => i === p.at ? `<span class="u">${c.text}</span>` : c.text).join('')}</div>`
          : '<div class="mverdict">سمع الفاحص قراءتك تختلف عن قراءتها. استمع إليهما وقارن.</div>';
      }
      if (isMadd && at < 0) {   // beads only when the same words were read, so both times measure the same sound
        // her madd: the first one in the part of her clip the learner read; the learner's: the first in their own reading
        const from = A[w.start] ? A[w.start].at : 0, ma = r.maddTime(ha.lp, ha.text.replace(/\s+/g, ''), from, null), mb = r.maddTime(hb.lp, hb.text.replace(/\s+/g, ''), 0, ma && ma.unit ? ma.unit / 1000 : null);
        if (ma && ma.count && mb && mb.count) h += `<div class="ckmadd"><span>زمن لفظ الصوت المدّي</span><b>زمنها ${beadsHTML(half(ma.count))}</b><b>زمنك ${beadsHTML(half(mb.count))}</b></div>`;
      }
      say(h);
    } catch (e) { say('<div class="mrow">تعذّر الفحص في هذا المتصفح.</div>'); }
  }

  // the checker's part of a «دورك» step: called by lesson.js once the learner has recorded (u = the recording's URL)
  function after(box, step, herURL, mine, isMadd) {
    if (get() === 'off') return;
    box.hidden = false;
    const intro = `<div class="ckhead">الفاحص على هاتفك <span class="beta">تجريبي</span></div>`;
    const foot = '<div class="beta">فاحص آلي قد يخطئ، ولا يغني عن المعلّم.</div>';
    if (get() !== 'yes') {
      box.innerHTML = `${intro}<div class="mrow">برنامج ذكاء اصطناعي يسمع قراءتك على هاتفك، ويقارنها بقراءتها. لا يُرسل تسجيلك إلى أي مكان.</div>
        <div class="mrow">قد يخطئ، ولا يغني عن معلّم.</div>
        <div class="mrow">يُنزَّل مرة واحدة، نحو ٧٣ ميغابايت، والأفضل عبر Wi-Fi. بعدها يعمل دون إنترنت.</div>
        <div class="cmp"><button class="pill" id="ckyes">نزّله وافحص</button><button class="pill" id="ckoff">بأذني فقط</button></div><div class="ckout"></div>`;
      box.querySelector('#ckoff').onclick = () => { put('off'); box.hidden = true; };
      box.querySelector('#ckyes').onclick = () => { put('yes'); box.querySelector('.cmp').remove(); check(box, step, herURL, mine, isMadd); };
      return;
    }
    box.innerHTML = `${intro}<div class="cmp"><button class="pill" id="ckgo">افحص قراءتي</button></div><div class="ckout"></div>${foot}`;
    box.querySelector('#ckgo').onclick = () => check(box, step, herURL, mine, isMadd);
  }
  window.TCheck = { after, load, _flat: flat, _within: within, _place: place, check };
})();
