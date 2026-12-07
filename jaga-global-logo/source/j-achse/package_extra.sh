#!/usr/bin/env bash
# package_extra.sh <final-dir> <out-dir> : run AFTER the shared package.sh (werkzeuge/tools) on the same out-dir. The
# shared tools stay unchanged; everything specific to "J-Achse" happens here.
#
# Environment (all optional; no absolute paths in this file):
#   JAGA_TOOLS  folder of the shared tools (render.js, svgcheck.py, profile.js, profilepreview.js).
#               Default: <script>/../werkzeuge (repo layout source/j-achse + source/werkzeuge),
#               if that does not exist: <script>/../../tools (work layout concepts/final + tools).
#   JAGA_PY     python with skia-pathops + fonttools (for build.py). Default: a venv at <script>/../venv or
#               <script>/../../venv, else python3.
#   JAGA_FONTS  folder with InterTight-*.ttf (build.py, brandsheet_local.js). Default: <script>/../fonts/ttf,
#               <script>/../../fonts/ttf or <tools>/../fonts/ttf.
#
# Steps:
#  1. Navigation lockups (the shared package.sh copies a fixed file list that predates them): svg/logo-nav-*.svg,
#     png/logo-nav-{dark,light}-{1x,2x}.png; svgcheck without errors/warnings, nonzero == evenodd, pixel test of the
#     hinted mark at the natural size (build.py --check).
#  2. Minimum sizes (screen + print) from build.py --sizes: the one source for every later step.
#  3. Profile pictures re-rendered with this logo's avatar ratio (86 %, build.py AVATAR; the shared package.sh renders
#     them with its default 79 %): the mark is checked to fill exactly that share of the picture.
#  4. E-mail signature PNGs: png/mail-mark-{light,dark}-{24,48}.png (24 = the 24 px cut at its nominal size, 48 = the
#     master at 48 px = 2x file), png/mail-logo-{light,dark}-{410,820}.png (horizontal logo at the minimum width and 2x),
#     each on a solid background (white / #060606) so that it stays visible in the dark mode of mail apps.
#     4b. favicon/site.webmanifest rewritten (tools/favicon.py writes "any maskable" in one entry and no start_url):
#     one "any" and one "maskable" entry per size (same PNGs; the mark lies inside the maskable safe zone, checked),
#     start_url / scope / id "/", lang "de".
#     4c. druck/: vector PDFs of the print files at their print minimum, pure K (druck_pdf.py, compared with the SVGs).
#  5. README.md (the owner's guide) into the package; KONSTRUKTION.md stays in the source folder (the README names its
#     path in the repository: source/j-achse/KONSTRUKTION.md).
#  6. index.html + ANLEITUNG.html: package_fix.py (use table of the README first, druck/, minimum sizes, header logo
#     with the <picture> code and the phone rule, e-mail section, colour table with print values; README as HTML).
#  7. logo-uebersicht.png re-rendered with brandsheet_local.js (every image measured against its minimum size).
#  8. package_check.js: index.html at 1024/1280/1440/1920 px (DPR 1), no file below its minimum size.
#  9. Self-test: old sizes / labels / HiDPI statements and developer terms nowhere in the owner's files; README
#     minimum-size table = build.py --sizes; phone rule in README and index.html; no absolute paths, no e-mail
#     addresses in the text files of the package. Then the check logs (.svgcheck*.json, .fillrule.json, written by
#     tools/package.sh and step 1) leave the package: they go to <final>/work/logs/ (or $JAGA_LOGS).
set -euo pipefail
die() { echo "package_extra.sh: FEHLER: $*" >&2; exit 1; }
[ $# -eq 2 ] || die "Aufruf: bash package_extra.sh <final-ordner> <paket-ordner>"
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -d "$1" ] || die "Quellordner $1 fehlt"
FINAL="$(cd "$1" && pwd)"
[ -d "$2" ] || die "Paketordner $2 fehlt: erst package.sh laufen lassen"
OUT="$(cd "$2" && pwd)"

# ---- tools, python, fonts
if [ -n "${JAGA_TOOLS:-}" ]; then T="$JAGA_TOOLS"
elif [ -d "$HERE/../werkzeuge" ]; then T="$HERE/../werkzeuge"
else T="$HERE/../../tools"; fi
[ -d "$T" ] || die "Werkzeug-Ordner nicht gefunden ($T). Bitte JAGA_TOOLS=/pfad/zu/werkzeuge setzen."
T="$(cd "$T" && pwd)"
for f in render.js svgcheck.py profile.js profilepreview.js; do
  [ -f "$T/$f" ] || die "$f fehlt im Werkzeug-Ordner $T (JAGA_TOOLS prüfen)"; done
export JAGA_TOOLS="$T"
if [ -n "${JAGA_PY:-}" ]; then PY="$JAGA_PY"
else PY=python3; for v in "$HERE/../venv/bin/python" "$HERE/../../venv/bin/python"; do [ -x "$v" ] && { PY="$v"; break; }; done; fi
"$PY" -c 'import pathops, fontTools' 2>/dev/null \
  || die "$PY kann skia-pathops / fonttools nicht laden. JAGA_PY=/pfad/zu/python setzen (pip install skia-pathops fonttools)."
command -v python3 >/dev/null || die "python3 fehlt"
command -v node >/dev/null || die "node fehlt"
command -v pdftoppm >/dev/null || die "pdftoppm fehlt (poppler-utils), nötig für die Prüfung der Druck-PDFs"
node -e "require('playwright')" 2>/dev/null || die "node findet playwright nicht (npm install playwright)"
if [ -z "${JAGA_FONTS:-}" ]; then
  for d in "$HERE/../fonts/ttf" "$HERE/../../fonts/ttf" "$T/../fonts/ttf"; do
    [ -f "$d/InterTight-700.ttf" ] && { JAGA_FONTS="$(cd "$d" && pwd)"; break; }; done; fi
[ -n "${JAGA_FONTS:-}" ] && [ -f "$JAGA_FONTS/InterTight-700.ttf" ] || die "InterTight-700.ttf nicht gefunden. Bitte JAGA_FONTS=/pfad/zu/fonts setzen."
export JAGA_FONTS
echo "tools: $T | python: $PY | fonts: $JAGA_FONTS"

[ -d "$OUT/svg" ] && [ -f "$OUT/index.html" ] || die "erst package.sh auf $OUT laufen lassen"
grep -q 'Welche Datei wofür' "$OUT/index.html" && die "index.html ist schon nachbearbeitet: erst package.sh, dann dieses Skript genau einmal"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
pngsize() { python3 -I -c 'import sys,struct; b=open(sys.argv[1],"rb").read(24); print("%dx%d" % struct.unpack(">II", b[16:24]))' "$1"; }

# ---- 1. navigation lockups
for f in logo-nav-dark logo-nav-light logo-nav-dark-2x logo-nav-light-2x; do cp "$FINAL/$f.svg" "$OUT/svg/$f.svg"; done
node "$T/render.js" "$OUT/svg/logo-nav-dark.svg" "$OUT/png/logo-nav-dark-1x.png" 311 transparent 1 >/dev/null
node "$T/render.js" "$OUT/svg/logo-nav-light.svg" "$OUT/png/logo-nav-light-1x.png" 311 transparent 1 >/dev/null
node "$T/render.js" "$OUT/svg/logo-nav-dark-2x.svg" "$OUT/png/logo-nav-dark-2x.png" 311 transparent 2 >/dev/null
node "$T/render.js" "$OUT/svg/logo-nav-light-2x.svg" "$OUT/png/logo-nav-light-2x.png" 311 transparent 2 >/dev/null
python3 -I "$T/svgcheck.py" "$OUT"/svg/logo-nav-*.svg > "$OUT/.svgcheck-nav.json" || { cat "$OUT/.svgcheck-nav.json"; die "svgcheck nav: errors"; }
if grep -q '"warnings": \[[^]]' "$OUT/.svgcheck-nav.json"; then cat "$OUT/.svgcheck-nav.json"; die "svgcheck nav: warnings"; fi
echo "svgcheck nav: ok (no errors, no warnings)"
"$PY" "$FINAL/build.py" --check "$OUT"/svg/logo-nav-*.svg | grep -E 'logo-nav|checks:'
for f in dark light; do [ "$(pngsize "$OUT/png/logo-nav-$f-1x.png")" = 311x32 ] && [ "$(pngsize "$OUT/png/logo-nav-$f-2x.png")" = 622x64 ] \
  || die "png/logo-nav-$f-1x/2x.png: falsche Größe"; done

# ---- 2. minimum sizes: one source (build.py)
SIZES="$("$PY" "$FINAL/build.py" --sizes)"; echo "minimum sizes (build.py --sizes): $SIZES"
js() { python3 -I -c 'import sys,json; v=json.loads(sys.argv[1])
for k in sys.argv[2].split("."): v=v[k]
print(v)' "$SIZES" "$1"; }
L="$(js logo)"; RATIO="$(js avatar_ratio)"

# ---- 3. profile pictures with this logo's avatar ratio
rm -rf "$OUT/profilbilder"
PROF="$(node "$T/profile.js" "$OUT/svg" "$OUT/profilbilder" "$RATIO")"
node "$T/profilepreview.js" "$OUT/profilbilder" "$OUT/profilbilder/vorschau.png" >/dev/null
want="$(python3 -I -c 'import sys; r=round(1080*float(sys.argv[1])); print("%dx%d" % (r, r))' "$RATIO")"
echo "$PROF" | grep -q "profilbild-dunkel-1080.png $want" || { echo "$PROF"; die "Profilbild: Marke nicht $want px"; }
[ "$(find "$OUT/profilbilder" -name '*.png' | wc -l)" -ge 15 ] || die "Profilbilder unvollständig"
echo "profilbilder: re-rendered with mark = ${RATIO} of the picture (mark $want px in 1080 px, ring fully inside the round crop)"

# ---- 4. e-mail signature PNGs (solid background: visible in the dark mode of mail apps)
rp() { node "$T/render.js" "$OUT/svg/$1" "$OUT/png/$2" "$3" "$4" 1 >/dev/null; }
rp mark-24-light.svg mail-mark-light-24.png 24 white;   rp mark-light.svg mail-mark-light-48.png 48 white
rp mark-24.svg       mail-mark-dark-24.png  24 '#060606'; rp mark.svg     mail-mark-dark-48.png  48 '#060606'
rp logo-light.svg "mail-logo-light-$L.png" "$L" white;   rp logo-light.svg "mail-logo-light-$((2 * L)).png" "$((2 * L))" white
rp logo-dark.svg  "mail-logo-dark-$L.png"  "$L" '#060606'; rp logo-dark.svg "mail-logo-dark-$((2 * L)).png" "$((2 * L))" '#060606'
for t in light dark; do
  for n in 24 48; do [ "$(pngsize "$OUT/png/mail-mark-$t-$n.png")" = "${n}x${n}" ] || die "png/mail-mark-$t-$n.png: nicht ${n}x${n}"; done
  for w in "$L" "$((2 * L))"; do s="$(pngsize "$OUT/png/mail-logo-$t-$w.png")"; [ "${s%x*}" = "$w" ] || die "png/mail-logo-$t-$w.png: $s"; done
done
echo "mail PNGs: mail-mark-{light,dark}-{24,48}.png, mail-logo-{light,dark}-{$L,$((2 * L))}.png ($(pngsize "$OUT/png/mail-logo-light-$L.png"), $(pngsize "$OUT/png/mail-logo-light-$((2 * L)).png"))"

# ---- 4b. web app manifest: separate "any" / "maskable" entries, start_url, scope, id, lang
python3 -I - "$OUT/favicon" <<'EOF'
import sys, os, json, math
from PIL import Image
d = sys.argv[1]; m = json.load(open(os.path.join(d, 'site.webmanifest')))
icons = [i for i in m['icons'] if os.path.exists(os.path.join(d, i['src']))]
assert len(icons) == 2, 'site.webmanifest: icons'
# maskable safe zone: everything that is not the tile colour lies within 40 % of the size around the centre
for i in icons:
    im = Image.open(os.path.join(d, i['src'])).convert('RGB'); w, h = im.size; bg = im.getpixel((w // 2, 2)); px = im.load()
    r = max((math.hypot(x + .5 - w / 2, y + .5 - h / 2) for y in range(h) for x in range(w)
             if max(abs(a - b) for a, b in zip(px[x, y], bg)) > 24), default=0) / w
    assert r < 0.40, '%s: mark reaches %.3f of the size, outside the maskable safe zone (0.40)' % (i['src'], r)
    print('  %s: mark within %.1f %% of the size from the centre (safe zone 40 %%)' % (i['src'], 100 * r))
new = {'id': '/', 'name': m['name'], 'short_name': m['short_name'], 'lang': 'de', 'start_url': '/', 'scope': '/',
       'display': m.get('display', 'standalone'), 'theme_color': m['theme_color'], 'background_color': m['background_color'],
       'icons': [dict(src=i['src'], sizes=i['sizes'], type=i['type'], purpose=p) for p in ('any', 'maskable') for i in icons]}
json.dump(new, open(os.path.join(d, 'site.webmanifest'), 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('site.webmanifest: %d icons (any + maskable separately), start_url/scope/id "/", lang de' % len(new['icons']))
EOF

# ---- 4c. print PDFs (druck/): vector, page = file at its print minimum, pure K; each compared with its SVG
python3 -I "$FINAL/druck_pdf.py" "$OUT/svg" "$OUT/druck" "$SIZES" "$T/render.js" "$TMP"

# ---- 5. README (owner's guide)
cp "$FINAL/README.md" "$OUT/README.md"; echo "README.md copied"

# ---- 6. index.html
python3 -I "$FINAL/package_fix.py" "$OUT" "$SIZES"

# ---- 7. overview sheet (the page source goes to a temp dir for the text self-test, not into the package)
node "$FINAL/brandsheet_local.js" "$OUT/svg" "$OUT/logo-uebersicht.png" "$SIZES" "$TMP/logo-uebersicht.html"

# ---- 8. index.html rendered: no file below its minimum size, pixel cuts and nav files at their nominal size
node "$FINAL/package_check.js" "$OUT" "$SIZES"

# ---- 9. self-test
for f in "$OUT"/.svgcheck.json "$OUT"/.svgcheck-nav.json "$OUT"/.fillrule.json; do      # check logs: relative paths
  [ -f "$f" ] && sed -i "s#$OUT/##g" "$f"; done
fail=0
if grep -rIn -e '320 px' -e 'Marke 32 px' -e 'Akzent auf hellem Grund' -e 'Silber dunkel (auf Weiß)' -e 'DPR ≥ 1,5' -e 'DPR >= 1,5' \
     -e 'ab 82 mm' -e 'D ab 8 mm' "$OUT" "$TMP/logo-uebersicht.html" | cut -c1-200; then
  echo "self-test: old sizes / labels / HiDPI statements found (above)"; fail=1; fi
if grep -rInE -e '/(tmp|home|root|Users)/' -e '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}' "$OUT" | cut -c1-200; then
  echo "self-test: absolute path or e-mail address in the package (above)"; fail=1; fi
grep -q 'nur für Nebentexte auf hellem Grund, nicht im Logo' "$OUT/index.html" || { echo "self-test: #6f7783 row in index.html"; fail=1; }
grep -q 'nur für Nebentexte auf hellem Grund, nicht im Logo' "$TMP/logo-uebersicht.html" || { echo "self-test: #6f7783 label in logo-uebersicht"; fail=1; }
# the owner's files speak one plain language (README terms): no developer terms outside the code blocks; phone rule for
# the header logo in README and index.html (same line), no "311-409 px not intended"
python3 -I - "$OUT/README.md" "$OUT/index.html" "$OUT/ANLEITUNG.html" "$TMP/logo-uebersicht.html" <<'EOF' || fail=1
import sys, re, html
bad = 0
MQ = '@media (max-width: 420px) and (min-resolution: 2dppx) { .logo img { width: 240px; height: auto; } }'
for f in sys.argv[1:]:
    t = open(f, encoding='utf-8').read()
    if f.endswith(('README.md', 'index.html')) and MQ not in html.unescape(t):
        print('self-test: phone rule not in', f.rsplit('/', 1)[-1]); bad = 1
    t = re.sub(r'```.*?```|<pre>.*?</pre>', '', t, flags=re.S)
    t = re.sub(r'data:[^"]+', '', t)
    for w in ('DPR', 'Gerätepixel', 'gehintet', 'Master', 'Pixelschnitt', 'Nenngröße', 'Media Query', 'Tracking', 'Stopp',
              'Bildpunkte', 'sekundäre', 'nicht vorgesehen'):
        for m in re.finditer(re.escape(w), t):
            print('self-test: "%s" in %s: ...%s...' % (w, f.rsplit('/', 1)[-1], t[max(0, m.start() - 60):m.end() + 40].replace('\n', ' '))); bad = 1
sys.exit(bad)
EOF
# KONSTRUKTION.md: named with its repository path, not as a file of the package
grep -q 'source/j-achse/KONSTRUKTION.md' "$OUT/README.md" || { echo "self-test: KONSTRUKTION.md path in README"; fail=1; }
# use table first in index.html, druck/ complete, manifest
case "$(grep -o '<h2[^>]*>[^<]*' "$OUT/index.html" | head -1)" in *'Welche Datei wofür'*) ;; *) echo "self-test: use table not first"; fail=1;; esac
[ "$(find "$OUT/druck" -name '*.pdf' | wc -l)" -eq 11 ] || { echo "self-test: druck/ not 11 PDFs"; fail=1; }
python3 -I -c 'import sys,json; m=json.load(open(sys.argv[1])); assert m["start_url"]=="/" and m["scope"]=="/" and m["id"]=="/"
assert sorted(i["purpose"] for i in m["icons"])==["any","any","maskable","maskable"]' "$OUT/favicon/site.webmanifest" \
  || { echo "self-test: site.webmanifest"; fail=1; }
for f in logo-nav-dark logo-nav-light logo-nav-dark-2x logo-nav-light-2x; do
  grep -q "svg/$f.svg" "$OUT/index.html" || { echo "self-test: $f.svg not in index.html"; fail=1; }
  grep -q "data-f=\"$f.svg\"" "$TMP/logo-uebersicht.html" || { echo "self-test: $f.svg not in logo-uebersicht.png"; fail=1; }
done
for f in mail-mark-light-24 mail-mark-light-48 mail-mark-dark-24 mail-mark-dark-48 "mail-logo-light-$L" "mail-logo-light-$((2 * L))" \
         "mail-logo-dark-$L" "mail-logo-dark-$((2 * L))"; do
  grep -q "png/$f.png" "$OUT/README.md" || { echo "self-test: png/$f.png not in README.md"; fail=1; }; done
# README minimum-size table = build.py --sizes (screen px and print mm in the row of each file family)
row() { grep -F "| \`$1\`" "$OUT/README.md" | head -1; }
for k in logo stacked mark wordmark; do
  case $k in logo) n='logo-*.svg';; stacked) n='stacked-*.svg';; mark) n='mark*.svg';; wordmark) n='wordmark-*.svg';; esac
  r="$(row "$n")"; px="$(js "$k")"
  for want in "ab $px px" "ab $(js "print.$k.print") mm" "ab $(js "print.$k.stamp") mm" "ab $(js "print.$k.vinyl") mm"; do
    case "$r" in *"$want"*) ;; *) echo "self-test: README row $n lacks '$want'"; fail=1;; esac; done
done
case "$(row 'avatar-round.svg')" in *"ab $(js avatar) px"*) ;; *) echo "self-test: README avatar row"; fail=1;; esac
grep -q 'flex-shrink: 0' "$OUT/README.md" && grep -q 'nicht auf 30 px' "$OUT/README.md" || { echo "self-test: nav note in README"; fail=1; }
grep -q '(resolution: 1dppx)' "$OUT/README.md" || { echo "self-test: picture snippet in README"; fail=1; }
[ "$fail" = 0 ] || die "self-test failed"
echo "self-test: ok (no old sizes / labels / HiDPI statements / developer terms, README table = build.py --sizes, mail" \
     "files in README, phone rule in README + index.html, use table first, druck/ 11 PDFs, manifest, no absolute paths" \
     "or e-mail addresses, nav files in index.html and logo-uebersicht.png)"

# ---- check logs out of the package (tools/package.sh and step 1 write them into it)
LOGS="${JAGA_LOGS:-$FINAL/work/logs}"; mkdir -p "$LOGS"
for f in .svgcheck.json .svgcheck-nav.json .fillrule.json; do [ -f "$OUT/$f" ] && mv "$OUT/$f" "$LOGS/${f#.}"; done
left="$(find "$OUT" -name '.*' ! -path "$OUT")"; [ -z "$left" ] || die "hidden files in the package: $left"
echo "check logs moved to $(basename "$(dirname "$LOGS")")/$(basename "$LOGS")/ (svgcheck.json, svgcheck-nav.json, fillrule.json); no hidden files in the package"
