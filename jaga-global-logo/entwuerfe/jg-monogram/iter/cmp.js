const { chromium } = require('/opt/node-tools/node_modules/playwright'); const fs=require('fs');
const dir=process.argv[2]; const vs=process.argv.slice(4); const out=process.argv[3];
const rd=f=>'data:image/svg+xml;base64,'+Buffer.from(fs.readFileSync(f)).toString('base64');
let html='<html><body style="margin:0;background:#060606;display:flex;gap:24px;padding:24px;align-items:flex-end">';
for(const v of vs){const s=rd(`${dir}/${v}/mark.svg`);html+=`<div style="display:flex;flex-direction:column;gap:14px;align-items:center"><img src="${s}" style="width:260px"><div style="display:flex;gap:16px;align-items:flex-end"><img src="${s}" style="width:64px"><img src="${s}" style="width:32px"><img src="${s}" style="width:16px"></div><span style="font:12px monospace;color:#888">${v}</span></div>`}
html+='</body></html>';
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1});await p.setContent(html);await p.waitForTimeout(100);await p.screenshot({path:out,fullPage:true});await b.close();console.log('wrote',out)})();
