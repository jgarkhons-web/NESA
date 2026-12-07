// node cmp.js out.png bg big small1,small2,... file1.svg file2.svg ...
// each file: one column with the big render + small renders at 1:1 and x4 nearest-neighbour (real raster, no smoothing)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [out, bg, big, smalls, ...files] = process.argv.slice(2);
const sizes = smalls.split(',').map(Number);
const b64 = f => 'data:image/svg+xml;base64,' + fs.readFileSync(f).toString('base64');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1, viewport: { width: 1600, height: 200 } });
  const ras = {};
  for (const f of files) for (const s of sizes) {
    await p.setContent(`<html><body style="margin:0;background:${bg}"><img id=i src="${b64(f)}" style="display:block;width:${s}px;height:${s}px"></body></html>`);
    await p.waitForTimeout(40); const el = await p.$('#i'); ras[f + s] = 'data:image/png;base64,' + (await el.screenshot()).toString('base64');
  }
  const col = f => `<div style="display:flex;flex-direction:column;gap:10px;align-items:center;padding:10px;border:1px solid #888">
    <img src="${b64(f)}" style="width:${big}px;height:${big}px">
    <div style="display:flex;gap:8px;align-items:flex-end">${sizes.map(s => `<img src="${ras[f + s]}" style="width:${s}px;height:${s}px">`).join('')}</div>
    <div style="display:flex;gap:8px;align-items:flex-end">${sizes.map(s => `<img src="${ras[f + s]}" style="width:${s * 4}px;height:${s * 4}px;image-rendering:pixelated">`).join('')}</div>
    <span style="font:12px monospace;color:#888">${path.basename(f)}</span></div>`;
  await p.setContent(`<html><body style="margin:0;background:${bg};display:flex;flex-wrap:wrap;gap:8px;padding:8px;width:1584px">${files.map(col).join('')}</body></html>`);
  await p.waitForTimeout(100); await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out);
})().catch(e => { console.error(e); process.exit(1) });
