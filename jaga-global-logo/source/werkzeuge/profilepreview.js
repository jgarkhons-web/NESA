// profilepreview.js <profile-dir> <out.png> : circle-cropped profile pictures at real display sizes, dark + light UI
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const FONTS = process.env.JAGA_FONTS || require('path').join(__dirname, '..', 'fonts', 'ttf');
const [d, out] = process.argv.slice(2);
const img = f => 'data:image/png;base64,' + fs.readFileSync(path.join(d, f)).toString('base64');
const IT = n => 'data:font/ttf;base64,' + fs.readFileSync(`${FONTS}/InterTight-${n}.ttf`).toString('base64');
const JB = 'data:font/ttf;base64,' + fs.readFileSync('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf').toString('base64');
const has = f => fs.existsSync(path.join(d, f));
const dk = img('profilbild-dunkel-1080.png'), sv = has('profilbild-silber-1080.png') ? img('profilbild-silber-1080.png') : null, hl = img('profilbild-hell-1080.png');
const sizes = [[32, 'Kommentar'], [40, 'Chatliste klein'], [49, 'WhatsApp-Chatliste'], [56, 'Story-Leiste'], [77, 'Insta-Profil (Mobil)'], [110, 'Profilseite'], [180, 'Profilseite groß']];
const row = (src, theme) => `<div class="row ${theme}">${sizes.map(([s, l]) => `<div class="cell"><img src="${src}" style="width:${s}px;height:${s}px"><span>${s} px<br>${l}</span></div>`).join('')}</div>`;
const chat = (src, theme) => `<div class="chat ${theme}">${[['JAGA Global', 'Ihre neue Website ist online ✓', '09:41'], ['Kundin', 'Danke, sieht super aus!', '09:12']].map(([n, m, t], i) => `<div class="msg">${i ? '<div class="ph"></div>' : `<img src="${src}">`}<div class="tx"><b>${n}</b><span>${m}</span></div><em>${t}</em></div>`).join('')}</div>`;
const html = `<html><head><style>
@font-face{font-family:IT;src:url(${IT(500)})}@font-face{font-family:IT;font-weight:700;src:url(${IT(700)})}@font-face{font-family:JB;src:url(${JB})}
body{margin:0;width:1600px;background:#141416;color:#f2f4f7;font-family:IT;padding:48px;box-sizing:border-box}
h1{font-size:30px;margin:0 0 6px}p.s{color:#9ca2ab;margin:0 0 34px;font-size:17px}
h2{font:500 12px JB;letter-spacing:.16em;text-transform:uppercase;color:#9ca2ab;margin:34px 0 12px}
.row{display:flex;align-items:flex-end;gap:34px;padding:28px 30px;border-radius:14px}
.row.dark{background:#000}.row.light{background:#fff;color:#111}
.cell{display:flex;flex-direction:column;align-items:center;gap:10px}.cell img{border-radius:50%;display:block}
.cell span{font:500 11px/1.4 JB;color:#8d95a1;text-align:center}
.chats{display:flex;gap:30px}.chat{flex:1;border-radius:14px;padding:8px 0}.chat.dark{background:#0b141a}.chat.light{background:#fff;color:#111}
.msg{display:flex;align-items:center;gap:14px;padding:12px 20px}.msg img{width:49px;height:49px;border-radius:50%}.msg .ph{width:49px;height:49px;border-radius:50%;background:#6f7783}
.tx{flex:1;display:flex;flex-direction:column;gap:3px}.tx b{font-size:17px}.tx span{color:#8696a0;font-size:15px}.msg em{font-style:normal;color:#8696a0;font-size:13px}
.big{display:flex;gap:30px}.big div{flex:1;display:flex;flex-direction:column;align-items:center;gap:12px;padding:26px;border-radius:14px;background:#000}.big img{width:300px;height:300px}
.big span{font:500 12px JB;letter-spacing:.12em;color:#9ca2ab;text-transform:uppercase}.round{border-radius:50%}
</style></head><body>
<h1>JAGA Global – Profilbild</h1><p class="s">So wirkt das Profilbild in echter Anzeigegröße, rund zugeschnitten wie bei WhatsApp, Instagram, TikTok &amp; Co.</p>
<h2>Varianten (rund und quadratisch)</h2>
<div class="big"><div><img class="round" src="${dk}"><span>Dunkel · Empfehlung</span></div>${sv ? `<div><img class="round" src="${sv}"><span>Silber-Verlauf</span></div>` : ''}<div style="background:#fff"><img class="round" src="${hl}"><span>Hell</span></div><div><img src="${dk}"><span>Quadratisch (LinkedIn-Seite, Google)</span></div></div>
<h2>Echte Größen · dunkles Design der Apps</h2>${row(dk, 'dark')}
<h2>Echte Größen · helles Design der Apps</h2>${row(dk, 'light')}
<h2>In der Chatliste</h2><div class="chats">${chat(dk, 'dark')}${chat(dk, 'light')}</div>
</body></html>`;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  await p.setContent(html); await p.waitForTimeout(200); await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out) })().catch(e => { console.error(e); process.exit(1) });
