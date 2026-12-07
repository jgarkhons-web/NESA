# JAGA Global – Logo „J-Achse": Konstruktion und Prüfungen

Technische Dokumentation für Grafiker und für spätere Änderungen. Die Anleitung für die Nutzung steht in `README.md` (geht ins Paket, dazu als `ANLEITUNG.html`). Diese Datei bleibt im Quellordner; im Repository liegt sie unter `source/j-achse/KONSTRUKTION.md`, so nennt sie die README.

Einheiten: Raster = 64er-Raster der Marke (H = 64 = Außendurchmesser), E = Master-Einheiten (1 Raster = 5 E, Marke 96–416 im 512er-Raum), D = Markendurchmesser, px = Pixel, Gerätepixel = CSS-px × DPR. Alle Werte misst und prüft `build.py`.

## Idee

Das J von JAGA ist die Erdachse. Der Äquator läuft als Breitenkreis hinter dem J vorbei und ist links und rechts vom Schaft ausgespart. So steht das J vorn.
Der Äquator ist nach unten gewölbt, wie bei einer Kugel, die man etwas von oben sieht. Seit Runde 4 ist er **auf die J-Achse zentriert**: Sein tiefster Punkt liegt hinter dem Schaft, beide Enden an den Aussparungen stehen auf gleicher Höhe, und der rechte Stummel ist das Spiegelbild des inneren Teils des linken Arms. Man liest einen Breitenkreis, den das J unterbricht.
Das Zeichen führt das bisherige Favicon (Kreis und Äquator) fort, ersetzt aber dessen Meridian-Linse durch das J.
Ob Laien ohne Erklärung „Globus" oder „Welt" sagen, ist noch nicht getestet (siehe „Bewusst nicht geändert").

## Runde 6: Endkontrolle und Lösung

| Kritikpunkt | Lösung |
|---|---|
| **must:** Kopfzeilen-Code bricht auf Handys (311 px + Menü-Knopf + Innenabstand > 360 px, waagerechter Scrollbalken) | Zweite CSS-Zeile in README und `index.html`: `@media (max-width: 420px) and (min-resolution: 2dppx) { .logo img { width: 240px; height: auto; } }`. Handys bekommen über `<picture>` die `-2x`-Datei; bei 240 px ist die Marke 23,2 CSS-px, also bei Pixeldichte 2 46 Gerätepixel (≥ 40). 420 statt 400 px, damit auch Kopfzeilen mit 20 px Innenabstand und 412-px-Handys passen (311 + 2 × 20 + 16 + 44 = 411). Geprüft (Playwright, Kopfzeile mit 44-px-Menü-Knopf, 16 bzw. 20 px Innenabstand): 320–420 px bei Pixeldichte 2 / 2,625 / 2,75 / 3 kein Überlauf, Knopf sichtbar, `-2x`-Datei geladen; ab 430 px und am PC 311 × 32. Bewusste Grenze: Handys mit Pixeldichte unter 2 (heute praktisch keine) behalten 311 px; 240 px wären dort D < 40. Der Satz „Logobreiten zwischen 311 und 409 px sind nicht vorgesehen" ist ersetzt durch „Handy: 240 px". |
| README nennt `KONSTRUKTION.md` ohne Pfad | README nennt den Repository-Pfad `source/j-achse/KONSTRUKTION.md` und sagt, dass die Datei nicht im Paket liegt. Nicht mitkopiert: Sie enthält bewusst die alten Werte der Kritik-Tabellen, die der Selbsttest im Paket verbietet. |
| Prüfprotokolle als versteckte Dateien im Paket | `package_extra.sh` verschiebt `.svgcheck.json`, `.svgcheck-nav.json`, `.fillrule.json` nach dem Selbsttest nach `work/logs/` (oder `$JAGA_LOGS`) und bricht ab, wenn danach noch eine versteckte Datei im Paket liegt. `tools/package.sh` bleibt unverändert. |
| `site.webmanifest`: „any maskable" in einem Eintrag, kein `start_url`/`scope`/`id` | `package_extra.sh` schreibt das Manifest neu: je Größe ein Eintrag `any` und einer `maskable` (dieselben PNGs), `id`, `start_url`, `scope` = `/`, `lang` = `de`. Vorher geprüft: Die Marke reicht in `android-chrome-192/512.png` bis 31,5 % der Kantenlänge vom Mittelpunkt (Sicherheitszone 40 %). |
| Tabelle „Welche Datei wofür" nur im Markdown | `package_fix.py` setzt sie als ersten Abschnitt in `index.html` (aus `README.md` gelesen, eine Quelle; jeder Dateiname ein Link) und schreibt `ANLEITUNG.html` (README als lesbare Seite, Dateinamen als Links). |
| Druckerei bekommt `svg/` mit Bildschirm-Dateien, kein PDF | Neuer Ordner `druck/`: 11 Vektor-PDFs (`logo-light`, `logo-mono-black/-white`, `stacked-light/-dark`, `stacked-mono-black/-white`, `mark-light`, `mark-mono-black/-white`, `wordmark-light`), geschrieben von `druck_pdf.py` direkt aus den SVG-Pfaden (kein Renderer, keine Schrift, keine Transparenz). Seite = viewBox der SVG, Breite = Druck-Mindestgröße (42 / 55 / 5 / 28 mm): Jede PDF öffnet sich in ihrer kleinsten Druckgröße. Prüfung: jede PDF mit allen Farben als K100 über `pdftoppm` gerendert und mit der schwarz gefärbten SVG (Chromium) verglichen: keine Abweichung über 1 px hinaus. README-Zeilen Visitenkarte, Stempel, Schild, Fahrzeug, Stick und „Druckerei" zeigen auf `druck/`. Die Pixel-Dateien bleiben in `svg/` (Verschieben würde `tools/` und alle Pfade berühren). |
| Keine Druckfarben | Spalte „Druck" in README, `index.html` und `logo-uebersicht.png`: Schwarz C0 M0 Y0 K100, Weiß keine Farbe (ausgespart), Silber etwa K20 (Startwert aus L* 82,6 von #c9ced6; nach Probedruck als Grauton, Sonderfarbe oder Folie festlegen), Silber dunkel etwa K65 (L* 49,7), Verlauf nicht drucken. Satz für die Druckerei: „Logo bitte in 100 % K, nicht 4-farbig". Die PDFs in `druck/` sind so angelegt (DeviceCMYK, Schwarz nur K, Silber K20). |
| „Kleiner: nie" gegen „Handy: die Hälfte" und Druck | README: Am PC nicht kleiner als die Datei beim Öffnen, auf dem Handy die Hälfte; im Druck nur die mm-Werte (SVG erst auf die mm-Breite verkleinern, PDFs in `druck/` nur größer ziehen). |
| Einfarbig gegen `stacked-dark` auf Schild und Fahrzeug | README „Wann einfarbig": Visitenkarte, Briefpapier, Stempel einfarbig; Schild und Fahrzeug im Digitaldruck dürfen `stacked-dark` (Weiß + Silber); geplottete Folie, Gravur, Stick immer einfarbig. |
| Entwickler-Begriffe in den Dateien für den Inhaber | Hinweistexte in `index.html` und `logo-uebersicht.png` neu, höchstens zwei Sätze, Begriffe der README (Pixeldichte, Pixel-Dateien, kleinste Größe). Website- und Code-Abschnitte heißen „Für die Person, die die Website baut". Die Begründungen (`<picture>` statt `srcset`, Windows 125 %, Herkunft der Mindestgrößen, Verlaufsstopps) stehen nur hier (Abschnitte „HiDPI", „Mindestgrößen", „Farben"). Der Selbsttest sucht DPR, Gerätepixel, gehintet, Master, Pixelschnitt, Nenngröße, Media Query, Tracking, Stopp, Bildpunkte, sekundäre außerhalb der Code-Blöcke. |
| Baukasten: kein Weg ohne Code | README „Mit Baukasten": Logo `png/logo-dark-1200.png` (410 px, Handy 240 px), Website-Icon `favicon/favicon.ico` oder `favicon/android-chrome-512.png`, Link-Vorschau ins Social-/Teilen-Feld (SEO-Plugin); dazu `<meta property="og:image">` für Handarbeit. Dasselbe in `index.html`. |
| Stick und Gravur ohne Mindestgröße | Spalte „Folie, Schild, Stick" (Lücke 1 mm: Logo ab 138 mm, Marke ab 15 mm), Spalte „Druck" gilt auch für Lasergravur, gefräste Gravur wie Folie. Brustlogo: nur die Marke ab 15 mm oder Probestick. |
| Bildunterschriften der Übersicht 7 px, grau, Versalien | `logo-uebersicht.png`: 16 px, #9ca2ab auf Dunkel / #4a5059 auf Hell, keine Versalien, voller Pfad (`svg/mono/logo-mono-black.svg`). `index.html`: 12 px, dieselben Farben. |

## Runde 5: Kritik und Lösung

| Kritikpunkt | Lösung |
|---|---|
| **Druck + Visitenkarte:** Druckminimum „D ≥ 8 mm, Logo ≥ 82 mm" nicht hergeleitet, schließt die Visitenkarte aus | Neu hergeleitet aus der kleinsten Lücke jeder Datei (`druckmass.py`, Abschnitt „Mindestgrößen – Druck"). Ergebnis bei 0,3 mm Lücke (Offset/Digital): **Logo horizontal ab 42 mm** (D 4,05 mm), Marke ab 5 mm, gestapelt ab 55 mm, Wortmarke ab 28 mm. Dazu Stempel (0,4 mm) und Folie (1,0 mm). Die Anwendungstabelle der README nennt Visitenkarte (logo-light.svg, 50 mm), Briefbogen/Rechnung (60 mm), Fußzeile, Stempel (56 mm), Schild (30 cm), Fahrzeug (ab 50 cm). Im Druck gibt es keine Kleinform: immer der Master. |
| README mischt Anleitung und Entwicklerhistorie | `README.md` ist die Anleitung für den Inhaber (Was ist wo, Datei nach Einsatzzweck, Farben, Schrift, Schutzraum, eine Mindestgrößen-Tabelle Bildschirm + Druck, Website-Code, E-Mail, Do/Don't, DPMA). Alles Technische steht hier. |
| HiDPI: „2x ab DPR ≥ 1,5" falsch | Gemessen (Playwright/Chromium, je neuer Kontext): Bei `srcset="… 1x, … 2x"` nimmt Chromium die 2x-Datei schon ab DPR 1,1 (1,1 / 1,25 / 1,4 / 1,5 / 1,75 / 2 / 3 → 2x). Empfehlung jetzt `<picture>` mit exakter Media Query: Nav `(resolution: 1dppx)` → 1x, sonst `-2x`; Pixelschnitte 1dppx → mark-16, 1.5dppx → mark-24, 2dppx → mark-32, sonst Master. Ehrliche Einordnung für 1,25 / 1,75: Abschnitt „HiDPI". |
| Regel-Konsistenz: „natürliche Größe = Mindestgröße" nicht für alle Dateien wahr; keine Mindestgröße für die Wortmarke; D-33-Fall widerspricht der 40er-Regel | `mark*.svg` öffnen sich jetzt mit **44 × 44** (vorher 64), `wordmark-*.svg` mit **160 px** Breite (neue Mindestgröße, Versalhöhe 12,1 px). Damit gilt für `logo-*`, `stacked-*`, `mark*`, `wordmark-*`: natürliche Größe = Mindestgröße. App-Icon/Avatar öffnen sich mit 512 (Icon-Größe), ihre Mindestgröße ist kleiner; das steht so in der README. Der D-33-Fall ist jetzt die benannte **Ausnahme Z** (Zwischen-DPR, Abschnitt „HiDPI") und kommt in den Empfehlungen der README nicht mehr vor. |
| E-Mail-Signatur: „selbst rendern" | `package_extra.sh` rendert `png/mail-mark-{light,dark}-24.png` (24er-Schnitt in Nenngröße), `-48.png` (Master bei 48 px = D 44), `png/mail-logo-{light,dark}-410.png` und `-820.png` (Logo in Mindestbreite und 2x). Fester Grund (Weiß bzw. #060606), damit das Logo im Dunkelmodus der Mail-Apps sichtbar bleibt. Größen werden geprüft; die README verweist auf die Dateien. |
| `package_extra.sh` nicht portabel (absolute Pfade) | Werkzeuge über `JAGA_TOOLS` (Vorgabe `<skript>/../werkzeuge`, sonst `<skript>/../../tools`), Python über `JAGA_PY` (Vorgabe venv neben dem Projekt, sonst `python3`), Schriften über `JAGA_FONTS`. Klare Fehlermeldung, wenn etwas fehlt (auch: python ohne skia-pathops, node ohne playwright). Kein absoluter Pfad mehr in `package_extra.sh`, `build.py`, `brandsheet_local.js`, `sheet_extra.js`. Getestet im Arbeits-Layout ohne Variablen und mit `JAGA_TOOLS`. |
| nice: 24er-Fasen und 2-px-Haken undokumentiert; `sheet.png` zeigt Demo unter Mindestgröße unbeschriftet, leerer Streifen | Fasen und Haken als gewollt dokumentiert (Abschnitt „Pixelschnitte", mit Gegenproben). `sheet_extra.js` findet die „small sizes"-Reihe von `sheet.js` im Bild und beschriftet sie „unter Mindestgröße – nicht verwenden", schneidet den leeren Streifen (154 px, `sheet.js` rendert mindestens 1200 px hoch) ab und nutzt unten die volle Breite. |
| Profilbilder prüfen | Geprüft (`profilbilder/vorschau.png`, 40/49 px vergrößert): Mit 79 % stand das J klein im Kreis, bei 49 px D 38,7. Jetzt **86 %** (`AVATAR` in `build.py`, über `build.py --sizes` an `package_extra.sh`, das die Profilbilder mit `tools/profile.js` neu rendert; `tools/` unverändert). Bei 49 px D 42,1 ≥ 40. Der dunkle Rand zwischen Ring und Kreisausschnitt (7 % des Durchmessers) bleibt breiter als die kleinste Lücke der Marke (6,4 %): Ring und Rand verschmelzen nicht, nichts wird abgeschnitten. `avatar-round.svg` gleich (Mindestgröße 47 px). |

## Mindestgrößen – Bildschirm

**Regel:** Die Master-Zeichnung braucht einen Markendurchmesser **D ≥ 40 Gerätepixel**. Bei D 30–36 px werden Aussparungen und Äquator grau (`work/r4/master-small.png`). Das entspricht einer kleinsten Lücke von 0,0742 × 40 = 2,97 Gerätepixeln. Darunter gibt es nur die Pixelschnitte, und zwar nur in ihrer Nenngröße.

| Datei | D-Anteil | Minimum (DPR 1) | D dort | natürliche Größe |
|---|---|---|---|---|
| `mark*.svg` | 92,6 % der Kante | 44 px | 40,7 | 44 × 44 |
| `logo-*.svg` | 9,78 % der Breite | 410 px | 40,1 | 410 × 43,3 |
| `stacked-*.svg` | 29 % der Breite | 240 px (Unterzeile 10 px Versalhöhe) | 69,9 | 240 × 223,8 |
| `wordmark-*.svg` | – (keine Marke) | 160 px (Versalhöhe 12,1 px = 16-px-Fließtext) | – | 160 × 13,4 |
| `app-icon*.svg` | 62,5 % | 64 px, darunter Favicon-Schnitte | 40 | 512 |
| `avatar-round.svg`, Profilbilder | 86 % | 47 px | 40,4 | 512 |
| `logo-nav-*.svg` | – | genau 311 × 32 | 30 (Schnitt) | 311 × 32 |
| Pixelschnitte | – | nur Nenngröße | – | Nenngröße |

Wortmarke: Ohne Marke gilt eine Schriftregel. Bei 120 px (Versalhöhe 9 px) ist sie noch lesbar, bei 160 px klar (`G`-Öffnung 1,7 px; `work/r5/wordmark-small.png`: 120/140/160/200 px, x3). 160 px ist die Mindestgröße.

## Mindestgrößen – Druck

**Methode (`druckmass.py`, exakte Vektorgeometrie mit skia-pathops):** Farbzuwachs im Druck wirkt wie eine Dilatation jeder Fläche um s. Eine Lücke „läuft zu", sobald sich die Topologie ändert: Zwei Farbflächen verschmelzen, eine weiße Fläche wird geteilt oder ein Innenraum füllt sich. Gesucht wird das kleinste s mit Topologie-Änderung (Raster 0,25 E, dann Bisektion auf 0,01 E). Die kleinste Lücke ist 2 s. Gemessen je Element und für die ganze Datei.

| Datei | Marke | JAGA | GLOBAL | Unterzeile | engste Stelle | kleinste Lücke / Breite |
|---|---|---|---|---|---|---|
| `mark-light.svg` | 23,7 E = 0,0742 D | – | – | – | Haken/Endstück ↔ Äquator (wie `build.py`: 23,7 E) | 0,06868 |
| `logo-light.svg` | 23,7 E | 29,8 E (Öffnung G) | 29,8 E (Öffnung G) | – | Marke | 0,00725 |
| `stacked-light.svg` | 23,7 E | 29,8 E | 17,3 E (Öffnung G, Innenraum A; 800 kleiner) | 6,0 E (Öffnung G, JetBrains Mono) | Unterzeile | 0,00550 |
| `wordmark-light.svg` | – | 29,8 E | 29,8 E | – | Öffnung G | 0,01072 |

**Geforderte Lücke:** Offset/Digital **0,30 mm** (Grenze ca. 0,25 mm, 0,3 mm mit Reserve für Papier und Toner), Stempel **0,40 mm** (Stempelfarbe läuft stärker), Folie/Schild **1,00 mm** (Entgittern). Kleinste Breite = Lücke / (kleinste Lücke / Breite), aufgerundet auf ganze mm:

| Datei | Druck 0,3 mm | Stempel 0,4 mm | Folie 1,0 mm | D beim Druckminimum |
|---|---|---|---|---|
| `logo-*.svg` | 41,4 → **42 mm** | 55,1 → **56 mm** | 137,9 → **138 mm** | 4,05 mm |
| `stacked-*.svg` | 54,5 → **55 mm** | 72,7 → **73 mm** | 181,7 → **182 mm** | 15,9 mm |
| `mark*.svg` | 4,4 → **5 mm** | 5,8 → **6 mm** | 14,6 → **15 mm** | 4,05 mm |
| `wordmark-*.svg` | 28,0 → **28 mm** | 37,3 → **38 mm** | 93,2 → **94 mm** | – |

- Positive Elemente sind unkritisch: Die dünnste Fläche (Äquator, Pole, Bogenboden 0,107 D) ist bei D 4,05 mm 0,43 mm stark.
- Negativ (helles Logo auf gedruckter dunkler Fläche) ist weniger kritisch: Dort wachsen die dunklen Lücken, die hellen Striche werden dünner; die Striche sind mindestens 0,107 D, also breiter als die kleinste Lücke.
- Anwendungen (README): Visitenkarte `logo-light.svg` 50 mm (D 4,9 mm, kleinste Lücke 0,36 mm); Briefbogen/Rechnung 60 mm (0,43 mm); Stempel `logo-mono-black.svg` ab 56 mm (Platte ab 60 mm); Schild 60 × 40 cm: `stacked-dark.svg` 30 cm (Unterzeile 12,7 mm Versalhöhe, Schutzraum 4,4 cm passt); Fahrzeug ab 50 cm (Unterzeile 21 mm).
- Pixelschnitte und `logo-nav-*` nie drucken; im Druck gibt es keine Kleinform, der Master hält bis D 4 mm.
- Eine Quelle: `build.py --sizes` liefert Bildschirm- und Druckwerte (`print_sizes()` ruft `druckmass.run()`). `package_extra.sh` prüft, dass die Tabelle in `README.md` genau diese Werte enthält.

## HiDPI: welche Datei bei welcher Pixeldichte

**Messung (Chromium über Playwright, jeder Fall in neuem Kontext, also ohne Cache):**

| DPR | `srcset` 1x/2x (Nav) | `<picture>` 1/1.5/2dppx (Marke 16 CSS-px) |
|---|---|---|
| 1 | 1x | mark-16 |
| 1,1 | **2x** | mark.svg |
| 1,25 | 2x | mark.svg |
| 1,4 | 2x | mark.svg |
| 1,5 | 2x | mark-24 |
| 1,75 | 2x | mark.svg |
| 2 | 2x | mark-32 |
| 3 | 2x | mark.svg |

`srcset` überlässt die Wahl dem Browser (Chromium: 2x ab DPR > 1; mit Cache kann ein schon geladener Kandidat gewinnen; Firefox/Safari dürfen anders wählen). `<source media>` ist verbindlich. Deshalb `<picture>` mit exakten Media Queries; Browser ohne Unterstützung von `resolution` fallen auf das `<img>` zurück, also den Master (sichere Seite).

**Navigation (311 × 32 CSS-px):** DPR 1 → `logo-nav-*.svg` (gehinteter 30-px-Schnitt, pixelgenau). Jede andere DPR → `logo-nav-*-2x.svg` (Master-Marke).
- Handy (Runde 6): `@media (max-width: 420px) and (min-resolution: 2dppx)` → 240 × 24,7 CSS-px, immer die `-2x`-Datei; D = 30 × 240/311 = 23,2 CSS-px = 46,3 Gerätepixel bei DPR 2 (69,5 bei DPR 3). Die Bedingung DPR ≥ 2 verhindert, dass der 1x-Schnitt verkleinert wird (DPR 1, schmales Fenster) und dass D unter 40 fällt (DPR 1,5: 34,7). Geräte mit DPR < 2 und ≤ 420 px behalten 311 px.
- DPR 1,25: Marke D 37,5 Gerätepixel, knapp unter 40. Aussparungen etwas weich, aber offen. Gegenprobe: die 1x-Datei auf 1,25 skaliert zeigt die Treppen vergrößert und ungleich (schlechter). Es gibt keine bessere Datei; Ausnahme Z.
- DPR 1,75: D 52,5, Master sauber. Die skalierte 1x-Datei zeigt deutliche Treppen.
- DPR ≥ 1,5: scharf. (Vergleichsbild: `work/r5/navdpr.png`.)

**Marke klein (Pixelschnitte):** nur in Nenngröße in Gerätepixeln. `<picture>`: 1dppx → `mark-16`, 1.5dppx → `mark-24`, 2dppx → `mark-32`, sonst `mark.svg` (bei 16 CSS-px und DPR 3 = 48 Gerätepixel → D 44, regelkonform).

**Ausnahme Z (Zwischen-DPR):** Bei DPR 1,1–1,4, 1,75 und Browser-Zoom gibt es für Marken unter 44 CSS-px keine regelkonforme Datei: Kein Pixelschnitt passt, der Master liegt unter D 40 (z. B. 16 CSS-px bei 1,25 → D 18,5; 24 CSS-px bei 1,5 → 36 Gerätepixel, D 33, der frühere „D-33-Fall"). Der Browser zeigt dann den Master, weich. Die README empfiehlt deshalb für die Website die Marke ab 44 px; das 16-px-Snippet steht nur für Sonderfälle und nennt die Einschränkung.

**Favicon:** ICO mit eigenen Schnitten für 16/24/32/48 px; der Browser wählt nach DPR (16 CSS-px bei DPR 2 → 32er-Eintrag). Kein `<link rel="icon" type="image/svg+xml">`: `favicon.svg` (= 32er-Schnitt) würde auf 16 px heruntergerechnet.

**E-Mail:** PNG, weil viele Mailprogramme SVG blockieren. 24er-Marke = Schnitt in Nenngröße (DPR 1), 48er = Master bei D 44 (DPR 2, angezeigt 24 × 24). Logo 410 px = Mindestbreite, 820 px für DPR 2. Fester Grund statt Transparenz: Mail-Apps im Dunkelmodus würden ein transparentes schwarzes Logo auf dunklem Grund unsichtbar machen.

## Konstruktion (Raster H = 64 = Außendurchmesser; Master: 1 Raster = 5 E, Marke 96–416 im 512er-Raum)

- **Strichsystem:** senkrecht 7,8 (= 39 E, H/8,2), waagerecht 6,825 (= 34,1 E, × 0,875 wie das O von Inter Tight).
- **Ring:** Außenkreis r 32, Innenellipse 24,2 × 25,175 (E: rx 121 / ry 125,9).
- **J:** gerader Schaft x 33,1–40,9, Achse x 37 (E 281). Er beginnt im Ringmaterial (T-Stoß). Superelliptischer Bogen (Henkel 0,615 außen / 0,645 innen), außen 24,6 breit, Boden bei y 50,3, Bodenstärke 6,825. Haken 7,8 breit, waagerecht abgeschnitten bei y 38,95. Breite/sichtbare Höhe 0,573.
- **Äquator:** untere Hälfte einer Ellipse, **Mitte auf der J-Achse** (x 37), rx 32 (= R), ry 10,36, senkrecht 6,825 stark, am Außenkreis beschnitten. Mittellinie an beiden Aussparungen y 31,0, am linken Ring y 25,5, tiefster Punkt y 31,62 hinter dem Schaft. Aussparung 7,0 auf beiden Seiten.
- **Abstände (alle ≥ 4,5 Raster = 22,5 E, sonst bricht `build.py` ab):** Bogen–Ring 25,6 E · Endstück–Äquator 23,7 E · Innenraumtiefe 22,6 E · Innenraumbreite 45 E · Aussparungen 35 / 35 E · Stufe zwischen den Armenden 0,00 E.
- **Mastersystem:** Der Markenpfad (5 Geraden, 20 Kubiken, 2 Konturen, 889 Byte, kein Segment < 0,5) ist in allen Logo-Dateien, beiden App-Icons und `avatar-round.svg` **zeichengleich**. In `logo-nav-*-2x.svg` ist er derselbe Pfad, skaliert mit 30/320. Alles ist fill-only, ohne Transforms, ohne Text und ohne überlappende Konturen.

### Pixelschnitte (eigene Zeichnungen, alle Kanten und Parameter auf ganzen Pixeln, Äquator als Treppe)

| Schnitt | Marke | Ring/Pol | Schaft | Äquator (Zeilen; Treppe links → Stummel) | Aussparung | kleinste Lücke |
|---|---|---|---|---|---|---|
| 16 | 14 px (87,5 %) | 2 / 2 | 2 (Sp. 9–10) | 1 Zeile (6), nur links, kein Stummel | 2 | 1,00 (Endstück), Bogen–Ring 1,39 diagonal |
| 24 | 22 px (91,7 %) | 3 / 2 | 3 (Sp. 12–14) | 2; Sp. 4–6 Z. 9–10, 7–9 Z. 10–11; Stummel 17–19 Z. 10–11 | 2 / 2 | 1,93 |
| 30 (Nav) | 30 px | 3 / 3 | 3 (Sp. 16–18) | 3; 3–5 / 6–8 / 9–12, Z. 11–13 → 13–15; Stummel 22–26 Z. 13–15 | 3 / 3 | 2,00 |
| 32 | 28 px (87,5 %) | 3 / 3 | 3 (Sp. 17–19) | 3; 5–7 / 8–10 / 11–13, Z. 12–14 → 14–16; Stummel 23–26 Z. 14–16 | 3 / 3 | 2,00 |
| 48 | 42 px (87,5 %) | 5 / 4 | 5 (Sp. 25–29) | 4; 8–11 / 12–14 / 15–19, Z. 19–22 → 21–24; Stummel 35–39 Z. 21–24 | 5 / 5 | 3,00 |

Dateien: `favicon-16/24/32/48.svg` (dunkle Kachel), `mark-16/24/32[-light].svg` (ohne Kachel), der 30er-Schnitt steckt in `logo-nav-*.svg` (Versatz 1 px).

**Gewollt im 24er-Schnitt (Gegenproben mit `jmark.pixel_cut`, kleinste erlaubte Lücke 1,5 px):**
- **Fasen** an den äußeren Bogenecken: 2 px auf der Hakenseite, 1 px auf der Schaftseite (45°, `ch=2`, `chs=1`). Bei 24 px ist keine Rundung darstellbar; die Fase liest sich als Rundung und hält den Bogen vom Ring frei. Bogen–Ring: mit Fasen 2/1 **1,93 px**; Fasen 1/1: 1,37 px; ohne Fasen: 0,73 px (Bogen klebt am Ring). Die Fasen-Diagonalen sind die einzigen halb gedeckten Pixel am J; Arme und Schaft bleiben auf ganzen Pixeln (geprüft).
- **Haken 2 px** (Sp. 7–8) bei Schaft 3 px: Ein 3-px-Haken nach links (6–8) drückt Haken–Ring auf 1,06 px; nach rechts (7–9) schrumpft der Innenraum des J auf 2 px und läuft optisch zu. Mit 2 px bleiben Innenraum 3 px und Haken–Ring 1,93 px. Im 16er sind Haken und Schaft gleich (2 px).

## Proportionen

- **Horizontal** (`logo-*.svg`): Inter Tight 700, Größe 288,8, Versalhöhe 210,1. Marke = 1,52 × Versalhöhe, Abstand Marke → J = 0,80 × Versalhöhe, Tracking 0,28 em, Wortabstand +0,04 em, Paar-Kerning in GLOBAL (L→O −28, O→B +10, G→L +6 bei Größe 288,8). Die Versalmitte sitzt auf dem Flächenschwerpunkt der Marke. Strich Marke / Stamm Schrift 0,89.
- **Navigation** (`logo-nav-*.svg`): 311 × 32 px, Marke 30 px bei x/y 1–31, Versalhöhe 20 px (Größe 27,49), Grundlinie y 26, Abstand 16 px, sonst wie horizontal.
- **Gestapelt** (`stacked-*.svg`): JAGA 700 in derselben Größe wie horizontal (Marke = 1,52 × Versalhöhe), GLOBAL 800 (Versalhöhe 136,7, auf JAGA-Breite minus J-Überhang 27,3). Abstände Marke → JAGA 0,50 und JAGA → GLOBAL 0,36 Versalhöhen von JAGA, GLOBAL → Unterzeile 0,40 Versalhöhen von GLOBAL. Unterzeile „WEBDESIGN · NORDHORN" in JetBrains Mono SemiBold, 0,16 em, auf die optische Breite von GLOBAL justiert. Jede Zeile ist optisch auf die Markenachse zentriert, die viewBox liegt symmetrisch zur Markenachse.
- **Icons:** `app-icon.svg` und `app-icon-square.svg` mit Marke 62,5 %, `avatar-round.svg` mit 79 %.
- **Avatar/Profilbilder:** Marke 86 % des Kreises (`AVATAR`), dunkler Rand 7 %.

## Farben (Details)

Druckwerte (README „Farben"): Schwarz #060606 → C0 M0 Y0 K100, nie 4-farbig (die Druck-Mindestgrößen setzen eine Druckfarbe voraus: Passerversatz bei 4 Farben macht die 0,3-mm-Lücken fransig). Weiß → keine Farbe (Papier bzw. ausgespart). Silber #c9ced6 (L* 82,6) → etwa K20, Silber dunkel #6f7783 (L* 49,7) → etwa K65; beides Näherungen für gestrichenes Papier, nach Probedruck festlegen. `druck_pdf.py` schreibt genau diese Werte (DeviceCMYK); eine andere Farbe in einer Druckdatei bricht ab.


Silber-Verlauf nur in `logo-dark-silver.svg`, nur auf GLOBAL: `linearGradient` 100° (wie im CSS der Website) über die Box von GLOBAL, Stopps `0 #c9ced6 · 0,40 #e4e7ec · 0,70 #c9ced6 · 1 #b3b9c3`. Lichtkante #e4e7ec mit relativer Leuchtdichte ≈ 0,79 (unter JAGA-Weiß 0,90), Auslauf #b3b9c3 (kein Buchstabe dunkler als ≈ 0,48). Silber #c9ced6 auf #060606: 12,8:1. Nur Bildschirm; Druck, Folie, Gravur, Stick einfarbig (`svg/mono/`). Alle Dateien sind frei von Überlappungen (nonzero = evenodd), also auch für Plotter, Laser und Stickprogramme geeignet.

## Erzeugung und Paket

- **`build.py`** (python mit skia-pathops + fonttools): Parameter `M`, `L`, `KERN_GLOBAL`, `ST`, `FAV`, `NAV`, Mindestgrößen `MASTER_MIN_D`, `MARK_MIN`, `LOGO_MIN_W`, `ST_MIN_W`, `WORDMARK_MIN_W`, `APP_MIN`, `AVATAR`, `AVATAR_MIN`. Misst die Lücken, schreibt alle 27 Dateien und prüft sie: Pfadgleichheit, svgcheck inkl. Warnungen, Farben, Dezimalen, Kleinstsegmente, Konturen je Glyphe, Buchstabenabstände, Stufe zwischen den Armenden, nonzero = evenodd, halbe Pixel (Pixelschnitte und Nav bei Nenngröße), Kerben, Berührungen J/Ring, ganzzahlige Schnitt-Parameter. `build.py --check a.svg …` prüft fremde Dateien, `build.py --sizes` gibt alle Mindestgrößen (Bildschirm + Druck) als JSON aus. Geometrie in `jmark.py`, Hilfsfunktionen in `geom.py`, Render-Tests in `check_render.js`, Druckmaß in `druckmass.py`.
- **Pfade:** keine absoluten Pfade. `JAGA_TOOLS` (gemeinsame Werkzeuge; Vorgabe `../werkzeuge`, sonst `../../tools`), `JAGA_FONTS` (Inter Tight TTF; Vorgabe `../fonts/ttf`, `../../fonts/ttf`, `<werkzeuge>/../fonts/ttf`), `JAGA_PY` (nur `package_extra.sh`; Vorgabe venv `../venv` bzw. `../../venv`, sonst `python3`). Fehlt etwas, brechen die Skripte mit einer deutschen Meldung ab, die die Variable nennt.
- **`sheet.png`** = `node <werkzeuge>/sheet.js . <tmp>/base.png` plus `node sheet_extra.js . sheet.png <tmp>/base.png`.
- **Paket:** Erst `bash <werkzeuge>/package.sh <final> <paket>`, danach `bash package_extra.sh <final> <paket>`. Die Werkzeuge bleiben unverändert (gemeinsam mit der anderen Variante). `package_extra.sh`: (1) Nav-Dateien kopieren, 1x/2x-PNGs rendern, prüfen. (2) Mindestgrößen aus `build.py --sizes`. (3) Profilbilder mit 86 % neu rendern (prüft die Markengröße 929 px in 1080). (4) E-Mail-PNGs rendern und Größen prüfen. (5) `README.md` ins Paket. (6) `package_fix.py`: `index.html` mit Bildschirm- und Druck-Mindestgrößen, Navigation mit `<picture>`-Snippet, E-Mail-Abschnitt, Farbtabelle; jeder lokale Link muss existieren. (7) `brandsheet_local.js` rendert `logo-uebersicht.png` und misst jedes Bild. (8) `package_check.js` rendert `index.html` bei 1024/1280/1440/1920 px (DPR 1): kein Master unter Mindestgröße, Schnitte/Nav genau in Nenngröße. (9) Selbsttest: alte Größen/Beschriftungen/HiDPI-Aussagen und Entwickler-Begriffe nirgends in den Dateien für den Inhaber, README-Tabelle = `build.py --sizes`, Handy-Regel in README und `index.html`, Nav- und E-Mail-Hinweise in der README, Nutzungstabelle zuerst, 11 PDFs, Manifest, keine absoluten Pfade und keine E-Mail-Adressen in Textdateien; danach Prüfprotokolle nach `work/logs/`. Seit Runde 6 zusätzlich: (4b) `site.webmanifest` neu, (4c) `druck/` mit `druck_pdf.py` (braucht `pdftoppm` für die Prüfung), (6) auch `ANLEITUNG.html`.

## Paketinhalt (nach `package.sh` + `package_extra.sh`)

`index.html` (zuerst „Welche Datei wofür") · `ANLEITUNG.html` · `logo-uebersicht.png` · `README.md` (Anleitung) · `druck/` (11 Vektor-PDFs, 100 % K) · `svg/` (Master, Pixelschnitte, `logo-nav-*`) · `svg/mono/` · `png/` (Renderings, `logo-nav-*-1x/2x.png`, `mail-*`) · `favicon/` (ICO, PNG, Manifest mit `any`/`maskable` getrennt) · `profilbilder/` (86 %) · `social/`. Keine versteckten Dateien: Die Prüfprotokolle gehen nach `work/logs/`. `build.py`, `jmark.py`, `druckmass.py`, `druck_pdf.py`, `work/`, `KONSTRUKTION.md` liegen nur im Quellordner.

## Runde 4: Kritik und Lösung (Stand Runde 4; Korrekturen siehe Runde 5)

Einheiten: Raster = 64er-Raster der Marke, E = Master-Einheiten (1 Raster = 5 E), px = Pixel. Alle Werte misst und prüft `build.py`.

| Kritikpunkt | Lösung |
|---|---|
| **must:** Mindestgrößen widersprachen sich (alte Regel: Logo ab 320 Pixel Breite, dort aber Marke nur 31,3 px; Marke allein erst ab 32 Pixel). Website-Navigation (Marke ca. 30 px, Lockup ca. 307 px) nicht abgedeckt: Aussparungen und Äquator grau, Stummel und Ring bilden eine „3" | **Eine Regel für alle Dateien:** Die Master-Zeichnung braucht einen Markendurchmesser **D ≥ 40 Gerätepixel**. Bei D 30–36 px werden Aussparungen und Äquator grau (`work/r4/master-small.png`). Daraus folgen alle Mindestgrößen (Tabelle unten): `mark*.svg` ab 44 px (D 40,7), `logo-*.svg` ab **410 px** (D 40,1), gestapelt ab 240 px (D 70). Die natürliche Größe (`width`/`height`) jeder Datei liegt nicht unter ihrer Mindestgröße (Runde 5: bei `logo-*`, `stacked-*`, `mark*`, `wordmark-*` genau die Mindestgröße). **Neu für die Navigation:** `logo-nav-dark.svg` / `logo-nav-light.svg`, 311 × 32 px. Darin steht eine eigene, gehintete 30-px-Marke: Ring und Pol 3 px, J 3 px, Äquator 3 Zeilen, Aussparungen 3 px, alle Kanten auf ganzen Pixeln. Die Versalhöhe ist 20 px auf ganzen Pixeln (Versaloberkante y 6, Grundlinie y 26, Versalmitte = Markenmitte). Marke/Versalhöhe 1,5, Abstand 16 px = 0,8 Versalhöhen. Der Stummel ist 5 px lang und steht auf denselben Zeilen wie das Armende, er liest sich deshalb nicht mehr als „3". Dazu gibt es `logo-nav-*-2x.svg`: gleiche Box, gleiche Schrift, aber die Master-Marke für höhere DPR (Runde 5: per `<picture>` für jede DPR außer 1, siehe „HiDPI“). **Test:** Die 1x-Datei wird in ihrer natürlichen Größe mit scale 1 gerendert. Auf Armen und Schaft ist kein Pixel halb gedeckt (0). Vergleich im `sheet.png`: Nav-Fassung neben dem Master bei 307 px. |
| Äquator auf die Ringmitte (x 256) statt auf die J-Achse (x 281) zentriert: Stufe von 6,5 E zwischen den Armenden, tiefster Punkt im Knock-out, Stummel fast quadratisch („Lasche/Ohr") | Die Ellipse ist jetzt auf die **J-Achse x 37 (E 281)** zentriert. Ihre Halbachse rx ist 32, also der Kugelradius R. ry 10,36 folgt aus zwei Vorgaben: Mittellinie an beiden Aussparungen y 31,0, am linken Ring y 25,5. Ergebnis: **Stufe zwischen den Armenden 0,00 E** (vorher 6,5). Der tiefste Punkt (y 31,62) liegt verdeckt hinter dem Schaft. Der Stummel steigt jetzt mit **9,9°** zum Ring (vorher 22,2°, das war das „Ohr"). Er ist das Spiegelbild des inneren linken Arms, also die Fortsetzung desselben Breitenkreises. Der linke Arm: Sehne 16,7°, Durchhang 1,12 Raster. Weil die Ellipse jetzt bis über den Ring hinausreicht, wird sie am Außenkreis beschnitten (`jmark.parts`). Abstände: Endstück–Äquator 23,7 E (vorher 22,6), alle anderen unverändert. |
| Pixelschnitte: 16er-Pol 1,5 px (halbe Zeilen), 1–2-px-Kerben an der Äquator-Unterkante in 24/32/48, im 16er berühren die Bogenecken den Ring diagonal | **16:** Ring 2 / **Pol 2** (keine halben Zeilen). Die Bogenecken sind als ganze Pixelstufe abgeschnitten (`pixel_j(sq=True)`), der Bogenboden liegt auf Zeile 10. Damit hat jedes J-Pixel ringsum, auch diagonal, 1 px Luft: Abstand Bogen–Ring **1,39 px** (vorher 0,91), Berührungen J/Ring **0** (vorher 6). Der Äquator ist 1 Zeile (Zeile 6), 1 px über dem Endstück. **Treppen (alle Schnitte):** Die Stufen werden nicht mehr spaltenweise gerundet, sondern per kleinster Quadrate auf ganze Zeilen gelegt (`jmark.fit_levels`). Jede Stufe ist genau 1 Zeile hoch, jede Trittfläche am Ring mindestens 3 px breit. So entsteht unter dem Arm keine 1–2-px-Kerbe zwischen Ring und nächster Stufe. Die Spalten werden symmetrisch zur Pixel-Achse abgetastet, deshalb stehen linkes Armende und Stummel immer auf denselben Zeilen. **Tests:** Kerben unter dem Äquator 0 in 16/24/32/48/30 (Gegenprobe Runde 3: je 2 in 24/32/48). Berührungen J/Ring unterhalb des Äquators 0. Alle Schnitt-Parameter sind ganzzahlig. Gleiche Zeilen an beiden Aussparungen. |
| Regeln für Zwischengrößen und HiDPI fehlen | Abschnitt **„Welche Datei bei welcher Größe"**: Pixelschnitte nur in ihrer Nenngröße in Gerätepixeln (CSS-Größe × DPR = Nenngröße), sonst Master. Bei DPR 2 den doppelt so großen Schnitt bzw. den Master. Pixelschnitte nie für Druck, PDF oder Office. (Runde 5: `<picture>` mit exakten Media Queries statt `srcset`.) |
| `stacked-*.svg`: natürliche Größe unter der eigenen Mindestgröße, JAGA-Zeile nicht optisch zentriert (J-Überhang 20,8 E), Unterzeile zu schwach und zu weit weg | Natürliche Größe jetzt **240 × 223,8** (= Mindestgröße). **Optische Zentrierung jeder Zeile:** Pro Zeile wird der linke und rechte Tintenrand über die Versalhöhe gemittelt. Jede Zeile wird dabei bei 0,25 Versalhöhen gekappt: Die offene obere Hälfte des J, die Diagonale des A und der Fuß des L zählen nur teilweise (`optical_edges`). Ergebnis: Die Tintenmitte von JAGA liegt jetzt **3,3 E** links der Achse. Nach der alten Regel (halber Überhang) wären es 13,7 E. GLOBAL liegt 8,2 E rechts, wegen des leichten L. Beide Zeilen rücken also gegenüber der alten Regel um rund 10 E nach rechts. Der J-Haken steht weiter 25 E über GLOBAL hinaus, die rechten Kanten sind bis auf 2 E bündig. Die **Unterzeile** ist jetzt JetBrains Mono **SemiBold** statt Medium. Ihr Abstand zu GLOBAL beträgt **0,40 Versalhöhen von GLOBAL** (54,7 E), vorher 0,95 (99 E). Abstände Marke → JAGA 0,50 und JAGA → GLOBAL 0,36 Versalhöhen von JAGA, die Abstände nehmen also nach unten ab. |
| Gewicht Marke/Schrift horizontal 0,89, gestapelt 1,15 | In beiden Lockups gilt jetzt **Marke = 1,52 × Versalhöhe von JAGA**. JAGA ist gestapelt dieselbe Kontur in derselben Größe wie horizontal (700, Größe 288,8). Strich Marke / Stamm Schrift: **0,89 und 0,89**. GLOBAL (800) ist gestapelt auf JAGA-Breite minus Überhang gerechnet: Größe 187,9, Versalhöhe 136,7. |
| Silber-Stopps nicht dokumentiert | Siehe Tabelle „Farben": `#c9ced6` 0 · **`#e4e7ec` 0,40** · `#c9ced6` 0,70 · **`#b3b9c3` 1**. |

### Bewusst nicht geändert

- **Erstlese-Test mit 5 Personen:** In dieser Umgebung ist er nicht durchführbar. Vorbereitet ist er so: `mark-light.svg` bei 64 px zeigen und ohne Hinweis fragen „Was sehen Sie?". Er gilt als bestanden, wenn mindestens 3 von 5 „Globus", „Welt" oder „Erde" sagen. Falls nicht, wäre als zweites Globus-Merkmal ein angedeuteter zweiter Breitenkreis über dem Äquator zu prüfen.
- **Durchhang des linken Arms 1,12 statt 1,30 Raster:** Bei einer auf die Achse zentrierten Ellipse liegt der sichtbare Arm im steileren Außenteil, deshalb ist die Sehne steiler (16,7° statt 14,4°) und der Durchhang etwas kleiner. Mehr Wölbung (Armende tiefer als y 31,0) würde den Abstand Endstück–Äquator unter 22,5 E drücken (gemessen bei y 31,4: 21,7 E).
- **Stummel 8,3 Raster lang (1,22 × Äquatorstärke):** Die Länge ergibt sich aus der Lage des J und dem Knock-out von 7 Raster. Ein längerer Stummel hätte entweder einen schmaleren Knock-out (dann wieder grau) oder ein nach links versetztes J bedeutet (dann Bogen–Ring unter 22,5 E). Lesbar wird er jetzt durch gleiche Höhe und Neigung wie der Arm.
- **Strichstärke der Nav-Marke 3 px:** Das Verhältnis Marke/Schrift ist dort 3 / 4,17 = 0,72, im Master 0,89. Mit 4 px (Variante B in `work/r4/nav/navcmp.png`) würde der Stummel 4 × 3 px groß und wieder zur „3". Mit J 4 / Ring 3 (Variante A4) bekäme der Stummel eine Stufe. 3 px ist dieselbe Zeichnung wie im 32er-Favicon.
- **Gestapelt schriftbetonter:** Mit 1,52 statt 2,0 ist die Marke im gestapelten Logo kleiner gegenüber der Schrift. Das ist die Folge der gleichen Gewichtsrelation. Für Schild und Fahrzeug, wo man aus Distanz lesen muss, ist das ein Vorteil.
- **Farbe der Marke im dunklen Lockup:** Sie bleibt #c9ced6 (Marke und GLOBAL silber, JAGA weiß), wie auf der Website.
- **Grundform „Initiale im Kreis", Kachel im Favicon, kein Silber-Profilbild:** unverändert und begründet wie in Runde 3 (`work/r3-final/README.md`).

## Iterationen

1.–4. siehe `work/round1/README.md` (Meridian-J, gekrümmter Schaft, gerade J-Achse, Endkontrolle).
5. Runde 2 (`work/r2/`): J aus Primitiven, gewölbter Äquator, 16/32-px-Schnitte, gestapelt 600/800, Silber nur auf GLOBAL.
6. Runde 3 (`work/r3/`, Endstand `work/r3-final/` mit README): ein Strichsystem, breiteres J, Wölbung ×2, 24/48-px-Schnitte, Überlappungen entfernt, Paket.
7. Runde 4 (`work/r4/`): Äquator-Varianten (`p1/cmp1.png`, `p2/cmp2.png`, `p2/cmp3.png`: alt / gewählt r32_e31_g25.5 / Alternative), Master bei 32–48 px (`master-small.png`, Grundlage der 40-px-Regel), Nav-Varianten A/A4/B (`nav/navcmp.png`, gewählt A), gestapelt alt/neu (`st-cmp.png`). Sichtkontrolle mit scale 1: `final-16-64-light.png`, `final-16-64-dark.png` (16/24/32/48/64 px).
8. Runde 5 (`work/r5/`): Druckmaß aus der kleinsten Lücke (`druckmass.py`), README geteilt (Anleitung / `KONSTRUKTION.md`), `<picture>` statt `srcset`, natürliche Größe = Mindestgröße für alle Logo-Dateien, Wortmarke 160 px, E-Mail-PNGs, portable Skripte, Profilbilder 86 % (`work/r5/prof-cmp.png`: 79 / 84 / 88 % bei 32–49 px), `sheet.png` beschriftet.
