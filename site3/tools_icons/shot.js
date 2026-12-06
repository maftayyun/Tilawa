// node shot.js <site dir> <out prefix> [scale]
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const DIR=process.argv[2], OUT=process.argv[3], SC=+(process.argv[4]||2), base='http://localhost:8765/';
const T={'.html':'text/html','.js':'text/javascript','.webp':'image/webp','.png':'image/png','.json':'application/json','.ttf':'font/ttf','.jpg':'image/jpeg','.svg':'image/svg+xml'};
(async()=>{const b=await chromium.launch();
for (const dark of [false, true]) {
const ctx=await b.newContext({viewport:{width:360,height:640},deviceScaleFactor:SC,colorScheme:dark?'dark':'light'});
await ctx.route(base+'**',r=>{const rel=decodeURIComponent(new URL(r.request().url()).pathname).replace(/^\/+/,'')||'index.html';const f=path.join(DIR,rel);if(!fs.existsSync(f)||fs.statSync(f).isDirectory())return r.fulfill({status:404,body:''});r.fulfill({status:200,body:fs.readFileSync(f),contentType:T[path.extname(f)]||'application/octet-stream'})});
await ctx.addInitScript(()=>{try{localStorage.setItem('tilawa-done',JSON.stringify({haraka:1,sakin:1}));localStorage.setItem('tilawa-checker','off');}catch(e){}});
const d=dark?'-dark':'';
const shot=async(url,name,fn)=>{const p=await ctx.newPage();await p.goto(base+url);await p.waitForTimeout(900);if(fn)await fn(p);await p.waitForTimeout(400);await p.screenshot({path:OUT+name+d+'.png'});await p.close();};
await shot('index.html','index',async p=>{await p.evaluate(()=>{const n=document.querySelector('.node');n&&n.scrollIntoView({block:'start'});window.scrollBy(0,-40);});});
await shot('lesson.html#haraka/3','play');
await shot('lesson.html#haraka/8','mic');
await shot('lesson.html#haraka/8','stop',async p=>{await p.evaluate(()=>{const b=[...document.querySelectorAll('.layer button.play')].find(x=>x.offsetParent&&getComputedStyle(x.parentNode).visibility!=='hidden');b.classList.add('on');b.innerHTML=STOP;});await p.waitForTimeout(200);});
await shot('lesson-p3.html#tafkhim/'+(process.env.P3END||'60'),'end');
await ctx.close();}
await b.close();})();
