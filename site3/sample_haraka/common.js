if (location.hash === '#phone' && window.top === window) {   // for walking the page at 360x640 from a wider browser
  document.body.innerHTML = '<div class="fr"><iframe src="' + location.pathname + location.search + '"></iframe></div>';
  throw 0;
}
const app = document.getElementById('app');
const N = STEPS.length;
let i = 0, score = 0;
const audio = new Audio();
let playing = null;
function play(code, btn) {
  if (playing) playing.classList.remove('on');
  audio.pause(); audio.src = 'audio/' + code + '.mp3'; audio.currentTime = 0;
  playing = btn || null; if (btn) btn.classList.add('on');
  audio.play().catch(() => {});
}
audio.onended = () => { if (playing) playing.classList.remove('on'); playing = null; };
const isMN = c => /^MN-/.test(c);
const pbtn = (code, label) => code ? `<button class="play" data-code="${code}">${label || 'استمع'}${isMN(code) ? ' · المنشاوي' : ''}</button>` : '<span class="note">لا تسجيل بعد</span>';
const ONE = 'حركة', MORE = 'حركة + بعض حركة';
const beads = (stop, lab) => `<div class="beads"><i></i>${stop ? '<i class="h"></i>' : ''}${lab === false ? '' : `<span class="bl">${stop ? MORE : ONE}</span>`}</div>`;
const modeTag = it => it.stop ? '<span class="mode">قِف</span>' : '<span class="mode wl">صِل</span>';
function wire() {
  app.querySelectorAll('.play').forEach(b => b.onclick = () => {
    play(b.dataset.code, b);
    const bd = b.closest('.card') && b.closest('.card').querySelector('.beads');
    if (bd) { bd.classList.remove('lit'); void bd.offsetWidth; bd.classList.add('lit'); }
  });
}
let onLeave = null;
function shell(tag, inner, canNext) {
  app.innerHTML = `<div class="top"><span>الخطوة ${i + 1} من ${N}</span><span class="bar"><i style="width:${(i + 1) / N * 100}%"></i></span></div>
    <div class="body"><div class="tag">${tag}</div>${inner}</div>
    <div class="foot"><button class="next" id="nx"${canNext ? '' : ' disabled'}>${i === N - 1 ? 'ابدأ من جديد' : (i === 0 ? 'ابدأ' : 'التالي')}</button></div>`;
  wire();
  document.getElementById('nx').onclick = () => {
    audio.pause(); if (onLeave) { onLeave(); onLeave = null; }
    if (i === N - 1) { i = 0; score = 0; } else i++; render(); scrollTo(0, 0);
  };
}
const enableNext = () => { document.getElementById('nx').disabled = false; };

// «حركة» or «حركة + بعض حركة»: the two answers for the red letter
function choose(it, onDone) {
  const box = app.querySelector('.opts');
  box.innerHTML = `<button class="opt" data-v="0">${ONE}</button><button class="opt" data-v="1">${MORE}</button>`;
  box.querySelectorAll('.opt').forEach(b => b.onclick = () => {
    const right = (b.dataset.v === '1') === it.stop;
    box.querySelectorAll('.opt').forEach(x => { x.disabled = true; if ((x.dataset.v === '1') === it.stop) x.classList.add('ok'); });
    if (!right) b.classList.add('no');
    onDone(right);
  });
}
const why = it => it.stop
  ? `تقف عليها، فيُسكَّن الحرف الأحمر: <span class="q">${it.form}</span>، بزمن= ${MORE}.${it.note ? '<br><span class="note">' + it.note + '</span>' : ''}`
  : `تصلها بما بعدها، فيُلفظ الحرف الأحمر مع حركته بزمن= ${ONE} واحدة.`;

function checkStep(st) {
  const it = st.it;
  const n = STEPS.slice(0, i + 1).filter(s => s.t === 'check').length;
  shell(`تحقّق ${n} من 3: عبارة لم ترها`, `<div style="text-align:center">${modeTag(it)}</div><div class="ayah said q">${it.word}</div>
    <h2>الحرف الأحمر يُلفظ بزمن:</h2><div class="opts"></div><div id="fb"></div>`, false);
  choose(it, right => {
    if (right) score++;
    document.getElementById('fb').innerHTML = `<div class="fb ${right ? 'ok' : 'no'}"><b>${right ? 'صحيح' : 'ليس تمامًا'}</b>${why(it)}</div>${beads(it.stop)}`;
    enableNext();
  });
}
function guessStep(st) {
  const it = st.it;
  shell('خمّن أولًا، ثم اسمع', `<div class="cards"><div class="card">${modeTag(it)}<div class="w q">${it.word}</div></div></div>
    <h2>الحرف الأحمر يُلفظ بزمن:</h2><div class="opts"></div><div id="fb"></div>`, false);
  choose(it, right => {
    document.getElementById('fb').innerHTML = `<div class="fb ${right ? 'ok' : 'no'}"><b>${right ? 'صحيح' : 'ليس تمامًا'}</b>${why(it)}</div>
      ${beads(it.stop)}${it.said ? `<p class="note" style="margin-top:10px">تسمعها في:</p><div class="said q">${it.said}</div>` : ''}
      <div style="text-align:center">${pbtn(it.code, 'استمع')}</div>`;
    wire(); const b = app.querySelector('#fb .play'); play(it.code, b);
    enableNext();
  });
}
function sayStep(st) {
  shell('دورك', `<h2>${st.title}</h2><div class="cards">${st.cards}</div>
    <div class="rec"><div class="row"><button class="recb" id="rb">سجّل صوتك</button><button class="play" id="mine" hidden>اسمع صوتك</button></div>
    <p class="note" id="rn">${st.hint} لا يُرسل تسجيلك إلى أي مكان.</p></div>`, true);
  const rb = document.getElementById('rb'), mine = document.getElementById('mine'), rn = document.getElementById('rn');
  let rec = null, url = null; const mineAudio = new Audio();
  rb.onclick = async () => {
    if (rec && rec.state === 'recording') { rec.stop(); return; }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const chunks = []; rec = new MediaRecorder(stream);
      rec.ondataavailable = e => chunks.push(e.data);
      rec.onstop = () => { stream.getTracks().forEach(t => t.stop()); if (url) URL.revokeObjectURL(url);
        url = URL.createObjectURL(new Blob(chunks, { type: rec.mimeType })); mine.hidden = false;
        rb.textContent = 'سجّل مرة أخرى'; rb.classList.remove('live'); rn.textContent = 'قارن: اسمع صوتك، ثم اسمع التسجيل.'; };
      rec.start(); rb.textContent = 'أوقف التسجيل'; rb.classList.add('live');
      setTimeout(() => { if (rec && rec.state === 'recording') rec.stop(); }, 8000);
    } catch (e) { rn.textContent = 'لم يُتح الميكروفون. اقرأ بصوت عالٍ، ثم استمع إلى التسجيل وقارن.'; }
  };
  mine.onclick = () => { audio.pause(); mineAudio.src = url; mineAudio.play().catch(() => {}); };
}
function endStep() {
  shell('انتهى الدرس', `<div class="end"><div class="score">${score} من 3</div></div>
    <p class="lead" style="text-align:center">في العبارات التي لم ترها من قبل.</p>
    <div class="quote">أخبرني برسالة قصيرة: «تعلّمتها»، أو «تهت عند الخطوة …» مع رقم الخطوة.</div>`, true);
}
