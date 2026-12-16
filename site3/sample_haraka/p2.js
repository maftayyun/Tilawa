// Sample (preview, unlinked): teaching «الحركة» as a steady beat, then holding the red letter for one beat (صِل)
// or one beat and part of another (قِف). Rules and words from the book; the beat and the tones are made in the page.
const R = s => `<span class="r">${s}</span>`;
const Q_ONE = 'الحركة الواحدة= زمن نطق حرف واحد متحرك بالفتح، أو الضمّ، أو الكسر.';
const Q_WASL = 'وصلًا؛ يلفظ الحرف المتحرك بـ (فتحة، أو ضمة، أو كسرة) بزمن= حركة واحدة عند اتصاله بالحرف المتحرك أو بالصّوت المدّيّ الذي يليه في نفس الكلمة أو في الكلمة التالية.';
const Q_WAQF = 'وقفًا؛ تُلفظ الحروف المتحركة بـ(فتحة، أو ضمة، أو كسرة) نهاية الكلمات بالتّسكين بزمن= حركة واحدة + بعض حركة';
const N_TA = 'تُلفظ(التا المربوطة)(هـا) بالتّسكين عند الوقف عليها.';
const BEAT = 700;   // ms: a slow beat for learning
const STEPS = [
  { t: 'intro' },
  { t: 'pulse' },
  { t: 'tapwith' },
  { t: 'saywith' },
  { t: 'tapalone' },
  { t: 'rule', it: { stop: false, word: `وَكَيۡ${R('فَ')} تَكۡفُرُونَ`, code: 'MN-L2-A-01-W' } },
  { t: 'rule', it: { stop: true, word: `وَكَيۡ${R('فَ')}`, form: `وَكَيۡ${R('فۡ')}`, code: 'L2-A-01-Q' } },
  { t: 'hold', stop: false },
  { t: 'hold', stop: true },
  { t: 'guess', it: { stop: true, word: `وَيُقِيمُو${R('نَ')}`, form: `وَيُقِيمُو${R('نۡ')}`, code: 'L2-A-07-Q',
      said: 'ٱلَّذِينَ يُؤۡمِنُونَ بِٱلۡغَيۡبِ <span class="hit">وَيُقِيمُونَ</span>' } },
  { t: 'guess', it: { stop: false, word: `ٱلصَّلَوٰ${R('ةَ')} وَمِمَّا`, code: 'MN-L2-A-08-W',
      said: 'بِٱلۡغَيۡبِ وَيُقِيمُونَ <span class="hit">ٱلصَّلَوٰةَ وَمِمَّا</span> رَزَقۡنَٰهُمۡ' } },
  { t: 'check', it: { stop: false, word: `خَيۡ${R('رَ')} أُمَّةٍ` } },
  { t: 'check', it: { stop: true, word: `خَيۡ${R('رَ')}`, form: `خَيۡ${R('رۡ')}` } },
  { t: 'check', it: { stop: true, word: `أُمَّ${R('ةٍ')}`, form: `أُمَّ${R('هۡ')}`, note: N_TA } },
  { t: 'end' },
];

let ctx = null;
function ac() { if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === 'suspended') ctx.resume(); return ctx; }
function click(hi) {
  const c = ac(), o = c.createOscillator(), g = c.createGain(), t = c.currentTime;
  o.frequency.value = hi ? 1200 : 900; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.5, t + 0.005);
  g.gain.exponentialRampToValueAtTime(0.0001, t + 0.06); o.connect(g).connect(c.destination); o.start(t); o.stop(t + 0.07);
}
function tone(beats) {
  const c = ac(), o = c.createOscillator(), g = c.createGain(), t = c.currentTime, d = beats * BEAT / 1000;
  o.frequency.value = 330; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.35, t + 0.03);
  g.gain.setValueAtTime(0.35, t + d - 0.05); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + 0.02);
}
// a steady beat: calls onBeat(k, time) on every beat until stopped
function beat(onBeat) {
  let k = 0; const go = () => { const now = performance.now(); click(k % 4 === 0); onBeat(k++, now); };
  go(); const id = setInterval(go, BEAT); return () => clearInterval(id);
}
const flash = el => { el.classList.add('beat'); setTimeout(() => el.classList.remove('beat'), 160); };
const dots = n => `<div class="dots">${'<i></i>'.repeat(n)}</div>`;
const card = it => `<div class="card">${modeTag(it)}<div class="w q">${it.word}</div>` +
  (it.stop ? `<div class="form">وقفًا: <span class="q">${it.form}</span></div>` : '') + pbtn(it.code) + `</div>`;

function render() {
  const st = STEPS[i], it = st.it;
  if (st.t === 'intro') {
    shell('عيّنة تجريبية', `<h1>الحركة: نبضة ثابتة</h1>
      <p class="lead">بعد هذا الدرس تشعر بزمن الحركة الواحدة كنبضة ثابتة، وتعرف متى يأخذ الحرف نبضة، ومتى يأخذ نبضة وبعض نبضة.</p>
      <p class="note">نحو 8 دقائق. شغّل الصوت. كل الكلمات والقواعد من كتاب «السنية في التلاوة العملية». بعض التسجيلات بصوت الشيخ المنشاوي، والباقي تسجيل مؤقت إلى أن يسجّلها قارئ متقن. النبض والنغمات من الصفحة نفسها، للتمرين فقط.</p>
      <p class="note">إن تهت في خطوة، فاذكر رقمها المكتوب في أعلى الشاشة.</p>`, true);
  } else if (st.t === 'pulse') {
    shell('نبضة = حركة', `<div class="quote"><small>من الكتاب</small>${Q_ONE}</div>
      <h2>في هذا الدرس: كل نبضة حركة واحدة.</h2>
      <div class="pulse" id="pl">فَ</div>
      <button class="recb" id="go" style="align-self:center">شغّل النبض</button>
      <p class="note">استمع إلى النبض قليلًا. نبض بطيء للتعلّم.</p>`, false);
    const pl = document.getElementById('pl'), go = document.getElementById('go'); let stop = null;
    go.onclick = () => {
      if (stop) { stop(); stop = null; go.textContent = 'شغّل النبض'; return; }
      go.textContent = 'أوقف النبض';
      stop = beat(k => { flash(pl); if (k >= 3) enableNext(); });
    };
    onLeave = () => stop && stop();
  } else if (st.t === 'tapwith') {
    shell('اضغط مع النبض', `<h2>اضغط الزر مرة مع كل نبضة، 8 مرات.</h2>
      <div class="pulse" id="pl">فَ</div>${dots(8)}
      <button class="tapb" id="tp">اضغط هنا</button><div id="fb"></div>`, false);
    const pl = document.getElementById('pl'), tp = document.getElementById('tp'), ds = app.querySelectorAll('.dots i');
    let beats = [], taps = 0, ok = 0, tries = 0, stop = null, used = new Set();
    const start = () => { beats = []; taps = 0; ok = 0; used = new Set(); ds.forEach(d => d.className = ''); document.getElementById('fb').innerHTML = '';
      stop = beat((k, t) => { beats.push(t); flash(pl); }); };
    tp.onpointerdown = e => {
      e.preventDefault(); ac();
      if (!stop) { start(); tp.textContent = 'اضغط مع كل نبضة'; return; }
      // nearest beat (the next one counts too); each beat can match only one tap
      const now = performance.now(), cand = beats.concat(beats[beats.length - 1] + BEAT);
      let bi = 0; cand.forEach((b, k) => { if (Math.abs(now - b) < Math.abs(now - cand[bi])) bi = k; });
      const good = Math.abs(now - cand[bi]) <= BEAT * 0.25 && !used.has(bi); if (good) { ok++; used.add(bi); }
      ds[taps].className = good ? 'ok' : 'no';
      if (++taps < 8) return;
      stop(); stop = null; tries++;
      const pass = ok >= 5;
      document.getElementById('fb').innerHTML = `<div class="fb ${pass ? 'ok' : 'no'}"><b>${pass ? 'أحسنت' : 'حاول مرة أخرى'}</b>${ok} من 8 مع النبض.</div>`;
      tp.textContent = 'ابدأ من جديد';
      if (pass || tries >= 3) enableNext();
    };
    tp.textContent = 'اضغط هنا لتبدأ';
    onLeave = () => stop && stop();
  } else if (st.t === 'saywith') {
    shell('قل مع النبض', `<h2>مع كل نبضة قل حرفًا واحدًا:</h2>
      <div class="seq" id="sq"><span>فَ</span><span>فُ</span><span>فِ</span><span>فَ</span><span>فُ</span><span>فِ</span></div>
      <button class="recb" id="go" style="align-self:center">ابدأ</button>
      <p class="note">كل حرف عليه فتحة أو ضمة أو كسرة يأخذ نبضة واحدة: لا أطول ولا أقصر.</p>`, false);
    const sp = app.querySelectorAll('#sq span'), go = document.getElementById('go'); let stop = null;
    go.onclick = () => {
      if (stop) return;
      go.disabled = true;
      stop = beat(k => {
        sp.forEach(s => s.classList.remove('on'));
        if (k < sp.length) sp[k].classList.add('on');
        else { stop(); stop = null; go.disabled = false; go.textContent = 'مرة أخرى'; enableNext(); }
      });
    };
    onLeave = () => stop && stop();
  } else if (st.t === 'tapalone') {
    shell('وحدك، دون نبض', `<h2>اضغط 7 مرات بنبض ثابت من عندك، وقل مع كل ضغطة: فَ</h2>${dots(7)}
      <button class="tapb" id="tp">اضغط</button><div id="fb"></div>`, false);
    const tp = document.getElementById('tp'), ds = app.querySelectorAll('.dots i'); let ts = [], tries = 0;
    tp.onpointerdown = e => {
      e.preventDefault();
      if (ts.length === 7) { ts = []; ds.forEach(d => d.className = ''); document.getElementById('fb').innerHTML = ''; }
      ts.push(performance.now()); ds[ts.length - 1].className = 'ok';
      if (ts.length < 7) return;
      const g = ts.slice(1).map((t, k) => t - ts[k]), m = g.reduce((a, b) => a + b) / g.length;
      const cv = Math.sqrt(g.reduce((a, b) => a + (b - m) ** 2, 0) / g.length) / m; tries++;
      const fast = m < 350, pass = cv <= 0.2 && !fast && m <= 1500;
      document.getElementById('fb').innerHTML = `<div class="fb ${pass ? 'ok' : 'no'}"><b>${pass ? 'نبضك ثابت' : fast ? 'أسرع من اللازم' : 'نبضك غير ثابت بعد'}</b>${pass ? 'هذا هو زمن الحركة الواحدة عندك.' : 'اضغط مرة أخرى من البداية، بهدوء ومسافات متساوية.'}</div>`;
      if (pass || tries >= 3) enableNext();
    };
  } else if (st.t === 'rule') {
    shell(it.stop ? 'قِف: نبضة + بعض نبضة' : 'صِل: نبضة واحدة', `<h2>${it.stop ? 'إذا وقفت على الكلمة' : 'إذا وصلت الكلمة بما بعدها'}</h2>
      <div class="quote"><small>من الكتاب</small>${it.stop ? Q_WAQF : Q_WASL}</div>
      <div class="cards">${card(it)}</div>
      <div class="card"><div class="lab">زمن الحرف الأحمر</div>${beads(it.stop)}
      <button class="recb" id="tn">اسمع الطول بنغمة</button></div>
      <p class="note">${it.stop ? 'بعض حركة: أقلّ من حركة كاملة. النغمة هنا نبضة ونصف، مثالًا.' : 'النغمة نبضة واحدة.'}</p>`, true);
    document.getElementById('tn').onclick = () => tone(it.stop ? 1.5 : 1);
  } else if (st.t === 'hold') {
    const lo = st.stop ? 1.15 : 0.6, hi = st.stop ? 1.95 : 1.4;
    shell(st.stop ? 'اضغط بطول الحرف: قِف' : 'اضغط بطول الحرف: صِل', `<h2>${st.stop
        ? `اضغط مطوّلًا على الزر وقل: «<span class="q">وَكَيۡ${R('فۡ')}</span>». اترك بعد النقرة الثانية بقليل، وقبل الثالثة.`
        : `اضغط على الزر وقل: «<span class="q">وَكَيۡ${R('فَ')}</span>» كأنك تصلها. اترك مع النقرة الثانية.`}</h2>
      <div class="meter" id="mt"><b></b><u style="right:${100 / 2.5}%"></u><u style="right:${200 / 2.5}%"></u></div>
      <div class="meter-l"><span style="right:${100 / 2.5}%">نبضة</span><span style="right:${200 / 2.5}%">نبضتان</span></div>
      <button class="tapb" id="tp">اضغط مطوّلًا</button><div id="fb"></div>
      <p class="note">تسمع نقرة عند الضغط، ثم نقرة مع كل نبضة ما دمت ضاغطًا.</p>`, false);
    const tp = document.getElementById('tp'), bar = app.querySelector('#mt b'); let t0 = 0, raf = 0, stop = null, tries = 0;
    const draw = () => { bar.style.width = Math.min(100, (performance.now() - t0) / BEAT / 2.5 * 100) + '%'; raf = requestAnimationFrame(draw); };
    tp.onpointerdown = e => { e.preventDefault(); ac(); tp.setPointerCapture && tp.setPointerCapture(e.pointerId); tp.classList.add('down');
      t0 = performance.now(); stop = beat(() => {}); draw(); };
    const up = () => {
      if (!stop) return; stop(); stop = null; cancelAnimationFrame(raf); tp.classList.remove('down');
      const b = (performance.now() - t0) / BEAT, pass = b >= lo && b <= hi;
      const said = b < 1 ? 'أقلّ من نبضة' : b < 2 ? 'نبضة و' + (b < 1.15 ? 'قليل جدًّا' : 'بعض نبضة') : 'نبضتان أو أكثر';
      document.getElementById('fb').innerHTML = `<div class="fb ${pass ? 'ok' : 'no'}"><b>${pass ? 'أحسنت' : 'حاول مرة أخرى'}</b>ضغطت: ${said}.
        ${pass ? '' : (st.stop ? 'المطلوب: نبضة + بعض نبضة.' : 'المطلوب: نبضة واحدة.')}</div>`;
      if (pass || ++tries >= 3) enableNext();
    };
    tp.onpointerup = up; tp.onpointercancel = up; tp.oncontextmenu = e => e.preventDefault();
    onLeave = () => stop && stop();
  } else if (st.t === 'guess') {
    guessStep(st);
  } else if (st.t === 'check') {
    checkStep(st);
  } else if (st.t === 'end') {
    endStep();
  }
}
