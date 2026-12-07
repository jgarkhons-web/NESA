// brandsheet_local.js <svg-dir> <out.png> '<sizes-json>' [html-out]  -> 1800 px wide overview sheet (logo-uebersicht.png)
// Local copy of tools/brandsheet.js for "J-Achse" (the shared tool stays unchanged, the other variant uses it), called by
// package_extra.sh after tools/package.sh. <sizes-json> = build.py --sizes. Changes against the shared tool:
//  - "Skalierung" at THIS logo's minimum sizes (master needs D >= 40 device px: horizontal 410 px, mark 44 px); below
//    them only the pixel cuts at their nominal size; every item labelled
//  - new section "Website-Navigation": logo-nav-*.svg (1x, 311 x 32 at DPR 1) and logo-nav-*-2x.svg at 622 x 64 device px
//    (= 311 x 32 at DPR 2), dark and light
//  - colours as in the README: #6f7783 only for secondary typography on light, not in the logo files; gradient stops
//  - after layout every image is measured (DPR 1 = device px): the script fails if a file is missing, a master is shown
//    below its minimum size or a pixel cut / nav file not at exactly its nominal size (rule() from package_check.js)
//  - [html-out]: the page source is also written there (for the text self-test of package_extra.sh)
//  - readable for the owner: captions 16 px, #9ca2ab on dark / #4a5059 on light, no capitals, every file with its full
//    path in the real spelling (svg/mono/logo-mono-black.svg); plain words (README terms), print values of the colours
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const { verify, fontDir } = require(path.join(__dirname, 'package_check.js'));
const [d, out, sj, htmlOut] = process.argv.slice(2); const S = JSON.parse(sj);
const b64 = f => { const p = path.join(d, f); if (!fs.existsSync(p)) throw new Error('missing ' + p); return 'data:image/svg+xml;base64,' + fs.readFileSync(p).toString('base64'); };
const FONT_DIR = fontDir();   // JAGA_FONTS or relative defaults (package_check.js)
const font = w => 'data:font/ttf;base64,' + fs.readFileSync(path.join(FONT_DIR, `InterTight-${w}.ttf`)).toString('base64');
const mono = 'data:font/ttf;base64,' + fs.readFileSync('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf').toString('base64');
const img = (f, w, extra = '') => `<img src="${b64(f)}" data-f="${f}" style="width:${w}px;${extra}">`;
const it = (f, w, cap) => `<div class="it">${img(f, w)}<span>${cap}</span></div>`;            // labelled size sample
const cap = f => `<span class="cap">svg/${f}</span>`;                                           // full path as in the package
const sw = (hex, name, druck, use) => `<div class="sw"><div class="chip" style="background:${hex}"></div><div class="lbl">${name} <span>${hex}</span> · Druck: ${druck}<br><em>${use}</em></div></div>`;
const [NW, NH] = S.nav;
const navcard = (tone, bg) => `<div class="card ${bg} nav">
  <div class="it">${img(`logo-nav-${tone}.svg`, NW)}<span>svg/logo-nav-${tone}.svg · ${NW} × ${NH} px · für normale PC-Bildschirme</span></div>
  <div class="it">${img(`logo-nav-${tone}-2x.svg`, 2 * NW)}<span>svg/logo-nav-${tone}-2x.svg · hier doppelt groß, auf der Website ${NW} × ${NH} px (Handy 240 px) · für Handy, Retina und alle anderen</span></div></div>`;
const html = `<html><head><meta charset="utf-8"><style>
@font-face{font-family:IT;font-weight:500;src:url(${font(500)})}@font-face{font-family:IT;font-weight:700;src:url(${font(700)})}@font-face{font-family:JB;src:url(${mono})}
body{margin:0;width:1800px;background:#0b0b0c;color:#f2f4f7;font-family:IT;padding:56px;box-sizing:border-box}
h1{font-weight:700;font-size:40px;margin:0 0 6px;letter-spacing:-.01em}.sub{color:#9ca2ab;font-size:18px;margin-bottom:44px}
h2{font-weight:700;font-size:20px;color:#c9ced6;margin:40px 0 14px}
.grid{display:grid;gap:14px}.g2{grid-template-columns:1fr 1fr}.g3{grid-template-columns:1fr 1fr 1fr}.g4{grid-template-columns:repeat(4,1fr)}
.card{border:1px solid #1e1f22;border-radius:12px;display:flex;align-items:center;justify-content:center;padding:40px 40px 52px;min-height:220px;position:relative}
.card.dark{background:#060606}.card.light{background:#fff}.card .cap{position:absolute;left:16px;bottom:12px;font-weight:500;font-size:16px;color:#9ca2ab}.card.light .cap,.card.light .it span{color:#4a5059}
.card img{flex:none}
.it{display:flex;flex-direction:column;align-items:flex-start;gap:10px}.it span{font-weight:500;font-size:16px;color:#9ca2ab;white-space:nowrap}
.sizes{flex-direction:column;align-items:flex-start;justify-content:flex-start;gap:26px;padding:30px 36px}
.row{display:flex;flex-wrap:wrap;gap:22px 30px;align-items:flex-end}.sep{width:1px;align-self:stretch;background:#2a2b2f}.card.light .sep{background:#dfe2e6}
.nav{flex-direction:column;align-items:flex-start;gap:30px;padding:34px 36px 30px}.nav .it span{white-space:normal;max-width:640px;line-height:1.35}
.hint{font-size:16px;color:#9ca2ab}.sw{display:flex;gap:12px;align-items:center}.chip{width:56px;height:56px;border-radius:10px;border:1px solid #2a2b2f;flex:none}.lbl{font-size:17px;line-height:1.45}.lbl span{color:#c9ced6;font:500 15px JB}.lbl em{font-style:normal;color:#9ca2ab;font-size:16px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:22px 28px;width:100%}
.grad{grid-column:1/-1;display:flex;gap:12px;align-items:center}.grad .bar{width:240px;height:22px;border-radius:6px;border:1px solid #2a2b2f;flex:none;background:linear-gradient(90deg,#c9ced6 0%,#e4e7ec 40%,#c9ced6 70%,#b3b9c3 100%)}
.type{font-size:44px;font-weight:700;letter-spacing:.28em;text-transform:uppercase}.type2{font-size:18px;color:#9ca2ab;margin-top:12px}
</style></head><body>
<h1>JAGA Global – Logo-System</h1><div class="sub">Übersicht aller Varianten · Welche Datei wofür: index.html · Alle Regeln: ANLEITUNG.html</div>
<h2>Primärlogo (horizontal)</h2>
<div class="grid g2"><div class="card dark">${img('logo-dark.svg', 640)}${cap('logo-dark.svg')}</div><div class="card light">${img('logo-light.svg', 640)}${cap('logo-light.svg')}</div></div>
<h2>Gestapelt · Silber-Variante</h2>
<div class="grid g3"><div class="card dark">${img('stacked-dark.svg', 300)}${cap('stacked-dark.svg')}</div><div class="card light">${img('stacked-light.svg', 300)}${cap('stacked-light.svg')}</div><div class="card dark">${img('logo-dark-silver.svg', 460)}${cap('logo-dark-silver.svg')}</div></div>
<h2>Website-Kopfzeile · svg/logo-nav-*.svg · am PC genau ${NW} × ${NH} px, auf dem Handy 240 px breit · Code in index.html</h2>
<div class="grid g2">${navcard('dark', 'dark')}${navcard('light', 'light')}</div>
<h2>Marke · App-Icon · Wortmarke</h2>
<div class="grid g4"><div class="card dark">${img('mark.svg', 160)}${cap('mark.svg')}</div><div class="card light">${img('mark-light.svg', 160)}${cap('mark-light.svg')}</div><div class="card light" style="gap:24px">${img('app-icon.svg', 150)}${img('avatar-round.svg', 150, 'border-radius:50%')}<span class="cap">svg/app-icon.svg · svg/avatar-round.svg</span></div><div class="card dark" style="flex-direction:column;gap:26px">${img('wordmark-dark.svg', 300)}${cap('wordmark-dark.svg')}</div></div>
<h2>Einfarbig (Schwarz / Weiß)</h2>
<div class="grid g2"><div class="card light">${img('mono/logo-mono-black.svg', 560)}${cap('mono/logo-mono-black.svg')}</div><div class="card dark">${img('mono/logo-mono-white.svg', 560)}${cap('mono/logo-mono-white.svg')}</div></div>
<h2>Kleinste Größen · am PC: Logo ${S.logo} px · gestapelt ${S.stacked} px · Marke ${S.mark} px · Schrift ${S.wordmark} px (Handy: die Hälfte) · im Druck: Logo ${S.print.logo.print} mm · gestapelt ${S.print.stacked.print} mm · Marke ${S.print.mark.print} mm · Schrift ${S.print.wordmark.print} mm</h2>
<div class="grid g2"><div class="card dark sizes">
  <div class="row">${it('logo-dark.svg', S.logo, `svg/logo-dark.svg · ${S.logo} px · kleinste Größe`)}</div>
  <div class="row">${it('mark.svg', 64, 'svg/mark.svg · 64 px')}${it('mark.svg', S.mark, `svg/mark.svg · ${S.mark} px · kleinste Größe`)}</div>
  <div class="row">${it('mark-32.svg', 32, 'svg/mark-32.svg')}${it('mark-24.svg', 24, 'svg/mark-24.svg')}${it('mark-16.svg', 16, 'svg/mark-16.svg')}</div>
  <div class="row">${it('favicon-32.svg', 32, 'svg/favicon-32.svg')}${it('favicon-16.svg', 16, 'svg/favicon-16.svg')}</div>
  <div class="row"><span class="hint">Die kleinen Pixel-Dateien nur genau in ihrer Größe (16, 24, 32 px) und nur am Bildschirm.</span></div></div>
<div class="card light sizes">
  <div class="row">${it('logo-light.svg', S.logo, `svg/logo-light.svg · ${S.logo} px · kleinste Größe`)}</div>
  <div class="row">${it('mark-light.svg', 64, 'svg/mark-light.svg · 64 px')}${it('mark-light.svg', S.mark, `svg/mark-light.svg · ${S.mark} px · kleinste Größe`)}</div>
  <div class="row">${it('mark-32-light.svg', 32, 'svg/mark-32-light.svg')}${it('mark-24-light.svg', 24, 'svg/mark-24-light.svg')}${it('mark-16-light.svg', 16, 'svg/mark-16-light.svg')}</div></div></div>
<h2>Farben · Schrift · im Druck: Logo nur in 100 % K (reines Schwarz), nicht 4-farbig</h2>
<div class="grid" style="grid-template-columns:1.3fr 1fr"><div class="card dark"><div class="cols">${sw('#060606', 'Schwarz', 'C0 M0 Y0 K100', 'Hintergrund; alle hellen Varianten (-light)')}${sw('#f2f4f7', 'Weiß', 'keine Farbe (Papierweiß)', '„JAGA“ auf dunklem Grund')}${sw('#c9ced6', 'Silber', 'etwa K20, nach Probedruck', 'Marke, „GLOBAL“ und Unterzeile auf dunklem Grund, Icons')}${sw('#6f7783', 'Silber dunkel', 'etwa K65', 'nur für Nebentexte auf hellem Grund, nicht im Logo')}
<div class="grad"><div class="bar"></div><div class="lbl">Silber-Verlauf <span>#c9ced6 · #e4e7ec · #c9ced6 · #b3b9c3</span> · nicht drucken<br><em>nur svg/logo-dark-silver.svg, nur auf „GLOBAL“, nur am Bildschirm</em></div></div></div></div>
<div class="card dark" style="flex-direction:column;align-items:flex-start"><div class="type">Jaga Global</div><div class="type2">Schrift: Inter Tight Bold · Unterzeile: JetBrains Mono</div></div></div>
</body></html>`;
if (htmlOut) fs.writeFileSync(htmlOut, html);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1800, height: 1200 }, deviceScaleFactor: 1 });
  await p.setContent(html); await p.waitForTimeout(250);
  const items = await p.evaluate(() => [...document.images].map(i => ({ src: i.dataset.f, w: i.getBoundingClientRect().width, ok: i.complete && i.naturalWidth > 0 })));
  const err = verify(items, S);
  if (err.length) { console.error('brandsheet_local: BAD ' + err.join(' | ')); await b.close(); process.exit(1); }
  await p.screenshot({ path: out, fullPage: true }); await b.close();
  console.log(`wrote ${out} (${items.length} images measured: none below its minimum size, cuts and nav at nominal size)`);
})().catch(e => { console.error(e); process.exit(1) });
