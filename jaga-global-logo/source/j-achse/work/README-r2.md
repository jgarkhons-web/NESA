# JAGA Global – finales Logo („J-Achse"), Runde 2

## Idee

Das J von JAGA ist die Erdachse. Der Äquator läuft als Breitenkreis hinter dem J vorbei und ist links und rechts vom Schaft ausgespart. So steht das J vorn.
Der Äquator ist leicht nach unten gewölbt, wie bei einer Kugel, die man etwas von oben sieht. Der Ring liest sich dadurch als Kugel und nicht als Rahmen oder Münzrand.
Das Zeichen führt das bisherige Favicon (Kreis und Äquator) fort, ersetzt aber dessen Meridian-Linse durch das J.
Ob Laien ohne Erklärung „Globus" oder „Welt" sagen, ist noch nicht getestet (siehe unten).

## Runde 2: Kritik und Lösung

| Kritikpunkt | Lösung |
|---|---|
| **must:** Lücke Bogen–Ring nur 15,3 Einheiten (H/20,9). README-Wert war nicht gemessen. | Der Bogen ist neu gezeichnet, kleiner und höher. **Gemessen am ausgelieferten Pfad: 25,2 Einheiten = 5,05 Raster (H/12,7)**, engste Stelle bei (215, 344). `build.py` misst alle Lücken an den echten Konturen und **bricht ab**, wenn eine unter H/16 liegt. |
| **must:** Favicon bei 16 px unlesbar (Marke nur 62,5 % = 10 px). | Eigene, pixelgenau gezeichnete Schnitte `favicon-16.svg` und `favicon-32.svg`, die Marke füllt 14/16 bzw. 28/32 = 87,5 % der Kachel. Bei 16 px: Ring 2 px (Pole 1,5), Schaft genau Spalte 9, Äquator genau Zeile 7, J-Bogen 1 px, alle achsparallelen Lücken 1 px. `favicon.ico` (16/32/48) wird aus diesen Schnitten erzeugt. `tools/favicon.py` und `package.sh` sind angepasst. |
| Doppelt gerundete Ecken auf iOS/Android | `app-icon-square.svg`: randlose 512er-Fläche ohne rx, für apple-touch-icon und android-chrome (maskable). `app-icon.svg` (rx 112) nur für Avatare und Kacheln ab 48 px. |
| Marke liest sich als Münze oder Währungszeichen (gerade Durchstreichung, Ɉ); bei 16 px als ⊕ oder Radkreuz | Der Äquator ist jetzt ein **gewölbter Breitenkreis** (untere Hälfte einer Ellipse, 26,5 × 4,5 Raster). Der Ring ist von 9 auf 8,5 Raster verdünnt. Im 16-px-Schnitt brechen Haken und Bogen die Kreuzform auf. Das Erdsymbol ⊕ kommt in den Texten nicht mehr vor. |
| Pfad mit 78 Kubiken, Mikrosegmenten und wackelnden Geraden | Aufbau aus echten Primitiven (`jmark.py`): Kreis- und Ellipsenviertel, Geraden, **eine Kubik je Bogenviertel**. Markenpfad: **5 Geraden und 17 Kubiken in 2 Konturen** (712 Byte), das J selbst hat 4 Geraden und 4 Kubiken. Kein Segment ist kürzer als 0,5 Einheiten (geprüft). Schaftkanten sind exakte `V`-Befehle. |
| Krümmungssprung Schaft → Bogen (nur G1) | Der Bogen ist superelliptisch (Henkel 0,615 außen und 0,645 innen; Kreis = 0,552), nachgemessen am J von Inter Tight 700. Die Anfangskrümmung sinkt damit auf etwa 0,6–0,7/r statt 1/r. Auf der Schaftseite setzt der Bogen 1 Raster früher ein. Die Bogenunterseite ist auf 0,875 verjüngt (6,3 statt 7,2), gesteuert über die Geometrie, nicht über Stützpunkte. |
| J der Marke zu dünn gegenüber der Wortmarke | Zeichnung 6,4 → **7,2** (36 Einheiten gegenüber 43,9 beim Schrift-J, Verhältnis 0,82 statt 0,73). Ring 9 → **8,5** (42,5 gegenüber der O-Flanke 45). Äquator 6,3 (31,5 gegenüber den Querbalken von G und A mit 33–35). Die Schriftgröße ist **fest 288,8** und nicht mehr an den Ring gekoppelt. |
| Gestapelt: GLOBAL zu licht, Hierarchie kippt | JAGA in **Inter Tight 600**, GLOBAL in **800**. Stammverhältnis GLOBAL/JAGA 0,84 statt 0,67. Marke = 2,2 × Versalhöhe statt 2,5. |
| Gestapelt: JAGA wirkt eingerückt | Der J-Haken hängt **18,9 Einheiten (0,13 × Versalhöhe)** links über. GLOBAL ist auf JAGA-Breite minus Überhang gerechnet, rechts stehen A-Fuß und L-Arm bündig. Die viewBox ist symmetrisch zur Markenachse, damit zentriertes Einsetzen auch optisch zentriert ist. |
| Unterzeile #6f7783 auf Schwarz nur 4,48:1; graue Schrift auf hellem Untergrund | `stacked-dark`: Unterzeile in **#c9ced6 (12,8:1)**. `stacked-light`: **alles #060606**, stempel- und faxtauglich. |
| Silber: Helligkeitssprung am G, zwei Lichtquellen, Münzeffekt auf der Marke | Es gibt nur noch **einen** Verlauf, und zwar auf GLOBAL: `#c9ced6 → #f0f2f6 38 % → #c9ced6 62 % → #8d95a1`. Er beginnt auf Silber, nicht dunkler. Die Marke bleibt flächig #c9ced6. |
| Logo sagt nicht „Websites" (Fahrzeug, Schild) | Neue Anwendungsregel (unten). Beispiele für Schild, Fahrzeug, Google-Profil und Browser-Tab stehen im `sheet.png`. |

### Bewusst nicht geändert

- **Pixelraster in der Hauptmarke (Schaft 34–40):** Das widerspricht der gewünschten Stärke 7,2. Außerdem bringt es nichts, weil `mark.svg` 4 % Rand hat und in beliebigen Größen eingebunden wird. Die Kanten treffen also nie verlässlich aufs Pixel. Das Hinting steckt deshalb in den eigenen Schnitten `favicon-16/-32`, die SVG-Master bleiben optisch gezeichnet.
- **#9ca2ab für die Unterzeile:** Diese Farbe ist nicht in der Freigabe-Palette (#060606 / #f2f4f7 / #c9ced6 / #6f7783). Stattdessen #c9ced6 auf Dunkel und #060606 auf Hell.
- **`mark-silver.svg` und `stacked-dark-silver.svg`:** Ein Verlauf ist nur in `logo-dark-silver.svg` erlaubt. Die Marke bleibt dort außerdem bewusst flächig, damit kein Münzeffekt entsteht. Eine `mark-silver.svg` wäre damit identisch mit `mark.svg`.
- **Ein gemeinsamer Verlauf über das ganze Lockup:** Er ist überflüssig. Mit dem Verlauf nur auf GLOBAL gibt es ohnehin nur eine Lichtquelle, und die Marke bleibt ohne Medaillen-Optik.
- **Ring höchstens 1,4 × JAGA-Stamm im gestapelten Logo:** Mit JAGA 600 und Marke 2,2 × Versalhöhe liegt der Wert bei 1,63 (vorher 1,68). Für 1,4 müsste die Marke auf 1,9 × Versalhöhe schrumpfen und wirkte über dem 2,6-mal so breiten Wort zu klein. Das gestapelte Logo darf von der Marke geführt werden.
- **Erstlese-Test mit 3–5 Personen:** Er ist in dieser Umgebung nicht durchführbar. Die Kontinuitätsbehauptung ist deshalb abgeschwächt (siehe Idee). Empfehlung: den Test vor dem ersten Druckauftrag mit `mark-light.svg` bei 64 px machen.
- **Kachel im Favicon:** Sie bleibt (rx 3 bzw. 6 px) und wird nicht weggelassen. Ohne dunkle Fläche hat Silber auf einem hellen Browser-Tab nur 1,6:1 Kontrast.
- **Gewölbter Äquator im 16-px-Schnitt:** Bei 16 px zerfiele eine gebogene 1-px-Linie in zwei halbgraue Zeilen (getestet: `work/r2/p16c`). Deshalb ist er dort gerade. Ab 32 px ist er gewölbt.

## Konstruktion (Raster H = 64 = Außendurchmesser; Master: 1 Raster = 5 Einheiten, Marke 96–416 im 512er-Raum)

- **Ring:** Außenkreis r 32, Innenellipse 23,5 × 24,56. Flanken 8,5 (H/7,5), Pole 7,44 (= 0,875).
- **J:** gerader Schaft x 33,4–40,6, Stärke 7,2 (H/8,9). Er beginnt im Ringmaterial (T-Stoß). Superelliptischer Bogen, außen 22 breit, Boden bei y 50,8, Bodenstärke 6,3. Haken 7,2 breit, waagerecht abgeschnitten bei y 39,8 wie beim J von Inter Tight. Bogen-Innenraum 7,6 breit und 4,7 tief.
- **Äquator:** untere Hälfte der Ellipse mit Mitte (32 | 27,2), rx 26,5, ry 4,5, senkrecht 6,3 stark. Er kreuzt den Schaft bei y ≈ 31,6. Knock-out 5,0 auf beiden Seiten des Schafts.
- **Gemessene Abstände** (`build.py`, an den echten Konturen, Abbruch unter 4): Bogen/Haken → Ring **5,05** · Endstück → Äquator **5,07** · Schaft → Äquator links 5,00 · J → Äquator rechts 5,00 · alle Linien ≥ 6,3. Alles ≥ H/12,8. Flächenschwerpunkt 32,09 | 32,05.
- **Favicon-Schnitte:** 16 px: siehe oben, diagonal an der Bogenecke 0,91 px (die Ecke ist halb gedeckt). 32 px: Ring 4 / Pole 3, Schaft 3 px (Spalten 17–19), Äquator 3 px gewölbt, alle Lücken ≥ 2 px.
- **Mastersystem:** Der Markenpfad ist in allen Logo-Dateien und beiden App-Icons **zeichengleich**. Nur die Favicon-Schnitte sind eigene Zeichnungen. Alle Dateien sind fill-only, ohne Transforms und ohne Text.
- **Erzeugung:** `build.py` (Parameter `M`, `L`, `ST`, `FAV16`, `FAV32`) misst, schreibt und prüft (Pfadgleichheit, svgcheck, Farben, Dezimalen, Kleinstsegmente). Die Geometrie steckt in `jmark.py`, die Hilfsfunktionen in `geom.py`. `sheet.png` = `tools/sheet.js` plus `sheet_extra.js`. Prototypen liegen in `work/r2/`, der Stand von Runde 1 in `work/round1/`.

## Proportionen

- **Horizontal** (`logo-*.svg`): Inter Tight 700, Größe 288,8, Versalhöhe 210,1. Marke = 1,52 × Versalhöhe, Abstand Marke → J = 0,80 × Versalhöhe. Tracking 0,28 em, Wortabstand +0,04 em. Die Versalmitte sitzt auf dem Flächenschwerpunkt der Marke.
- **Gestapelt** (`stacked-*.svg`): JAGA 600 (Versalhöhe 145,5 = Marke / 2,2), GLOBAL 800 (Versalhöhe 91,6), beide mit Tracking 0,28 em. Abstände 0,62 / 0,42 × Versalhöhe. Unterzeile „WEBDESIGN · NORDHORN" in JetBrains Mono Medium, 0,16 em, auf GLOBAL-Breite justiert.
- **Icons:** `app-icon.svg` und `app-icon-square.svg` 512 × 512 mit Marke 320 (62,5 %). `favicon-16.svg`, `favicon-32.svg` und `favicon.svg` (= 32er-Schnitt als Vektor) mit 87,5 %.

## Schutzraum, Mindestgrößen, Favicon

- **Schutzraum:** ringsum ½ Markenhöhe, gemessen von der Außenkante des Artworks.
- **Marke allein:** ab 24 px bzw. 6 mm. Für Icons unter 24 px gilt nur `favicon-16`/`-32`.
- **Horizontales Logo:** ab 205 px Breite (Marke 20 px) bzw. 60 mm.
- **Gestapelt mit Unterzeile:** ab 240 px bzw. 40 mm Breite (Unterzeile ≈ 1,7 mm Versalhöhe).
- **Favicon-Einbindung:** `<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">`, `<link rel="apple-touch-icon" href="/apple-touch-icon.png">`, `<link rel="manifest" href="/site.webmanifest">`. Bei der ICO-Datei wählt der Browser je nach Pixeldichte den passenden gehinteten Schnitt. `favicon.svg` ist der Vektor-Master für Systeme, die SVG verlangen. Wer es als `<link rel="icon" type="image/svg+xml">` einbindet, bekommt auf 1x-Bildschirmen den etwas weicheren 32er-Schnitt.

## Anwendungsregel

- **Fahrzeug, Außenschild, Google-Unternehmensprofil (Titelbild), Social-Header, Messewand:** immer `stacked-*.svg` **mit** „WEBDESIGN · NORDHORN". Ein Fremder muss dort lesen können, was angeboten wird.
- **Website-Navigation, Rechnung, Briefbogen, Signatur:** `logo-*.svg` (horizontal, ohne Unterzeile).
- **Profilbild, Avatar:** `app-icon.svg`. Rund beschnitten passt die Marke (62,5 %) vollständig hinein.

## Farben

| Name | Hex | Einsatz |
|---|---|---|
| Schwarz | `#060606` | Hintergrund, alle hellen Varianten (inkl. Unterzeile) |
| Weiß | `#f2f4f7` | „JAGA" auf Dunkel |
| Silber | `#c9ced6` | Marke, „GLOBAL" und Unterzeile auf Dunkel, Icons (12,8:1 auf #060606) |
| Silber dunkel | `#6f7783` | nicht in den Logo-Dateien, nur für sekundäre Typografie auf Hell |

Der Verlauf liegt nur in `logo-dark-silver.svg`, nur auf GLOBAL und ist nur für Bildschirme gedacht. Für Druck, Folie, Gravur und Stick gilt die einfarbige Fassung. Alle Varianten sind mit `tools/mono.py` einfarbig geprüft (`work/r2/mono-*`).

## Do / Don't

- **Do:** `*-dark` auf #060606 oder sehr dunklen Flächen, `*-light` auf Weiß. Den Schutzraum einhalten. Die SVG-Master unverändert verwenden. Unter 24 px nur die Favicon-Schnitte.
- **Don't:** Marke und Schrift nicht neu anordnen oder einzeln skalieren. Das J nicht drehen oder spiegeln. Den Knock-out nicht schließen. Den Äquator nicht gerade ziehen. Keine Konturen, Schatten oder Glows. Kein Verlauf im Druck und keiner auf der Marke. Keine weiteren Farben. Kein Silber #c9ced6 auf Weiß. Keine Unterzeile im horizontalen Logo (dafür gibt es die gestapelte Fassung).

## Iterationen

1.–4. siehe `work/round1/README.md` (Meridian-J, gekrümmter Schaft, gerade J-Achse, Endkontrolle).
5. Runde 2 (`work/r2/`): J aus Primitiven (`a`–`g`, Bogenhöhe, Bogenbreite und Lead verglichen in `cmp1.png` und `fg-crop.png`), gewölbter Äquator. 16-px-Schnitte `p16a`–`h` (Haken- und Schaftspalte, Pole, Fase, Äquator-Andeutung), 32-px-Schnitte `f32a`–`c`. Gestapelt alt/neu in `st-cmp.png`, Silber in `hz.png`. Sichtkontrolle mit scale 1: `work/final2-small.png` (16/32 px), `work/final2-64.png`, `work/r2/favtiles.png` (ICO 16/32/48 auf hellem und dunklem Tab).
