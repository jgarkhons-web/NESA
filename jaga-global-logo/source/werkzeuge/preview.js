// preview.js <package-dir>  -> writes <package-dir>/index.html (offline preview with relative paths)
const fs = require('fs'); const path = require('path'); const d = process.argv[2];
const ex = f => fs.existsSync(path.join(d, f));
const card = (bg, src, w, cap, extra = '') => ex(src) ? `<figure class="card ${bg}"><img src="${src}" style="width:${w}px;${extra}"><figcaption>${cap || src}</figcaption></figure>` : '';
const html = `<!doctype html><html lang="de"><head><meta charset="utf-8"><title>JAGA Global – Logo-Paket</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;background:#0b0b0c;color:#f2f4f7;font:16px/1.5 "Inter Tight",Inter,system-ui,sans-serif;padding:48px}
h1{font-size:34px;margin:0 0 4px;letter-spacing:-.01em}.sub{color:#9ca2ab;margin-bottom:36px}
h2{font:500 12px/1 "JetBrains Mono",ui-monospace,monospace;letter-spacing:.16em;text-transform:uppercase;color:#656b74;margin:40px 0 14px}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.card{margin:0;border:1px solid #1e1f22;border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:40px 28px 30px;gap:18px;min-height:180px}
.card.dark{background:#060606}.card.light{background:#fff}.card img{max-width:100%;height:auto}
figcaption{font:500 10px "JetBrains Mono",ui-monospace,monospace;letter-spacing:.14em;text-transform:uppercase;color:#656b74}
.sizes{flex-direction:row;flex-wrap:wrap;gap:30px;justify-content:flex-start}
table{border-collapse:collapse;width:100%;max-width:900px}td,th{text-align:left;padding:8px 10px;border-bottom:1px solid #1e1f22;font-size:14px}th{color:#9ca2ab;font-weight:500}
code{font:12px "JetBrains Mono",ui-monospace,monospace;color:#c9ced6}
.chip{display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:8px;border:1px solid #2a2b2f}
a{color:#c9ced6}
</style></head><body>
<h1>JAGA Global – Logo-Paket</h1><div class="sub">Offline-Vorschau aller Dateien. Details und Regeln: <a href="README.md">README.md</a></div>
<h2>Primärlogo</h2><div class="grid">${card('dark', 'svg/logo-dark.svg', 560)}${card('light', 'svg/logo-light.svg', 560)}${card('dark', 'svg/logo-dark-silver.svg', 560)}</div>
<h2>Gestapelt</h2><div class="grid">${card('dark', 'svg/stacked-dark.svg', 300)}${card('light', 'svg/stacked-light.svg', 300)}</div>
<h2>Marke · App-Icon · Wortmarke</h2><div class="grid">${card('dark', 'svg/mark.svg', 150)}${card('light', 'svg/mark-light.svg', 150)}${card('light', 'svg/app-icon.svg', 150, '', 'border-radius:22%')}${card('light', 'svg/avatar-round.svg', 150, 'svg/avatar-round.svg (rund)', 'border-radius:50%')}${card('dark', 'svg/wordmark-dark.svg', 320)}${card('light', 'svg/wordmark-light.svg', 320)}</div>
<h2>Einfarbig</h2><div class="grid">${card('light', 'svg/mono/logo-mono-black.svg', 520)}${card('dark', 'svg/mono/logo-mono-white.svg', 520)}${card('light', 'svg/mono/mark-mono-black.svg', 120)}${card('dark', 'svg/mono/mark-mono-white.svg', 120)}</div>
<h2>Skalierung</h2><div class="grid">
<figure class="card dark sizes"><img src="svg/logo-dark.svg" style="width:440px"><img src="svg/logo-dark.svg" style="width:320px"><img src="svg/mark.svg" style="width:64px"><img src="svg/mark.svg" style="width:32px"><img src="svg/mark-24.svg" style="width:24px"><img src="svg/mark-16.svg" style="width:16px"><img src="favicon/favicon-32.png" style="width:32px"><img src="favicon/favicon-16.png" style="width:16px"><figcaption>Mindestgrößen: horizontal 320 px · Marke 32 px · darunter mark-24 / mark-16</figcaption></figure>
<figure class="card light sizes"><img src="svg/logo-light.svg" style="width:440px"><img src="svg/logo-light.svg" style="width:320px"><img src="svg/mark-light.svg" style="width:64px"><img src="svg/mark-light.svg" style="width:32px"><img src="svg/mark-24-light.svg" style="width:24px"><img src="svg/mark-16-light.svg" style="width:16px"></figure></div>
<h2>Profilbilder (WhatsApp, Instagram, TikTok …)</h2><div class="grid">${card('light', 'profilbilder/profilbild-dunkel-1080.png', 220, 'Dunkel · Empfehlung', 'border-radius:50%')}${card('light', 'profilbilder/profilbild-silber-1080.png', 220, 'Silber-Verlauf', 'border-radius:50%')}${card('dark', 'profilbilder/profilbild-hell-1080.png', 220, 'Hell', 'border-radius:50%')}</div>
<div class="grid" style="margin-top:14px">${card('dark', 'profilbilder/vorschau.png', 1100, 'profilbilder/vorschau.png – echte Anzeigegrößen')}</div>
<h2>Link-Vorschau</h2><div class="grid">${card('dark', 'social/og-image-1200x630.png', 600, 'social/og-image-1200x630.png')}</div>
<h2>Farben</h2><table><tr><th>Name</th><th>Hex</th><th>Verwendung</th></tr>
<tr><td><span class="chip" style="background:#060606"></span>Schwarz</td><td><code>#060606</code></td><td>Hintergrund, Logo auf hellem Grund</td></tr>
<tr><td><span class="chip" style="background:#f2f4f7"></span>Weiß</td><td><code>#f2f4f7</code></td><td>Wortmarke auf dunklem Grund</td></tr>
<tr><td><span class="chip" style="background:#c9ced6"></span>Silber</td><td><code>#c9ced6</code></td><td>Marke / Akzent auf dunklem Grund</td></tr>
<tr><td><span class="chip" style="background:#6f7783"></span>Silber dunkel</td><td><code>#6f7783</code></td><td>Marke / Akzent auf hellem Grund</td></tr></table>
<h2>Favicon einbinden</h2><pre><code>&lt;link rel="icon" href="/favicon/favicon.ico" sizes="16x16 24x24 32x32 48x48"&gt;
&lt;link rel="apple-touch-icon" href="/favicon/apple-touch-icon.png"&gt;
&lt;link rel="manifest" href="/favicon/site.webmanifest"&gt;
&lt;meta name="theme-color" content="#060606"&gt;</code></pre>
</body></html>`;
fs.writeFileSync(path.join(d, 'index.html'), html); console.log('wrote', path.join(d, 'index.html'));
