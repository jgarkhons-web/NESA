// sheet_extra.js <final-dir> <out.png> [base.png] : second part of sheet.png - favicon cuts at real pixel size (+ x8 zoom),
// transparent small marks (mark-16/24/32), app icons + round avatar, and application examples (sign, vehicle, Google
// profile, browser tab, invoice footer / signature). Appended below tools/sheet.js output.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [d, out, base] = process.argv.slice(2);
const baseImg = base ? fs.readFileSync(base) : null;            // output of tools/sheet.js, placed on top
const W = baseImg ? Math.max(1600, baseImg.readUInt32BE(16)) : 1600;
const b64 = f => 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(d, f)).toString('base64');
const mono = 'data:font/ttf;base64,' + fs.readFileSync('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf').toString('base64');
const font = w => 'data:font/ttf;base64,' + fs.readFileSync(`${process.env.JAGA_FONTS || path.join(__dirname, '..', 'werkzeuge', 'fonts')}/InterTight-${w}.ttf`).toString('base64');
const RAS = {};   // real 1x rasters of the favicon cuts (filled in below), shown 1:1 and enlarged with hard pixels
const px = (f, s, z) => `<div class="fv"><img src="${RAS[f + s]}" style="width:${s}px;height:${s}px"><img src="${RAS[f + s]}" style="width:${s * z}px;height:${s * z}px;image-rendering:pixelated"><span>${f} @${s}px, 1:1 und x${z}</span></div>`;
const page = () => `<html><head><style>
@font-face{font-family:JB;src:url(${mono})}@font-face{font-family:IT;font-weight:500;src:url(${font(500)})}
body{margin:0;width:${W}px;background:#1a1a1a;font:11px JB;color:#888}.wrap{width:1600px}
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
</style></head><body>${baseImg ? `<img src="data:image/png;base64,${baseImg.toString('base64')}" style="display:block">` : ''}<div class="wrap">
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
  <div class="fv"><img src="${b64('mark-light.svg')}" style="width:64px;height:64px"><span>mark-light.svg @64px<br>(Master ab 32 px)</span></div>
 </div>
 <div class="p" style="flex:1;background:#fff;align-items:flex-start;gap:14px">
  <div style="font:500 13px IT;color:#202124;display:flex;align-items:center;gap:8px"><img src="${b64('mark-16-light.svg')}" style="width:16px;height:16px">Rechnungsfuß · jagaglobal.com · Nordhorn</div>
  <div style="font:500 15px IT;color:#202124;display:flex;align-items:center;gap:9px"><img src="${b64('mark-24-light.svg')}" style="width:24px;height:24px">E-Mail-Signatur · JAGA Global – Webdesign Nordhorn</div>
  <div style="font:500 13px IT;color:#e8eaed;background:#202124;padding:6px 10px;border-radius:6px;display:flex;align-items:center;gap:8px"><img src="${b64('mark-16.svg')}" style="width:16px;height:16px">Inline-Icon auf Dunkel (mark-16.svg)</div>
  <span class="lab">Kleinformen ohne Kachel, 1:1 (unter 32 px nur diese)</span>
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
  await p.setContent(page()); await p.waitForTimeout(150); await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out); })()
  .catch(e => { console.error(e); process.exit(1); });
