// Review grid: node review.js out.png label=file.svg [label=file.svg ...]
// Each row: mark @280 dark, @280 light, then 64/32/16 px on dark and on light (device scale 1 = real pixels).
const { chromium } = require('playwright'); const fs = require('fs');
const out = process.argv[2]; const items = process.argv.slice(3).map(s => { const [l, f] = s.split('='); return { l, src: 'data:image/svg+xml;base64,' + Buffer.from(fs.readFileSync(f)).toString('base64') }; });
const cell = (bg, inner) => `<div style="background:${bg};padding:16px;display:flex;align-items:center;gap:22px;border:1px solid #333">${inner}</div>`;
const img = (src, w) => `<img src="${src}" style="width:${w}px;display:block;image-rendering:auto">`;
const rows = items.map(it => `<div style="display:grid;grid-template-columns:320px 320px 1fr 1fr;gap:8px;margin-bottom:8px">
 ${cell('#060606', img(it.src, 280) + `<span style="font:11px monospace;color:#777;writing-mode:vertical-rl">${it.l}</span>`)}
 ${cell('#ffffff', img(it.src, 280))}
 ${cell('#060606', [128, 64, 48, 32, 24, 16].map(w => img(it.src, w)).join(''))}
 ${cell('#ffffff', [128, 64, 48, 32, 24, 16].map(w => img(it.src, w)).join(''))}
</div>`).join('');
const html = `<html><body style="margin:0;background:#1a1a1a;width:1500px;padding:8px">${rows}</body></html>`;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1, viewport: { width: 1516, height: 400 } }); await p.setContent(html); await p.waitForTimeout(120); await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out); })().catch(e => { console.error(e); process.exit(1); });
