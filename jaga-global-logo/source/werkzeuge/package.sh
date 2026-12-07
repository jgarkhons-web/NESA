#!/usr/bin/env bash
# package.sh <final-dir> <out-dir>  : builds the deliverable logo package from the final SVG masters
set -euo pipefail
FINAL="$1"; OUT="$2"; T="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$OUT"; mkdir -p "$OUT/svg/mono" "$OUT/png" "$OUT/favicon" "$OUT/social"
for f in logo-dark logo-light logo-dark-silver stacked-dark stacked-light mark mark-light wordmark-dark wordmark-light \
         app-icon app-icon-square avatar-round favicon favicon-16 favicon-24 favicon-32 favicon-48 \
         mark-16 mark-16-light mark-24 mark-24-light mark-32 mark-32-light; do
  [ -f "$FINAL/$f.svg" ] && cp "$FINAL/$f.svg" "$OUT/svg/$f.svg" || echo "WARN missing $f.svg"
done
python3 -I "$T/mono.py" "$OUT/svg/logo-dark.svg" "$OUT/svg/mono/logo-mono-white.svg" '#ffffff' >/dev/null
python3 -I "$T/mono.py" "$OUT/svg/logo-light.svg" "$OUT/svg/mono/logo-mono-black.svg" '#000000' >/dev/null
python3 -I "$T/mono.py" "$OUT/svg/mark.svg" "$OUT/svg/mono/mark-mono-white.svg" '#ffffff' >/dev/null
python3 -I "$T/mono.py" "$OUT/svg/mark-light.svg" "$OUT/svg/mono/mark-mono-black.svg" '#000000' >/dev/null
[ -f "$OUT/svg/stacked-dark.svg" ] && python3 -I "$T/mono.py" "$OUT/svg/stacked-dark.svg" "$OUT/svg/mono/stacked-mono-white.svg" '#ffffff' >/dev/null
[ -f "$OUT/svg/stacked-light.svg" ] && python3 -I "$T/mono.py" "$OUT/svg/stacked-light.svg" "$OUT/svg/mono/stacked-mono-black.svg" '#000000' >/dev/null
r(){ node "$T/render.js" "$OUT/svg/$1.svg" "$OUT/png/$2.png" "$3" "$4" 1 >/dev/null && echo "  png/$2.png"; }
r logo-dark logo-dark-2400 2400 transparent;  r logo-dark logo-dark-1200 1200 transparent;  r logo-dark logo-dark-on-black-2400 2400 '#060606'
r logo-light logo-light-2400 2400 transparent; r logo-light logo-light-1200 1200 transparent; r logo-light logo-light-on-white-2400 2400 white
r logo-dark-silver logo-dark-silver-2400 2400 transparent
[ -f "$OUT/svg/stacked-dark.svg" ] && r stacked-dark stacked-dark-1600 1600 transparent && r stacked-light stacked-light-1600 1600 transparent
r mark mark-1024 1024 transparent; r mark mark-512 512 transparent; r mark mark-256 256 transparent
r mark-light mark-light-1024 1024 transparent; r mark-light mark-light-512 512 transparent; r mark-light mark-light-256 256 transparent
r wordmark-dark wordmark-dark-2400 2400 transparent; r wordmark-light wordmark-light-2400 2400 transparent
r app-icon app-icon-1024 1024 transparent; r app-icon app-icon-512 512 transparent
[ -f "$OUT/svg/avatar-round.svg" ] && r avatar-round avatar-round-1024 1024 transparent
node "$T/render.js" "$OUT/svg/mono/logo-mono-black.svg" "$OUT/png/logo-mono-black-2400.png" 2400 transparent 1 >/dev/null
node "$T/render.js" "$OUT/svg/mono/logo-mono-white.svg" "$OUT/png/logo-mono-white-2400.png" 2400 transparent 1 >/dev/null
# favicon: pixel-hinted 16/24/32/48 cuts for the ICO, full-bleed square icon for iOS/Android (they round the corners)
if [ -f "$OUT/svg/favicon-16.svg" ] && [ -f "$OUT/svg/favicon-32.svg" ] && [ -f "$OUT/svg/app-icon-square.svg" ]; then
  python3 -I "$T/favicon.py" "$OUT/svg/app-icon-square.svg" "$OUT/favicon" "$OUT/svg/favicon-16.svg" "$OUT/svg/favicon-32.svg" \
    "$OUT/svg/favicon-48.svg" "$OUT/svg/favicon-24.svg"
  cp "$OUT/svg/favicon.svg" "$OUT/favicon/favicon.svg"
else
  python3 -I "$T/favicon.py" "$OUT/svg/app-icon.svg" "$OUT/favicon"
  cp "$OUT/svg/app-icon.svg" "$OUT/favicon/favicon.svg"
fi
node "$T/profile.js" "$OUT/svg" "$OUT/profilbilder" "${PROFILE_RATIO:-0.79}" >/dev/null && node "$T/profilepreview.js" "$OUT/profilbilder" "$OUT/profilbilder/vorschau.png" && echo "  profilbilder/ ok"
node "$T/ogimage.js" "$OUT/svg" "$OUT/social/og-image-1200x630.png"
node "$T/brandsheet.js" "$OUT/svg" "$OUT/logo-uebersicht.png"
node "$T/preview.js" "$OUT"
python3 -I "$T/svgcheck.py" "$OUT"/svg/*.svg "$OUT"/svg/mono/*.svg > "$OUT/.svgcheck.json" && echo "svgcheck: ok (no errors)" || { echo "svgcheck: ERRORS"; cat "$OUT/.svgcheck.json"; exit 1; }
grep -h '"warnings": \[[^]]' "$OUT/.svgcheck.json" | grep -v 'gradient present' && { echo "svgcheck: WARNINGS above"; } || echo "svgcheck: no warnings (except the gradient of logo-dark-silver)"
# nonzero vs evenodd: every SVG of the package must render pixel-identically with both fill rules (no overlapping contours
# -> safe for plotters, lasers, embroidery and evenodd-based converters)
node "$T/check_render.js" "$OUT"/svg/*.svg "$OUT"/svg/mono/*.svg > "$OUT/.fillrule.json" && echo "fill-rule test: ok (nonzero == evenodd in every file)" \
  || { echo "fill-rule test: FAILED"; grep -v '"diff":0' "$OUT/.fillrule.json" | cut -c1-200; exit 1; }
du -sh "$OUT"; find "$OUT" -type f | sort
