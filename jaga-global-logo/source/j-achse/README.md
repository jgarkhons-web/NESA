# JAGA Global – finales Logo („J-Achse"), Runde 3

> Hinweis zur Ablage im Repo: `tools/` in diesem Text entspricht `source/werkzeuge/`. Die Arbeitsordner `work/r2`, `work/r3`, `work/round1` und `work/r2-final` liegen bei; die älteren Kontrollbilder (`work/r1-…` bis `work/r5-…`) nicht.

## Idee

Das J von JAGA ist die Erdachse. Der Äquator läuft als Breitenkreis hinter dem J vorbei und ist links und rechts vom Schaft ausgespart. So steht das J vorn.
Der Äquator ist deutlich nach unten gewölbt, wie bei einer Kugel, die man etwas von oben sieht. Dadurch liest sich der Ring als Kugel und nicht als Rahmen oder Münzrand.
Das Zeichen führt das bisherige Favicon (Kreis und Äquator) fort, ersetzt aber dessen Meridian-Linse durch das J.
Ob Laien ohne Erklärung „Globus" oder „Welt" sagen, ist noch nicht getestet (siehe „Bewusst nicht geändert").

## Runde 3: Kritik und Lösung

| Kritikpunkt | Lösung (gemessen, `build.py`) |
|---|---|
| **must:** Überlappende Konturen in der Wortmarke (A-Querbalken auf beiden Beinen, Kerbe im G). Mit evenodd 4.245 bzw. 24.820 Pixel Unterschied | Jedes Schriftzeichen und jedes Wort wird mit skia-pathops vereinigt (`simplify(fix_winding=True)`) und danach auf 3 Dezimalen gerundet. Das gilt auch für die Unterzeile. **Neuer Test:** `check_render.js` rendert jede Datei mit nonzero und mit evenodd (Lockups bei 3000 px) und vergleicht sie: **0 Pixel Unterschied in allen 23 Dateien** und in allen 29 SVGs des Pakets (inkl. `mono/`). Gegenprobe mit dem alten `logo-light.svg`: 4.525 Pixel, der Test schlägt also an. **Konturenzahl je Glyphe** wird geprüft: J/G/L = 1, A = 2, O = 2, B = 3. |
| **must:** L–O in GLOBAL ist ein Loch (165 gegenüber Ø 129) | Zusätzliches Paar-Kerning in `KERN_GLOBAL` (Einheiten bei Größe 288,8): **L→O −28**, **O→B +10**, **G→L +6**. Die beiden letzten waren danach die engsten Paare. Messung wie in der Kritik (Weißraum je Zeile auf Versalhöhe, gekappt bei Minimum + 0,25 × Versalhöhe): **G-L 131,0 · L-O 135,0 · O-B 130,8 · B-A 136,1 · A-L 130,1**, Mittel 132,6, größte Abweichung **2,7 %** (Grenze 6 %). JAGA: Mittel 140,3. Im gestapelten Logo sind dieselben Werte in em gesetzt: Abweichung 3,5 %. `build.py` bricht ab, wenn ein GLOBAL-Paar mehr als 6 % abweicht. |
| Strichstärken: vier Werte, Ring 18 % schwerer als das J | **Ein Strichsystem:** senkrecht **39** (Ringflanken, J-Schaft, Haken), waagerecht **34,1 = 0,875 × 39** (Ringpole, Bogenboden, Äquator). Innenellipse rx 121, ry 125,9. J-Schaft x 261,5–300,5. Ring und J sind jetzt gleich schwer, das J ist durch seine Länge das Hauptelement. |
| Marken-J wirkt wie ein gestauchtes Schrift-J | Bogen außen 110 → **123**, Haken-Außenkante 189 → **177,5**, Haken 39 = Schaft. Verhältnis Breite/sichtbare Höhe 0,514 → **0,573**. Stamm Marke/Schrift 0,82 → **0,89** (39 / 43,9). Prüfung im 1:1-Ausschnitt: Marke und JAGA nebeneinander (`work/r3/crop-mj.png`, oben alt, unten neu). |
| Äquator wirkt als zwei schräge Balken, keine Wölbung (Durchhang 0,6 Raster) | Ellipse rx 26,5 → **25**, ry 4,5 → **6,5**. Die Mitte ist so nachgeführt, dass der Äquator den Schaft bei **y 31,2** kreuzt. Der sichtbare linke Arm hängt jetzt **1,30 Raster** unter seiner Sehne durch (vorher 0,61), die Sehne ist 14,4° geneigt (vorher 6,8°). |
| Aussparung bei 20–24 px nur grau | Knock-out `eq_gap` 5,0 → **7,0 Raster (35 Einheiten)**. Master bei 24 px nachgerendert: links 2 Spalten voll schwarz, rechts 1 voll und 1 überwiegend (≥ 70 %) schwarz. Bei 20 px links 2, rechts 1 + 1. Für 20–24 px gibt es zusätzlich den Pixelschnitt `favicon-24`/`mark-24` mit 2-px-Lücken. |
| Gewicht Marke/Schrift kippt (horizontal 0,97, gestapelt 1,63), drei Schnitte | Gestapelt jetzt **JAGA 700** wie horizontal, Marke = **2,0 × Versalhöhe** (Versalhöhe 160, Größe 219,9, Stamm 33,4). GLOBAL 800 ist auf JAGA-Breite minus Überhang gerechnet: Größe 143,1, Versalhöhe 104,1. Ring/Stamm und J/Stamm: gestapelt **1,17 / 1,17**, horizontal **0,89 / 0,89**. 700 ist der Leitschnitt, 800 gibt es nur in der kleinen GLOBAL-Zeile. Abstände 0,62 / 0,42 sind beibehalten. |
| Silber franst aus (O 0,85 fast wie JAGA, Ende 0,33 dunkler als die Marke) | Stopps **0 #c9ced6 · 0,40 #e4e7ec · 0,70 #c9ced6 · 1 #b3b9c3**. Gemessen bei 640 px auf #060606 (Median je Buchstabe): G 0,64 · L 0,71 · O 0,77 · B 0,68 · A 0,58 · L 0,52 (vorher 0,66 … 0,83 … 0,36). Der höchste Wert liegt also sichtbar unter JAGA (0,90), kein Buchstabe ist dunkler als 0,48. Vergleich alt/neu/flach: `work/r3/silver-cmp.png`. |
| 32 px: gewölbter Äquator gibt Graurampen | Alle Pixelschnitte zeichnen den Äquator als **Treppe auf ganzen Pixeln** (`jmark.stair`, aus der Mittellinie des Masters abgeleitet). 32 px: links y 12–15 / 13–16 / 14–17, rechts 14–17 / 13–16, je 3 px stark. **Test:** Jede Pixeldatei wird bei Nenngröße und scale 1 gerendert. Auf Armen und Schaft ist kein Pixel halb gedeckt (geprüft: alle Pixel im Arm- und Schaftbereich, die den runden Ring nicht berühren). Ergebnis: **0 in allen 11 Pixeldateien**. Gegenprobe am alten `favicon-32.svg`: 25 halb gedeckte Pixel in den Armzeilen. |
| 48er-Eintrag im ICO nicht gehintet | Eigener Schnitt **`favicon-48.svg`**: Ring 5 / Pol 4, Schaft 5 px (Spalten 25–30), Haken 5, Boden 4, Äquator 4 px als Treppe, Lücken ≥ 3 px. `favicon.ico` enthält jetzt **16/24/32/48**, jede Größe 1:1 aus ihrem eigenen Schnitt. `tools/favicon.py` prüft, dass jeder ICO-Eintrag bytegleich mit seinem 1:1-Render ist. |
| 16 px liest sich als Ɉ (durchgestrichenes J) | 16er-Schnitt neu: J in 2-px-Strichen (Schaft Spalten 9–10, Haken 5–6), so kräftig wie der Ring. Äquator nur **links**, mit **2 px Lücke**, **ohne rechten Stummel** (`right_stub=False`). So gibt es keine Durchstreichung mehr. |
| Keine transparente Kleinform für Hell unter 24 px | **`mark-16/-24/-32.svg`** (#c9ced6) und **`mark-16/-24/-32-light.svg`** (#060606) ohne Kachel, viewBox 0 0 N N. Das sind dieselben Zeichnungen wie die Favicon-Schnitte. |
| Kein `width`/`height` im Root-`<svg>` | Alle Dateien haben jetzt eine natürliche Größe (viewBox unverändert): mark 64×64, logo-* **378,7×40** (exaktes Seitenverhältnis), wordmark-* 300×25,2, stacked-* **180,8×200**, Pixelschnitte N×N, favicon.svg 32×32, app-icon*/avatar-round 512×512. `tools/svgcheck.py` warnt jetzt bei fehlendem width/height. `build.py` behandelt jede svgcheck-Warnung als Fehler (außer dem Verlauf in der Silber-Datei). |
| „Initiale im Kreis" ist generisch, Ring im runden Avatar wirkt wie ein Knopf | Die Unterscheidungsmerkmale sind gestärkt (Wölbung ×2, breitere Aussparung, J als Held). Neu ist **`avatar-round.svg`**: Die Marke nimmt **79 %** des Kreisdurchmessers ein (vorher 62,5 %), und zwar mit identischem Markenpfad, nur die viewBox ist enger. Die Profilbilder im Paket verwenden ebenfalls 79 %. Empfehlung zur Anmeldung siehe „Rechtliches". |
| Abgabepaket nicht gebaut, Repo auf altem Stand | `tools/package.sh` erzeugt das Paket aus diesem Ordner (svg, png, favicon inkl. `favicon.ico`/`apple-touch-icon.png`/`site.webmanifest`, profilbilder, social, Übersicht, index.html). Danach laufen **svgcheck** und der **evenodd-Test** über alle Paket-SVGs und brechen bei Fehlern ab. Ins Repo übertragen unter `/home/user/NESA/jaga-global-logo` (README auf „J-Achse", Meridian archiviert). |

### Bewusst nicht geändert

- **Erstlese-Test mit 5 Personen:** In dieser Umgebung ist er nicht durchführbar. Vorbereitet ist er so: `mark-light.svg` bei 64 px zeigen, ohne Hinweis fragen „Was sehen Sie?". Er gilt als bestanden, wenn mindestens 3 von 5 „Globus", „Welt" oder „Erde" sagen. Falls nicht, wäre als zweites Globus-Merkmal ein angedeuteter zweiter Breitenkreis über dem Äquator zu prüfen. Bis dahin ist die Kontinuitätsbehauptung oben bewusst vorsichtig formuliert.
- **Farbe der Marke im dunklen Lockup:** Sie bleibt #c9ced6 und wird nicht #f2f4f7. Die Zweifarbigkeit (JAGA weiß, Marke und GLOBAL silber) ist das System der Website. Das Gewichtsproblem ist über die Strichstärke gelöst (J 36 → 39, breiter).
- **Knock-out 23,5 statt 25 (Strichsystem-Punkt):** Dieser Wert widerspricht der Forderung, die Aussparung bei 24 px sichtbar zu machen. Diese Forderung hat Vorrang, deshalb 35 Einheiten.
- **Bogenboden 346:** Er liegt jetzt bei **347,5**. Bei 346 wäre entweder die Tiefe des Bogen-Innenraums oder der Abstand Endstück–Äquator unter die neue Untergrenze von 22,5 gefallen. Gemessen: Bogen–Ring **25,6** · Endstück–Äquator **22,6** · Innenraumtiefe **22,6** · Innenraumbreite 45 · Knock-out 35/35. Alle Werte ≥ 22,5. `build.py` bricht unter 22,5 ab.
- **Haken-Außenkante 179:** Sie liegt jetzt bei **177,5**. Nur so erreicht das J das geforderte Verhältnis ≥ 0,57 (0,573).
- **Ring 6 px im 48er bzw. Ring 4 px im 32er (Kritikvorschlag):** Mit dem neuen Strichsystem ist der Ring so stark wie der Schaft. Deshalb hat der 48er Ring 5 / Schaft 5 und der 32er Ring 3 / Schaft 3. Der Knock-out im 32er ist 3 px statt 2, weil der Master jetzt 3,06 px vorgibt. Die Treppe hat 2 Stufen statt 1, weil der Master stärker gewölbt ist.
- **24er-Haken 2 px statt 3:** Bei 3 px berührt der Bogen den Ring (Lücke 1,4 px) oder der Innenraum schrumpft auf 2 px. Der 2-px-Haken liest sich bei 24 px als Verjüngung zum Endstück.
- **GLOBAL-Mittel 135 (Kritikziel):** Erreicht sind 132,6. Weiteres Öffnen würde GLOBAL länger machen, ohne den Rhythmus zu verbessern (Abweichung schon 2,7 %).
- **Grundform „Initiale im Kreis":** Sie bleibt. Ring und Äquator sind das Erbe des bisherigen Favicons, und das Briefing verlangt, sie fortzuführen. Die Eigenständigkeit kommt aus Wölbung, Aussparung und J. Die Schutzfähigkeit wird über die Anmeldung als Wort-/Bildmarke gesichert, nicht über die Form.
- **Kachel im Favicon:** Sie bleibt. Ohne dunkle Fläche hat Silber auf einem hellen Browser-Tab nur 1,6:1 Kontrast. Für Hell ohne Kachel gibt es jetzt `mark-16/24/32-light.svg`.
- **Silber-Profilbild:** Es entfällt. Ein Verlauf auf der Marke ist im System verboten (Münzeffekt). Profilbilder gibt es nur noch dunkel und hell.

## Konstruktion (Raster H = 64 = Außendurchmesser; Master: 1 Raster = 5 Einheiten, Marke 96–416 im 512er-Raum)

- **Strichsystem:** senkrecht 7,8 (= 39, H/8,2), waagerecht 6,825 (= 34,1, × 0,875 wie das O von Inter Tight).
- **Ring:** Außenkreis r 32, Innenellipse 24,2 × 25,175 (Master rx 121 / ry 125,9).
- **J:** gerader Schaft x 33,1–40,9. Er beginnt im Ringmaterial (T-Stoß). Superelliptischer Bogen (Henkel 0,615 außen / 0,645 innen), außen 24,6 breit, Boden bei y 50,3, Bodenstärke 6,825. Haken 7,8 breit, waagerecht abgeschnitten bei y 38,95.
- **Äquator:** untere Hälfte der Ellipse mit rx 25 und ry 6,5, senkrecht 6,825 stark. Er kreuzt den Schaft bei y 31,2. Knock-out 7,0 auf beiden Seiten.
- **Mastersystem:** Der Markenpfad (5 Geraden, 19 Kubiken, 2 Konturen, 815 Byte, kein Segment < 0,5) ist in allen Logo-Dateien, beiden App-Icons und `avatar-round.svg` **zeichengleich**. Die Pixelschnitte sind eigene Zeichnungen. Alle Dateien sind fill-only, ohne Transforms, ohne Text und ohne überlappende Konturen.
- **Pixelschnitte** (Marke = 87,5 % der Kachel, Kanten auf ganzen Pixeln, Äquator als Treppe):

| Schnitt | Ring/Pol | Schaft | Äquator | Knock-out | kleinste Lücke |
|---|---|---|---|---|---|
| 16 | 2 / 1,5 | 2 (Sp. 9–10) | 1 Zeile, nur links | 2 | 0,91 diagonal an der Bogenecke |
| 24 | 3 / 2 | 3 (Sp. 12–15) | 2, 1 Stufe | 2 / 2 | 1,93 |
| 32 | 3 / 3 | 3 (Sp. 17–20) | 3, 2 Stufen | 3 / 3 | 2,00 |
| 48 | 5 / 4 | 5 (Sp. 25–30) | 4, 2 Stufen | 5 / 5 | 3,00 |

- **Erzeugung:** `build.py` (Parameter `M`, `L`, `KERN_GLOBAL`, `ST`, `FAV`) misst die Lücken, schreibt alle Dateien und prüft sie: Pfadgleichheit, svgcheck inkl. Warnungen, Farben, Dezimalen, Kleinstsegmente, Konturen je Glyphe, Buchstabenabstände, nonzero = evenodd, halbe Pixel. Die Geometrie steckt in `jmark.py`, die Hilfsfunktionen in `geom.py`, die Render-Tests in `check_render.js`. `build.py --check a.svg …` prüft fremde Dateien. `sheet.png` = `tools/sheet.js` plus `sheet_extra.js`. Die Prototypen von Runde 3 liegen in `work/r3/`, der Stand von Runde 2 in `work/r2-final/` und `work/*-r2.*`.

## Proportionen

- **Horizontal** (`logo-*.svg`): Inter Tight 700, Größe 288,8, Versalhöhe 210,1. Marke = 1,52 × Versalhöhe, Abstand Marke → J = 0,80 × Versalhöhe, Tracking 0,28 em, Wortabstand +0,04 em, Paar-Kerning in GLOBAL (siehe oben). Die Versalmitte sitzt auf dem Flächenschwerpunkt der Marke.
- **Gestapelt** (`stacked-*.svg`): JAGA 700 (Versalhöhe 160 = Marke / 2,0), GLOBAL 800 (Versalhöhe 104,1, auf JAGA-Breite minus J-Überhang 20,8). Abstände 0,62 / 0,42 × Versalhöhe. Unterzeile „WEBDESIGN · NORDHORN" in JetBrains Mono Medium, 0,16 em, auf GLOBAL-Breite justiert. Die viewBox ist symmetrisch zur Markenachse.
- **Icons:** `app-icon.svg` und `app-icon-square.svg` mit Marke 62,5 %, `avatar-round.svg` mit 79 %, Pixelschnitte mit 87,5 %.

## Schutzraum, Mindestgrößen, Favicon

- **Schutzraum:** ringsum ½ Markenhöhe, gemessen von der Außenkante des Artworks.
- **Marke allein (`mark*.svg`):** ab **32 px** bzw. 8 mm.
- **20–31 px:** `mark-24.svg` / `mark-24-light.svg`. **Unter 20 px:** `mark-16.svg` / `mark-16-light.svg`. Das gilt für Signatur, Rechnungsfuß und Inline-Icons. Auf Weiß immer die `-light`-Fassung, auf Dunkel die silberne.
- **Horizontales Logo:** ab **320 px Breite** (Marke ≈ 31 px) bzw. 80 mm. Darunter die Marke allein bzw. ihre Kleinform verwenden.
- **Gestapelt mit Unterzeile:** ab 240 px bzw. 40 mm Breite.
- **Favicon-Einbindung:** `<link rel="icon" href="/favicon.ico" sizes="16x16 24x24 32x32 48x48">`, `<link rel="apple-touch-icon" href="/apple-touch-icon.png">`, `<link rel="manifest" href="/site.webmanifest">`. Die ICO-Datei enthält für 16, 24, 32 und 48 px je den eigenen gehinteten Schnitt. `favicon.svg` (= 32er-Schnitt) ist für Systeme gedacht, die SVG verlangen.

## Anwendungsregel

- **Fahrzeug, Außenschild, Google-Unternehmensprofil (Titelbild), Social-Header, Messewand:** immer `stacked-*.svg` **mit** „WEBDESIGN · NORDHORN". Ein Fremder muss dort lesen können, was angeboten wird.
- **Website-Navigation, Rechnung, Briefbogen, Signatur:** `logo-*.svg` (horizontal, ohne Unterzeile), unter 320 px nur die Marke.
- **Profilbild, runder Avatar:** `avatar-round.svg` bzw. die fertigen Profilbilder (Marke 79 %). **App-Kachel:** `app-icon.svg`. **iOS/Android:** `app-icon-square.svg`.

## Farben

| Name | Hex | Einsatz |
|---|---|---|
| Schwarz | `#060606` | Hintergrund, alle hellen Varianten (inkl. Unterzeile) |
| Weiß | `#f2f4f7` | „JAGA" auf Dunkel |
| Silber | `#c9ced6` | Marke, „GLOBAL" und Unterzeile auf Dunkel, Icons (12,8:1 auf #060606) |
| Silber dunkel | `#6f7783` | nicht in den Logo-Dateien, nur für sekundäre Typografie auf Hell |

Der Verlauf liegt nur in `logo-dark-silver.svg`, nur auf GLOBAL und ist nur für Bildschirme gedacht. Für Druck, Folie, Gravur und Stick gilt die einfarbige Fassung (Pakete `svg/mono/`). Alle Dateien sind frei von Überlappungen und deshalb auch für Plotter, Laser und Stickprogramme geeignet.

## Do / Don't

- **Do:** `*-dark` auf #060606 oder sehr dunklen Flächen, `*-light` auf Weiß. Den Schutzraum einhalten. Die SVG-Master unverändert verwenden. Unter 32 px nur die Pixelschnitte.
- **Don't:** Marke und Schrift nicht neu anordnen oder einzeln skalieren. Das J nicht drehen oder spiegeln. Den Knock-out nicht schließen. Den Äquator nicht gerade ziehen. Keine Konturen, Schatten oder Glows. Kein Verlauf im Druck und keiner auf der Marke. Keine weiteren Farben. Kein Silber #c9ced6 auf Weiß. Keine Unterzeile im horizontalen Logo (dafür gibt es die gestapelte Fassung).

## Rechtliches

Die Grundform „Buchstabe im Kreis" gilt bei Markenämtern oft als wenig unterscheidungskräftig. Deshalb die Empfehlung, **„JAGA GLOBAL" als kombinierte Wort-/Bildmarke** (Lockup horizontal) beim DPMA anzumelden und die Marke nicht allein als Bildmarke. Vorher eine Ähnlichkeitsrecherche machen.

## Iterationen

1.–4. siehe `work/round1/README.md` (Meridian-J, gekrümmter Schaft, gerade J-Achse, Endkontrolle).
5. Runde 2 (`work/r2/`): J aus Primitiven, gewölbter Äquator, 16/32-px-Schnitte, gestapelt 600/800, Silber nur auf GLOBAL.
6. Runde 3 (`work/r3/`): Parametervarianten `v-b … v-e` (`c1.png`), 16-px-Varianten A–F (`v16d.png`/`v16l.png`, gewählt: C), 24-px-Varianten A/B/D/E (`v24b.png`, gewählt: A), Silber alt/neu (`silver-cmp.png`), Marke/JAGA 1:1 (`crop-mj.png`). Sichtkontrolle mit scale 1 (finaler Stand): `final-16-32-64-light.png`, `final-16-32-64-dark.png` (16/32/48/64 px), `ico-entries.png` (ICO-Einträge); `px-*.png` zeigen den Zwischenstand vor der 16-px-Variante C.
