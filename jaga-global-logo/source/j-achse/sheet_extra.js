// sheet_extra.js <final-dir> <out.png> [base.png] : second part of sheet.png - favicon cuts at real pixel size (+ x8 zoom),
// transparent small marks (mark-16/24/32), the website navigation (logo-nav: 1x cut at DPR 1, -2x file at DPR 2, and
// for comparison the master lockup at the same 307 px = below its minimum), app icons + round avatar, and application
// examples (sign, vehicle, Google profile, browser tab, invoice footer / signature). Appended below tools/sheet.js output.
// Note: the "small sizes" row of tools/sheet.js (logo at 240/140/90 px, mark at 32/16 px) is the generic stress test of
// the shared tool - those sizes are below this logo's minimum sizes. The row is found in the base image and labelled
// "unter Mindestgröße – nicht verwenden"; the empty band below the base content (sheet.js renders at least 1200 px tall)
// is cut off, and the lower part uses the full width of the base image.
// Fonts: JAGA_FONTS (folder with InterTight-*.ttf), default ../fonts/ttf, ../../fonts/ttf or $JAGA_TOOLS/../fonts/ttf.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [d, out, base] = process.argv.slice(2);
const baseImg = base ? fs.readFileSync(base) : null;            // output of tools/sheet.js, placed on top
const W = baseImg ? Math.max(1600, baseImg.readUInt32BE(16)) : 1600;
const b64 = f => 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(d, f)).toString('base64');
const mono = 'data:font/ttf;base64,' + fs.readFileSync('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf').toString('base64');
const FONT_DIR = require(path.join(__dirname, 'package_check.js')).fontDir();
const font = w => 'data:font/ttf;base64,' + fs.readFileSync(path.join(FONT_DIR, `InterTight-${w}.ttf`)).toString('base64');
const RAS = {};   // real 1x rasters of the favicon cuts (filled in below), shown 1:1 and enlarged with hard pixels
const NAVR = {};  // nav lockups: 1x file at DPR 1, -2x file at DPR 2 (device pixels), master logo-dark.svg at 307 px
const navcell = (k, bg, label, w, h, z, cw) => `<div class="fv" style="background:${bg};padding:12px;box-sizing:border-box"><img src="${NAVR[k]}" style="width:${w}px;height:${h}px"><div style="width:${cw * z}px;height:${h * z}px;overflow:hidden"><img src="${NAVR[k]}" style="width:${w * z}px;height:${h * z}px;image-rendering:pixelated"></div><span>${label}</span></div>`;
const px = (f, s, z) => `<div class="fv"><img src="${RAS[f + s]}" style="width:${s}px;height:${s}px"><img src="${RAS[f + s]}" style="width:${s * z}px;height:${s * z}px;image-rendering:pixelated"><span>${f} @${s}px, 1:1 und x${z}</span></div>`;
const page = () => `<html><head><style>
@font-face{font-family:JB;src:url(${mono})}@font-face{font-family:IT;font-weight:500;src:url(${font(500)})}
body{margin:0;width:${W}px;background:#1a1a1a;font:11px JB;color:#888}.wrap{width:${W}px}
.base{position:relative;overflow:hidden}.base>img{display:block}
.warn{position:absolute;font:600 11px JB;letter-spacing:.06em;padding:3px 8px;border-radius:4px;white-space:nowrap}
.warn.d{background:#f2f4f7;color:#060606}.warn.l{background:#060606;color:#f2f4f7}
.note{padding:8px 12px 12px;font:12px JB;color:#bbb}
.row{display:flex;gap:12px;padding:0 12px 12px}.p{border:1px solid #333;padding:22px;display:flex;align-items:center;gap:26px;flex-direction:column;justify-content:center}
.fv{display:flex;flex-direction:column;align-items:flex-start;gap:8px}.fv img{image-rendering:pixelated}
.lab{font:11px JB;color:#888}
.van{position:relative;width:560px;height:250px;background:#f4f5f7;border-radius:26px 90px 18px 18px;box-shadow:inset 0 -14px 0 #e3e5e9}
.van .win{position:absolute;right:26px;top:22px;width:120px;height:78px;background:#2a2d33;border-radius:10px 60px 8px 8px}
.van .wh{position:absolute;bottom:-34px;width:84px;height:84px;border-radius:50%;background:#1b1c1f;border:12px solid #60646b;box-sizing:border-box}
.sign{width:400px;height:270px;background:#0b0b0c;border:1px solid #2b2d31;border-radius:6px;position:relative;display:flex;align-items:center;justify-content:center}
.sign i{position:absolute;width:9px;height:9px;border-radius:50%;background:#3a3d42}
.tab{width:330px;height:36px;background:#fff;border-radius:9px 9px 0 0;display:flex;align-items:center;gap:8px;padding:0 12px;font:500 12px IT;color:#202124}
.tabs{background:#dee1e6;padding:8px 8px 0;border-radius:8px 8px 0 0}.tabs.dk{background:#202124}.tabs.dk .tab{background:#35363a;color:#e8eaed}
</style></head><body>${baseImg ? `<div class="base" id="base"><img id="bimg" src="data:image/png;base64,${baseImg.toString('base64')}"></div><div class="note" id="bnote">↑ Reihe „small sizes“ (Standardtest von sheet.js): Logo bei 240 / 140 / 90 px und Marke bei 32 / 16 px = Master unter Mindestgröße – nicht verwenden. Mindestgrößen: Logo 410 px, Marke 44 px (die Marke bei 64 px ist in Ordnung). Für kleinere Darstellungen gibt es die Pixelschnitte und die Nav-Fassung (unten).</div>` : ''}<div class="wrap">
<div class="row">
 <div class="p" style="flex:1.6;background:#2b2b2b;flex-direction:row;align-items:flex-start;gap:26px">
  ${px('favicon-16.svg', 16, 6)}${px('favicon-24.svg', 24, 4)}${px('favicon-32.svg', 32, 3)}${px('favicon-48.svg', 48, 2)}
 </div>
 <div class="p" style="flex:1;background:#fff;flex-direction:row;gap:26px">
  <div class="fv"><img src="${b64('app-icon.svg')}" style="width:110px"><span>app-icon.svg (rx 112)</span></div>
  <div class="fv"><img src="${b64('app-icon-square.svg')}" style="width:110px;border-radius:25px"><span>app-icon-square.svg<br>(iOS/Android runden selbst)</span></div>
  <div class="fv"><img src="${b64('avatar-round.svg')}" style="width:110px;border-radius:50%"><span>avatar-round.svg<br>Google-Profil (Kreis)</span></div>
 </div>
</div>
<div class="row">
 <div class="p" style="flex:1.6;background:#fff;flex-direction:row;align-items:flex-start;gap:26px">
  ${px('mark-16-light.svg', 16, 6)}${px('mark-24-light.svg', 24, 4)}${px('mark-32-light.svg', 32, 3)}
  <div class="fv"><img src="${b64('mark-light.svg')}" style="width:44px;height:44px"><span>mark-light.svg @44px<br>(Master ab 44 px, D 40)</span></div>
 </div>
 <div class="p" style="flex:1;background:#fff;align-items:flex-start;gap:14px">
  <div style="font:500 13px IT;color:#202124;display:flex;align-items:center;gap:8px"><img src="${b64('mark-16-light.svg')}" style="width:16px;height:16px">Rechnungsfuß (HTML, Bildschirm) · jagaglobal.com · Nordhorn</div>
  <div style="font:500 15px IT;color:#202124;display:flex;align-items:center;gap:9px"><img src="${b64('mark-24-light.svg')}" style="width:24px;height:24px">E-Mail-Signatur · JAGA Global – Webdesign Nordhorn</div>
  <div style="font:500 13px IT;color:#e8eaed;background:#202124;padding:6px 10px;border-radius:6px;display:flex;align-items:center;gap:8px"><img src="${b64('mark-16.svg')}" style="width:16px;height:16px">Inline-Icon auf Dunkel (mark-16.svg)</div>
  <span class="lab">Kleinformen ohne Kachel, 1:1 – nur am Bildschirm in Nenngröße (PDF/Druck: Master)</span>
 </div>
</div>
<div class="row">
 <div class="p" style="flex:1;background:#2b2b2b;align-items:flex-start;gap:12px">
  <span class="lab" style="color:#bbb">Website-Navigation (Marke 30 px): jede Datei 1:1, darunter der Markenbereich vergrößert (harte Pixel)</span>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;width:100%">
  ${navcell('nd1', '#060606', 'logo-nav-dark.svg, DPR 1: gehinteter 30-px-Schnitt, Versalhöhe 20 px auf ganzen Pixeln (x4)', 311, 32, 4, 150)}
  ${navcell('nl1', '#ffffff', 'logo-nav-light.svg, DPR 1 (x4)', 311, 32, 4, 150)}
  ${navcell('nd2', '#060606', 'logo-nav-dark-2x.svg auf DPR 2: 622x64 Gerätepixel, Master-Marke (x2)', 622, 64, 2, 300)}
  ${navcell('old', '#060606', 'Vergleich: logo-dark.svg bei 307 px = Master mit D 30 px: unter der Mindestgröße, nicht verwenden (x4)', 307, 33, 4, 150)}
  </div>
 </div>
</div>
<div class="row">
 <div class="p" style="flex:1;background:#d9dbdf">
  <div class="tabs"><div class="tab"><img src="${b64('favicon-16.svg')}" style="width:16px;height:16px">JAGA Global – Webdesign Nordhorn</div></div>
  <div class="tabs dk"><div class="tab"><img src="${b64('favicon-16.svg')}" style="width:16px;height:16px">JAGA Global – Webdesign Nordhorn</div></div>
  <span class="lab">Browser-Tab, 16 px (1x)</span>
 </div>
 <div class="p" style="flex:1.05;background:#8b8f96">
  <div class="sign"><i style="left:14px;top:14px"></i><i style="right:14px;top:14px"></i><i style="left:14px;bottom:14px"></i><i style="right:14px;bottom:14px"></i>
   <img src="${b64('stacked-dark.svg')}" style="height:196px"></div>
  <span class="lab" style="color:#222">Außenschild 60 × 40 cm · stacked-dark.svg</span>
 </div>
 <div class="p" style="flex:1.5;background:#c4c8ce">
  <div class="van"><div class="win"></div><div class="wh" style="left:56px"></div><div class="wh" style="right:70px"></div>
   <img src="${b64('stacked-light.svg')}" style="position:absolute;left:150px;top:34px;height:166px"></div>
  <span class="lab" style="color:#222;margin-top:26px">Fahrzeug (Seitenfläche) · stacked-light.svg</span>
 </div>
</div></div></body></html>`;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1, viewport: { width: W, height: 100 } });
  for (const [f, s] of [['favicon-16.svg', 16], ['favicon-24.svg', 24], ['favicon-32.svg', 32], ['favicon-48.svg', 48],
                        ['mark-16-light.svg', 16], ['mark-24-light.svg', 24], ['mark-32-light.svg', 32]]) {
    await p.setContent(`<html><body style="margin:0;background:transparent"><img id=i src="${b64(f)}" style="display:block;width:${s}px;height:${s}px"></body></html>`);
    await p.waitForTimeout(60); const el = await p.$('#i');
    RAS[f + s] = 'data:image/png;base64,' + (await el.screenshot({ omitBackground: true })).toString('base64'); }
  for (const [k, f, w, h, dpr] of [['nd1', 'logo-nav-dark.svg', 311, 32, 1], ['nl1', 'logo-nav-light.svg', 311, 32, 1],
                                   ['nd2', 'logo-nav-dark-2x.svg', 311, 32, 2], ['old', 'logo-dark.svg', 307, 33, 1]]) {
    const q = await b.newPage({ deviceScaleFactor: dpr, viewport: { width: 700, height: 100 } });
    await q.setContent(`<html><body style="margin:0;background:transparent"><img id=i src="${b64(f)}" style="display:block;width:${w}px;height:${h}px"></body></html>`);
    await q.waitForTimeout(60); const el = await q.$('#i');
    NAVR[k] = 'data:image/png;base64,' + (await el.screenshot({ omitBackground: true })).toString('base64'); await q.close(); }
  await p.setContent(page()); await p.waitForTimeout(150);
  if (baseImg) {   // crop the empty band of the base image, find the "small sizes" row and label it
    const r = await p.evaluate(() => {
      const im = document.getElementById('bimg'); const cv = document.createElement('canvas');
      cv.width = im.naturalWidth; cv.height = im.naturalHeight; const x = cv.getContext('2d'); x.drawImage(im, 0, 0);
      const d = x.getImageData(0, 0, cv.width, cv.height).data, W = cv.width, H = cv.height;
      const bg = (px, py) => { const i = 4 * (py * W + px); return Math.abs(d[i] - 26) < 3 && Math.abs(d[i + 1] - 26) < 3 && Math.abs(d[i + 2] - 26) < 3; };
      let bottom = H - 1;                                       // last row with content
      while (bottom > 0) { let any = false; for (let px = 0; px < W; px += 2) if (!bg(px, bottom)) { any = true; break; } if (any) break; bottom--; }
      let top = bottom; while (top > 0 && !bg(20, top - 1)) top--;   // top of the last row (the "small sizes" panels)
      const mid = Math.round((top + bottom) / 2); let lx = 20;      // left edge of the light panel
      while (lx < W && !(d[4 * (mid * W + lx)] > 250 && d[4 * (mid * W + lx) + 1] > 250)) lx++;
      return { bottom, top, lx, H };
    });
    if (r.bottom - r.top < 60 || r.lx >= W - 100) throw new Error('small-sizes row not found in the base image: ' + JSON.stringify(r));
    await p.evaluate(r => {
      const b = document.getElementById('base'); b.style.height = (r.bottom + 1) + 'px';
      for (const [x, cls] of [[13, 'd'], [r.lx + 1, 'l']]) {
        const t = document.createElement('span'); t.className = 'warn ' + cls; t.style.left = (x + 10) + 'px'; t.style.top = (r.top + 4) + 'px';
        t.textContent = 'unter Mindestgröße – nicht verwenden (außer Marke 64 px)'; b.appendChild(t); }
    }, r);
    console.log(`base image: content up to y ${r.bottom} of ${r.H} (empty band of ${r.H - 1 - r.bottom} px cut), small-sizes row y ${r.top}-${r.bottom} labelled`);
  }
  await p.waitForTimeout(50); await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out); })()
  .catch(e => { console.error(e); process.exit(1); });
