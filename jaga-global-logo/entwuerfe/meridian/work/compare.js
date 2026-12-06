// Side-by-side comparison sheet: node compare.js out.png a.svg b.svg ...
// Each SVG: 200px preview on dark and light, plus true 64/32/16 px renders (scale 1) shown pixelated and enlarged.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [out, ...files] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  const small = {};
  const b64s = {};
  for (const f of files) {
    const b64 = Buffer.from(fs.readFileSync(f)).toString('base64'); b64s[f] = b64; small[f] = {};
    for (const w of [16, 32, 64]) for (const bg of ['#060606', '#ffffff']) {
      await page.setContent(`<html><body style="margin:0;background:${bg};display:inline-block"><img id=i src="data:image/svg+xml;base64,${b64}" style="display:block;width:${w}px"></body></html>`);
      await page.waitForTimeout(30);
      const el = await page.$('#i'); const buf = await el.screenshot();
      small[f][w + bg] = buf.toString('base64');
    }
  }
  let html = '<html><body style="margin:0;background:#1a1a1a;font:11px monospace;color:#888;width:1500px">';
  for (const f of files) {
    html += `<div style="display:flex;gap:10px;align-items:center;padding:6px;border-bottom:1px solid #333">`;
    html += `<div style="width:120px;word-break:break-all">${path.basename(f)}</div>`;
    for (const bg of ['#060606', '#ffffff']) {
      html += `<div style="background:${bg};padding:10px;display:flex;gap:14px;align-items:center"><img src="data:image/svg+xml;base64,${b64s[f]}" style="width:180px">`;
      for (const w of [64, 32, 16]) html += `<img src="data:image/png;base64,${small[f][w + bg]}" style="width:${w * (w == 16 ? 6 : w == 32 ? 4 : 2)}px;image-rendering:pixelated">`;
      html += '</div>';
    }
    html += '</div>';
  }
  html += '</body></html>';
  const p2 = await browser.newPage({ deviceScaleFactor: 1, viewport: { width: 1500, height: 800 } });
  await p2.setContent(html); await p2.waitForTimeout(100);
  await p2.screenshot({ path: out, fullPage: true }); await browser.close(); console.log('wrote', out);
})().catch(e => { console.error(e); process.exit(1); });
