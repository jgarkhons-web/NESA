# JAGA Global – MERIDIAN · finales Logo-System

Das ist die Reinzeichnung des Entwurfs `concepts/meridian`. Die Silhouette bleibt: ein kräftiger Ring, eine schlanke Meridian-Ellipse und der Äquator als zwei Striche, die hinter dem Meridian ausgespart sind. Verändert wurden nur Proportionen, Strichstärken, Längen und Aussparungen. Es gibt kein neues Element, kein J und kein Monogramm. Die Wortmarke ist dieselbe wie im Schwester-System `concepts/final`: gleicher Code, gleiche Konturen, gleiche Position.

Alles entsteht aus `build.py`. Das Skript erzeugt die 23 Dateien, misst sie, prüft sie und rendert `sheet.png`:

```
../../venv/bin/python build.py            # alles schreiben, messen, prüfen, sheet.png
../../venv/bin/python build.py --check pkg/svg/*.svg pkg/svg/mono/*.svg   # fremde Dateien prüfen (z. B. das Paket)
```

## 1. Was gegenüber dem Entwurf geändert wurde

| Schwäche im Entwurf | Änderung | Nachweis |
|---|---|---|
| Bei 90–320 px liest sich die Marke kurz als „Ǝ ( ) E“ | Der Meridian ist jetzt **eine geschlossene Ellipse**. Sie wächst an beiden Polen in den Ring (0,75 tief, Kehlen r 2). Es stehen also keine zwei losen Bögen „( )“ mehr da. Der Meridian ist **etwas weiter** (Mittellinie 10,75 statt 9,8). Dadurch werden die Sicheln schmaler (11,1 statt 11,8) und lesen sich als Kugelsegmente, nicht als Buchstaben-Innenräume. Die **Stummel sind kürzer** (6,36 statt 7,8) und wirken nicht mehr wie E-Arme. Die Gewichte sind klar gestaffelt: Ring 7,5 > Meridian 5,30 > Äquator 4,64. Die Aussparung ist so breit wie der Äquator. Er läuft also sichtbar **hinter** dem Meridian durch und wirkt nicht abgeschnitten. | `sheet.png`, Zeile „Marke bei 90 / 128 / 200 / 320 px“. `work/q3.png`: Entwurf, Zwischenstand Q0 und final Q1 bei 64–200 px. `work/q.png`: Meridianbreiten 9,75–12,75. `work/q2b.png`: Unschärfe-Test bei 128 px, in allen Fassungen bleibt die Gestalt „Kreis + Ellipse + Äquator“. |
| Bei 16 px verschwinden die Äquatorstriche | Der 16er ist ein eigener **Pixelschnitt** (Pixel-Art, ohne Kantenglättung). Der Äquator ist eine volle Pixelzeile (Zeile 8) mit 2-px-Stummel und 1 px Aussparung. Der Ring ist an den Seiten nur 1 px stark, so bleibt für die Linse 4 px. | `favicon-16.svg` / `mark-16*.svg` bei 1:1 gerendert: **0 Pixel** weichen von der Maske ab. `sheet.png`: Browser-Tab, Vergrößerung. |
| Ring 8/64 ist für das Favicon an der schweren Grenze | Ring **7,5/64** (−6 %). Die Pole sind 6,5625 (= 7,5 × 0,875), der Ring atmet also wie das O der Inter Tight. In den Pixelschnitten ist der Ring 1 / 2 / 3 / 5 px stark (16 / 24 / 32 / 48). | `build.py`-Messung, Abschnitt Pixelschnitte |
| Spitze Linsenenden an den Polen, scharfer Keil, wo der Meridian in den Ring läuft | Die Linse ist eine **Superellipse** (Henkel 0,6 statt 0,552). Ihre Enden haben jetzt Radius **4,26** (H/15) statt 0. Die Sicheln enden in **Kehlen r 2**: Die Spitze ist 4 breit (= H/16), es gibt keinen Keil. Der Meridian ist am Pol so stark wie der Äquator (4,64). | `build.py`-Messung („lens tip radius“, „crescent tip width“) |
| Die helle Variante ist ganz schwarz | Hell: Marke und JAGA **#060606**, GLOBAL (und die Unterzeile im gestapelten Logo) **#6f7783**. Das ergibt 4,5 : 1 auf Weiß und dieselbe Hierarchie wie auf Dunkel (JAGA am stärksten, GLOBAL eine Stufe leiser). Für einfarbige Anwendungen gibt es die Mono-Dateien des Pakets. | `logo-light.svg`, `stacked-light.svg`, `wordmark-light.svg` |

## 2. Konstruktion und Strichsystem

Raster: H = 64 = Außendurchmesser, Mitte (32, 32). Die Masterdateien liegen im 512er-App-Icon-Raum (1 Rastereinheit = 5 Einheiten, Marke 96–416). Die Marke ist eine Scheibe minus drei Innenformen: linke Sichel, rechte Sichel, Linse. Jede Kante ist ein exakter Ellipsen- oder Kreisbogen (Kubik, höchstens 90° je Stück) oder eine Gerade (`mmark.py`). Der Pfad hat 6 Geraden, 24 Kubiken und 4 Konturen. Die Löcher laufen gegen die Außenkontur, deshalb gilt nonzero = evenodd.

**Ein Strichsystem:** Alle Maße folgen aus dem Ring V und zwei Faktoren.

| Element | Formel | Raster | Master |
|---|---|---|---|
| Ring (Seite) | V | 7,500 | 37,5 |
| Ring (Pol) | V × 0,875 | 6,5625 | 32,8 |
| Meridian (am Äquator) | V / √2 (der Ring, um 45° gedreht gesehen) | 5,303 | 26,5 |
| Äquator, Aussparung, Meridian am Pol | Meridian × 0,875 | 4,640 | 23,2 |
| Meridian (dünnste sichtbare Stelle) | gemessen | 4,95 | 24,8 |
| Kehle der Sichelspitze | r 2 → Spitze 4 = H/16 | 2,0 | 10 |
| Linsenspitze (Radius) | aus Henkel 0,6 | 4,26 | 21,3 |
| Linse (Breite) / Sichel (Breite am Äquator) | gemessen | 16,2 / 11,1 | 81 / 55,5 |
| Stummel (sichtbare Länge) | gemessen | 6,36 | 31,8 |

0,875 ist das Verhältnis horizontal : vertikal der Inter Tight (Querstrich zu Stamm). Jede Linie und jede Kehle ist ≥ H/16, jede Lücke ≥ 4,5. `build.py` bricht ab, wenn ein Wert darunter fällt oder das Strichsystem nicht mehr aufgeht.

## 3. Lockups

- **Horizontal** (`logo-*.svg`): Inter Tight 700, Größe 288,8, Versalhöhe 210,1, Sperrung 0,28 em, Wortabstand +0,04 em. Abstand Marke → J = 0,80 Versalhöhen. Marke/Versalhöhe = 1,52. Die Versalmitte liegt auf dem Flächenschwerpunkt der Marke (= Ringmitte, die Marke ist symmetrisch). Zusatzkerning GLOBAL (Einheiten bei 288,8): **L→O −28, O→B +10, G→L +6**. Weißraum je Paar: G-L 131,0 · L-O 135,0 · O-B 130,8 · B-A 136,1 · A-L 130,1, also höchstens **2,7 %** Abweichung vom Mittel (Grenze 6 %, sonst Abbruch). Alle Glyphen sind mit skia-pathops vereinigt (keine überlappenden Konturen) und auf 3 Dezimalen gerundet.
- **Gestapelt** (`stacked-*.svg`): Marke, darunter JAGA in **derselben Größe und Stärke wie horizontal** (700 bei 288,8). GLOBAL in 800 ist auf JAGA-Breite minus J-Überhang gesetzt (Größe 187,9, Versalhöhe 136,7). Die Unterzeile „WEBDESIGN · NORDHORN“ steht in JetBrains Mono SemiBold, 0,16 em, auf GLOBALs optische Breite justiert. Ihre Versalhöhe ist 0,34 × GLOBAL. Abstände: Marke → JAGA 0,50, JAGA → GLOBAL 0,36 (in JAGA-Versalhöhen), GLOBAL → Unterzeile 0,40 GLOBAL-Versalhöhen. Die Unterzeile sitzt damit enger an GLOBAL (54) als GLOBAL an JAGA (76) und gehört sichtbar zum Namensblock. Jede Zeile ist **optisch** auf die Markenachse zentriert, nicht nach Tintenbox. Das gleicht den offenen Oberlängenraum des J und die Diagonale des A aus: JAGA ist um −3,3, GLOBAL um +8,2 Einheiten versetzt. Die viewBox ist symmetrisch zur Markenachse.
- **Gewicht Marke : Schrift:** Ring / J-Stamm = 37,5 / 43,9 = **0,855 horizontal und 0,855 gestapelt**. Das ist dieselbe Relation, auf derselben Seite von 1. `build.py` prüft das (≤ 5 % Abstand).
- **Wortmarke** (`wordmark-*.svg`): Sie hat Pfaddaten und viewBox **identisch** mit `../final/wordmark-*.svg`. `wordmark-dark.svg` ist sogar bytegleich. `wordmark-light.svg` unterscheidet sich nur in der Farbe von GLOBAL (helles Farbschema, siehe 4.).

## 4. Farben

Erlaubt sind nur **#060606** (Schwarz), **#f2f4f7** (Weiß), **#c9ced6** (Silber) und **#6f7783** (Stahl).

| Datei | Marke | JAGA | GLOBAL | Unterzeile |
|---|---|---|---|---|
| `*-dark` | #c9ced6 | #f2f4f7 | #c9ced6 | #c9ced6 |
| `*-light` | #060606 | #060606 | #6f7783 | #6f7783 |
| `logo-dark-silver.svg` | #c9ced6 | #f2f4f7 | Verlauf | – |

**Verlauf** (nur in `logo-dark-silver.svg`, nur auf GLOBAL, nur Bildschirm): CSS 100° über GLOBALs Tintenbox, Stopps **0 #c9ced6 · 0,45 #e6e9ee · 1 #c9ced6**. Er beginnt und endet am flachen Silber der Marke, wird also nie dunkler als die Marke. Das Glanzlicht #e6e9ee liegt in jedem Kanal unter JAGAs #f2f4f7, wird also nie heller als JAGA. `build.py` prüft beides. Die Marke bleibt flach.

## 5. Mindestgrößen, Schnitte, HiDPI, Druck, Schutzraum

**Eine Regel:** D = Markendurchmesser in **Gerätepixeln** (CSS-px × devicePixelRatio). Die Master-Zeichnung braucht **D ≥ 28**. Begründung: Die kleinsten Maße (Äquator, Aussparung, Meridian am Pol, je 4,64/64) sind dann ≥ 2 px. Damit hat jede Linie und jede Lücke mindestens eine voll gedeckte bzw. voll offene Pixelreihe, egal wo sie auf dem Raster liegt. **Test:** Der Master wird bei D 28 und D 30 je in 4 Subpixel-Lagen mit scale 1 gerendert, und zwar durch die Äquatorzeile, durch einen Stummel und durch die Linse. Alle 8 Fälle zeigen die volle Folge Ring | Lücke | Meridian | Linse | …

Alle Dateigrößen folgen aus dieser Regel. Jede Datei hat eine natürliche Größe (`width`/`height`), die mindestens ihrer Mindestgröße entspricht.

| Datei | Bildschirm (Minimum) | natürliche Größe | Druck / PDF |
|---|---|---|---|
| `mark.svg`, `mark-light.svg` | 31 px Kante (D 28,7) | 64 px | Marke ≥ 5 mm |
| `logo-*.svg` (horizontal) | **287 px** breit (D 28) | 320 px (D 31,3) | ≥ 52 mm breit (Marke 5 mm) |
| `stacked-*.svg` | 190 px breit (Unterzeile Versalhöhe 8 px) | 190 px | ≥ 30 mm breit (Unterzeile 1,2 mm) |
| `wordmark-*.svg` | 243 px breit (Schrift wie beim Logo im Minimum) | 300 px | ≥ 45 mm breit |
| `mark-16/-24/-32*.svg`, `favicon-*.svg` | nur genau 16 / 24 / 32 / 48 Gerätepixel | = Nenngröße | **nie** |

**Website-Navigation (bisher Marke 30 px):** Hier wird der Master verwendet, `logo-dark.svg` bzw. `logo-light.svg` mit **307 × 32,4 CSS-px**. Das ergibt D 30 auf DPR 1 und D 60 auf DPR 2. Beispiel: `<img src="/logo-dark.svg" alt="JAGA Global" style="width:307px;height:auto">`. Ein eigener Nav-Schnitt ist nicht nötig. Auf DPR 1 zeigt die vierfache Vergrößerung (`sheet.png`) Stummel, Aussparung und Meridian als volle Pixel. Schutzraum in der Navigation: 15 px.

**Welche Datei bei welcher Größe:** d = Markengröße in Gerätepixeln.

| d | Datei |
|---|---|
| unter 16 | nicht verwenden |
| 16–23 | `mark-16*.svg` bzw. `favicon-16.svg`, **genau 16 px**, nie skaliert. Der Rest ist Freiraum. |
| 24–27 | `mark-24*.svg` bzw. `favicon-24.svg`, genau 24 px |
| ab 28 | Master (`mark*.svg`, `logo-*.svg`, `stacked-*.svg`). Ausnahme: Icon-Plätze mit genau 32 bzw. 48 Gerätepixeln (ICO, Taskleiste, Toolbar). Dort ist `mark-32*.svg` / `favicon-32.svg` bzw. `favicon-48.svg` 1:1 schärfer. |

**HiDPI:** Gezählt werden Gerätepixel. Ab DPR 2 ist jede Marke ab 14 CSS-px schon d ≥ 28, also Master. Die Pixelschnitte sind für DPR 1 (und 1,5) und für die ICO-Einträge da. Ein Inline-Icon mit 16 CSS-px bindet man so ein: `<img src="mark-16-light.svg" srcset="mark-16-light.svg 1x, mark-24-light.svg 1.5x, mark-light.svg 2x" width="16" height="16" alt="">`. Bei 24 CSS-px: `mark-24-light.svg 1x, mark-light.svg 2x`.

**Druck / PDF:** Immer der Master, **nie ein Pixelschnitt**. Die Marke muss ≥ 5 mm sein: Die kleinste Linie bzw. Lücke ist dann 0,36 mm. Für Stick, Gravur und Folienplott gilt eine Marke ≥ 10 mm (kleinste Lücke 0,73 mm). Großformat (Schild, 2 m Fahrzeug) ist ebenfalls der Master: Er besteht nur aus Kurven und Flächen und skaliert ohne Grenze.

**Schutzraum:** ½ Markenhöhe auf allen Seiten (Master: 160 Einheiten, Navigation: 15 px). Die 4 % Rand in den viewBoxen zählen nicht als Schutzraum.

**Favicon-Einbindung:** `<link rel="icon" href="/favicon.ico" sizes="16x16 24x24 32x32 48x48">`, dazu `<link rel="apple-touch-icon" href="/apple-touch-icon.png">` und `<link rel="manifest" href="/site.webmanifest">`. Die ICO enthält für 16, 24, 32 und 48 je den eigenen Pixelschnitt (`tools/favicon.py` prüft: jeder Eintrag ist bytegleich mit seinem 1:1-Render). `favicon.svg` ist der 32er-Schnitt und nur für Systeme gedacht, die ein SVG verlangen. Nicht zusätzlich als `rel="icon"` deklarieren, sonst ersetzt ein Browser bei DPR 1 die scharfe 16er-ICO durch einen verkleinerten 32er.

## 6. Pixelschnitte

Die Pixelschnitte stehen als Pixel-Art in `pixelart.py` (`#` = an). Es gibt keine Kantenglättung: Jede Kante liegt auf ganzen Pixeln. 16 und 24 sind von Hand gezeichnet. 32 und 48 sind aus den Master-Proportionen abgeleitet (`work/gen_px2.py`), die Sichelspitzen und der Ring wurden von Hand korrigiert, dann ist alles eingefroren.

| Schnitt | Ring | Meridian | Linse | Sichel | Äquator | Stummel | Lücke | Pol + Hals | Marke |
|---|---|---|---|---|---|---|---|---|---|
| 16 | 1 | 1 | 4 | 3 | 1 Zeile (8) | 2 | 1 | 2 | 14 px |
| 24 | 2 | 2 | 6 | 4 | 2 Zeilen (11–12) | 3 | 1 | 3 | 22 px |
| 32 | 3 | 2 | 8 | 5 | 2 Zeilen (15–16) | 3 | 2 | 5 | 28 px |
| 48 | 5 | 3 | 12 | 7 | 3 Zeilen (23–25) | 4 | 3 | 7 | 42 px |

Geprüft wird jeder Schnitt:
- Kerben (1 px), Einzelpixel-Buckel und Ecken, die sich nur diagonal berühren: jeweils 0.
- Links/rechts spiegelgleich.
- Oben/unten spiegelgleich, mit einer gewollten Ausnahme: Bei 16 und 48 hat der Äquator eine ungerade Zeilenzahl und liegt einen halben Pixel unter der Mitte (ein Breitenkreis, leicht von oben gesehen).
- Der geschriebene Pfad deckt exakt die Maske.
- 1:1 gerendert: **0 Pixel** weichen von der Maske ab, also keine halb gedeckten Pixel. Ausnahme sind nur die runden Ecken der Kachel.

Kachel: #060606, Eckradius 3/16 der Kachelgröße.

## 7. Dateien

| Datei | Zweck |
|---|---|
| `logo-dark.svg`, `logo-light.svg` | horizontales Logo, Website-Navigation, Rechnung, Briefbogen, Visitenkarte |
| `logo-dark-silver.svg` | wie `logo-dark`, GLOBAL mit Silberverlauf (nur Bildschirm: Hero, Präsentation) |
| `stacked-dark.svg`, `stacked-light.svg` | gestapelt mit Unterzeile: Schild, Fahrzeug, Messe, Social-Header |
| `mark.svg`, `mark-light.svg` | Marke allein (Master) |
| `wordmark-dark.svg`, `wordmark-light.svg` | Wortmarke allein (identisch mit dem Schwester-System) |
| `app-icon.svg` | 512er-Kachel mit Eckradius 112 (`<rect id="bg">`) |
| `app-icon-square.svg` | 512, randlos (iOS/Android runden selbst) |
| `avatar-round.svg` | randlos; die Plattform schneidet den Kreis, die Marke hat 80 % des Durchmessers |
| `favicon.svg`, `favicon-16/24/32/48.svg` | Pixelschnitte auf der dunklen Kachel (ICO-Einträge) |
| `mark-16/24/32.svg`, `mark-16/24/32-light.svg` | dieselben Schnitte ohne Kachel, Silber bzw. #060606 |
| `build.py`, `mmark.py`, `pixelart.py`, `geom.py` | Erzeugung (Parameter `M`, `L`, `KERN_GLOBAL`, `ST`, `MASTER_MIN_D` …), Geometrie, Pixelschnitte, Hilfen |
| `check_render.js` | Render-Test nonzero vs. evenodd und 1:1-Raster der Pixelschnitte |
| `sheet_extra.js`, `sheet.png` | Übersicht: `tools/sheet.js` oben, darunter Größen, Favicons, Navigation und Anwendungen |

## 8. Do / Don't

- **Do:**
  - `*-dark` auf #060606 oder sehr dunklen Flächen verwenden, `*-light` auf Weiß und hellen Flächen.
  - Den Schutzraum einhalten (½ Markenhöhe).
  - Die SVGs unverändert verwenden.
  - Unter 28 Gerätepixeln nur die Pixelschnitte verwenden, und zwar in ihrer Nenngröße.
  - Im Druck nur Master verwenden.
- **Don't:**
  - Pixelschnitte skalieren oder drucken.
  - Den Master unter D 28 Gerätepixeln einsetzen.
  - Den Äquator schließen, verlängern oder durch die Linse ziehen.
  - Den Meridian vom Ring lösen.
  - Konturen hinzufügen oder Strichstärken ändern.
  - Den Silberverlauf auf die Marke oder auf JAGA legen.
  - Weitere Farben verwenden.
  - Das helle Logo komplett in Stahl setzen (die Marke bleibt #060606).
  - Die Unterzeile vom Namensblock lösen.

## 9. Prüfungen (Stand dieses Builds)

- **Messung Master:** alle Linien/Kehlen ≥ H/16, alle Lücken ≥ 4,5, Strichsystem stimmt, D_min = 28 hergeleitet.
- **Pixelschnitte:** 0 Kerben, 0 Buckel, 0 Diagonalkontakte, Spiegelung wie erwartet, Pfad = Maske.
- **svgcheck:** alle 23 Dateien 0 Fehler, 0 Striche, 0 Transforms. Keine Warnung außer dem Verlauf in `logo-dark-silver.svg`. Nur erlaubte Farben, höchstens 3 Dezimalen. Jede Datei hat `width`/`height` ≥ Minimum. Der Markenpfad ist in allen 10 Masterdateien zeichengleich, kein Segment ist kürzer als 0,5 Einheiten. `favicon.svg` = `favicon-32.svg`.
- **check_render.js:** nonzero = evenodd, **0 Pixel Unterschied in allen 23 Dateien** (Lockups bei 3000 px, sonst 1200 px). Pixelschnitte 1:1: 0 abweichende Pixel in allen 10 Schnittdateien.
- **Kleintest Master:** D 28 und D 30, je 4 Subpixel-Lagen: alle 8 bestanden.
- **Typo:** Konturen je Glyphe (J/G/L 1, A/O 2, B 3, Marke 4) stimmen. Gewicht Marke : Schrift ist 0,855 / 0,855. GLOBAL-Abstände weichen höchstens 2,7 % ab (gestapelt 3,5 %).
- **Wortmarke:** Pfaddaten identisch mit `../final`, dark bytegleich.
- **Paket-Test** (`tools/package.sh . ../../pkg-test-meridian`): svgcheck ok, keine Warnung außer dem Verlauf. Fill-Rule-Test ok in allen 29 SVGs (inkl. `mono/`). ICO-Einträge sind bytegleich mit den 1:1-Renders. Zusätzlich hat `build.py --check` alle 29 Paket-SVGs geprüft: alles OK.

## 10. Hinweise

- `tools/brandsheet.js` und `tools/preview.js` (gemeinsame Werkzeuge, hier nicht geändert) beschriften die Skalierungszeile mit „Mindestgrößen: horizontal 320 px · Marke 32 px“. Für MERIDIAN gilt die Regel aus Abschnitt 5: Logo ab 287 px, `mark.svg` ab 31 px. 320 bzw. 32 px sind erlaubte Größen über dem Minimum, aber nicht die Grenze.
- Das Schwester-System setzt `wordmark-light.svg` ganz in #060606. Hier ist GLOBAL #6f7783, weil die ganz schwarze helle Variante ausdrücklich als Schwäche benannt war. Die Konturen sind identisch.
- Ein Erstlese-Test mit Personen ist in dieser Umgebung nicht möglich. Vorschlag: `mark-light.svg` bei 96 px zeigen und ohne Hinweis fragen „Was sehen Sie?“. Er gilt als bestanden, wenn mindestens 3 von 5 Personen „Globus“, „Welt“ oder „Erde“ sagen.

## 11. Arbeitsweg (`work/`)

1. `p1*` (`p1.png`): Kehlen, Meridianbreite, Ring 6,5–8. Große Kehlen bei breitem Meridian ergeben schwere Polklumpen. Gewählt: schmaler Meridian, Kehle 2, Landung 0,75, Linse mit Henkel 0,6.
2. `p2*`, `p3*` (`p2.png`, `p3.png`): Ring 7 / 7,5, Äquator, Aussparung, Hals, Landung. `proto_lock.py` / `lock.png`: Ring 7,0/7,5 gegen Abstand 0,7/0,8 im Lockup. Gewählt: 7,5 und 0,8.
3. Pixelschnitte (`px*.png`, `pa-*.png`, `pc-3248.png`, `proto_px*.py`): Kantengeglättete Schnitte waren bei 16 px matschig, Blockstummel lasen sich als „Ǝ‖Ɛ“. Deshalb Pixel-Art mit 1-px-Ring bei 16.
4. `sizes.png`: Master bei D 24–40 auf Dunkel/Weiß, Grundlage für D_min = 28.
5. Lese-Runde (`proto4.py`, `q.png`, `q2b.png`, `q3.png`): Meridianbreite 9,75 → **10,75** gegen die „Ǝ ( ) E“-Lesart. 32 und 48 neu abgeleitet (`gen_px2.py`).
6. Finale Kontrolle: `sheet.png` (Größen, Favicons 1:1 und vergrößert, Navigation DPR 1/2, Tab, Visitenkarte, Schild, Fahrzeug), `pxA.png` / `pxB.png` (Schnitte vergrößert), Paketübersicht `../../pkg-test-meridian/logo-uebersicht.png`.
