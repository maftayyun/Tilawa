const STEPS = __STEPS__;
const AUDIO = '__AUDIO__';
const app = document.getElementById('app');
const START = STEPS.findIndex((s) => !['chapter', 'cover'].includes(s.t));
const N = STEPS.length - START - 1; // beads on the thread: every lesson step before the end
let i = 0, li = 0, score = 0, mine = '';
const PLAY = '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>';
const STOP = '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>';
const MIC = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';
const COLORS = ['#F0B12E', '#A8231D', '#1F6B6F', '#FBF3E2'];

// ---- audio: one player, a list plays in turn ----
const player = new Audio(); player.preload = 'auto';
let cur = null, queue = [];
function stopAll() { queue = []; try { player.pause(); } catch (e) {} if (cur) { cur.classList.remove('on'); cur.innerHTML = cur.dataset.label || PLAY; cur = null; } }
function playList(srcs, btn) {
  if (cur === btn) { stopAll(); return; }
  stopAll(); cur = btn; btn.classList.add('on'); btn.innerHTML = btn.dataset.label ? STOP + ' إيقاف' : STOP; queue = srcs.slice(); next();
}
function next() { const s = queue.shift(); if (!s) { stopAll(); return; } player.src = s; const p = player.play(); if (p && p.catch) p.catch(stopAll); }
player.addEventListener('ended', () => { if (queue.length) setTimeout(next, 500); else stopAll(); });
player.addEventListener('error', stopAll);
const her = (c) => AUDIO + c + '.mp3';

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
const sec = (x) => x.toFixed(1).replace('.', '٫').replace(/\d/g, (c) => '٠١٢٣٤٥٦٧٨٩'[c]);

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

const thread = () => `<div class="thread">${Array.from({ length: N }, (_, k) => `<b class="${k < i - START ? 'on' : ''}"></b>${k < N - 1 ? '<i></i>' : ''}`).join('')}</div>`;
const beads = (half, shown) => `<span class="bead${shown ? ' in' : ''}"></span>${half ? `<span class="bead half${shown ? ' in' : ''}"></span>` : ''}`;
function burst(el) {
  const r = el.getBoundingClientRect();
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

function render() {
  stopAll(); if (R) R.stop();
  const s = STEPS[i];
  app.classList.toggle('arch', !['cover', 'chapter', 'end'].includes(s.t));
  app.classList.toggle('chap', s.t === 'chapter');
  app.classList.toggle('fin', s.t === 'end');
  let h = '';
  if (s.t === 'chapter') h = `<div class="layer fade" style="padding-bottom:28px"><div class="mid" style="justify-content:flex-end;gap:6px;padding-bottom:18px">
      <div class="tag" style="color:var(--saffron)">سناء صبحي الحطاب</div><div class="title">السنية في<br>التلاوة العملية</div><div class="cap">الحروف المتحرّكة</div></div>
      <div class="foot" style="height:auto">${nextBtn('افتح الباب', true)}</div></div>`;
  if (s.t === 'cover') h = `<div class="layer fade"><div class="mid" style="justify-content:flex-start;padding-top:24vh;gap:10px;align-items:flex-start;text-align:right">
      <div class="tag" style="color:var(--saffron)">بابك الآن</div><div class="title">الحروف<br>المتحرّكة</div></div>
      <div class="foot">${nextBtn('ابدأ', true)}</div></div>
      <div class="lens away" id="lens" style="top:62%;left:38%"><div class="glass"><span class="q">${s.focus}</span></div></div>`;
  if (s.t === 'learn') h = layer(`<div class="tag">حرف عليه حركة</div>
      <div class="slip"><div class="glyphs q">${s.glyphs}</div><div class="names"><span>فتحة</span><span>ضمة</span><span>كسرة</span></div></div>
      <p class="book"><b>من الكتاب: </b>${s.quote}</p>`, nextBtn('التالي', true));
  if (s.t === 'join') h = layer(`<div class="tag">صِل الكلمتين</div>
      <div class="slip"><div class="words" id="wd"><div class="line"><span class="w q first">${s.first}</span><span class="gap"></span><span class="w q second">${s.second}</span></div><div class="alt j"><span class="w q">${s.joinedRed}</span></div></div></div>
      <div class="beads" id="bd">${beads(false)}</div><div class="cap" id="cap"></div>
      <div class="hear" id="hear" style="visibility:hidden"><button class="play" data-p="${s.wasl}" aria-label="استمع">${PLAY}</button>بصوت المؤلّفة</div>
      ${s.minsh ? `<div class="hear minsh" id="minsh" style="visibility:hidden"><button class="play" data-u="${s.minsh}" aria-label="استمع إلى المنشاوي">${PLAY}</button>المنشاوي: الآية كاملة <span class="beta">تجريبي</span></div>` : ''}`,
      `<button class="act" id="act">صِل</button>${nextBtn()}`);
  if (s.t === 'stop') h = layer(`<div class="tag">والآن قِف عليها</div>
      <div class="slip"><div class="words" id="wd"><div class="line"><span class="w q first">${s.first}</span><span class="gap"></span><span class="w q second">${s.second}</span></div><div class="alt s"><span class="w q">${s.stopRed}</span></div></div></div>
      <div class="beads" id="bd">${beads(true)}</div><div class="cap" id="cap"></div>
      <div class="hear" id="hear" style="visibility:hidden"><button class="play" data-p="${s.waqf}" aria-label="استمع">${PLAY}</button>بصوت المؤلّفة</div>`,
      `<button class="act" id="act">قِف</button>${nextBtn()}`);
  if (s.t === 'listen') {
    const it = s.items[li];
    h = layer(`<div class="tag">اسمع: وصلت أم وقفت؟</div>
      <div class="dots">${s.items.map((_, k) => `<i class="${k <= li ? 'on' : ''}"></i>`).join('')}</div>
      <div class="slip"><div class="words" style="height:100px"><span class="w q">${it.word}</span></div><div id="said"></div></div>
      <div class="hear"><button class="play" data-p="${it.code}" aria-label="استمع">${PLAY}</button>استمع إليها</div>
      <div class="tiles"><button class="tile" data-stop="0"><span class="lab">وصلت</span><span class="beads">${beads(false, true)}</span></button>
        <button class="tile" data-stop="1"><span class="lab">وقفت</span><span class="beads">${beads(true, true)}</span></button></div>
      <div class="cap" id="cap"></div>`, nextBtn());
  }
  if (s.t === 'say') h = layer(`<div class="tag">دورك: قِف عليها كما وقفت</div>
      <div class="slip"><div class="words"><span class="w q">${s.word}</span></div></div>
      <div class="hear"><button class="play" data-p="${s.code}" aria-label="استمع">${PLAY}</button>اسمعها أولًا</div>
      <button class="mic" id="mic" aria-label="سجّل">${MIC}</button>
      <div class="cmp" id="cmp" hidden><button class="pill" data-p="mine" data-label="قراءتك">${PLAY} قراءتك</button><button class="pill" data-p="both" data-label="هي ثم أنت">${PLAY} هي ثم أنت</button></div>
      <div class="small" id="cap">اضغط، اقرأ، ثم اضغط مرة أخرى</div>
      <div class="slip meter" id="meter" hidden></div>`, nextBtn('التالي', true));
  if (s.t === 'end') h = layer(`<div class="title" id="well" style="margin-bottom:auto;margin-top:6vh">أحسنت</div>
      <div class="sum slip" style="padding:18px 22px"><div><b>وصلًا</b><span class="beads">${beads(false, true)}</span></div><div><b>وقفًا</b><span class="beads">${beads(true, true)}</span></div></div>
      <div class="cap">سمعت وميّزت ${'٠١٢٣'[score]} من ٣</div>`, `<a class="next show" href="./" style="display:grid;place-items:center;text-decoration:none">إلى الفهرس</a><button class="again" id="nx">أعد الدرس</button>`);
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
      const p = b.dataset.p;
      playList(p === 'mine' ? [mine] : p === 'both' ? [her(s.code), mine] : [her(p)], b);
    });
  });
  app.querySelectorAll('[data-u]').forEach((b) => b.addEventListener('click', () => playList([b.dataset.u], b)));
  if (act) act.addEventListener('click', () => {
    act.style.display = 'none';
    $('#wd').classList.add(s.t === 'join' ? 'joined' : 'stopped');
    const bs = [...app.querySelectorAll('#bd .bead')];
    setTimeout(() => { bs[0].classList.add('in'); fx('tick'); if (s.t === 'join') cap.textContent = 'حركة واحدة'; }, 900);
    if (s.t === 'stop') setTimeout(() => { bs[1].classList.add('in'); fx('tick'); cap.textContent = 'حركة + بعض حركة'; }, 1450);
    setTimeout(() => { $('#hear').style.visibility = 'visible'; const m = $('#minsh'); if (m) m.style.visibility = 'visible'; nx.classList.add('show'); }, 1700);
  });
  if (s.t === 'listen') {
    const it = s.items[li]; let tried = false;
    app.querySelectorAll('.tile').forEach((t) => t.addEventListener('click', () => {
      if (nx.classList.contains('show')) return;
      if ((t.dataset.stop === '1') === it.stop) {
        if (!tried) score++;
        t.classList.add('right'); burst(t); fx('yes'); nx.classList.add('show');
        $('#said').innerHTML = `<div class="said q">${it.said}</div>` + (it.note ? `<div class="note">من الكتاب: ${it.note}</div>` : '');
        cap.textContent = it.stop ? 'وقفت عليها: سكّنت آخرها' : 'وصلتها بما بعدها: بحركتها';
      } else { tried = true; fx('no'); t.classList.remove('wrong'); void t.offsetWidth; t.classList.add('wrong'); cap.textContent = 'اسمع مرة أخرى'; }
    }));
  }
  if (s.t === 'say') {
    const m = $('#mic');
    m.addEventListener('click', () => record(m, (u) => {
      if (!u) { cap.textContent = 'لم يعمل الميكروفون في هذا المتصفح'; return; }
      mine = u; $('#cmp').hidden = false; cap.textContent = 'استمع وقارن';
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
  if (nx) nx.addEventListener('click', () => {
    if (s.t === 'listen' && li < s.items.length - 1) { li++; render(); return; }
    li = 0; i = (i + 1) % STEPS.length; if (i === 0) score = 0;
    render();
    if (STEPS[i].t === 'end') setTimeout(() => burst($('#well') || document.getElementById('well')), 200);
  });
}
render();
