const { chromium } = require('/opt/node-tools/node_modules/playwright'); const fs=require('fs');
const out=process.argv[2]; const items=JSON.parse(process.argv[3]);
const rd=f=>'data:image/svg+xml;base64,'+Buffer.from(fs.readFileSync(f)).toString('base64');
let html='<html><body style="margin:0;background:#1a1a1a;padding:0">';
for(const [file,bg,w,label] of items){html+=`<div style="background:${bg};padding:24px;display:flex;align-items:center;gap:24px"><img src="${rd(file)}" style="width:${w}px"><span style="font:12px monospace;color:#888">${label}</span></div>`}
html+='</body></html>';
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1,viewport:{width:1200,height:800}});await p.setContent(html);await p.waitForTimeout(100);await p.screenshot({path:out,fullPage:true});await b.close();console.log('wrote',out)})();
