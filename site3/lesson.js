const ALL = __CHAPTERS__;
const AUDIO = '__AUDIO__';
const AYAT = __AYAT__;   // 'sura:ayah' -> the Uthmani text (quran-json), for the cards' ayah view
const [HID, HSTEP] = location.hash.slice(1).split('/');   // lesson.html#<chapter> or #<chapter>/<step> (to continue)
const CID = ALL[HID] ? HID : Object.keys(ALL)[0];
const C = ALL[CID], PRACTICE = HSTEP === 'p';   // «تمرّن»: lesson.html#<chapter>/p plays the chapter's questions again
const STEPS = PRACTICE ? C.steps.filter((s) => s.t === 'judge').concat(C.steps.filter((s) => s.t === 'end')) : C.steps;
const app = document.getElementById('app');
const START = STEPS.findIndex((s) => !['chapter', 'cover'].includes(s.t));
const N = STEPS.length - START - 1; // beads on the thread: every lesson step before the end
let i = HSTEP && STEPS[+HSTEP] ? +HSTEP : 0, li = 0, score = 0, asked = 0, mine = '', guessed = null, more = 0;
const PLAY = '<svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 6.2v11.6a1 1 0 0 0 1.5.86l9.3-5.8a1 1 0 0 0 0-1.72L10 5.34a1 1 0 0 0-1.5.86z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const STOP = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 8.5A1.5 1.5 0 0 1 8.5 7h7A1.5 1.5 0 0 1 17 8.5v7a1.5 1.5 0 0 1-1.5 1.5h-7A1.5 1.5 0 0 1 7 15.5z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const MIC = '<svg width="36" height="36" viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 6a2.5 2.5 0 0 1 5 0v5a2.5 2.5 0 0 1-5 0zM6 11a6 6 0 0 0 12 0M12 17v3.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const PREV = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M5.5 12h13M14 7.5l4.5 4.5-4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const NEXT = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M18.5 12h-13M10 7.5L5.5 12l4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const COLORS = ['#F0B12E', '#A8231D', '#1F6B6F', '#FBF3E2'];
const AR = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);

// ---- audio: one player, a list plays in turn; hooks run when it starts and stops ----
const player = new Audio(); player.preload = 'auto';
let cur = null, queue = [], onStop = null;
function stopAll() {
  queue = []; try { player.pause(); } catch (e) {}
  if (cur) { cur.classList.remove('on'); cur.innerHTML = cur.dataset.label || PLAY; cur = null; }
  if (onStop) { const f = onStop; onStop = null; f(); }
}
function playList(srcs, btn, start, end) {
  if (cur === btn) { stopAll(); return; }
  stopAll(); cur = btn; btn.classList.add('on'); btn.innerHTML = btn.dataset.label ? STOP + ' إيقاف' : STOP; queue = srcs.slice();
  if (start) start(); onStop = end || null; next();
}
function next() { const s = queue.shift(); if (!s) { stopAll(); return; } player.src = s; const p = player.play(); if (p && p.catch) p.catch(() => stopAll()); }
player.addEventListener('ended', () => { if (queue.length) setTimeout(next, 500); else stopAll(); });
player.addEventListener('error', () => stopAll());
const her = (c) => AUDIO + c + '.mp3';
const voice = (c) => /^MN-/.test(c) ? 'بصوت المنشاوي' : 'بصوت المؤلّفة';   // MN-: al-Minshawi's new cut in place of her temporary recording

// ---- deferred 1: a soft click and a short vibration, off unless turned on in the index ----
let FX = false; try { FX = localStorage.getItem('tilawa-fx') === '1'; } catch (e) {}
let actx = null;
function fx(kind) {
  if (!FX) return;
  try { if (navigator.vibrate) navigator.vibrate(kind === 'no' ? [18, 50, 18] : 22); } catch (e) {}
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    const o = actx.createOscillator(), g = actx.createGain(), t = actx.currentTime;
    o.frequency.value = kind === 'no' ? 330 : kind === 'yes' ? 880 : 660; o.type = 'sine';
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.18, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.12);
    o.connect(g).connect(actx.destination); o.start(t); o.stop(t + 0.14);
  } catch (e) {}
}

// ---- deferred 3: a first automatic check. It measures only how long the reading lasts, against hers ----
async function speechSpan(url) {
  const ab = await (await fetch(url)).arrayBuffer();
  actx = actx || new (window.AudioContext || window.webkitAudioContext)();
  const buf = await new Promise((ok, no) => { const p = actx.decodeAudioData(ab, ok, no); if (p && p.then) p.then(ok, no); });
  const d = buf.getChannelData(0), hop = Math.round(buf.sampleRate * 0.01), rms = [];
  for (let k = 0; k + hop <= d.length; k += hop) { let e = 0; for (let j = k; j < k + hop; j++) e += d[j] * d[j]; rms.push(Math.sqrt(e / hop)); }
  const peak = Math.max(...rms), thr = peak * 0.0316; // 30 dB under the loudest moment
  const a = rms.findIndex((v) => v > thr), b = rms.length - 1 - [...rms].reverse().findIndex((v) => v > thr);
  return a < 0 ? 0 : (b - a + 1) * 0.01;
}
const sec = (x) => AR(x.toFixed(1).replace('.', '٫'));

// ---- microphone: the voice stays on this phone ----
let R = null;
function record(btn, onDone) {
  if (R) { R.stop(); return; }
  stopAll();
  if (!(navigator.mediaDevices && window.MediaRecorder)) { onDone(''); return; }
  navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }).then((st) => {
    const ch = [], r = new MediaRecorder(st); R = r;
    r.ondataavailable = (e) => { if (e.data && e.data.size) ch.push(e.data); };
    r.onstop = () => { st.getTracks().forEach((t) => t.stop()); R = null; btn.classList.remove('on'); btn.innerHTML = MIC; onDone(URL.createObjectURL(new Blob(ch, { type: r.mimeType || 'audio/mp4' }))); };
    r.start(); btn.classList.add('on'); btn.innerHTML = STOP;
  }).catch(() => onDone(''));
}

const thread = () => C.sumP3 && N > 24 ? `<div class="thread bar"><i style="width:${Math.round(Math.max(0, i - START) / N * 100)}%"></i></div>` : `<div class="thread">${Array.from({ length: N }, (_, k) => `<b class="${k < i - START ? 'on' : ''}"></b>${k < N - 1 ? '<i></i>' : ''}`).join('')}</div>`;
// Beads on the cards (live since 5 Dec, Dr. Ayman's yes): her stated time as beads, one per haraka, half for «بعض حركة»,
// crossed for «لا تلفظ», read from «بزمن=» in the card's label and, on press, its caption.
const TIMES = (t) => {
  const txt = (t || '').replace(/<[^>]+>/g, ''), n = [];
  for (const m of txt.matchAll(/بزمن\s*=\s*((?:(?!بزمن)[^،.:؛·])*)/g)) {
    const p = m[1].trim(), d = p.match(/^([0-9٠-٩]+)\s*حركات/);
    const k = d ? +d[1].replace(/[٠-٩]/g, (c) => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)) : /^حركتان/.test(p) ? 2
      : /^حركة\s*(واحدة)?\s*(\+|و)\s*بعض\s*حركة/.test(p) ? 1.5 : /^حركة/.test(p) ? 1 : 0;
    if (k) n.push(k);
  }
  return { n, x: /لا\s?تُ?لفظ/.test(txt) };
};
const cardBeads = (t, shown) => {
  const { n, x } = TIMES(t);
  if (!n.length && !x) return '';
  return `<div class="cbeads">${n.map((k) => `<span class="grp">${beads(k, shown)}</span>`).join('')}${x ? `<span class="grp"><span class="bead x${shown ? ' in' : ''}"></span></span>` : ''}</div>`;
};
const beads = (n, shown) => { let h = ''; for (let k = 0; k < Math.floor(n); k++) h += `<span class="bead${shown ? ' in' : ''}"></span>`; if (n % 1) h += `<span class="bead half${shown ? ' in' : ''}"></span>`; return h; };
function burst(el) {
  if (!el) return; const r = el.getBoundingClientRect();
  for (let k = 0; k < 26; k++) {
    const s = document.createElement('span'); s.className = 'spark'; s.style.background = COLORS[k % 4];
    const a = Math.random() * Math.PI * 2, d = 60 + Math.random() * 100;
    s.style.left = r.left + r.width / 2 + 'px'; s.style.top = r.top + r.height / 2 + 'px';
    s.style.setProperty('--dx', Math.cos(a) * d + 'px'); s.style.setProperty('--dy', Math.sin(a) * d + 'px');
    document.body.appendChild(s); setTimeout(() => s.remove(), 1000);
  }
}
const layer = (mid, foot) => `<div class="layer fade">${thread()}<div class="mid">${mid}</div><div class="foot">${foot}</div></div>`;
const nextBtn = (label = 'التالي', show = false) => `<button class="next${show ? ' show' : ''}" id="nx">${label}</button>`;
const hearBtn = (code, label, hidden) => `<div class="hear"${hidden ? ' id="hear" style="visibility:hidden"' : ''}><button class="play" data-p="${code}" aria-label="استمع">${PLAY}</button>${label}</div>`;
const pills = (clips) => `<div class="cmp">${clips.map((a) => `<button class="pill" data-p="${a.code}" data-mode="${a.mode || ''}" data-label="1">${PLAY} ${a.label}</button>`).join('')}</div>`;
const book = (q) => q ? `<p class="book"><b>من الكتاب: </b>${q}</p>` : '';
// the card's word in its ayah (underlined, not red), the ayat around it, and three sounds: al-Minshawi reads the whole
// ayah, then the learner, then the same rule in another ayah (ADOPT_PLAN P2)
const ayNum = (n) => `<span class="an">${AR(n)}</span>`;
function ayahView(ay) {
  if (!ay) return '';
  // only the card's ayah, or its two ayat when the words run across two; the card's words underlined
  const nums = Array.from({ length: ay.n || 1 }, (_, k) => ay.a + k);
  let toks = [];
  nums.forEach((a) => { toks = toks.concat(AYAT[ay.s + ':' + a].split(' ').map((w) => ({ w }))); toks.push({ end: a }); });
  let k = 0;   // word index, not counting the ayah numbers
  const html = toks.map((t) => {
    if (t.end) return ayNum(t.end);
    const u = ay.w && k >= ay.w[0] && k < ay.w[1]; k++;
    return u ? `<span class="u">${t.w}</span>` : t.w;
  }).join(' ');
  return `<details class="ayd"><summary>في آيتها</summary>
    <div class="ayctx q">${html}</div>
    <div class="aybtn">${ay.au ? `<button class="pill" data-u="${ay.au.join('|')}" data-label="1">${PLAY} المنشاوي: ${ay.au.length > 1 ? 'الآيتان كاملتان' : 'الآية كاملة'}</button>` : ''}
      <button class="pill" id="aymic" data-label="1">${MIC} دورك: اقرأ ${(ay.n || 1) > 1 ? 'الآيتين' : 'الآية'}</button>
      <button class="pill" data-p="mine" id="aymine" data-label="1" hidden>${PLAY} قراءتك</button>
      ${ay.alt ? `<button class="pill" data-p="${ay.alt.code}" data-label="1">${PLAY} القاعدة نفسها في آية أخرى: <span class="q">${ay.alt.word}</span></button>` : ''}</div></details>`;
}


function render() {
  stopAll(); if (R) R.stop();
  const s = STEPS[i];
  try {   // where the learner is, for «تابع من حيث وقفت» on the index; a finished chapter is no longer «where they stopped»
    if (s.t === 'end' && !C.isReview) { const l = JSON.parse(localStorage.getItem('tilawa-last') || 'null'); if (l && l.id === CID) localStorage.removeItem('tilawa-last'); }
    else if (i >= START && !PRACTICE && !C.isReview) localStorage.setItem('tilawa-last', JSON.stringify({ id: CID, i, k: i - START + 1, n: N }));
  } catch (e) {}
  app.classList.toggle('arch', !['cover', 'chapter', 'end'].includes(s.t));
  app.classList.toggle('chap', s.t === 'chapter');
  app.classList.toggle('fin', s.t === 'end');
  app.style.backgroundImage = s.t === 'end' && C.endImg ? `url(${C.endImg})` : ''; // each chapter may end on its own scene
  let h = '';
  if (s.t === 'chapter') h = `<div class="layer fade" style="padding-bottom:28px"><div class="mid" style="justify-content:flex-end;gap:6px;padding-bottom:18px">
      <div class="tag" style="color:var(--saffron)">سناء صبحي الحطاب</div><div class="title">السنية في<br>التلاوة العملية</div><div class="cap">${C.title}</div></div>
      <div class="foot" style="height:auto">${nextBtn('افتح الباب', true)}<a class="again" href="./">إلى الفهرس</a></div></div>`;
  // msimg (batch 3, preview only): a band from an old Kufic leaf at the top of the chapter's opening (C.ms; Dr. Ayman: «هذه استثناء»)
  if (s.t === 'cover') h = `${C.ms ? `<div class="msband" style="background-image:url(${C.ms})"></div>` : ''}<div class="layer fade"><div class="mid" style="justify-content:flex-start;padding-top:24vh;gap:10px;align-items:flex-start;text-align:right">
      <div class="tag" style="color:var(--saffron)">الباب</div><div class="title">${C.title.replace(' ', '<br>')}</div></div>
      <div class="foot">${nextBtn('ابدأ', true)}</div></div>
      <div class="lens away" id="lens" style="top:62%;left:38%"><div class="glass${s.mark ? ' gmark' : ''}"><span class="q">${s.focus}</span></div></div>`;
  if (s.t === 'learn') h = layer(`<div class="tag">${s.tag}</div>
      <div class="slip"><div class="glyphs q">${s.glyphs}</div><div class="names">${s.names.map((x) => `<span>${x}</span>`).join('')}</div></div>${book(s.quote)}`, nextBtn('التالي', true));
  if (s.t === 'letters') h = layer(`<div class="tag">حرف فوقه سكون</div>
      <div class="slip lt"><div class="row shake"><span class="ls">${s.shake.split(' ').map((x) => `<b class="r">${x}</b>`).join('')}</span><span class="lsay">${s.sayShake}</span></div>
        <div class="row"><span class="ls rest">${s.rest}</span><span class="lsay">${s.sayRest}</span></div></div>
      <div class="beads">${beads(1.5, true)}</div><div class="cap">حركة + بعض حركة، في الحالتين</div>${book(s.quote)}`, nextBtn('التالي', true));
  if (s.t === 'join' || s.t === 'stop') {
    const stop = s.t === 'stop';
    h = layer(`<div class="tag">${stop ? 'والآن قِف عليها' : 'صِل الكلمتين'}</div>
      <div class="slip"><div class="words" id="wd"><div class="line"><span class="w q first">${s.first}</span><span class="gap"></span><span class="w q second">${s.second}</span></div><div class="alt ${stop ? 's' : 'j'}"><span class="w q">${stop ? s.stopRed : s.joinedRed}</span></div></div></div>
      <div class="beads" id="bd">${beads(stop ? 1.5 : 1)}</div><div class="cap" id="cap"></div>
      ${hearBtn(stop ? s.waqf : s.wasl, voice(stop ? s.waqf : s.wasl), true)}
      ${!stop && s.minsh ? `<div class="hear minsh" id="minsh" style="visibility:hidden"><button class="play" data-u="${s.minsh}" aria-label="استمع إلى المنشاوي">${PLAY}</button>المنشاوي: الآية كاملة <span class="beta">تجريبي</span></div>` : ''}`,
      `<button class="act" id="act">${stop ? 'قِف' : 'صِل'}</button>${nextBtn()}`);
  }
  if (s.t === 'shake') h = layer(`<div class="tag">قِف عليها، وانظر إلى الحرف الأحمر</div>
      <div class="slip"><div class="words" id="wd"><div class="line"><span class="w q first">${s.word}</span></div><div class="alt s ${s.shakes ? 'shake' : 'still'}"><span class="w q">${s.stopRed}</span></div></div></div>
      <div class="beads" id="bd">${beads(1.5)}</div><div class="cap" id="cap"></div>
      ${hearBtn(s.code, voice(s.code), true)}`, `<button class="act" id="act">قِف</button>${nextBtn()}`);
  if (s.t === 'listen' || s.t === 'pick') {
    const it = s.items[li], pick = s.t === 'pick';
    h = layer(`<div class="tag">${pick ? 'اسمع: يهتزّ أم يثبت؟' : 'اسمع: وصلت أم وقفت؟'}</div>
      <div class="dots">${s.items.map((_, k) => `<i class="${k <= li ? 'on' : ''}"></i>`).join('')}</div>
      <div class="slip"><div class="words" style="height:100px"><span class="w q">${it.word}</span></div><div id="said"></div></div>
      ${hearBtn(it.code, 'استمع إليها')}
      <div class="tiles">${pick
        ? `<button class="tile" data-ans="1"><span class="lab">يهتزّ</span><span class="mini shake"><b>ق</b></span><small>في مخرجه</small></button><button class="tile" data-ans="0"><span class="lab">يثبت</span><span class="mini"><b>ع</b></span><small>في مخرجه</small></button>`
        : `<button class="tile" data-ans="0"><span class="lab">وصلت</span><span class="beads">${beads(1, true)}</span></button><button class="tile" data-ans="1"><span class="lab">وقفت</span><span class="beads">${beads(1.5, true)}</span></button>`}</div>
      <div class="cap" id="cap"></div>`, nextBtn());
  }
  if (s.t === 'marks') h = layer(`<div class="tag">إشارات الوقف</div>
      <div class="slip marklist">${s.marks.map((m) => `<div><span class="mk q"><span>${m.mark}</span></span><span>${m.ruling}</span></div>`).join('')}</div>${book(s.quote)}`, nextBtn('التالي', true));
  if (s.t === 'mark') h = layer(`<div class="tag">${s.ruling}</div>
      <div class="slip ay"><div class="mkbig q"><span>${s.mark}</span></div><div class="ayah q" id="ay"><span class="pre">${s.pre}</span><span class="post">${s.post}</span></div></div>
      ${pills(s.clips)}${book(s.note)}`, nextBtn('التالي', true));
  if (s.t === 'sakt') h = layer(`<div class="tag">السّكت: سكتة دون نفس</div>
      <div class="slip ay"><div class="ayah q" id="ay"><span class="pre">${s.pre}</span><span class="sgap" id="gap">${beads(2)}</span><span class="post">${s.post}</span></div></div>
      <div class="cap" id="cap"></div><div id="after" style="visibility:hidden">${pills(s.clips)}</div>${book(s.quote)}`,
      `<button class="act" id="act">صِل</button>${nextBtn()}`);
  if (s.t === 'mq') {
    const it = s.items[li];
    h = layer(`<div class="tag">${it.q}</div>
      <div class="dots">${s.items.map((_, k) => `<i class="${k <= li ? 'on' : ''}"></i>`).join('')}</div>
      <div class="slip ay"><div class="ayah q">${it.word}</div></div>
      <div class="olist">${it.options.map((o, k) => `<button class="opt" data-k="${k}">${o}</button>`).join('')}</div>
      <div class="cap" id="cap"></div>`, nextBtn());
  }
  if (s.t === 'rows') {
    const it = s.items[li];
    h = layer(`<div class="tag">${s.tag}</div>
      ${s.items.length > 1 ? `<div class="dots">${s.items.map((_, k) => `<i class="${k <= li ? 'on' : ''}"></i>`).join('')}</div>` : ''}
      <div class="slip rw">${it.label ? `<div class="rlab">${it.label}</div>${cardBeads(it.label, true)}` : ''}<div class="words long"><span class="w q" id="rw">${it.word}</span></div><div class="rcap" id="rcap"></div><div id="cb"></div></div>
      <div class="acts">${it.acts.map((a, k) => `<button class="act2" data-k="${k}">${a.code ? PLAY + ' ' : ''}${a.label}</button>`).join('')}</div>
      <div id="said"></div>${ayahView(it.ay)}
      ${s.quote.length ? `<details class="bookd"${li === 0 ? ' open' : ''}><summary>من الكتاب</summary>${s.quote.map((q) => `<p>${q}</p>`).join('')}</details>` : ''}`, nextBtn());
  }
  if (s.t === 'hear' || s.t === 'verdict') {
    const it = s.items[li], v = s.t === 'verdict';
    h = layer(`<div class="tag">${v ? 'اسمع: تُفخّم أم تُرقّق؟' : 'اسمع: أيّها قرأت؟'}</div>
      <div class="dots">${s.items.map((_, k) => `<i class="${k <= li ? 'on' : ''}"></i>`).join('')}</div>
      ${v ? `<div class="slip"><div class="words long"><span class="w q">${it.word}</span></div></div>` : ''}
      ${hearBtn(it.code, 'استمع إليها')}
      <div class="${v ? 'tiles' : 'olist'}">${v
        ? `<button class="tile" data-ans="1"><span class="lab">تُفخّم</span><small>تسمين الحرف</small></button><button class="tile" data-ans="0"><span class="lab">تُرقّق</span><small>تنحيف الحرف</small></button>`
        : it.options.map((o, k) => `<button class="opt q formopt" data-k="${k}">${o}</button>`).join('')}</div>
      <div id="said"></div><div class="cap" id="cap"></div>`, nextBtn());
  }
  // P6 (batch 3), review only: «كم زمن لفظ الأحمر؟» answered in beads, the answer from her caption on the card
  if (s.t === 'time') {
    const it = s.items[li];
    h = layer(`<div class="tag">${it.act}: كم زمن لفظ الأحمر؟</div>
      <div class="slip"><div class="words long"><span class="w q">${it.word}</span></div></div>
      ${hearBtn(it.code, 'استمع إليها')}
      <div class="olist" style="flex-direction:row;display:flex;gap:8px">${it.opts.map((n, k) => `<button class="opt" data-k="${k}" style="flex:1;padding:12px 4px"><span class="beads" style="transform:scale(.8)">${beads(n, true)}</span></button>`).join('')}</div>
      <div id="said"></div><div class="cap" id="cap"></div>`, nextBtn());
  }
  if (s.t === 'say') h = layer(`<div class="tag">${s.tag}</div>
      <div class="slip"><div class="words ${s.long ? 'long' : ''}"><span class="w q">${s.word}</span></div></div>
      ${hearBtn(s.code, 'اسمعها أولًا')}
      <button class="mic" id="mic" aria-label="سجّل">${MIC}</button>
      <div class="cmp" id="cmp" hidden><button class="pill" data-p="mine" data-label="1">${PLAY} قراءتك</button><button class="pill" data-p="both" data-label="1">${PLAY} هي ثم أنت</button></div>
      <div class="small" id="cap">اضغط، اقرأ، ثم اضغط مرة أخرى</div>
      <div class="slip meter" id="meter" hidden></div>${C.checker ? '<div class="slip meter ck" id="ck" hidden></div>' : ''}`, nextBtn('التالي', true));
  // P3 (batch 2): guess first, the worked example, look here, alone
  const TILES = (pick) => `<div class="tiles p3"><button class="tile${pick === 1 ? ' sel' : ''}" data-ans="1"><span class="lab">تُفخّم</span><small>تسمين الحرف</small></button><button class="tile${pick === 0 ? ' sel' : ''}" data-ans="0"><span class="lab">تُرقّق</span><small>تنحيف الحرف</small></button></div>`;
  if (s.t === 'guess') h = layer(`<div class="tag">خمّن أولًا: تُفخّم أم تُرقّق؟</div>
      <div class="slip"><div class="words long"><span class="w q">${s.word}</span></div></div>
      ${hearBtn(s.code, 'استمع إليها')}${TILES(null)}<div class="cap" id="cap"></div>`, nextBtn());
  if (s.t === 'worked') h = layer(`<div class="tag">${s.tag}</div>
      <div class="slip"><div class="words long"><span class="w q" id="rw">${s.word}</span></div></div>
      <div class="cap" id="cap">مثال محلول</div><div id="rule"></div><div id="hear" style="visibility:hidden">${hearBtn(s.code, 'استمع إليها')}</div>`,
      `<button class="act" id="act">انظر</button>${nextBtn()}`);
  if (s.t === 'judge') {
    const it = more ? s.more[(more - 1) % s.more.length] : s.items[li], alone = s.kind === 'alone';
    h = layer(`<div class="tag">${alone ? 'وحدك: تُفخّم أم تُرقّق؟' : 'انظر هنا: تُفخّم أم تُرقّق؟'}</div>
      ${s.items.length > 1 ? `<div class="dots">${s.items.map((_, k) => `<i class="${k <= li ? 'on' : ''}"></i>`).join('')}</div>` : ''}
      <div class="slip"><div class="words long"><span class="w q">${it.word}</span></div>${alone ? '<div class="rlab">كما في المصحف</div>' : ''}</div>
      ${TILES(null)}<div id="said"></div><div class="cap" id="cap"></div>`, nextBtn());
  }
  if (s.t === 'end' && C.sumP3) {
    const ids = Object.keys(ALL), k = ids.indexOf(CID), prev = ids[k - 1], nxt = ids[k + 1];
    h = layer(`<div class="title" id="well" style="margin-top:2vh">أحسنت</div>
      ${asked ? `<div class="cap">أصبت ${AR(score)} من ${AR(asked)} من أول محاولة</div>` : ''}
      <div class="sum slip sump3">${C.sumP3.map((r) => `<div><b>${r.label}</b><span class="q">${r.ex}</span></div>`).join('')}</div>
      <div class="chbar">${prev ? `<a class="pill" href="#${prev}">${PREV} ${ALL[prev].title}</a>` : ''}<a class="pill" href="#${CID}/p">تمرّن</a>${nxt ? `<a class="pill" href="#${nxt}">${ALL[nxt].title} ${NEXT}</a>` : ''}</div>`,
      `<a class="next show" href="./" style="display:grid;place-items:center;text-decoration:none">إلى الفهرس</a><button class="again" id="nx">أعد الباب</button>`);
  }
  if (s.t === 'end' && C.isReview) h = layer(`<div class="title" id="well" style="margin-bottom:auto;margin-top:6vh">أحسنت</div>
      <div class="sum slip" style="padding:18px 22px">${C.sumText.map((r) => `<div><b>${r.label}</b><span class="stext">${r.text}</span></div>`).join('')}</div>
      ${asked ? `<div class="cap">أصبت ${AR(score)} من ${AR(asked)} من أول محاولة</div>` : ''}`,
      `<a class="next show" href="progress.html" style="display:grid;place-items:center;text-decoration:none">تقدّمي</a><a class="again" href="./">إلى الفهرس</a>`);
  if (s.t === 'end' && !C.sumP3 && !C.isReview) h = layer(`<div class="title" id="well" style="margin-bottom:auto;margin-top:6vh">أحسنت</div>
      <div class="sum slip" style="padding:18px 22px">${C.sum ? C.sum.map((r) => `<div><b>${r.label}</b><span class="beads">${beads(r.beads, true)}</span></div>`).join('') : C.sumText.map((r) => `<div><b>${r.label}</b><span class="stext">${r.text}</span></div>`).join('')}</div>
      ${asked ? `<div class="cap">أصبت ${AR(score)} من ${AR(asked)} من أول محاولة</div>` : ''}`,
      `<a class="next show" href="./" style="display:grid;place-items:center;text-decoration:none">إلى الفهرس</a><button class="again" id="nx">أعد الباب</button>`);
  app.innerHTML = h;
  wire(s);
}

function wire(s) {
  const $ = (q) => app.querySelector(q);
  const nx = $('#nx'), act = $('#act'), cap = $('#cap');
  const lens = $('#lens'); if (lens) setTimeout(() => { lens.classList.remove('away'); lens.classList.add('home'); }, 250);
  app.querySelectorAll('[data-p]').forEach((b) => {
    if (b.dataset.label) b.dataset.label = b.innerHTML;
    b.addEventListener('click', () => {
      const p = b.dataset.p, m = b.dataset.mode, ay = $('#ay');
      // stop marks: her stop dims what follows the mark, her new start dims what came before
      const start = ay && m ? () => { ay.classList.remove('cut', 'from', 'full'); ay.classList.add(m === 'Q' ? 'cut' : m === 'B' ? 'from' : 'full'); } : null;
      const end = ay && m ? () => ay.classList.remove('cut', 'from', 'full') : null;
      playList(p === 'mine' ? [mine] : p === 'both' ? [her(s.code), mine] : [her(p)], b, start, end);
    });
  });
  app.querySelectorAll('[data-u]').forEach((b) => { if (b.dataset.label) b.dataset.label = b.innerHTML; b.addEventListener('click', () => playList(b.dataset.u.split('|'), b)); });   // one ayah, or two in turn
  if (act && s.t !== 'worked') act.addEventListener('click', () => {
    act.style.display = 'none';
    if (s.t === 'sakt') {
      $('#ay').classList.add('open'); const bs = [...app.querySelectorAll('#gap .bead')];
      bs.forEach((b, k) => setTimeout(() => { b.classList.add('in'); fx('tick'); }, 700 + k * 450));
      setTimeout(() => { cap.textContent = 'بزمن حركتين، ثم تتابع'; $('#after').style.visibility = 'visible'; nx.classList.add('show'); }, 1700);
      return;
    }
    $('#wd').classList.add(s.t === 'join' ? 'joined' : 'stopped');
    const bs = [...app.querySelectorAll('#bd .bead')];
    setTimeout(() => { bs[0].classList.add('in'); fx('tick'); if (s.t === 'join') cap.textContent = 'حركة واحدة'; }, 900);
    if (bs[1]) setTimeout(() => { bs[1].classList.add('in'); fx('tick'); cap.textContent = s.t === 'shake' ? s.say : 'حركة + بعض حركة'; }, 1450);
    setTimeout(() => { $('#hear').style.visibility = 'visible'; const m = $('#minsh'); if (m) m.style.visibility = 'visible'; nx.classList.add('show'); }, 1700);
  });
  if (s.t === 'listen' || s.t === 'pick') {
    const it = s.items[li]; let tried = false;
    app.querySelectorAll('.tile').forEach((t) => t.addEventListener('click', () => {
      if (nx.classList.contains('show')) return;
      if ((t.dataset.ans === '1') === it.yes) {
        if (!tried) score++; asked++; if (C.onAnswer) C.onAnswer(it, !tried);
        t.classList.add('right'); burst(t); fx('yes'); nx.classList.add('show');
        $('#said').innerHTML = (it.form ? `<div class="said q">تقف عليها: ${it.form}</div>` : '') + (it.said ? `<div class="said q">${it.said}</div>` : '') + (it.note ? `<div class="note">من الكتاب: ${it.note}</div>` : '');
        cap.innerHTML = it.why;
      } else { tried = true; fx('no'); t.classList.remove('wrong'); void t.offsetWidth; t.classList.add('wrong'); cap.textContent = 'اسمع مرة أخرى'; }
    }));
  }
  if (s.t === 'guess') {
    app.querySelectorAll('.tile').forEach((t) => t.addEventListener('click', () => {
      guessed = +t.dataset.ans; app.querySelectorAll('.tile').forEach((x) => x.classList.toggle('sel', x === t)); fx('tick');
      cap.textContent = 'الجواب بعد القاعدة'; nx.classList.add('show');
    }));
  }
  if (s.t === 'worked') {
    let press = 0;
    act.addEventListener('click', () => {
      press++; fx('tick');
      if (press === 1) { act.style.display = ''; act.textContent = 'القاعدة'; $('#rw').innerHTML = s.red; cap.textContent = 'انظر إلى الحرف الأحمر'; return; }
      act.style.display = 'none';
      const ans = s.yes ? 'تُفخّم' : 'تُرقّق';
      $('#rule').innerHTML = s.quote.map((q) => book(q)).join('');
      cap.innerHTML = `الجواب: <b>${ans}</b>` + (s.guess && guessed !== null ? ` · خمّنت: ${guessed ? 'تُفخّم' : 'تُرقّق'}` : '');
      $('#hear').style.visibility = 'visible'; nx.classList.add('show'); guessed = null;
    });
  }
  if (s.t === 'judge') {
    const it = more ? s.more[(more - 1) % s.more.length] : s.items[li]; let tried = false;
    app.querySelectorAll('.tile').forEach((o) => o.addEventListener('click', () => {
      if (nx.classList.contains('show')) return;
      if ((o.dataset.ans === '1') === it.yes) {
        if (!tried && !more) score++; if (!more) asked++;
        o.classList.add('right'); burst(o); fx('yes'); nx.classList.add('show');
        $('#said').innerHTML = `<div class="cmp"><button class="pill" data-p="${it.code}">${PLAY} استمع إليها</button>${s.kind === 'alone' && s.more.length ? '<button class="pill" id="more">مثال آخر</button>' : ''}</div><div class="said q small2">${it.said}</div>`;
        $('#said').querySelectorAll('[data-p]').forEach((b) => { b.dataset.label = b.innerHTML; b.addEventListener('click', () => playList([her(b.dataset.p)], b)); });
        const m = $('#more'); if (m) m.addEventListener('click', () => { more++; render(); });
      } else { tried = true; fx('no'); o.classList.remove('wrong'); void o.offsetWidth; o.classList.add('wrong'); cap.textContent = 'انظر مرة أخرى'; }
    }));
  }
  const am = $('#aymic'), amL = am ? am.innerHTML : '';
  if (am) am.addEventListener('click', () => record(am, (u) => {
    am.innerHTML = amL;
    if (u) { mine = u; $('#aymine').hidden = false; }
  }));
  if (s.t === 'rows') {
    const it = s.items[li], rw = $('#rw'), rcap = $('#rcap');
    app.querySelectorAll('.act2').forEach((b) => b.addEventListener('click', () => {
      const a = it.acts[+b.dataset.k];
      app.querySelectorAll('.act2').forEach((x) => x.classList.toggle('sel', x === b));
      rw.classList.add('swap'); setTimeout(() => { rw.innerHTML = a.form; rw.classList.remove('swap'); }, 180);
      rcap.innerHTML = [a.cap, a.note].filter(Boolean).join(' · ');
      const cb = $('#cb'); cb.innerHTML = cardBeads([a.cap, a.note, a.form].join(' '), false);
      cb.querySelectorAll('.bead').forEach((e, k) => setTimeout(() => e.classList.add('in'), 250 + 140 * k));
      $('#said').innerHTML = a.said ? `<div class="said q small2">${a.said}</div>` : '';
      fx('tick'); nx.classList.add('show');
      if (a.code) { b.dataset.label = b.dataset.label || b.innerHTML; playList([her(a.code)], b); }
    }));
  }
  if (s.t === 'hear' || s.t === 'verdict') {
    const it = s.items[li]; let tried = false;
    app.querySelectorAll(s.t === 'verdict' ? '.tile' : '.opt').forEach((o) => o.addEventListener('click', () => {
      if (nx.classList.contains('show')) return;
      const ok = s.t === 'verdict' ? (o.dataset.ans === '1') === it.yes : +o.dataset.k === it.correct;
      if (ok) {
        if (!tried) score++; asked++; if (C.onAnswer) C.onAnswer(it, !tried);
        o.classList.add('right'); burst(o); fx('yes'); nx.classList.add('show');
        $('#said').innerHTML = `<div class="said q small2">${it.said}</div>`;
      } else { tried = true; fx('no'); o.classList.remove('wrong'); void o.offsetWidth; o.classList.add('wrong'); cap.textContent = 'اسمع مرة أخرى'; }
    }));
  }
  if (s.t === 'time') {
    const it = s.items[li]; let tried = false;
    app.querySelectorAll('.opt').forEach((o) => o.addEventListener('click', () => {
      if (nx.classList.contains('show')) return;
      if (it.opts[+o.dataset.k] === it.n) {
        if (!tried) score++; asked++; if (C.onAnswer) C.onAnswer(it, !tried);
        o.classList.add('right'); burst(o); fx('yes'); nx.classList.add('show');
        cap.textContent = ''; $('#said').innerHTML = `<div class="note">من الكتاب: ${it.cap}</div>` + (it.said ? `<div class="said q small2">${it.said}</div>` : '');
      } else { tried = true; fx('no'); o.classList.remove('wrong'); void o.offsetWidth; o.classList.add('wrong'); cap.textContent = 'اسمع مرة أخرى'; }
    }));
  }
  if (s.t === 'mq') {
    const it = s.items[li]; let tried = false;
    app.querySelectorAll('.opt').forEach((o) => o.addEventListener('click', () => {
      if (nx.classList.contains('show')) return;
      if (+o.dataset.k === it.correct) {
        if (!tried) score++; asked++;
        o.classList.add('right'); burst(o); fx('yes'); nx.classList.add('show'); cap.innerHTML = `<span class="book" style="display:block">من الكتاب: ${it.explain}</span>`;
      } else { tried = true; fx('no'); o.classList.remove('wrong'); void o.offsetWidth; o.classList.add('wrong'); }
    }));
  }
  if (s.t === 'say') {
    const m = $('#mic');
    m.addEventListener('click', () => record(m, (u) => {
      if (!u) { cap.textContent = 'لم يعمل الميكروفون في هذا المتصفح'; return; }
      mine = u; $('#cmp').hidden = false; cap.textContent = 'استمع وقارن';
      // P7 (batch 3, preview): the checker on the phone, after «دورك» (checker.js)
      if (C.checker && window.TCheck) TCheck.after($('#ck'), Object.assign({ plain: s.word.replace(/<[^>]+>/g, '') }, s), her(s.code), u, CID === 'madd');
      const box = $('#meter'); box.hidden = false; box.innerHTML = '<div class="mrow">يقيس…</div>';
      Promise.all([speechSpan(her(s.code)), speechSpan(u)]).then(([a, b]) => {
        if (!b) { box.innerHTML = '<div class="mrow">لم يُسمع صوت في تسجيلك</div>'; return; }
        const max = Math.max(a, b), r = b / a;
        const say = r > 1.25 ? 'قراءتك أطول من قراءتها' : r < 0.8 ? 'قراءتك أقصر من قراءتها' : 'قراءتك قريبة من زمن قراءتها';
        box.innerHTML = `<div class="mrow"><span>زمنها</span><i style="width:${a / max * 100}%"></i><b>${sec(a)} ث</b></div>
          <div class="mrow you"><span>زمنك</span><i style="width:${b / max * 100}%"></i><b>${sec(b)} ث</b></div>
          <div class="mverdict">${say}</div><div class="beta">تجريبي: يقيس طول القراءة فقط، ولا يحكم على النطق</div>`;
        fx(r >= 0.8 && r <= 1.25 ? 'yes' : 'tick');
      }).catch(() => { box.innerHTML = '<div class="mrow">تعذّر القياس في هذا المتصفح</div>'; });
    }));
  }
  if (s.t === 'end' && !C.isReview) { try { const d = JSON.parse(localStorage.getItem('tilawa-done') || '{}'); d[CID] = 1; localStorage.setItem('tilawa-done', JSON.stringify(d)); } catch (e) {} setTimeout(() => burst($('#well')), 200); }
  if (nx) nx.addEventListener('click', () => {
    if (['listen', 'pick', 'mq', 'rows', 'hear', 'verdict', 'judge'].includes(s.t) && li < s.items.length - 1 && !more) { li++; render(); return; }
    li = 0; more = 0; i = (i + 1) % STEPS.length; if (i === 0) { score = 0; asked = 0; }
    render();
  });
}
window.addEventListener('hashchange', () => location.reload());
render();
