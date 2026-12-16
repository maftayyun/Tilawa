// Sample (preview, unlinked): teaching «الحركة» with beads and «صِل» against «قِف». Rules and words from the book,
// «الحروف المتحركة بحركة إعرابية» and its table; recordings already on the site (MN- = al-Minshawi's cut).
const R = s => `<span class="r">${s}</span>`;
const Q_UNIT = 'الحركة: هي الوحدة القياسية المستخدمة لتقدير وحساب(زمن اللفظ)؛ أي زمن لفظ الحرف، أو زمن لفظ الصّوت المدّيّ.';
const Q_ONE = 'الحركة الواحدة= زمن نطق حرف واحد متحرك بالفتح، أو الضمّ، أو الكسر.';
const Q_WASL = 'وصلًا؛ يلفظ الحرف المتحرك بـ (فتحة، أو ضمة، أو كسرة) بزمن= حركة واحدة عند اتصاله بالحرف المتحرك أو بالصّوت المدّيّ الذي يليه في نفس الكلمة أو في الكلمة التالية.';
const Q_WAQF = 'وقفًا؛ تُلفظ الحروف المتحركة بـ(فتحة، أو ضمة، أو كسرة) نهاية الكلمات بالتّسكين بزمن= حركة واحدة + بعض حركة';
const N_TA = 'تُلفظ(التا المربوطة)(هـا) بالتّسكين عند الوقف عليها.';
const STEPS = [
  { t: 'intro' },
  { t: 'unit' },
  { t: 'one', it: { stop: false, word: `وَكَيۡ${R('فَ')} تَكۡفُرُونَ`, code: 'MN-L2-A-01-W', said: 'وَكَيۡفَ تَكۡفُرُونَ وَأَنتُمۡ' } },
  { t: 'one', it: { stop: true, word: `وَكَيۡ${R('فَ')}`, form: `وَكَيۡ${R('فۡ')}`, code: 'L2-A-01-Q' } },
  { t: 'pair', a: { stop: false, word: `تَكۡفُرُو${R('نَ')} وَأَنتُمۡ`, code: 'MN-L2-A-02-W' },
               b: { stop: true, word: `تَكۡفُرُو${R('نَ')}`, form: `تَكۡفُرُو${R('نۡ')}`, code: 'L2-A-02-Q' } },
  { t: 'ab', word: `ٱلصَّلَوٰ${R('ةَ')}`, first: 'L2-A-08-Q', second: 'MN-L2-A-08-W' },
  { t: 'guess', it: { stop: true, word: `وَيُقِيمُو${R('نَ')}`, form: `وَيُقِيمُو${R('نۡ')}`, code: 'L2-A-07-Q',
      said: 'ٱلَّذِينَ يُؤۡمِنُونَ بِٱلۡغَيۡبِ <span class="hit">وَيُقِيمُونَ</span>' } },
  { t: 'guess', it: { stop: false, word: `ٱلصَّلَوٰ${R('ةَ')} وَمِمَّا`, code: 'MN-L2-A-08-W',
      said: 'بِٱلۡغَيۡبِ وَيُقِيمُونَ <span class="hit">ٱلصَّلَوٰةَ وَمِمَّا</span> رَزَقۡنَٰهُمۡ' } },
  { t: 'find', words: ['وَكَيۡفَ', 'تَكۡفُرُونَ', 'وَأَنتُمۡ', 'تُتۡلَىٰ', 'عَلَيۡكُمۡ'], answer: [0, 1], code: 'MN-L2-A-02-W' },
  { t: 'say' },
  { t: 'check', it: { stop: false, word: `خَيۡ${R('رَ')} أُمَّةٍ` } },
  { t: 'check', it: { stop: true, word: `خَيۡ${R('رَ')}`, form: `خَيۡ${R('رۡ')}` } },
  { t: 'check', it: { stop: true, word: `أُمَّ${R('ةٍ')}`, form: `أُمَّ${R('هۡ')}`, note: N_TA } },
  { t: 'end' },
];
const card = (it, extra) => `<div class="card">${modeTag(it)}<div class="w q">${it.word}</div>` +
  (it.stop ? `<div class="form">وقفًا: <span class="q">${it.form}</span></div>` : '') + beads(it.stop) + pbtn(it.code) + (extra || '') + `</div>`;

function render() {
  const st = STEPS[i], it = st.it;
  if (st.t === 'intro') {
    shell('عيّنة تجريبية', `<h1>الحركة: زمن الحرف</h1>
      <p class="lead">بعد هذا الدرس تعرف كم يأخذ الحرف المتحرك من الزمن إذا وصلت، وكم يأخذ إذا وقفت عليه.</p>
      <p class="note">نحو 8 دقائق. كل الكلمات والقواعد من كتاب «السنية في التلاوة العملية». بعض التسجيلات بصوت الشيخ المنشاوي، والباقي تسجيل مؤقت إلى أن يسجّلها قارئ متقن.</p>
      <p class="note">إن تهت في خطوة، فاذكر رقمها المكتوب في أعلى الشاشة.</p>`, true);
  } else if (st.t === 'unit') {
    shell('ما الحركة؟', `<h2>الحركة وحدة لقياس زمن الحرف</h2>
      <div class="quote"><small>من الكتاب</small>${Q_UNIT}<br>${Q_ONE}</div>
      <div class="glyphs">فَ فُ فِ</div>
      <div class="card"><div class="beads"><i></i><span class="bl">= حركة واحدة</span></div>
      <div class="lab">في هذا الدرس: كل حركة خرزة. وبعض الحركة نصف خرزة.</div>
      <div class="beads"><i class="h"></i><span class="bl">= بعض حركة</span></div></div>`, true);
  } else if (st.t === 'one') {
    shell(it.stop ? 'قِف: حركة + بعض حركة' : 'صِل: حركة واحدة', `<h2>${it.stop ? 'إذا وقفت على الكلمة' : 'إذا وصلت الكلمة بما بعدها'}</h2>
      <div class="quote"><small>من الكتاب</small>${it.stop ? Q_WAQF : Q_WASL}</div>
      <div class="cards">${card(it)}</div>
      ${it.said ? `<p class="note">تسمعها في: <span class="q" style="font-size:1.3em">${it.said}</span></p>` : ''}
      <p class="note">اضغط «استمع»، وانتبه إلى الحرف الأحمر.</p>`, true);
  } else if (st.t === 'pair') {
    shell('اسمع الفرق', `<h2>الكلمة نفسها: صِل ثم قِف</h2>
      <div class="cards two">${card(st.a)}${card(st.b)}</div>
      <p class="note">استمع إلى الاثنتين أكثر من مرة. عند الوقف يُسكَّن الحرف الأحمر ويطول قليلًا.</p>`, true);
  } else if (st.t === 'ab') {
    shell('أيّهما أطول؟', `<h2>اسمع التسجيلين، ثم اختر: في أيّهما يطول الحرف الأحمر؟</h2>
      <div class="cards"><div class="card"><div class="w q">${st.word}</div></div></div>
      <div class="ab"><button class="play" data-code="${st.first}">التسجيل الأول</button><button class="play" data-code="${st.second}">التسجيل الثاني</button></div>
      <div class="opts"><button class="opt" data-v="1">في الأول</button><button class="opt" data-v="2">في الثاني</button></div><div id="fb"></div>`, false);
    app.querySelectorAll('.opt').forEach(b => b.onclick = () => {
      const right = b.dataset.v === '1';
      app.querySelectorAll('.opt').forEach(x => { x.disabled = true; if (x.dataset.v === '1') x.classList.add('ok'); });
      if (!right) b.classList.add('no');
      document.getElementById('fb').innerHTML = `<div class="fb ${right ? 'ok' : 'no'}"><b>${right ? 'صحيح' : 'ليس تمامًا'}</b>
        في الأول وقف القارئ عليها: <span class="q">ٱلصَّلَوٰ${R('هۡ')}</span> بزمن= ${MORE}.<br>وفي الثاني وصلها بما بعدها${isMN(st.second) ? ' (الشيخ المنشاوي)' : ''}: بزمن= ${ONE} واحدة.
        <br><span class="note">${N_TA}</span></div>
        <div class="cards two"><div class="card"><div class="lab">الأول · قِف</div>${beads(true)}</div><div class="card"><div class="lab">الثاني · صِل</div>${beads(false)}</div></div>`;
      enableNext();
    });
  } else if (st.t === 'guess') {
    guessStep(st);
  } else if (st.t === 'find') {
    shell('ابحث في الآية', `<h2>اضغط الكلمتين اللتين آخرهما حرف عليه فتحة أو ضمة أو كسرة</h2>
      <div class="ayah">${st.words.map((w, k) => `<button data-k="${k}">${w}</button>`).join(' ')}</div><div id="fb"></div>`, false);
    const got = [];
    app.querySelectorAll('.ayah button').forEach(b => b.onclick = () => {
      const k = +b.dataset.k;
      if (got.includes(k)) return;
      got.push(k); b.classList.add(st.answer.includes(k) ? 'ok' : 'no');
      if (got.length < 2) return;
      const right = st.answer.every(a => got.includes(a));
      app.querySelectorAll('.ayah button').forEach(x => { x.disabled = true; if (st.answer.includes(+x.dataset.k)) x.classList.add('ok'); });
      document.getElementById('fb').innerHTML = `<div class="fb ${right ? 'ok' : 'no'}"><b>${right ? 'صحيح' : 'ليس تمامًا'}</b>
        «<span class="q">وَكَيۡ${R('فَ')}</span>» و«<span class="q">تَكۡفُرُو${R('نَ')}</span>»: وصلًا بزمن= ${ONE} واحدة، ووقفًا تُسكَّن بزمن= ${MORE}.
        <br>أمّا «<span class="q">وَأَنتُمۡ</span>» فآخرها عليه سكون، فهي وقفًا كما هي.</div>
        <div style="text-align:center;margin-top:10px">${pbtn(st.code, 'استمع')}</div>`;
      wire(); play(st.code, app.querySelector('#fb .play'));
      enableNext();
    });
  } else if (st.t === 'say') {
    sayStep({ title: 'اقرأها مرتين: صِل، ثم قِف', hint: 'اضغط «سجّل صوتك» واقرأ: «وَكَيۡفَ تَكۡفُرُونَ»، ثم «وَكَيۡفۡ» واقفًا. ثم قارن صوتك بالتسجيلين.',
      cards: `<div class="cards two">${card({ stop: false, word: `وَكَيۡ${R('فَ')} تَكۡفُرُونَ`, code: 'MN-L2-A-01-W' })}${card({ stop: true, word: `وَكَيۡ${R('فَ')}`, form: `وَكَيۡ${R('فۡ')}`, code: 'L2-A-01-Q' })}</div>` });
  } else if (st.t === 'check') {
    checkStep(st);
  } else if (st.t === 'end') {
    endStep();
  }
}
