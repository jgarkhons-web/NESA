// brandsheet.js <final-dir> <out.png>  -> 1800px wide overview sheet (Logo-Übersicht) as PNG
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const FONTS = process.env.JAGA_FONTS || require('path').join(__dirname, '..', 'fonts', 'ttf');
const [d, out] = process.argv.slice(2);
const b64 = f => fs.existsSync(path.join(d, f)) ? 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(d, f)).toString('base64') : '';
const font = w => 'data:font/ttf;base64,' + fs.readFileSync(`${FONTS}/InterTight-${w}.ttf`).toString('base64');
const mono = 'data:font/ttf;base64,' + fs.readFileSync('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf').toString('base64');
const sw = (hex, name) => `<div class="sw"><div class="chip" style="background:${hex}"></div><div class="lbl">${name}<br><span>${hex}</span></div></div>`;
const html = `<html><head><style>
@font-face{font-family:IT;font-weight:500;src:url(${font(500)})}@font-face{font-family:IT;font-weight:700;src:url(${font(700)})}@font-face{font-family:JB;src:url(${mono})}
body{margin:0;width:1800px;background:#0b0b0c;color:#f2f4f7;font-family:IT;padding:56px;box-sizing:border-box}
h1{font-weight:700;font-size:40px;margin:0 0 6px;letter-spacing:-.01em}.sub{color:#9ca2ab;font-size:18px;margin-bottom:44px}
h2{font:500 12px JB;letter-spacing:.16em;text-transform:uppercase;color:#656b74;margin:40px 0 14px}
.grid{display:grid;gap:14px}.g2{grid-template-columns:1fr 1fr}.g3{grid-template-columns:1fr 1fr 1fr}.g4{grid-template-columns:repeat(4,1fr)}
.card{border:1px solid #1e1f22;border-radius:12px;display:flex;align-items:center;justify-content:center;padding:40px;min-height:220px;position:relative}
.card.dark{background:#060606}.card.light{background:#fff}.card .cap{position:absolute;left:14px;bottom:10px;font:500 10px JB;letter-spacing:.14em;text-transform:uppercase;color:#656b74}
.sizes{display:flex;flex-wrap:wrap;gap:30px 34px;align-items:center;justify-content:flex-start;padding:30px 36px}
.sw{display:flex;gap:12px;align-items:center}.chip{width:56px;height:56px;border-radius:10px;border:1px solid #2a2b2f}.lbl{font-size:14px;line-height:1.35}.lbl span{color:#9ca2ab;font:500 11px JB;letter-spacing:.08em}
.type{font-size:44px;font-weight:700;letter-spacing:.28em;text-transform:uppercase}.type2{font:500 13px JB;letter-spacing:.16em;color:#9ca2ab;text-transform:uppercase;margin-top:10px}
.clear{position:relative;display:inline-block;padding:0}.clear img{display:block}.clear .box{position:absolute;border:1px dashed #6f7783;pointer-events:none}
</style></head><body>
<h1>JAGA Global – Logo-System</h1><div class="sub">Übersicht aller Varianten · Schwarz #060606 · Silber #c9ced6 · Inter Tight</div>
<h2>Primärlogo (horizontal)</h2>
<div class="grid g2"><div class="card dark"><img src="${b64('logo-dark.svg')}" style="width:640px"><span class="cap">logo-dark.svg</span></div><div class="card light"><img src="${b64('logo-light.svg')}" style="width:640px"><span class="cap">logo-light.svg</span></div></div>
<h2>Gestapelt · Silber-Variante</h2>
<div class="grid g3"><div class="card dark"><img src="${b64('stacked-dark.svg')}" style="width:300px"><span class="cap">stacked-dark.svg</span></div><div class="card light"><img src="${b64('stacked-light.svg')}" style="width:300px"><span class="cap">stacked-light.svg</span></div><div class="card dark"><img src="${b64('logo-dark-silver.svg')}" style="width:460px"><span class="cap">logo-dark-silver.svg</span></div></div>
<h2>Marke · App-Icon · Wortmarke</h2>
<div class="grid g4"><div class="card dark"><img src="${b64('mark.svg')}" style="width:160px"><span class="cap">mark.svg</span></div><div class="card light"><img src="${b64('mark-light.svg')}" style="width:160px"><span class="cap">mark-light.svg</span></div><div class="card light" style="gap:24px"><img src="${b64('app-icon.svg')}" style="width:150px"><img src="${b64('avatar-round.svg')}" style="width:150px;border-radius:50%"><span class="cap">app-icon.svg · avatar-round.svg</span></div><div class="card dark" style="flex-direction:column;gap:26px"><img src="${b64('wordmark-dark.svg')}" style="width:300px"><span class="cap">wordmark-dark.svg</span></div></div>
<h2>Einfarbig (Schwarz / Weiß)</h2>
<div class="grid g2"><div class="card light"><img src="${b64('mono/logo-mono-black.svg')}" style="width:560px"><span class="cap">mono/logo-mono-black.svg</span></div><div class="card dark"><img src="${b64('mono/logo-mono-white.svg')}" style="width:560px"><span class="cap">mono/logo-mono-white.svg</span></div></div>
<h2>Skalierung (Mindestgrößen: horizontal 320 px · Marke 32 px · darunter die Pixelschnitte)</h2>
<div class="grid g2"><div class="card dark sizes"><img src="${b64('logo-dark.svg')}" style="width:440px"><img src="${b64('logo-dark.svg')}" style="width:320px"><img src="${b64('mark.svg')}" style="width:64px"><img src="${b64('mark.svg')}" style="width:32px"><img src="${b64('mark-24.svg')}" style="width:24px"><img src="${b64('mark-16.svg')}" style="width:16px"><img src="${b64('favicon-32.svg')}" style="width:32px"><img src="${b64('favicon-16.svg')}" style="width:16px"></div>
<div class="card light sizes"><img src="${b64('logo-light.svg')}" style="width:440px"><img src="${b64('logo-light.svg')}" style="width:320px"><img src="${b64('mark-light.svg')}" style="width:64px"><img src="${b64('mark-light.svg')}" style="width:32px"><img src="${b64('mark-24-light.svg')}" style="width:24px"><img src="${b64('mark-16-light.svg')}" style="width:16px"></div></div>
<h2>Farben · Schrift</h2>
<div class="grid g2"><div class="card dark" style="justify-content:space-around">${sw('#060606','Schwarz (Hintergrund)')}${sw('#f2f4f7','Weiß (Schrift)')}${sw('#c9ced6','Silber (Akzent)')}${sw('#6f7783','Silber dunkel (auf Weiß)')}</div>
<div class="card dark" style="flex-direction:column;align-items:flex-start"><div class="type">Jaga Global</div><div class="type2">Inter Tight 700 · Tracking .28em · Unterzeilen: JetBrains Mono</div></div></div>
</body></html>`;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1800, height: 1200 }, deviceScaleFactor: 1 });
  await p.setContent(html); await p.waitForTimeout(200); await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out) })().catch(e => { console.error(e); process.exit(1) });
