const { chromium } = require('playwright'); const fs=require('fs');
const A=JSON.parse(fs.readFileSync('tools/app.json'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:512,height:512}});
for(const [s,svg] of Object.entries(A)){await p.setContent(`<html><body style="margin:0">${svg.replace('<svg ','<svg width="512" height="512" ')}</body></html>`);await p.waitForTimeout(300);await p.screenshot({path:`prev/app-${s}.png`});}
await b.close();})();
