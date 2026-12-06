// Build a review contact sheet for a concept dir containing logo-dark.svg, logo-light.svg, mark.svg (optional stacked-dark.svg)
// node sheet.js concept-dir out.png
const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
const d=process.argv[2], out=process.argv[3];
const rd=f=>{const p=path.join(d,f); return fs.existsSync(p)?'data:image/svg+xml;base64,'+Buffer.from(fs.readFileSync(p)).toString('base64'):null};
const dark=rd('logo-dark.svg'), light=rd('logo-light.svg'), mark=rd('mark.svg'), markL=rd('mark-light.svg')||rd('mark.svg'), stacked=rd('stacked-dark.svg'), stackedL=rd('stacked-light.svg');
const cell=(bg,src,w,label)=>src?`<div style="background:${bg};padding:28px;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:10px;border:1px solid #333"><img src="${src}" style="width:${w}px;display:block"><span style="font:11px/1 monospace;color:#888">${label}</span></div>`:'';
const html=`<html><body style="margin:0;background:#1a1a1a;font-family:sans-serif;width:1600px">
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:12px">
${cell('#060606',dark,640,'logo-dark @640px')}${cell('#ffffff',light,640,'logo-light @640px')}
${cell('#060606',mark,320,'mark @320 dark')}${cell('#ffffff',markL,320,'mark-light @320')}${stacked?cell('#060606',stacked,300,'stacked-dark @300'):''}${stackedL?cell('#ffffff',stackedL,300,'stacked-light @300'):''}
</div>
<div style="display:flex;gap:12px;padding:0 12px 12px">
 <div style="flex:1;background:#060606;padding:24px;display:flex;gap:30px;align-items:center;border:1px solid #333">
  <img src="${dark}" style="width:240px"><img src="${dark}" style="width:140px"><img src="${dark}" style="width:90px"><img src="${mark}" style="width:64px"><img src="${mark}" style="width:32px"><img src="${mark}" style="width:16px"><span style="font:11px monospace;color:#888">small sizes (dark)</span></div>
 <div style="flex:1;background:#fff;padding:24px;display:flex;gap:30px;align-items:center;border:1px solid #333">
  <img src="${light}" style="width:240px"><img src="${light}" style="width:140px"><img src="${light}" style="width:90px"><img src="${markL}" style="width:64px"><img src="${markL}" style="width:32px"><img src="${markL}" style="width:16px"><span style="font:11px monospace;color:#888">small sizes (light)</span></div>
</div></body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1,viewport:{width:1600,height:1200}});await p.setContent(html);await p.waitForTimeout(100);await p.screenshot({path:out,fullPage:true});await b.close();console.log('wrote',out)})().catch(e=>{console.error(e);process.exit(1)});
