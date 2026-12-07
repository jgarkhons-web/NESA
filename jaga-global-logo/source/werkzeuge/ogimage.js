// ogimage.js <final-dir> <out.png> [claim]  -> 1200x630 dark social preview with the horizontal logo
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const FONTS = process.env.JAGA_FONTS || require('path').join(__dirname, '..', 'fonts', 'ttf');
const [d, out, claim = 'Websites, die Nordhorn staunen lassen'] = process.argv.slice(2);
const b64 = f => 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(d, f)).toString('base64');
const font = 'data:font/ttf;base64,' + fs.readFileSync(FONTS + '/InterTight-500.ttf').toString('base64');
const mono = 'data:font/ttf;base64,' + fs.readFileSync('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf').toString('base64');
const html = `<html><head><style>
@font-face{font-family:IT;src:url(${font})}@font-face{font-family:JB;src:url(${mono})}
body{margin:0;width:1200px;height:630px;background:#060606;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:44px;font-family:IT}
.claim{color:#9ca2ab;font-size:30px;letter-spacing:.01em}
.tag{color:#656b74;font:500 13px JB;letter-spacing:.16em;text-transform:uppercase;position:absolute;bottom:40px}
</style></head><body><img src="${b64('logo-dark.svg')}" style="width:620px"><div class="claim">${claim}</div><div class="tag">jagaglobal.com · Webdesign aus Nordhorn</div></body></html>`;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await p.setContent(html); await p.waitForTimeout(150); await p.screenshot({ path: out }); await b.close(); console.log('wrote', out) })().catch(e => { console.error(e); process.exit(1) });
