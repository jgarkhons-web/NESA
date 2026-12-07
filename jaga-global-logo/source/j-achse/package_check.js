// package_check.js <package-dir> '<sizes-json>'  : renders <package-dir>/index.html at DPR 1 in several window widths and
// measures every logo image after layout. Fails (exit 1) if an image does not load, if a master file is shown below its
// minimum size, or if a pixel cut / nav file is not shown at exactly its nominal size. <sizes-json> = build.py --sizes.
// Also exports rule() for brandsheet_local.js (one place for "which file may be shown how small") and fontDir() (where
// the Inter Tight TTFs are: JAGA_FONTS, else ../fonts/ttf, ../../fonts/ttf or $JAGA_TOOLS/../fonts/ttf - no absolute paths).
const fs = require('fs'); const path = require('path');

function fontDir() {
  const need = 'InterTight-700.ttf';
  const env = process.env.JAGA_FONTS;
  if (env) { if (fs.existsSync(path.join(env, need))) return env; throw new Error(`JAGA_FONTS=${env} enthält kein ${need}`); }
  const c = [path.join(__dirname, '..', 'fonts', 'ttf'), path.join(__dirname, '..', '..', 'fonts', 'ttf')];
  if (process.env.JAGA_TOOLS) c.push(path.join(process.env.JAGA_TOOLS, '..', 'fonts', 'ttf'));
  for (const d of c) if (fs.existsSync(path.join(d, need))) return d;
  throw new Error(`${need} nicht gefunden (gesucht: ${c.join(', ')}). Ordner mit JAGA_FONTS=... angeben.`);
}

// minimum (or exact) display width in CSS px at DPR 1 for a package file; {} = no rule (wordmark, PNG previews ...)
function rule(src, S) {
  const b = path.basename(src.split(/[?#]/)[0]);
  let m;
  if ((m = b.match(/^logo-nav-(dark|light)-2x\.(svg|png)$/))) return { exact: 2 * S.nav[0], why: 'nav 2x file at DPR 2 (device px)' };
  if ((m = b.match(/^logo-nav-(dark|light)(-1x)?\.(svg|png)$/))) return { exact: S.nav[0], why: 'nav file, only at its natural size' };
  if ((m = b.match(/^(?:mark|favicon)-(\d+)(?:-light)?\.(svg|png)$/))) return { exact: +m[1], why: 'pixel cut at its nominal size' };
  if (/^(logo-(dark|light|dark-silver)|logo-mono-(black|white))\.svg$/.test(b)) return { min: S.logo, why: 'horizontal lockup (D >= ' + S.master_min_d + ')' };
  if (/^(mark|mark-light|mark-mono-(black|white))\.svg$/.test(b)) return { min: S.mark, why: 'master mark (D >= ' + S.master_min_d + ')' };
  if (/^stacked-(dark|light)\.svg$/.test(b)) return { min: S.stacked, why: 'stacked lockup' };
  if (/^wordmark-(dark|light)\.svg$/.test(b)) return { min: S.wordmark, why: 'wordmark (cap height >= 12 px)' };
  if ((m = b.match(/^mail-mark-(dark|light)-(24|48)\.png$/))) return { exact: 24, why: 'mail mark, shown at 24 x 24 px (48 = 2x file)' };
  if ((m = b.match(/^mail-logo-(dark|light)-(410|820)\.png$/))) return { min: S.logo, why: 'mail logo (horizontal lockup)' };
  if (/^app-icon(-square)?\.svg$/.test(b)) return { min: S.app_icon, why: 'app icon' };
  if (/^avatar-round\.svg$/.test(b)) return { min: S.avatar, why: 'round avatar' };
  return {};
}

// list of {src, w} -> list of error strings
function verify(items, S) {
  const err = [];
  for (const it of items) {
    if (!it.ok) { err.push(`${it.src}: not loaded`); continue; }
    const r = rule(it.src, S), w = Math.round(it.w * 100) / 100;
    if (r.min !== undefined && w < r.min - 0.01) err.push(`${it.src}: ${w} px < ${r.min} px (${r.why})`);
    if (r.exact !== undefined && Math.abs(w - r.exact) > 0.01) err.push(`${it.src}: ${w} px != ${r.exact} px (${r.why})`);
  }
  return err;
}

module.exports = { rule, verify, fontDir };

if (require.main === module) {
  const { chromium } = require('playwright');
  const [dir, sj] = process.argv.slice(2); const S = JSON.parse(sj);
  const file = path.resolve(dir, 'index.html');
  (async () => {
    const b = await chromium.launch(); let bad = 0, n = 0;
    for (const vw of [1024, 1280, 1440, 1920]) {
      const p = await b.newPage({ viewport: { width: vw, height: 900 }, deviceScaleFactor: 1 });
      await p.goto('file://' + file); await p.waitForLoadState('load'); await p.waitForTimeout(150);
      // the image actually shown (srcset picks by DPR; at DPR 1 that is the 1x candidate = src)
      const items = await p.evaluate(() => [...document.images].map(i => ({
        src: decodeURIComponent((i.currentSrc || i.src).replace(/^.*?\/(?=(svg|png|favicon|profilbilder|social)\/)/, '')),
        w: i.getBoundingClientRect().width, ok: i.complete && i.naturalWidth > 0 })));
      const err = verify(items, S); n = items.length; bad += err.length;
      console.log(`index.html @${vw}px, DPR 1: ${items.length} images, ${err.length ? 'BAD ' + err.join(' | ') : 'all loaded, none below its minimum size'}`);
      await p.close();
    }
    await b.close();
    if (bad || !n) process.exit(1);
  })().catch(e => { console.error(e); process.exit(2); });
}
