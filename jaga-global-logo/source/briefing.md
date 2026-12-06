# JAGA Global — Logo-Briefing (für Konzept-Agenten)

## Das Unternehmen
**JAGA Global** – Webdesign-Studio in **Nordhorn** (Grafschaft Bentheim, Deutschland), Domain jagaglobal.com.
Baut moderne Websites für lokale Betriebe: Restaurants, Cafés, Friseure, Studios, Werkstätten, Praxen.
Inhabergeführt, kleines Studio, das wie eine ernstzunehmende Agentur auftreten will. Claim: „Websites, die Nordhorn staunen lassen".
Tonalität: dunkel, präzise, hochwertig, technisch, ruhig. Schweizer Präzision statt Startup-Verspieltheit. Kein Kitsch, keine Swooshes.

## Bestehende Identität (muss weiterentwickelt, nicht ignoriert werden)
- **Farben** (Website): Hintergrund #060606 / #0b0b0c / #111112 · Schrift #f2f4f7 · gedämpft #9ca2ab · dim #656b74 ·
  **Silber-Akzent #c9ced6** · Silber hell #eef1f5 · Silber dunkel #6f7783 / #7a828e / #8d95a1 · kühles Highlight #cfe3f5.
  Silber-Verlauf: `linear-gradient(100deg,#8d95a1 0%,#f0f2f6 38%,#c9ced6 62%,#7a828e 100%)`.
  **Nur Schwarz / Weiß / Silber.** Keine andere Farbe (kein Blau, kein Gold).
- **Schrift**: Inter Tight (Display, Gewichte 400–800), JetBrains Mono (Labels, 11px, .16em Tracking, Versalien), Instrument Serif italic (nur redaktionelle Akzente, NICHT fürs Logo).
- **Aktuelles Nav-Logo**: 30px Globus-Marke + „JAGA GLOBAL", Gewicht 700, letter-spacing .3em, „GLOBAL" in Silber.
- **Aktuelles Favicon** (exakter Code):
  `<svg viewBox='0 0 64 64'><rect width='64' height='64' rx='14' fill='#060606'/><circle cx='32' cy='32' r='17' fill='none' stroke='#c9ced6' stroke-width='3'/><ellipse cx='32' cy='32' rx='7' ry='17' fill='none' stroke='#c9ced6' stroke-width='2'/><path d='M15 32h34' stroke='#c9ced6' stroke-width='2'/></svg>`
  (Kreis + eine Meridian-Ellipse + Äquatorlinie). Hero der Website: großer 3D-Drahtgitter-Globus.
- Referenz-Render der Wortmarke: ./test/wm-tight.png (Inter Tight 700, Tracking .3em)
  und des aktuellen Favicon-Globus als Fill-Geometrie: ./test/shapes.png (links).

## Ziel
Ein offizielles, eigenständiges Logo, das der Inhaber überall nutzen kann (Website, Visitenkarte, Rechnung, Social-Avatar, Favicon, Fahrzeug/Schild).
Es soll die bestehende Welt (schwarz/silber, Inter Tight, Globus-Motiv) erkennbar fortführen, aber als **gezeichnetes Markenzeichen** mit eigenem Charakter – nicht als generisches Icon.
Vermeiden: generischer Globus mit Swoosh, generische „G"-Tech-Logos, Telekom-artige Linien um eine Kugel, Clipart-Weltkarten.

## Abgabe pro Konzept (Dateinamen exakt so)
Dein Zielordner steht in deiner Aufgabe. Darin:
- `logo-dark.svg` – primäre horizontale Kombination (Marke + Wortmarke) für dunkle Hintergründe, transparent
- `logo-light.svg` – dieselbe Kombination für weiße/helle Hintergründe
- `mark.svg` – Marke allein, für dunkle Hintergründe (helle Farben)
- `mark-light.svg` – Marke allein, für helle Hintergründe
- `stacked-dark.svg` (optional) – gestapelte/zentrierte Variante
- `README.md` – 10–20 Zeilen: Konzeptname, Idee in 2 Sätzen, Konstruktion (Raster, Proportionen, Strichstärken), Verhalten bei kleinen Größen
- `sheet.png` – mit sheet.js erzeugt (Pflicht; ansehen, bevor du fertig meldest)

## Harte technische Regeln
1. **Self-contained SVG**: `xmlns`, `viewBox`, kein `<text>`, keine Fonts, keine externen Verweise/Bilder, kein Script, kein Filter, keine Mask/ClipPath/Use/Style. Verläufe (`<linearGradient>` in `<defs>`) nur für einen Silber-Effekt; alles muss auch flächig einfarbig funktionieren.
2. **Wortmarke als Pfade** über `textpath.py` mit **Inter Tight** (nie Schrift horizontal skalieren). Tracking für „JAGA GLOBAL" zwischen 0.18em und 0.32em, Gewicht 600–800. Zwei Zeilen/zwei Gewichte sind erlaubt, wenn begründet.
3. **Marke bevorzugt reine Flächen** (Fill-only) – nutze `shapes.py` (ring, ellipse_ring, arc, seg, bar, disc). Strokes sind im Konzept erlaubt, aber: max. 2 Strichstärken, konsistente Linienenden. Das finale Paket wird Fill-only.
4. **Mindeststärke** von Linien/Stegen in der Marke: ≥ 1/16 der Markenhöhe (überlebt 16 px). Keine Details feiner als 1/24 der Markenhöhe. Zähle Lücken mit: Zwischenräume ebenfalls ≥ 1/16.
5. `viewBox` eng ums Artwork + kleiner Rand (≈ 4 % der Höhe). Zahlen auf ≤ 3 Dezimalen.
6. **Farben**: dunkle Varianten – Wortmarke #f2f4f7 (ein Wort darf #c9ced6 oder Verlauf sein), Marke #c9ced6 oder Verlauf. Helle Varianten – Wortmarke #060606, Marke #060606 oder #6f7783 (Silber auf Weiß muss ≥ so dunkel wie #7a828e sein; #c9ced6 auf Weiß ist für Hauptformen zu blass).
7. **Lockup**: Markenhöhe ≈ 1.0–1.6 × Versalhöhe der Wortmarke; Abstand Marke→Wortmarke ≈ 0.6–1.0 × Versalhöhe; **optisch** ausrichten (Marke auf die Versalhöhe zentrieren, nicht auf die Em-Box).
8. Keine Produkt-/Modell-/Firmennamen von Dritten in den Dateien. Kein Text außer der Wortmarke (eine kleine Unterzeile wie „WEBDESIGN · NORDHORN" in JetBrains Mono ist in `stacked-dark.svg` erlaubt).

## Arbeitsweise
- Briefing lesen, Referenz-PNGs mit dem Read-Tool ansehen.
- Bauen → rendern (`render.js`, `sheet.js`) → **PNG mit dem Read-Tool ansehen** → korrigieren → wiederholen, mindestens zwei Iterationen. Marke gezielt bei 16 px und 32 px prüfen (render.js mit width 16/32 und scale 1 – dann das PNG ansehen; zusätzlich width 64 scale 4 zur Kontrolle).
- `svgcheck.py` muss für alle Abgabedateien ohne `errors` durchlaufen.
- Zwischenstände dürfen im Konzeptordner bleiben; die Abgabedateien müssen exakt die oben genannten Namen haben.
- Das aktuelle Favicon nicht 1:1 kopieren – gemäß deinem Winkel weiterentwickeln oder ersetzen.
- Entscheide selbst, frag nicht nach. Du hast viel Budget: Qualität vor Tempo.

## Werkzeuge (absolute Pfade)
`TOOLS=source/werkzeuge` · Python immer als `python3 -I`
- `python3 -I $TOOLS/textpath.py --text "JAGA GLOBAL" --font fonts/InterTight-700.ttf --size 100 --tracking 0.3 --kern [--x X --y BASELINE_Y]`
  → JSON `{d,width,capHeight,xHeight,ascender,descender,size,glyphs:[{char,x,adv}]}`; `--svg` druckt stattdessen ein eigenständiges SVG. y ist die **Grundlinie**, Koordinaten y-abwärts.
  Für Inter Tight 700 @100, Tracking .3: width ≈ 978, capHeight ≈ 72.75, xHeight ≈ 54.6.
  Fonts: `fonts/InterTight-{400,500,600,700,800,900}.ttf` ·
  JetBrains Mono: `/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-{Regular,Medium,SemiBold,Bold}.ttf` ·
  Inter / Inter Display OTF: `/usr/share/fonts/opentype/inter/`.
- `python3 -I $TOOLS/shapes.py` → Hilfe. Beispiele: `shapes.py ring 32 32 17 3` · `shapes.py ellipse_ring 32 32 7 17 2` · `shapes.py arc 32 32 17 3 200 340 round` · `shapes.py seg 15 32 49 32 2 butt` · `shapes.py bar 0 0 20 34 6` · `shapes.py disc 32 32 4`.
  Als Modul: `import sys; sys.path.insert(0,'source/werkzeuge'); from shapes import *` (Funktionen geben `d`-Strings zurück; Winkel in Grad, 0 = 3 Uhr, im Uhrzeigersinn).
  Am besten schreibst du ein kleines Python-Skript `build.py` im Konzeptordner, das alle SVGs aus Parametern erzeugt – so bleiben Änderungen billig.
- `node $TOOLS/render.js in.svg out.png [width=1600] [bg=transparent|#060606|white] [scale=2]`
- `node $TOOLS/sheet.js <konzeptordner> <konzeptordner>/sheet.png` (erwartet logo-dark.svg, logo-light.svg, mark.svg, optional mark-light.svg, stacked-dark.svg)
- `python3 -I $TOOLS/svgcheck.py a.svg b.svg …` → Lint-JSON pro Datei (Exit 1 bei errors)
- `python3 -I $TOOLS/mono.py in.svg out.svg '#000000'` → flächige Einfarb-Version (zum Prüfen der Lesbarkeit ohne Verlauf)
- Transparente PNGs sehen im Read-Tool auf dunklem Viewer evtl. anders aus – zum Beurteilen immer mit explizitem bg rendern (`#060606` bzw. `white`).
