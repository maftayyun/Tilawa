const { chromium } = require('playwright'); const fs=require('fs'),path=require('path');
const DIR=process.argv[2], base='http://localhost:8765/';
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:360,height:640}});
await ctx.route(base+'**',r=>{const rel=decodeURIComponent(new URL(r.request().url()).pathname).replace(/^\/+/,'')||'index.html';const f=path.join(DIR,rel);if(!fs.existsSync(f)||fs.statSync(f).isDirectory())return r.fulfill({status:404,body:''});r.fulfill({status:200,body:fs.readFileSync(f),contentType:{'.html':'text/html','.js':'text/javascript','.webp':'image/webp','.png':'image/png','.json':'application/json','.ttf':'font/ttf','.jpg':'image/jpeg'}[path.extname(f)]||'application/octet-stream'})});

for(const ch of ['haraka','sakin']){for(let k=0;k<40;k++){const p=await ctx.newPage();await p.goto(base+"lesson.html#"+ch+"/"+k);await p.waitForTimeout(400);
const r=await p.evaluate(()=>({play:document.querySelectorAll('.layer button.play:not([style*=hidden])').length,mic:!!document.querySelector('#mic'),pill:document.querySelectorAll('.layer .pill').length,chbar:!!document.querySelector('.chbar'),cls:document.querySelector('.layer')?.className}));
console.log(ch,k,JSON.stringify(r)); await p.close();if(r.chbar)break;}}
await b.close();})();
