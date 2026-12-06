// Render an SVG file to PNG with Chromium. node render.js in.svg out.png [width=1600] [bg=transparent] [scale=2]
const { chromium } = require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{ const [inp,out,w='1600',bg='transparent',sc='2']=process.argv.slice(2);
  if(!inp||!out){console.error('usage: render.js in.svg out.png [width] [bg] [scale]');process.exit(1)}
  const svg=fs.readFileSync(inp,'utf8'); const b64=Buffer.from(svg).toString('base64');
  const browser=await chromium.launch(); const page=await browser.newPage({deviceScaleFactor:parseFloat(sc)});
  await page.setContent(`<html><body style="margin:0;background:${bg};display:inline-block"><img id=i src="data:image/svg+xml;base64,${b64}" style="display:block;width:${w}px"></body></html>`);
  await page.waitForTimeout(80); const el=await page.$('#i'); await el.screenshot({path:out,omitBackground:bg==='transparent'}); await browser.close(); console.log('wrote',out); })().catch(e=>{console.error(e);process.exit(1)});
