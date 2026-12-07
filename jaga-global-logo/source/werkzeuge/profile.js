// profile.js <svg-dir> <out-dir> [ratio=0.79]
// Profile pictures for social platforms: square, solid background, mark centred inside the circular crop at 79 % of the
// diameter (J and equator carry the disc; a small mark in a big circle reads as a button / coin / placeholder avatar).
// Two variants: dunkel (recommended) and hell. No silver gradient: the mark is always flat (rule of the logo system).
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [dir, out, ratioArg] = process.argv.slice(2);
if (!dir || !out) { console.error('usage: profile.js <svg-dir> <out-dir> [ratio]'); process.exit(1) }
const RATIO = parseFloat(ratioArg || '0.79');
const inner = f => { const s = fs.readFileSync(path.join(dir, f), 'utf8'); return s.replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '') };
const recolor = (s, c) => s.replace(/fill="(?!none)[^"]*"/g, `fill="${c}"`).replace(/fill:\s*(?!none)[^;"]+/g, `fill:${c}`);
const VARIANTS = {
  dunkel: { bg: '#060606', mark: recolor(inner('mark.svg'), '#c9ced6') },
  hell:   { bg: '#f2f4f7', mark: recolor(inner(fs.existsSync(path.join(dir, 'mark-light.svg')) ? 'mark-light.svg' : 'mark.svg'), '#060606') },
};
const PLATFORMS = [ // [file, size, note]
  ['whatsapp-640', 640], ['instagram-1080', 1080], ['tiktok-1080', 1080], ['facebook-1080', 1080],
  ['linkedin-800', 800], ['x-twitter-400', 400], ['youtube-800', 800], ['google-unternehmensprofil-720', 720],
  ['telegram-640', 640], ['threads-1080', 1080], ['pinterest-1080', 1080], ['xing-1024', 1024],
];
fs.mkdirSync(path.join(out, 'plattformen'), { recursive: true });
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1 });
  async function render(v, S, file, type = 'png') {
    const V = VARIANTS[v];
    const svg = `<svg id=root xmlns="http://www.w3.org/2000/svg" width="${S}" height="${S}" viewBox="0 0 ${S} ${S}"><defs><linearGradient id="pg" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8d95a1"/><stop offset=".38" stop-color="#f0f2f6"/><stop offset=".62" stop-color="#c9ced6"/><stop offset="1" stop-color="#7a828e"/></linearGradient></defs><rect width="${S}" height="${S}" fill="${V.bg}"/><g id="m">${V.mark}</g></svg>`;
    await p.setViewportSize({ width: S, height: S });
    await p.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    const info = await p.evaluate(([S, R]) => {
      const g = document.getElementById('m'); const bb = g.getBBox(); const k = (S * R) / Math.max(bb.width, bb.height);
      const tx = S / 2 - (bb.x + bb.width / 2) * k, ty = S / 2 - (bb.y + bb.height / 2) * k;
      g.setAttribute('transform', `translate(${tx} ${ty}) scale(${k})`);
      const lg = document.getElementById('pg'); // ~100deg diagonal across the mark's box, in mark units
      const cy = bb.y + bb.height / 2, dy = bb.width * Math.tan(10 * Math.PI / 180) / 2;
      lg.setAttribute('x1', bb.x); lg.setAttribute('x2', bb.x + bb.width); lg.setAttribute('y1', cy - dy); lg.setAttribute('y2', cy + dy);
      return { w: bb.width * k, h: bb.height * k };
    }, [S, RATIO]);
    const opts = { path: file, clip: { x: 0, y: 0, width: S, height: S }, type };
    if (type === 'jpeg') opts.quality = 95;
    await p.screenshot(opts); return info;
  }
  const rel = f => path.relative(out, f);
  for (const v of Object.keys(VARIANTS)) {
    const f = path.join(out, `profilbild-${v}-1080.png`); const i = await render(v, 1080, f); console.log(rel(f), Math.round(i.w) + 'x' + Math.round(i.h));
  }
  await render('dunkel', 1080, path.join(out, 'profilbild-dunkel-1080.jpg'), 'jpeg'); console.log('profilbild-dunkel-1080.jpg');
  for (const [name, S] of PLATFORMS) { const f = path.join(out, 'plattformen', name + '.png'); await render('dunkel', S, f); console.log(rel(f)) }
  await render('dunkel', 720, path.join(out, 'plattformen', 'google-unternehmensprofil-720.jpg'), 'jpeg');
  await b.close();
})().catch(e => { console.error(e); process.exit(1) });
