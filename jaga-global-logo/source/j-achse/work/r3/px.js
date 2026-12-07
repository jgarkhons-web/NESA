// node px.js out.png bg zoom file:size ...  -> each file rendered at size (scale 1), shown 1:1 and enlarged (nearest)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [out, bg, zoom, ...items] = process.argv.slice(2); const Z = +zoom;
const b64 = f => 'data:image/svg+xml;base64,' + fs.readFileSync(f).toString('base64');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1, viewport: { width: 1600, height: 200 } });
  const cells = [];
  for (const it of items) { const [f, s] = it.split(':'); const S = +s;
    await p.setContent(`<html><body style="margin:0;background:${bg}"><img id=i src="${b64(f)}" style="display:block;width:${S}px;height:${S}px"></body></html>`);
    await p.waitForTimeout(40); const el = await p.$('#i'); const r = 'data:image/png;base64,' + (await el.screenshot()).toString('base64');
    cells.push(`<div style="display:flex;flex-direction:column;gap:6px;align-items:flex-start;padding:8px;border:1px solid #888"><img src="${r}" style="width:${S}px"><img src="${r}" style="width:${S * Z}px;image-rendering:pixelated"><span style="font:11px monospace;color:#888">${path.basename(f)} @${S}</span></div>`); }
  await p.setContent(`<html><body style="margin:0;background:${bg};display:flex;flex-wrap:wrap;gap:8px;padding:8px;width:1584px;align-items:flex-start">${cells.join('')}</body></html>`);
  await p.waitForTimeout(100); await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out);
})().catch(e => { console.error(e); process.exit(1) });
