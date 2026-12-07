// check_render.js file.svg ...  -> one JSON line per file:
//   {file, w, h, diff}         diff = pixels that differ between the file as is (fill-rule nonzero) and the same file
//                              with fill-rule="evenodd" on every <path>, rendered large (3000 px wide for lockups,
//                              1200 px otherwise). 0 = no overlapping or self-overlapping contours anywhere.
//   + {n, alpha}               for pixel cuts (favicon-N.svg, mark-N[-light].svg): the alpha / luminance raster at N px, scale 1
//   + {nw, nh, alpha}          for the nav lockups (logo-nav-dark/light.svg): the alpha raster at the natural size, scale 1
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const files = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 1 });
  await p.setContent('<html><body></body></html>');
  let bad = 0;
  for (const f of files) {
    const src = fs.readFileSync(f, 'utf8');
    const eo = src.replace(/<path /g, '<path fill-rule="evenodd" ');
    const vb = (src.match(/viewBox="([^"]+)"/) || [])[1].split(/[ ,]+/).map(Number);
    const W = vb[2] / vb[3] > 2 ? 3000 : 1200, H = Math.round(W * vb[3] / vb[2]);
    const m = path.basename(f).match(/^(?:favicon|mark)-(\d+)(?:-light)?\.svg$/);
    const nav = /^logo-nav-(dark|light)\.svg$/.test(path.basename(f)) ? [+src.match(/width="([\d.]+)"/)[1], +src.match(/height="([\d.]+)"/)[1]] : null;
    const res = await p.evaluate(async ([a, c, W, H, n, nav]) => {
      const load = s => new Promise((ok, err) => { const i = new Image(); i.onload = () => ok(i); i.onerror = err; i.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(s))); });
      const draw = (img, w, h) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d'); x.drawImage(img, 0, 0, w, h); return x.getImageData(0, 0, w, h).data; };
      const A = await load(a), C = await load(c);
      const da = draw(A, W, H), dc = draw(C, W, H);
      let diff = 0; for (let i = 0; i < da.length; i += 4) if (da[i] !== dc[i] || da[i + 1] !== dc[i + 1] || da[i + 2] !== dc[i + 2] || da[i + 3] !== dc[i + 3]) diff++;
      const out = { w: W, h: H, diff };
      if (n) { const d = draw(A, n, n); const al = [], lu = []; for (let i = 0; i < d.length; i += 4) { al.push(d[i + 3]); lu.push(d[i]); } out.n = n; out.alpha = al; out.red = lu; }
      if (nav) { const d = draw(A, nav[0], nav[1]); const al = []; for (let i = 3; i < d.length; i += 4) al.push(d[i]); out.nw = nav[0]; out.nh = nav[1]; out.alpha = al; }
      return out;
    }, [src, eo, W, H, m ? +m[1] : 0, nav]);
    res.file = f; if (res.diff) bad++;
    console.log(JSON.stringify(res));
  }
  await b.close(); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2) });
