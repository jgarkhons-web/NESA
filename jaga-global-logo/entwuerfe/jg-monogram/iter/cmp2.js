const { chromium } = require('/opt/node-tools/node_modules/playwright'); const fs=require('fs');
const dir=process.argv[2]; const out=process.argv[3]; const rows=JSON.parse(process.argv[4]);
const rd=f=>'data:image/svg+xml;base64,'+Buffer.from(fs.readFileSync(f)).toString('base64');
let html='<html><body style="margin:0;background:#060606;padding:20px">';
for(const row of rows){html+='<div style="display:flex;gap:30px;align-items:flex-end;margin-bottom:30px">';
for(const v of row){const s=rd(`${dir}/${v}/mark.svg`);html+=`<div style="display:flex;flex-direction:column;gap:12px;align-items:center"><img src="${s}" style="height:200px"><div style="display:flex;gap:14px;align-items:flex-end"><img src="${s}" style="height:64px"><img src="${s}" style="height:32px"><img src="${s}" style="height:16px"></div><span style="font:12px monospace;color:#888">${v}</span></div>`}
html+='</div>'}
html+='</body></html>';
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1});await p.setContent(html);await p.waitForTimeout(100);await p.screenshot({path:out,fullPage:true});await b.close();console.log('wrote',out)})();
