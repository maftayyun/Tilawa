/* Tilawa and Quran Lab's TajweedFormer SDK 4 (web). The SDK hears and reports what it heard, on the learner's device;
   the site's feedback on a whole ayah is its own engine (assets/engine.js), built on Quran Lab's documented engine.
   - the key: window.QURANLAB_KEY from quranlab-key.js (git-ignored; the deploy writes it). No key: nothing here starts.
   - the model downloads only after the learner's yes (localStorage «tilawa-checker»), as the site always asked.
   - a take: the learner's recording, decoded to 16 kHz mono, pushed into one Session; its heads once the take has ended.
   - lessons (window.TCheck.after): a word or a phrase is no whole ayah, so the engine cannot run: the page shows what was
     heard and judges nothing. The trainer (an ayah from its start to its stop): window.TilawaQL.judge runs the engine. */
(function () {
  'use strict';
  const LOADER = 'https://web.quranlab.ai/4/loader.js';
  const HEADS = ['log_probs', 'inter1_log_probs', 'timing_log_probs', 'attr_qalqalah', 'gem'];
  const KEY = 'tilawa-checker';   // 'yes' after consent, 'off' after «بأذني فقط»
  const AR = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
  const get = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const put = (v) => { try { localStorage.setItem(KEY, v); } catch (e) {} };
  let client = null, model = null, loading = null;

  const key = () => (typeof window.QURANLAB_KEY === 'string' && window.QURANLAB_KEY) || null;
  function script(src) {
    return new Promise((ok, no) => {
      const s = document.createElement('script'); s.src = src; s.crossOrigin = 'anonymous';
      s.onload = ok; s.onerror = () => no(new Error(src)); document.head.appendChild(s);
    });
  }
  async function getClient() {
    if (client) return client;
    if (!key()) throw new Error('no Quran Lab key');
    if (!window.QuranLab) await script(LOADER);
    client = await window.QuranLab.TajweedClient.create({ key: key() });
    return client;
  }
  // the model, after consent: progress(bytesDone, bytesTotal) while it downloads (once)
  function open(progress) {
    if (model) return Promise.resolve(model);
    if (loading) return loading;
    loading = (async () => {
      const c = await getClient();
      await c.prefetch({ onProgress: (p) => progress && progress(p.bytesDone, p.bytesTotal) });
      model = await c.model();
      return model;
    })();
    loading.catch(() => { loading = null; });
    return loading;
  }
  // a recording (Blob) as mono float samples at 16 kHz
  async function samples(blob) {
    const Ctx = window.AudioContext || window.webkitAudioContext, ctx = new Ctx();
    try {
      const buf = await ctx.decodeAudioData(await blob.arrayBuffer());
      const n = Math.max(1, Math.ceil(buf.duration * 16000)), off = new OfflineAudioContext(1, n, 16000);
      const src = off.createBufferSource(); src.buffer = buf; src.connect(off.destination); src.start();
      return (await off.startRendering()).getChannelData(0);
    } finally { ctx.close && ctx.close(); }
  }
  // one take: the context in force right before it, the samples pushed, the take's heads once it has ended
  async function hear(blob, progress) {
    const m = await open(progress), c = await getClient();
    let context = null; try { context = (await c.diagnose()).context; } catch (e) {}
    context = context || m.defaultContext;
    const session = m.session({ sampleRate: 16000, heads: HEADS, context });
    session.push(await samples(blob));
    const heads = await session.finish();
    return { session, heads, context, decoded: heads.decoded(), text: heads.decoded().text };
  }
  // the engine's input from model.reference: the ayah's units, and from its words the lengthening entries and shadda letters
  async function expected(surah, ayah) {
    const ref = model && model.reference;
    if (!ref) return null;
    const u = await ref.units(surah, ayah), lengthening = [], geminate = [];
    let words = null;
    try { await ref.fetch(); words = await ref.words(surah, ayah); } catch (e) { words = null; }
    if (words) for (const w of words) {
      const base = w.offset - w.index;   // the word's first unit, counted without the word bars
      w.flags.forEach((f, k) => { if (f.geminate) geminate.push(base + k); });
      w.madd.forEach((e) => { if (e.maddLetter) lengthening.push({ unit: base + e.unit, class: e.maddClass, scoring: e.accepted.slice() }); });
    }
    return { units: u.units, words: u.words, lengthening, geminate, haveWords: !!words };
  }
  // the engine on a whole ayah, after the take: null when it cannot run (no calibration, no reference): show what was heard
  async function judge(take, surah, ayah, optIn) {
    if (!model || !model.calibration || !window.TilawaEngine) return null;
    const x = await expected(surah, ayah);
    if (!x) return null;
    const heads = {};
    for (const n of HEADS) { const h = take.heads.get(n); if (!h) return null; heads[n] = { frames: h.frames, classes: h.classes, values: h.values }; }
    const out = window.TilawaEngine.run({ heads, calibration: model.calibration.json, context: take.context, units: x.units,
      words: x.words, lengthening: x.lengthening, geminate: x.geminate, optIn: optIn || [] });
    out.expected = x;
    return out;
  }
  // a unit (a token id) in Arabic, for the learner: a letter by its name, a vowel by its name
  const VOWEL_NAME = { 31: 'الفتحة', 32: 'الكسرة', 33: 'الضمّة', 34: 'مدّ الألف', 35: 'مدّ الياء', 36: 'مدّ الواو' };
  function unitName(id) {
    if (VOWEL_NAME[id]) return VOWEL_NAME[id];
    if (id === 30) return 'غنّة الإخفاء';
    const n = model && model.tokens.name(id);
    return n ? `«${n}»` : null;
  }

  // what was heard, in Arabic letters with their harakat (the model's vowels are tokens of their own)
  const HARAKA = { a: 'َ', i: 'ِ', u: 'ُ', aa: 'َا', ii: 'ِي', uu: 'ُو' };
  function arabic(decoded) {
    return decoded.words.map((w) => {
      let s = '';
      w.tokens.forEach((t, k) => {
        if (HARAKA[t.name]) { s += HARAKA[t.name]; return; }
        s += t.name === '<foreign>' ? '؟' : t.name;
        const nx = w.tokens[k + 1];
        if (t.id >= 2 && t.id <= 29 && (!nx || !HARAKA[nx.name])) s += 'ْ';
      });
      return s;
    }).join(' ');
  }

  /* The engine's result on an ayah, at the strict set, as the trainer shows it: the first place flagged in reading order,
     said as what was heard against what the ayah has. words: the ayah's words as written (the reference counts the same).
     Returns {kind: 'same'} or {kind: 'diff', word, type, cls, i, why, mistakes, rules}. */
  function verdict(r, words, set) {
    set = set || 'strict';
    const W = (wi) => `«${words[wi] || ''}»`, flags = [];
    for (const s of r.sites) {
      const c = s.flagged[set] && s.flagged[set].site_class;
      if (!c) continue;
      const win = s.window, alt = s.classes[c].alternative, w = W(s.word);
      let why;
      if (c === 'cons_sub') why = `سمع الفاحص ${unitName(alt[0])} مكان ${unitName(win[0])} في ${w}.`;
      else if (c === 'cons_del') why = `لم يسمع الفاحص ${unitName(win[0])} في ${w}.`;
      else if (c === 'vowel_del') why = `لم يسمع الفاحص ${unitName(win[1])} على ${unitName(win[0])} في ${w}.`;
      else if (c === 'vowel_ins') why = `سمع الفاحص ${unitName(alt[1])} على ${unitName(win[0])} في ${w}، وليست في الآية.`;
      else why = `سمع الفاحص ${unitName(alt[1])} مكان ${unitName(win[1])} على ${unitName(win[0])} في ${w}.`;
      flags.push({ i: s.i, word: s.word, type: 'site', cls: c, why });
    }
    for (const m of r.madd.items) if (m.flagged[set]) {
      const longer = m.count[set] > Math.max(...m.scoring);
      flags.push({ i: m.i, word: r.path_word[m.i], type: 'madd', cls: 'madd',
        why: `سمع الفاحص ${unitName(r.path[m.i])} في ${W(r.path_word[m.i])} ${longer ? 'أطول' : 'أقصر'} ممّا في الآية.` });
    }
    for (const q of r.qalqalah) if (q.flagged[set]) flags.push({ i: q.i, word: r.path_word[q.i], type: 'qalqalah', cls: 'qalqalah',
      why: `لم يسمع الفاحص اهتزاز ${unitName(r.path[q.i])} في ${W(r.path_word[q.i])}.` });
    for (const g of r.gemination) if (g.flagged[set]) flags.push({ i: g.i, word: r.path_word[g.i], type: 'gemination', cls: 'gemination',
      why: `لم يسمع الفاحص الشدّة على ${unitName(r.path[g.i])} في ${W(r.path_word[g.i])}.` });
    if (!flags.length) {   // the per-word readout: a word heard otherwise, where no letter was flagged
      const wset = set === 'strict' ? 'strict' : 'general';
      const w = r.words.find((x) => x.flagged[wset]);
      if (w) flags.push({ i: r.path_word.indexOf(w.word), word: w.word, type: 'word', cls: w.class, why: `سمع الفاحص ${W(w.word)} على غير ما في الآية.` });
    }
    if (!flags.length) return { kind: 'same', mistakes: 0, rules: [] };
    flags.sort((a, b) => a.i - b.i);
    return Object.assign({ kind: 'diff', mistakes: flags.length, rules: Array.from(new Set(flags.map((f) => f.cls))) }, flags[0]);
  }

  // ---- lessons: the checker's part of a «دورك» step (called by lesson.html once the learner has recorded) ----
  function after(box, step, herURL, mine) {
    if (!key() || get() === 'off') return;
    box.hidden = false;
    const intro = '<div class="ckhead">الفاحص على هاتفك <span class="beta">تجريبي</span></div>';
    const foot = '<div class="beta">فاحص آلي قد يخطئ، ولا يغني عن المعلّم.</div>';
    if (get() !== 'yes') {
      box.innerHTML = `${intro}<div class="mrow">برنامج ذكاء اصطناعي من Quran Lab يسمع قراءتك على هاتفك، ويكتب ما سمعه.</div>
        <div class="mrow">قد يخطئ، ولا يغني عن معلّم.</div>
        <div class="mrow">يُنزَّل مرة واحدة، نحو ٥٦ ميغابايت، والأفضل عبر Wi-Fi.</div>
        <div class="cmp"><button class="pill" id="ckyes">نزّله وافحص</button><button class="pill" id="ckoff">بأذني فقط</button></div><div class="ckout"></div>`;
      box.querySelector('#ckoff').onclick = () => { put('off'); box.hidden = true; };
      box.querySelector('#ckyes').onclick = () => { put('yes'); box.querySelector('.cmp').remove(); check(box, mine); };
      return;
    }
    box.innerHTML = `${intro}<div class="cmp"><button class="pill" id="ckgo">ماذا سمع الفاحص؟</button></div><div class="ckout"></div>${foot}`;
    box.querySelector('#ckgo').onclick = () => check(box, mine);
  }
  async function check(box, mine) {
    const say = (h) => { box.querySelector('.ckout').innerHTML = h; };
    say('<div class="mrow">يُحمَّل الفاحص…</div>');
    const progress = (got, total) => say(`<div class="mrow">يُنزَّل الفاحص: ${AR(total ? Math.round(got / total * 100) : Math.round(got / 1e6))}${total ? '٪' : ' ميغابايت'}</div>`);
    try { await open(progress); } catch (e) { say('<div class="mrow">تعذّر تنزيل الفاحص. اتصل بالإنترنت وحاول مرة أخرى.</div>'); return; }
    say('<div class="mrow">يسمع…</div>');
    try {
      const take = await hear(await (await fetch(mine)).blob());
      if (!take.text.trim()) { say('<div class="mrow">لم يسمع الفاحص قراءة. أعد التسجيل.</div>'); return; }
      // a word or a phrase is no whole ayah: what was heard, judged against nothing
      say(`<div class="mverdict">هذا ما سمعه الفاحص:</div><div class="ckw q">${arabic(take.decoded).replace(/[<>&]/g, '')}</div>
        <div class="mrow">استمع إلى قراءتها ثم إلى قراءتك، وقارن.</div>`);
    } catch (e) { say('<div class="mrow">تعذّر الفحص في هذا المتصفح. حاول لاحقًا.</div>'); }
  }

  window.TCheck = { after };
  window.TilawaQL = { HEADS, available: () => !!key(), consented: () => get() === 'yes', consent: () => put('yes'),
    client: getClient, open, hear, judge, expected, unitName, arabic, verdict, model: () => model };
  // the model ahead of use: on a page with the checker, once the learner has said yes (never before)
  if (key() && get() === 'yes') setTimeout(() => { open().catch(() => {}); }, 1500);
})();
