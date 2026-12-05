{
const DATA = __DATA__;
const TABLES = __TABLES__;
const AUDIO = '__AUDIO__';
const U = {}; DATA.units.forEach((u) => { U[u.id] = u; });
const C = {}; DATA.chapters.forEach((c, i) => { C[c.id] = c; c.n = i; });
const AR = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
const PARTS = (n) => n === 1 ? 'جزء واحد' : n === 2 ? 'جزآن' : n <= 10 ? AR(n) + ' أجزاء' : AR(n) + ' جزءًا';
const CHAPTERS = (n) => n === 1 ? 'باب واحد' : n === 2 ? 'بابان' : n <= 10 ? AR(n) + ' أبواب' : AR(n) + ' بابًا';
const STEPS = ['تعلّم', 'أمثلة', 'جرّب', 'في الآية'];
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
};
const done = store.get('tilawa-pilot-done', {});
const S = { unit: null, step: 0, ex: 0, items: [], ai: 0, aiAnswered: false, mix: null, mixI: 0, mixScore: 0, mixAnswered: false };
const app = document.getElementById('app');
const player = new Audio();
player.preload = 'auto';
let playingBtn = null, chain = null;

const playIco = '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5v14l11-7z"/></svg>';
const stopIco = '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>';
const micSvg = '<svg class="ico" style="width:18px;height:18px" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';

// ---------- audio ----------
const blobs = {};
function preload(codes) {
  codes.forEach((c) => {
    if (c in blobs) return;
    blobs[c] = '';
    fetch(AUDIO + c + '.mp3').then((r) => (r.ok ? r.blob() : Promise.reject(r.status)))
      .then((b) => { blobs[c] = URL.createObjectURL(b); }).catch(() => { blobs[c] = ''; });
  });
}
function setBtn(btn, on) {
  if (!btn) return;
  btn.classList.toggle('playing', on);
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  const i = btn.querySelector('.ico'); if (i) i.outerHTML = on ? stopIco : playIco;
}
function stopAudio() {
  chain = null;
  try { player.pause(); } catch (e) {}
  if (playingBtn) { setBtn(playingBtn, false); playingBtn = null; }
}
player.addEventListener('ended', () => {
  const next = chain; const b = playingBtn;
  if (next) { chain = null; next(); return; }
  if (b) { setBtn(b, false); playingBtn = null; }
});
function audioHelp(btn) {
  const box = btn && btn.closest('.card');
  if (!box || box.querySelector('.audio-help')) return;
  const p = document.createElement('p');
  p.className = 'note audio-help';
  p.textContent = 'لم يعمل الصوت. إن كان الهاتف على الوضع الصامت فأوقفه وارفع الصوت، ثم جرّب مرة أخرى.';
  box.appendChild(p);
}
function playSrc(src, btn, then) {
  if (playingBtn === btn && !then) { stopAudio(); return; }
  stopAudio(); playingBtn = btn; setBtn(btn, true); chain = then || null;
  player.src = src;
  const fail = () => { stopAudio(); audioHelp(btn); };
  player.onerror = fail;
  try { const p = player.play(); if (p && p.catch) p.catch(fail); } catch (e) { fail(); }
}
const srcOf = (a) => blobs[a.code] || AUDIO + a.code + '.mp3';
function play(a, btn, saidEl) {
  if (saidEl && a.said) { saidEl.innerHTML = a.said; saidEl.hidden = false; }
  playSrc(srcOf(a), btn);
}
function h(html) { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content; }
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const quran = (t) => esc(t).replace(/\{([^}]*)\}/g, '<span class="q">{$1}</span>');
const back = (href, label) => `<a class="icon-btn" href="${href}" aria-label="${label}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></a>`;
function audioRow(list, saidId) {
  return '<div class="row">' + list.filter((a) => a.ok).map((a, i) =>
    `<button type="button" class="btn out sm" data-a="${list.indexOf(a)}" aria-pressed="false">${playIco}${esc(a.label)}</button>`).join('') + '</div>' + `<p class="said q" id="${saidId}" hidden></p>`;
}
function wireAudio(root, list, saidId) {
  preload(list.filter((a) => a.ok).map((a) => a.code));
  root.querySelectorAll('[data-a]').forEach((b) => b.addEventListener('click', () => play(list[+b.dataset.a], b, document.getElementById(saidId))));
}

// ---------- microphone: the learner's own reading, kept only on this phone ----------
const canMic = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder);
const REC = { rec: null, stream: null, url: '', token: 0 };
const MIC_ERR = {
  NotAllowedError: 'لم يُسمح بالميكروفون. اسمح به من إعدادات المتصفح ثم جرّب مرة أخرى.',
  SecurityError: 'لم يُسمح بالميكروفون. اسمح به من إعدادات المتصفح ثم جرّب مرة أخرى.',
  NotFoundError: 'لم يُعثر على ميكروفون في هذا الجهاز.',
  NotReadableError: 'الميكروفون مشغول بتطبيق آخر. أغلقه ثم جرّب مرة أخرى.',
};
function stopMic() {
  REC.token++;
  if (REC.rec && REC.rec.state !== 'inactive') REC.rec.stop();
  else if (REC.stream) { REC.stream.getTracks().forEach((t) => t.stop()); REC.stream = null; }
}
function startMic(btn, onDone) {
  const token = ++REC.token;
  // the raw voice: phone processing would cut held sounds short
  navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }).then((stream) => {
    if (token !== REC.token || !btn.isConnected) { stream.getTracks().forEach((t) => t.stop()); return; }
    const chunks = []; const r = new MediaRecorder(stream);
    REC.rec = r; REC.stream = stream;
    r.ondataavailable = (e) => { if (e.data && e.data.size) chunks.push(e.data); };
    r.onstop = () => {
      stream.getTracks().forEach((t) => t.stop());
      REC.rec = null; REC.stream = null;
      if (!btn.isConnected) return;
      if (REC.url) URL.revokeObjectURL(REC.url);
      REC.url = URL.createObjectURL(new Blob(chunks, { type: r.mimeType || 'audio/mp4' }));
      onDone(REC.url, r.mimeType || 'audio/mp4');
    };
    r.start();
    btn.classList.add('playing'); btn.innerHTML = stopIco + ' يسجّل… اضغط للإيقاف';
  }).catch((err) => {
    if (token !== REC.token) return;
    btn.innerHTML = micSvg + ' جرّب مرة أخرى';
    const p = btn.closest('.card') || btn.parentElement;
    let n = p.querySelector('.mic-err');
    if (!n) { n = document.createElement('p'); n.className = 'note mic-err'; n.style.marginTop = '6px'; p.appendChild(n); }
    n.textContent = MIC_ERR[err && err.name] || 'تعذّر تشغيل الميكروفون في هذا المتصفح.';
    onDone('');
  });
}
window.addEventListener('pagehide', stopMic);
// record, listen back, and compare: hers then yours, one after the other
function micBlock(label, hers) {
  if (!canMic) return '<p class="note">هذا المتصفح لا يتيح التسجيل. افتح الموقع في Safari أو Chrome.</p>';
  return `<div class="row" style="margin-top:8px"><button type="button" class="btn out" data-mic>${micSvg} ${label}</button></div>
    <div class="row" data-after hidden style="margin-top:8px"><button type="button" class="btn out sm" data-micplay aria-pressed="false">${playIco}قراءتك</button>
    ${hers ? `<button type="button" class="btn out sm" data-compare aria-pressed="false">${playIco}قارن بقراءتها</button>` : ''}</div>`;
}
function wireMic(root, hers, after) {
  const b = root.querySelector('[data-mic]');
  if (!b) return;
  const box = root.querySelector('[data-after]'), pb = root.querySelector('[data-micplay]'), cb = root.querySelector('[data-compare]');
  let url = '';
  b.addEventListener('click', () => {
    if (REC.rec) { stopMic(); return; }
    stopAudio();
    startMic(b, (u, type) => {
      url = u; b.classList.remove('playing');
      if (!u) return;
      b.innerHTML = micSvg + ' سجّل مرة أخرى'; box.hidden = false;
      if (after) after(u, type);
    });
  });
  pb.addEventListener('click', () => playSrc(url, pb));
  if (cb) cb.addEventListener('click', () => {
    if (playingBtn === cb) { stopAudio(); return; }
    playSrc(srcOf(hers), cb, () => { setTimeout(() => { if (playingBtn === cb) playSrc(url, cb); }, 500); });
  });
}

// ---------- where the learner stopped ----------
function savePos() { if (S.unit) store.set('tilawa-pos', { unit: S.unit, step: S.step, ex: S.ex, ai: S.ai }); }

function renderHome() {
  const pos = store.get('tilawa-pos', null);
  const cont = pos && U[pos.unit] && !done[pos.unit] ? U[pos.unit] : null;
  app.innerHTML = `<section class="screen">
    <div><div style="font-size:13px;color:var(--muted)">سناء صبحي الحطاب</div><h1>السنية في التلاوة العملية</h1></div>
    <p class="pilot">نسخة تجريبية: ${CHAPTERS(DATA.chapters.length)} من الكتاب في مسار المتعلّم.</p>
    ${cont ? `<a class="cont" href="#u-${cont.id}" data-cont>${playIco}<span><small>تابع من حيث توقّفت</small><b>${esc(cont.title)}، ${STEPS[pos.step] || ''}</b></span></a>` : ''}
    <div class="card"><span class="lab">قبل أن تبدأ: اختبر الصوت</span><div class="row"><button type="button" class="btn out sm" id="snd" aria-pressed="false">${playIco}<span class="q" style="font-size:22px">قُلۡ أَعُوذُ بِرَبِّ ٱلۡفَلَقِ</span></button></div>
      <p class="note" style="margin-top:6px">إن لم تسمع شيئًا فأوقف الوضع الصامت وارفع الصوت.</p></div>
    <ul class="list">${DATA.chapters.map((c) => {
      const n = c.units.filter((u) => done[u]).length;
      return `<li><a href="#ch-${c.id}"><span class="num ${n === c.units.length ? 'done' : ''}">${AR(c.n + 1)}</span><span class="nav-t"><b>${esc(c.title)}</b><small>${PARTS(c.units.length)}، ${n === 0 ? 'لم تبدأ بعد' : n === c.units.length ? 'أنهيتها' : 'أنهيت ' + AR(n)}</small></span></a></li>`;
    }).join('')}</ul>
  </section>`;
  const b = document.getElementById('snd');
  preload(['L3-A2-01-Q']);
  b.addEventListener('click', () => play({ code: 'L3-A2-01-Q' }, b));
  const c = app.querySelector('[data-cont]');
  if (c) c.addEventListener('click', () => { S.unit = pos.unit; S.step = pos.step; S.ex = pos.ex || 0; S.ai = pos.ai || 0; S.items = []; S.resume = true; });
}

function renderChapter(id) {
  const c = C[id];
  app.innerHTML = `<section class="screen">
    <div class="top">${back('#home', 'رجوع إلى الأبواب')}<div class="top-t"><b>${esc(c.title)}</b><span>${PARTS(c.units.length)}، ثم تدريب الباب ونقطة المراجعة</span></div></div>
    <ul class="list">${c.units.map((uid, i) => `<li><a href="#u-${uid}"><span class="num ${done[uid] ? 'done' : ''}">${done[uid] ? '✓' : AR(i + 1)}</span><span class="nav-t"><b>${esc(U[uid].title)}</b><small>تعلّم، أمثلة، جرّب، في الآية</small></span></a></li>`).join('')}
      <li><a href="#mix-${c.id}"><span class="num">${AR(c.units.length + 1)}</span><span class="nav-t"><b>تدريب الباب</b><small>${esc(c.mix)}</small></span></a></li>
      <li><a href="#check-${c.id}"><span class="num">${AR(c.units.length + 2)}</span><span class="nav-t"><b>نقطة المراجعة</b><small>تلاوة واحدة للباب كله</small></span></a></li>
    </ul>
  </section>`;
}

function unitTop(u) {
  const c = C[u.chapter];
  return `<div class="top">${back('#ch-' + c.id, 'رجوع إلى الباب')}<div class="top-t"><b>${esc(u.title)}</b><span>${esc(c.title)}</span></div></div>
  <ol class="steps" aria-label="خطوات هذا الجزء">${STEPS.map((s, i) => `<li class="${i < S.step ? 'done' : i === S.step ? 'now' : ''}"${i === S.step ? ' aria-current="step"' : ''}>${s}</li>`).join('')}</ol>`;
}
const fn = (x) => x.note ? `<p class="fn">من الكتاب: ${quran(x.note)}</p>` : '';
const big = (w) => w.replace(/<[^>]+>/g, '').length > 40 ? 'ctx' : 'big';
function options(it) {
  return it.options.map((o, i) => `<button type="button" class="opt" data-o="${i}">${esc(o)}</button>`).join('');
}
function answer(app, it, b) {
  const ok = +b.dataset.o === it.correct;
  app.querySelectorAll('[data-o]').forEach((o) => { o.disabled = true; if (+o.dataset.o === it.correct) o.classList.add('right'); });
  if (!ok) b.classList.add('wrong');
  const ex = app.querySelector('#explain');
  ex.innerHTML = (ok ? '<b>صحيح.</b> ' : '<b>ليس كذلك.</b> ') + 'من الكتاب: ' + quran(it.explain) + (it.note ? '<br>' + quran(it.note) : '');
  ex.hidden = false;
  return ok;
}

function renderUnit() {
  const u = U[S.unit];
  stopAudio(); stopMic();
  if (!S.items.length) S.items = u.ayah.slice();
  let body = '';
  if (S.step === 0) {
    const k = u.learn.key;
    let key = '';
    if (k.marks) {
      key = `<ul class="marks">${k.marks.map((m) => `<li><span class="mk q" aria-hidden="true"><span>${esc(m.mark.replace(/ـ/g, ''))}</span></span><span>${esc(m.ruling)}</span></li>`).join('')}</ul>`;
    } else {
      const txt = k.glyphs.length > 12;
      key = `<div class="glyphs ${txt ? 'txt' : 'q'}">${esc(k.glyphs)}</div><div class="say">${esc(k.say)} <span class="tag">${k.tag}</span></div>
        <div class="cases">${k.cases.map((x) => `<div class="case"><small>${esc(x.label)}</small><span class="q">${x.word}</span>${x.form ? `<small>← <span class="q" style="font-size:24px">${esc(x.form)}</span></small>` : ''}</div>`).join('')}</div>`;
    }
    body = `<div class="card book"><span class="lab">من الكتاب</span>${u.learn.quote.map((p) => `<p>${quran(p)}</p>`).join('')}</div>
      <div class="card key">${key}</div>
      <div class="end"><button class="btn pri" data-next>التالي: أمثلة من الكتاب</button></div>`;
  } else if (S.step === 1) {
    const e = u.examples[S.ex], n = u.examples.length;
    let main = '';
    if (e.kind === 'mark') {
      main = `<div class="mk lg q" aria-hidden="true"><span>${esc(e.mark.replace(/ـ/g, ''))}</span></div><p class="ctx q">${e.word}</p><div class="good">${quran(e.ruling)}</div>`;
    } else if (e.kind === 'sakt') {
      main = `<p class="ctx q" style="text-align:center">${e.word}</p>
        <div class="cases"><div class="case"><small>وصلًا: سكتة دون نفس <span class="tag">2</span></small><span class="q">${esc(e.form)}</span></div>
        <div class="case"><small>وقفًا: تُلغى السكتة</small>${(() => { const [w, ...rest] = e.form2.split(/(?=بزمن)/); return `<span class="q">${esc(w.trim())}</span><small style="text-align:center">${esc(rest.join('').replace(/\s*\/\s*/g, '، '))}</small>`; })()}</div></div>`;
    } else if (e.kind === 'haraka') {
      main = `<p class="big q">${e.word}</p><div class="form"><span class="lab">${esc(e.say)}</span>${e.form ? `<span class="q">${esc(e.form)}</span>` : ''}<span class="tag">${e.tag}</span></div>`;
    } else {
      main = `<p class="big q">${e.word}</p>` + (e.form ? `<div class="form"><span class="lab">تُقرأ وقفًا</span><span class="q">${esc(e.form)}</span><span class="tag">+1</span><span class="lab">${esc(e.quality)}</span></div>`
        : `<div class="form"><span class="lab">الحرف الأحمر: ${esc(e.quality)}</span><span class="tag">+1</span></div>`);
    }
    body = `<div class="card"><div class="ex-head"><span class="lab">${esc(e.label)}</span><span class="counter">المثال ${AR(S.ex + 1)} من ${AR(n)}</span></div>${main}${fn(e)}</div>
      <div class="card"><span class="lab">بصوت المؤلّفة</span>${audioRow(e.audio, 'ex-said')}</div>
      ${TABLES[u.id] ? `<details class="ref card"><summary>الجدول كما في الكتاب</summary><div class="tbl">${TABLES[u.id]}</div></details>` : ''}
      <div class="end"><div class="row"><button class="btn out" data-prev ${S.ex === 0 ? 'disabled' : ''}>السابق</button><button class="btn pri" style="flex:1;width:auto" data-exnext>${S.ex === n - 1 ? 'التالي: جرّب' : 'التالي'}</button></div></div>`;
  } else if (S.step === 2) {
    const e = u.examples[u.try.example], a = e.audio.find((x) => x.ok);
    body = `<div class="card"><span class="lab">اقرأ كما تقرأ المؤلّفة</span><p class="${e.kind === 'mark' || e.kind === 'sakt' ? 'ctx' : 'big'} q">${e.word}</p>${fn(e)}</div>
      <div class="card"><span class="lab">١. استمع إليها</span>${audioRow(a ? [a] : [], 'try-said')}</div>
      <div class="card"><span class="lab">٢. اقرأ أنت، ثم قارن</span>${micBlock('دورك: اقرأ', a)}
        <div class="self" data-self hidden><b>قارن قراءتك بقراءتها، وبما في الكتاب:</b><span class="book-q">${quran(u.try.book)}</span></div></div>
      <div class="end"><button class="btn pri" data-next>التالي: في الآية</button></div>`;
  } else {
    const items = S.items, it = items[S.ai];
    body = `<div class="card"><div class="ex-head"><span class="lab">١. اعرف قبل أن تقرأ</span><span class="counter">${AR(S.ai + 1)} من ${AR(items.length)}</span></div>
        <p class="${big(it.word)} q">${it.word}</p><p class="msg" style="margin:8px 0">${esc(it.q)}</p><div class="opts">${options(it)}</div>
        <div class="good" id="explain" hidden aria-live="polite" style="margin-top:8px"></div></div>
      <div class="card" id="layer2" hidden><span class="lab">٢. استمع إليها، ثم اقرأ وقارن</span>
        ${audioRow([it.audio].concat(it.audio2 ? [it.audio2] : []), 'ay-said')}
        ${micBlock('دورك: اقرأ', it.audio && it.audio.ok ? it.audio : null)}</div>
      <div class="end"><button class="btn pri" data-ainext hidden>${S.ai === items.length - 1 ? 'أنهيت هذا الجزء' : 'التالي'}</button>
        <p class="note">٣. في نهاية الباب: نقطة المراجعة</p></div>`;
  }
  app.innerHTML = `<section class="screen">${unitTop(u)}${body}</section>`;
  wire(u);
  savePos();
  window.scrollTo(0, 0);
}

function wire(u) {
  const q = (s) => app.querySelector(s);
  app.querySelectorAll('[data-next]').forEach((b) => b.addEventListener('click', () => { S.step++; S.ex = 0; S.ai = 0; S.items = []; renderUnit(); }));
  if (S.step === 1) {
    wireAudio(app, u.examples[S.ex].audio, 'ex-said');
    q('[data-prev]').addEventListener('click', () => { if (S.ex > 0) { S.ex--; renderUnit(); } });
    q('[data-exnext]').addEventListener('click', () => { if (S.ex < u.examples.length - 1) S.ex++; else S.step = 2; renderUnit(); });
  }
  if (S.step === 2) {
    const e = u.examples[u.try.example], a = e.audio.find((x) => x.ok);
    wireAudio(app, a ? [a] : [], 'try-said');
    wireMic(app, a, () => { q('[data-self]').hidden = false; });
  }
  if (S.step === 3) {
    const it = S.items[S.ai];
    S.aiAnswered = false;
    wireAudio(app, [it.audio].concat(it.audio2 ? [it.audio2] : []), 'ay-said');
    wireMic(app, it.audio && it.audio.ok ? it.audio : null);
    app.querySelectorAll('[data-o]').forEach((b) => b.addEventListener('click', () => {
      if (S.aiAnswered) return; S.aiAnswered = true;
      const ok = answer(app, it, b);
      // a wrong answer comes back once at the end of this part
      if (!ok && !it._again) S.items.push(Object.assign({}, it, { _again: true }));
      q('#layer2').hidden = false; const nx = q('[data-ainext]'); nx.hidden = false;
      nx.textContent = S.ai === S.items.length - 1 ? 'أنهيت هذا الجزء' : 'التالي';
    }));
    q('[data-ainext]').addEventListener('click', () => {
      if (S.ai < S.items.length - 1) { S.ai++; renderUnit(); }
      else { done[u.id] = true; store.set('tilawa-pilot-done', done); store.set('tilawa-pos', null); S.items = []; location.hash = '#ch-' + u.chapter; }
    });
  }
}

// ---------- chapter drill: every question of the chapter, mixed; last time's mistakes first ----------
const keyOf = (it) => it.word.replace(/<[^>]+>/g, '') + '|' + it.q;
function mixItems(id) {
  const c = C[id], seen = new Set(), all = [];
  c.units.forEach((uid) => U[uid].quiz.forEach((it) => { const k = keyOf(it); if (!seen.has(k)) { seen.add(k); all.push(it); } }));
  // take from each part in turn, so the drill covers the whole chapter (the build has mixed each part's order)
  const per = c.units.map((uid) => all.filter((it) => U[uid].quiz.some((x) => keyOf(x) === keyOf(it))));
  const picked = [];
  for (let i = 0; picked.length < 8 && per.some((p) => i < p.length); i++) per.forEach((p) => { if (i < p.length && picked.length < 8) picked.push(p[i]); });
  const wrong = store.get('tilawa-wrong-' + id, []);
  const first = all.filter((it) => wrong.includes(keyOf(it)));
  const rest = picked.filter((it) => !first.includes(it));
  return first.concat(rest).slice(0, Math.max(8, first.length));
}
function renderMix(id) {
  const c = C[id];
  if (!S.mix) { S.mix = mixItems(id); S.mixWrong = []; }
  const items = S.mix;
  stopAudio();
  const top = (sub) => `<div class="top">${back('#ch-' + id, 'رجوع إلى الباب')}<div class="top-t"><b>تدريب الباب</b><span>${sub}</span></div></div>`;
  if (S.mixI >= items.length) {
    store.set('tilawa-wrong-' + id, S.mixWrong);
    app.innerHTML = `<section class="screen">${top(esc(c.title))}
      <div class="card" style="text-align:center"><h2>${AR(S.mixScore)} من ${AR(items.length)}</h2><p class="msg">${S.mixWrong.length ? 'ما أخطأت فيه يبدأ به التدريب في المرة القادمة.' : 'أجبت عن كل الأسئلة إجابة صحيحة.'}</p></div>
      <div class="end"><a class="btn pri" href="#check-${id}">إلى نقطة المراجعة</a><button class="btn ghost" data-again>أعد التدريب</button></div></section>`;
    app.querySelector('[data-again]').addEventListener('click', () => { S.mix = null; S.mixI = 0; S.mixScore = 0; renderMix(id); });
    return;
  }
  const it = items[S.mixI];
  app.innerHTML = `<section class="screen">${top(esc(c.mix))}
    <div class="card"><div class="ex-head"><span class="lab">${esc(c.title)}</span><span class="counter">${AR(S.mixI + 1)} من ${AR(items.length)}</span></div>
    <p class="${big(it.word)} q">${it.word}</p><p class="msg" style="margin:8px 0">${esc(it.q)}</p>
    <div class="opts">${options(it)}</div><div class="good" id="explain" hidden aria-live="polite" style="margin-top:8px"></div></div>
    <div class="end"><button class="btn pri" data-mixnext hidden>التالي</button></div></section>`;
  S.mixAnswered = false;
  app.querySelectorAll('[data-o]').forEach((b) => b.addEventListener('click', () => {
    if (S.mixAnswered) return; S.mixAnswered = true;
    if (answer(app, it, b)) S.mixScore++; else S.mixWrong.push(keyOf(it));
    app.querySelector('[data-mixnext]').hidden = false;
  }));
  app.querySelector('[data-mixnext]').addEventListener('click', () => { S.mixI++; renderMix(id); });
}

function renderCheck(id) {
  const c = C[id];
  const two = /الآيتان/.test(c.check.ref);
  app.innerHTML = `<section class="screen"><div class="top">${back('#ch-' + id, 'رجوع إلى الباب')}<div class="top-t"><b>نقطة المراجعة</b><span>${esc(c.check.ref)}</span></div></div>
    <p class="msg">${two ? 'اقرأ الآيتين' : 'اقرأ الآية'} مرة واحدة، وطبّق فيها ما تعلّمته في هذا الباب.</p>
    <div class="card"><p class="ctx q">${esc(c.check.text)}</p></div>
    <div class="card">${micBlock('سجّل التلاوة', null)}
      <div data-keep hidden style="margin-top:10px"><a class="btn out sm" data-dl download>احفظ التسجيل على هاتفك</a>
      <p class="note" style="margin-top:6px">إرسال التلاوة إلى المؤلّفة من الموقع لم يُبنَ بعد. تسجيلك يبقى على هاتفك ولا يُرفع إلى أي مكان.</p></div></div>
  </section>`;
  wireMic(app, null, (u, type) => {
    const k = app.querySelector('[data-keep]'), a = app.querySelector('[data-dl]');
    a.href = u; a.download = 'tilawa-' + id + (/mp4|m4a|aac/.test(type) ? '.m4a' : /ogg/.test(type) ? '.ogg' : '.webm'); k.hidden = false;
  });
}

function route() {
  const hsh = location.hash.slice(1) || 'home';
  stopAudio(); stopMic();
  if (hsh.startsWith('ch-') && C[hsh.slice(3)]) renderChapter(hsh.slice(3));
  else if (hsh.startsWith('u-') && U[hsh.slice(2)]) {
    if (S.resume) S.resume = false;
    else if (S.unit !== hsh.slice(2)) { S.unit = hsh.slice(2); S.step = 0; S.ex = 0; S.ai = 0; S.items = []; }
    if (S.step === 3 && S.ai > 0 && !S.items.length) { S.items = U[S.unit].ayah.slice(); if (S.ai >= S.items.length) S.ai = 0; }
    renderUnit();
  }
  else if (hsh.startsWith('mix-') && C[hsh.slice(4)]) { S.mix = null; S.mixI = 0; S.mixScore = 0; renderMix(hsh.slice(4)); }
  else if (hsh.startsWith('check-') && C[hsh.slice(6)]) renderCheck(hsh.slice(6));
  else renderHome();
  window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route);
route();
}
