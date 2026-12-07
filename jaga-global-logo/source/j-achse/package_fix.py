#!/usr/bin/env python3
"""package_fix.py <package-dir> '<sizes-json>'  : post-processes the index.html written by tools/preview.js (the shared
tool stays unchanged; the other variant uses it) and writes ANLEITUNG.html. Called by package_extra.sh after README.md
and druck/ are in the package. <sizes-json> = build.py --sizes.

index.html (for the owner first, the website code under "Für die Person, die die Website baut"):
  - first section "Welche Datei wofür": the table of README.md (one source), every file name a link
  - "Druck · druck/": the print PDFs (package_extra.sh / druck_pdf.py) with their smallest print width
  - "Kleinste Größen": images at THIS logo's minimum sizes (horizontal 410 px, mark 44 px) plus the print minimum
    sizes; below them only the small pixel files at their own size (plain src: the page shows every file 1:1 at
    pixel density 1)
  - "Logo in der Kopfzeile": logo-nav-*.svg / -2x (SVG and PNG) plus the <picture> code with the phone rule (240 px
    at max-width 420 px and pixel density >= 2: the -2x file, mark 23 CSS px = 46 device px)
  - "E-Mail-Signatur": png/mail-logo-* and png/mail-mark-* (rendered by package_extra.sh) + code
  - "Farben": the table of README.md with the print column (one source) + the sentence for the print shop
  - "Favicon", "Link-Vorschau": website builder (Baukasten) line + code
  - captions 12 px, #9ca2ab on dark / #4a5059 on light, no capitals, full paths in their real spelling
  - plain language: the reasons (picture vs srcset, 125 %, gradient stops) stay in KONSTRUKTION.md
  - lockup grids with a minimum column width, so no lockup is squeezed below 410 px at DPR 1 (package_check.js)
ANLEITUNG.html: README.md as a readable page (small Markdown subset: headings, paragraphs, lists, tables, code blocks,
inline code, bold); file names that exist in the package become links.
Every replaced block must be found exactly once and must still contain the text it replaces, otherwise the script stops
(if tools/preview.js changes, this fails loudly instead of silently). Afterwards every local link (src, srcset, href)
of index.html and ANLEITUNG.html must exist in the package.
"""
import sys, os, re, json, html

d, S = sys.argv[1], json.loads(sys.argv[2])
f = os.path.join(d, 'index.html')
s = open(f, encoding='utf-8').read()
README = open(os.path.join(d, 'README.md'), encoding='utf-8').read()
NW, NH = S['nav']
PHONE_W = 240                       # nav logo on phones (CSS px), only at pixel density >= 2 (-> the -2x file)
PHONE_MQ = '(max-width: 420px) and (min-resolution: 2dppx)'
assert PHONE_MQ in README and f'width: {PHONE_W}px' in README, 'README: phone rule for the nav logo missing'


def block(s, start, end, must_contain, new):
    """replace s[start ... end) (end excluded) - both markers exactly once, the old block must contain must_contain"""
    assert s.count(start) == 1, 'marker not found exactly once: ' + start
    i = s.index(start); j = s.index(end, i)
    for t in must_contain:
        assert t in s[i:j], 'expected text not in block %r: %r' % (start, t)
    return s[:i] + new + s[j:]


def once(s, a, b):
    assert s.count(a) == 1, 'not found exactly once: ' + a
    return s.replace(a, b)


# ------------------------------------------------------------------ Markdown subset (README.md -> HTML)
def code_link(c):
    """inline code; a file or folder of the package becomes a link (placeholders/patterns: link to their folder)"""
    e = html.escape(c, quote=False); target = None
    if re.match(r'^[\w][\w./-]*$', c) and os.path.exists(os.path.join(d, c)):
        target = c
    elif ('<' in c or '*' in c) and '/' in c and not c.startswith('/'):
        folder = c[:c.rindex('/') + 1]
        if re.match(r'^[\w][\w./-]*/$', folder) and os.path.isdir(os.path.join(d, folder)):
            target = folder
    cl = ' class="s"' if len(c) <= 24 else ''                     # short code never breaks at its hyphens
    return f'<a href="{html.escape(target)}"><code{cl}>{e}</code></a>' if target else f'<code{cl}>{e}</code>'


def inline(t):
    codes = []
    def keep(m):
        codes.append(code_link(m.group(1))); return '\x00%d\x00' % (len(codes) - 1)
    t = re.sub(r'`([^`]+)`', keep, t)
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'\x00(\d+)\x00', lambda m: codes[int(m.group(1))], t)


def cells(row):
    """split a Markdown table row at | outside of `code`"""
    out, cur, code = [], '', False
    for ch in row.strip()[1:-1] if row.strip().endswith('|') else row.strip()[1:]:
        if ch == '`':
            code = not code
        if ch == '|' and not code:
            out.append(cur.strip()); cur = ''
        else:
            cur += ch
    out.append(cur.strip())
    return out


def table(rows, cls='', chips=False):
    head, body = cells(rows[0]), [cells(r) for r in rows[2:]]
    h = f'<table class="{cls}">' if cls else '<table>'
    h += '<tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr>\n'
    for r in body:
        first = inline(r[0])
        if chips:
            hx = re.search(r'#[0-9a-fA-F]{6}', r[1]).group(0)
            first = f'<span class="chip" style="background:{hx}"></span>' + first
        h += '<tr><td>' + first + '</td>' + ''.join(f'<td>{inline(c)}</td>' for c in r[1:]) + '</tr>\n'
    return h + '</table>'


def md_section(title):
    """lines of the README section '## title' (up to the next '## ')"""
    i = README.index('\n## ' + title + '\n') + len(title) + 5
    j = README.find('\n## ', i)
    return README[i:j if j > 0 else None].strip('\n').split('\n')


def md_table(lines):
    rows = [l for l in lines if l.startswith('|')]
    assert len(rows) >= 3, 'no table'
    return rows


def md_paragraphs_after_table(lines):
    rest = [l for l in lines[lines.index(md_table(lines)[-1]) + 1:]]
    return [p.strip() for p in '\n'.join(rest).split('\n\n') if p.strip()]


def md_to_html(md):
    lines, out, i = md.split('\n'), [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1; continue
        if l.startswith('```'):
            j = i + 1; buf = []
            while not lines[j].startswith('```'):
                buf.append(lines[j]); j += 1
            out.append('<pre><code>%s</code></pre>' % html.escape('\n'.join(buf), quote=False)); i = j + 1; continue
        m = re.match(r'(#{1,4}) (.*)', l)
        if m:
            n = len(m.group(1)); slug = re.sub(r'[^a-z0-9äöüß]+', '-', m.group(2).lower()).strip('-')
            out.append(f'<h{n} id="{slug}">{inline(m.group(2))}</h{n}>'); i += 1; continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append(lines[i]); i += 1
            out.append(table(rows)); continue
        m = re.match(r'(- |\d+\. )', l)
        if m:
            tag = 'ul' if m.group(1) == '- ' else 'ol'; items = []
            while i < len(lines) and re.match(r'(- |\d+\. )', lines[i]):
                items.append(re.sub(r'^(- |\d+\. )', '', lines[i])); i += 1
            out.append(f'<{tag}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tag}>'); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r'(```|#{1,4} |\||- |\d+\. )', lines[i]):
            buf.append(lines[i]); i += 1
        out.append('<p>' + inline(' '.join(buf)) + '</p>')
    return '\n'.join(out)


# ------------------------------------------------------------------ ANLEITUNG.html (README.md, readable)
anl = f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><title>JAGA Global – Logo-Anleitung</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{{margin:0;background:#fff;color:#16181c;font:16px/1.6 "Inter Tight",Inter,system-ui,sans-serif;padding:40px 24px}}
main{{max-width:980px;margin:0 auto}}h1{{font-size:30px;line-height:1.2;margin:0 0 16px}}
h2{{font-size:22px;margin:40px 0 12px;padding-top:12px;border-top:1px solid #e3e6ea}}h3{{font-size:18px;margin:28px 0 8px}}h4{{font-size:16px;margin:22px 0 6px}}
table{{border-collapse:collapse;width:100%;margin:12px 0 18px;font-size:15px}}td,th{{text-align:left;vertical-align:top;padding:7px 10px;border:1px solid #dfe2e6}}
th{{background:#f3f4f6;font-weight:600}}code{{font:14px "JetBrains Mono",ui-monospace,monospace;background:#f1f2f4;border-radius:4px;padding:1px 4px;overflow-wrap:anywhere}}
pre{{background:#0b0b0c;color:#e6e8eb;border-radius:10px;padding:14px 16px;overflow-x:auto}}pre code{{background:none;color:inherit;padding:0}}
a{{color:#1f4fa3}}a code{{color:#1f4fa3}}code.s{{white-space:nowrap}}.top{{color:#5b616b;font-size:14px;margin-bottom:24px}}
</style></head><body><main>
<div class="top">Dieselbe Anleitung wie <a href="README.md">README.md</a>, zum Lesen im Browser. Alle Dateien mit Bild: <a href="index.html">index.html</a></div>
{md_to_html(README)}
</main></body></html>
'''
open(os.path.join(d, 'ANLEITUNG.html'), 'w', encoding='utf-8').write(anl)


def it(src, w, cap, srcset=''):
    ss = f' srcset="{srcset}"' if srcset else ''
    return f'<figure class="it"><img src="{src}"{ss} style="width:{w}px"><figcaption>{cap}</figcaption></figure>'


# ---- CSS: lockup grids with a minimum column (card padding 2 x 28 + border: 480 -> image area >= 422 > 410),
#      size samples never shrink, labelled samples, notes, the 1x/2x nav grid, readable captions, the use table
css = ('.grid.wide{grid-template-columns:repeat(auto-fit,minmax(480px,1fr))}'
       '.grid.nav2{grid-template-columns:repeat(auto-fit,minmax(700px,1fr))}'
       '.card img{flex:none}.it{margin:0;display:flex;flex-direction:column;align-items:flex-start;gap:8px}'
       '.sizes{flex-direction:column;align-items:flex-start;gap:26px}.row{display:flex;flex-wrap:wrap;gap:20px 28px;align-items:flex-end}'
       '.note{color:#b4bac3;max-width:980px;margin:-4px 0 14px;font-size:15px}'
       'figcaption{font:400 12px/1.4 "Inter Tight",Inter,system-ui,sans-serif;letter-spacing:0;text-transform:none;color:#9ca2ab}'
       '.card.light figcaption{color:#4a5059}'
       'h2{font:600 16px/1.3 "Inter Tight",Inter,system-ui,sans-serif;letter-spacing:0;text-transform:none;color:#c9ced6}'
       'h2.dev{color:#f2f4f7;border-top:1px solid #2a2b2f;padding-top:22px}'
       'table.use{max-width:1240px}table.use td{vertical-align:top;font-size:15px;color:#d5d9df}table.use td:first-child{color:#f2f4f7;width:24%}'
       'table.use code,.files code{font-size:13px}table.use strong{color:#fff}'
       '.files{columns:2;max-width:980px;padding-left:20px;margin:0 0 10px;color:#9ca2ab;font-size:14px}.files li{margin:3px 0}'
       'code{font-variant-ligatures:none}:not(pre)>code{white-space:nowrap}pre{background:#060606;border:1px solid #1e1f22;border-radius:12px;padding:18px 20px;overflow-x:auto}'
       '@media (max-width:760px){body{padding:24px 16px}h1{font-size:28px}'
       '.grid,.grid.wide,.grid.nav2{grid-template-columns:1fr}.card{padding:28px 16px 22px;min-height:0}'
       'table.use,table.use tbody,table.use tr,table.use td{display:block;width:auto}table.use tr:first-child{display:none}'
       'table.use tr{border-bottom:1px solid #1e1f22;padding:10px 0}table.use td{border:0;padding:2px 0}table.use td:first-child{width:auto;font-weight:600}'
       'table:not(.use){display:block;overflow-x:auto}:not(pre)>code{white-space:normal;overflow-wrap:anywhere}.files{columns:1}'
       '.row img,.it img{max-width:100%;height:auto}}\n</style>')
s = once(s, '</style>', css)
s = once(s, '<div class="sub">Offline-Vorschau aller Dateien. Details und Regeln: <a href="README.md">README.md</a></div>',
         '<div class="sub">Alle Dateien des Logo-Pakets. Oben steht, welche Datei wofür (die Dateinamen sind Links). '
         'Alle Regeln: <a href="ANLEITUNG.html">ANLEITUNG.html</a> (dasselbe als Text: <a href="README.md">README.md</a>)</div>')

# ---- first section: "Welche Datei wofür" (the README table, one source)
use_lines = md_section('Welche Datei wofür')
use = (f'<h2>Welche Datei wofür</h2>\n{table(md_table(use_lines), "use")}\n'
       + ''.join(f'<p class="note" style="margin-top:12px">{inline(p)}</p>\n' for p in md_paragraphs_after_table(use_lines)))
s = once(s, '<h2>Primärlogo</h2><div class="grid">', use + '<h2>Primärlogo</h2><div class="grid wide">')
s = once(s, '<h2>Einfarbig</h2><div class="grid">', '<h2>Einfarbig</h2><div class="grid wide">')

# ---- Druck (print PDFs) + kleinste Größen + Kopfzeile + E-Mail (replaces the old scale section up to "Profilbilder")
L, M, P = S['logo'], S['mark'], S['print']
fam = lambda n: 'logo' if n.startswith('logo') else 'stacked' if n.startswith('stacked') else 'mark' if n.startswith('mark') else 'wordmark'
pdfs = sorted(x[:-4] for x in os.listdir(os.path.join(d, 'druck')) if x.endswith('.pdf'))
assert len(pdfs) >= 11, 'druck/: PDFs missing'
druck = (f'<h2>Druck · Ordner druck/</h2>\n'
         f'<p class="note">PDF für Druckerei, Stempel, Schild und Stick, in reinem Schwarz (100 % K) bzw. Weiß. '
         f'Jede PDF öffnet sich in ihrer kleinsten Druckgröße: nur größer ziehen; die weißen Fassungen sehen am Bildschirm leer aus.</p>\n'
         '<ul class="files">' + ''.join(f'<li><a href="druck/{n}.pdf"><code>druck/{n}.pdf</code></a> · ab {P[fam(n)]["print"]} mm</li>'
                                        for n in pdfs) + '</ul>\n')

scale = (f'<h2>Kleinste Größen · Logo {L} px · Marke {M} px</h2>\n'
         f'<p class="note">Am PC-Bildschirm: Logo ab {L} px, gestapelt ab {S["stacked"]} px, Marke ab {M} px, Schrift allein ab '
         f'{S["wordmark"]} px; auf dem Handy reicht die Hälfte. Im Druck: Logo ab {P["logo"]["print"]} mm, gestapelt ab '
         f'{P["stacked"]["print"]} mm, Marke ab {P["mark"]["print"]} mm, Schrift allein ab {P["wordmark"]["print"]} mm; '
         f'die kleinen Pixel-Dateien (<code>mark-16/24/32</code>, Favicon) nur am Bildschirm und nur genau in ihrer Größe.</p>\n'
         f'<div class="grid wide">\n'
         f'<figure class="card dark sizes"><div class="row">{it("svg/logo-dark.svg", L, f"svg/logo-dark.svg · {L} px · kleinste Größe")}</div>'
         f'<div class="row">{it("svg/mark.svg", 64, "svg/mark.svg · 64 px")}{it("svg/mark.svg", M, f"svg/mark.svg · {M} px · kleinste Größe")}</div>'
         f'<div class="row">{it("svg/mark-32.svg", 32, "svg/mark-32.svg · nur 32 px")}{it("svg/mark-24.svg", 24, "svg/mark-24.svg · nur 24 px")}'
         f'{it("svg/mark-16.svg", 16, "svg/mark-16.svg · nur 16 px")}'
         f'{it("favicon/favicon-32.png", 32, "favicon/favicon-32.png")}'
         f'{it("favicon/favicon-16.png", 16, "favicon/favicon-16.png")}'
         f'</div></figure>\n'
         f'<figure class="card light sizes"><div class="row">{it("svg/logo-light.svg", L, f"svg/logo-light.svg · {L} px · kleinste Größe")}</div>'
         f'<div class="row">{it("svg/mark-light.svg", 64, "svg/mark-light.svg · 64 px")}{it("svg/mark-light.svg", M, f"svg/mark-light.svg · {M} px · kleinste Größe")}</div>'
         f'<div class="row">{it("svg/mark-32-light.svg", 32, "svg/mark-32-light.svg · nur 32 px")}{it("svg/mark-24-light.svg", 24, "svg/mark-24-light.svg · nur 24 px")}'
         f'{it("svg/mark-16-light.svg", 16, "svg/mark-16-light.svg · nur 16 px")}</div></figure></div>\n')

snippet = f'''<!-- Logo in der Kopfzeile, dunkler Kopf -->
<a class="logo" href="/">
  <picture>
    <source media="(resolution: 1dppx)" srcset="/logo/logo-nav-dark.svg">
    <img src="/logo/logo-nav-dark-2x.svg" width="{NW}" height="{NH}" alt="JAGA Global">
  </picture>
</a>

<style>
  /* PC: genau {NW} x {NH} px, nicht schrumpfen, nicht auf 30 px setzen */
  .logo img {{ display: block; width: {NW}px; height: {NH}px; flex-shrink: 0; }}
  /* Handy: {PHONE_W} px breit (Handys bekommen die -2x-Datei, die Marke bleibt scharf) */
  @media {PHONE_MQ} {{ .logo img {{ width: {PHONE_W}px; height: auto; }} }}
</style>

<!-- heller Kopf: dieselben Zeilen mit logo-nav-light.svg / logo-nav-light-2x.svg -->
<!-- Server ohne SVG: logo-nav-dark-1x.png / logo-nav-dark-2x.png -->'''
assert '.logo img { display: block; width: %dpx; height: %dpx; flex-shrink: 0; }' % (NW, NH) in README, 'README: nav CSS differs'
assert '@media %s { .logo img { width: %dpx; height: auto; } }' % (PHONE_MQ, PHONE_W) in README, 'README: phone CSS differs'

MAILSNIP = f'''<!-- E-Mail-Signatur (HTML): Bild von der eigenen Website laden, Breite {L} px -->
<img src="https://jagaglobal.com/logo/mail-logo-light-820.png" width="{L}" alt="JAGA Global">
<!-- kleine Marke neben dem Namen -->
<img src="https://jagaglobal.com/logo/mail-mark-light-48.png" width="24" height="24" alt="">'''


def navlive(t, bg):
    return (f'<figure class="card {bg}"><picture><source media="(resolution: 1dppx)" srcset="svg/logo-nav-{t}.svg">'
            f'<img src="svg/logo-nav-{t}-2x.svg" width="{NW}" height="{NH}" alt="JAGA Global" style="width:{NW}px;height:{NH}px;flex-shrink:0"></picture>'
            f'<figcaption>svg/logo-nav-{t}.svg · so sieht es mit dem Code unten am PC aus ({NW} × {NH} px)</figcaption></figure>')


def navpx(t, bg):
    one = (f'<figure class="it"><img src="png/logo-nav-{t}-1x.png" style="width:{NW}px;height:{NH}px"><figcaption>'
           f'svg/logo-nav-{t}.svg und png/logo-nav-{t}-1x.png · {NW} × {NH} px · für normale PC-Bildschirme</figcaption></figure>')
    two = (f'<figure class="it"><img src="png/logo-nav-{t}-2x.png" style="width:{2 * NW}px;height:{2 * NH}px"><figcaption>'
           f'svg/logo-nav-{t}-2x.svg und png/logo-nav-{t}-2x.png · hier doppelt groß gezeigt, auf der Website {NW} × {NH} px '
           f'(Handy {PHONE_W} px) · für Handy, Retina und alle anderen Bildschirme</figcaption></figure>')
    return f'<figure class="card {bg} sizes">{one}{two}</figure>'


nav = (f'<h2 class="dev">Für die Person, die die Website baut · Logo in der Kopfzeile · svg/logo-nav-*.svg</h2>\n'
       f'<p class="note">Am PC genau {NW} × {NH} px, Handy: {PHONE_W} px breit; den Code unten unverändert übernehmen. '
       f'Die Datei ohne „-2x“ ist nur für normale PC-Bildschirme, die „-2x“-Datei für Handy, Retina und alle anderen; '
       f'der Code wählt selbst die richtige.</p>\n'
       f'<div class="grid wide">{navlive("dark", "dark")}{navlive("light", "light")}</div>\n'
       f'<div class="grid nav2" style="margin-top:14px">{navpx("dark", "dark")}{navpx("light", "light")}</div>\n'
       f'<pre><code>{html.escape(snippet, quote=False)}</code></pre>\n')

mail = (f'<h2>E-Mail-Signatur · png/mail-*</h2>\n'
        f'<p class="note">Logo: <code>png/mail-logo-light-820.png</code> einfügen und die Breite auf {L} px setzen '
        f'(Programm ohne Größeneinstellung: <code>png/mail-logo-light-{L}.png</code>); Marke neben dem Namen: '
        f'<code>png/mail-mark-light-48.png</code> mit 24 × 24 px (sonst <code>-24.png</code>). Dunkle Signatur: dieselben '
        f'Dateien mit <code>-dark</code>; der feste weiße bzw. schwarze Grund hält das Logo im Dunkelmodus sichtbar.</p>\n'
        f'<div class="grid wide"><figure class="card light sizes"><div class="row">'
        f'{it(f"png/mail-logo-light-{L}.png", L, f"png/mail-logo-light-{L}.png")}</div><div class="row">'
        f'{it("png/mail-mark-light-24.png", 24, "png/mail-mark-light-24.png")}{it("png/mail-mark-light-48.png", 24, "png/mail-mark-light-48.png · 24 px")}'
        f'</div></figure><figure class="card dark sizes"><div class="row">'
        f'{it(f"png/mail-logo-dark-{L}.png", L, f"png/mail-logo-dark-{L}.png")}</div><div class="row">'
        f'{it("png/mail-mark-dark-24.png", 24, "png/mail-mark-dark-24.png")}{it("png/mail-mark-dark-48.png", 24, "png/mail-mark-dark-48.png · 24 px")}'
        f'</div></figure></div>\n'
        f'<pre><code>{html.escape(MAILSNIP, quote=False)}</code></pre>\n')

s = block(s, '<h2>Skalierung</h2>', '<h2>Profilbilder', ['Mindestgrößen', 'svg/logo-dark.svg'], druck + scale + nav + mail)

# ---- profile pictures: captions with the file path
for a, b in (('>Dunkel · Empfehlung<', '>profilbilder/profilbild-dunkel-1080.png · Empfehlung<'),
             ('>Silber-Verlauf<', '>profilbilder/profilbild-silber-1080.png<'),       # only if preview.js shows it
             ('>Hell<', '>profilbilder/profilbild-hell-1080.png<'),
             ('>profilbilder/vorschau.png – echte Anzeigegrößen<', '>profilbilder/vorschau.png · so groß zeigen die Apps das Bild<')):
    if a == '>Silber-Verlauf<' and a not in s:
        continue
    s = once(s, a, b)
s = once(s, '<div class="grid" style="margin-top:14px">',
         '<p class="note" style="margin-top:14px">Für jede Plattform liegt ein fertiges Bild in '
         '<a href="profilbilder/plattformen/"><code>profilbilder/plattformen/</code></a>: so hochladen, nicht zuschneiden.</p>'
         '<div class="grid">')

# ---- Link-Vorschau: website builder + code
s = once(s, '<h2>Link-Vorschau</h2>',
         '<h2>Link-Vorschau</h2>\n<p class="note">Baukasten: <code>social/og-image-1200x630.png</code> ins Feld für das '
         'Social- oder Teilen-Bild hochladen (WordPress: im SEO-Plugin). Mit Code: <code>&lt;meta property="og:image" '
         'content="https://jagaglobal.com/social/og-image-1200x630.png"&gt;</code> in den <code>&lt;head&gt;</code> der Startseite.</p>')

# ---- Farben: the table of the README (one source) with the print column, + the sentences after it
col_lines = md_section('Farben')
colors = (f'<h2>Farben</h2>{table(md_table(col_lines), chips=True)}\n'
          + ''.join(f'<p class="note" style="margin-top:12px">{inline(p)}</p>\n' for p in md_paragraphs_after_table(col_lines)))
s = block(s, '<h2>Farben</h2>', '\n<h2>Favicon', ['#6f7783'], colors)

# ---- Favicon: website builder line + code (replaces the section of preview.js up to </body>)
fav = ('\n<h2 class="dev">Für die Person, die die Website baut · Favicon (Browser-Tab)</h2>\n'
       '<p class="note">Baukasten mit einem Feld „Website-Icon“: <a href="favicon/favicon.ico"><code>favicon/favicon.ico</code></a> '
       'hochladen, nimmt das Feld kein ICO: <a href="favicon/android-chrome-512.png"><code>favicon/android-chrome-512.png</code></a>. '
       'Eigene Website: den Ordner <code>favicon/</code> als <code>/favicon/</code> hochladen und diese Zeilen in den '
       '<code>&lt;head&gt;</code> jeder Seite setzen.</p>\n')
s = block(s, '\n<h2>Favicon einbinden</h2>', '</body>', ['favicon.ico', 'site.webmanifest'],
          fav + s[s.index('<pre><code>&lt;link rel="icon"'):s.index('</body>')])

open(f, 'w', encoding='utf-8').write(s)

# ---- every local link must exist (README.md, druck/, svg/, png/, favicon/ ...) in index.html and ANLEITUNG.html
n = 0
for page in ('index.html', 'ANLEITUNG.html'):
    t = open(os.path.join(d, page), encoding='utf-8').read()
    refs = set(re.findall(r'(?:src|href)="([^"#:]+)"', t))
    for ss in re.findall(r'srcset="([^"]+)"', t.split('<pre>')[0]):      # snippets in <pre> are examples (site paths)
        refs |= {c.strip().split(' ')[0] for c in ss.split(',')}
    missing = sorted(r for r in refs if not r.startswith('/') and not os.path.exists(os.path.join(d, r)))
    if missing:
        sys.exit('package_fix: %s links to missing files: %s' % (page, ', '.join(missing)))
    n += len(refs)
print('index.html: use table first (from README), druck/ (%d PDFs), sizes at %d / %d px, header logo %d x %d + phone %d px, '
      'colour table with print values (from README); ANLEITUNG.html written; %d local links all present'
      % (len(pdfs), L, M, NW, NH, PHONE_W, n))
