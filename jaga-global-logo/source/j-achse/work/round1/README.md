# JAGA Global – finales Logo („Meridian · J-Achse")

## Idee

Das Zeichen ist das astronomische Erdsymbol ⊕ aus Kreis, Äquator und Achse. Die Achse ist das **J von JAGA**.
Der Äquator läuft hinter dem J durch und ist dort ausgespart. So entsteht Tiefe, und das J steht vorn.
Ring, eine senkrechte Linie und eine waagerechte Linie: Die Silhouette des bisherigen Favicons bleibt erkennbar.
Das Zeichen sagt jetzt aber „JAGA" und „GLOBAL" zugleich und ist kein generisches Web-Piktogramm mehr.

## Was sich gegenüber dem Wettbewerbsentwurf geändert hat (Jury → Entscheidung)

| Schwäche laut Jury | Lösung im Finale |
|---|---|
| Generisches „Internet"-Icon, kaum schützbar, sagt nicht „JAGA" (Marke 5,5) | Die symmetrische Meridian-Linse wurde durch die J-Achse ersetzt (Vorschlag aus J-Orbit). Das Zeichen hat jetzt eine eindeutige, eigene Silhouette. |
| Linse + Seitenstriche lesen sich als Auge, Kaffeebohne oder Theta (Kunde) | Die Linse ist weg. Es gibt nur noch ein asymmetrisches J mit einem durchgehenden Äquator. |
| Äquator-Stummel wirken wie „[ \| ]"-Klammern (Handwerk) | Links läuft ein langer Äquatorstrich vom Ring bis zum J, rechts ein Reststück von 9,9 Einheiten. Er liest sich als eine Linie hinter dem J. |
| Spitze Keile an den Polen (Handwerk) | Der J-Schaft trifft den Ring fast rechtwinklig (T-Stoß). Es gibt keine tangentialen Einläufe und keine Keile mehr. Eine Kehlung wurde nicht gebraucht. |
| 16 px: Knock-out schließt, Inneres wird grau (Handwerk) | Weniger Elemente (Ring, J, Äquator). Alle Lücken sind ≥ H/14, alle Linien ≥ H/11,4 (Konzept: H/16). |
| Drei Strichstärken 8 / 4,8 / 4,3 (Kunde) | Zwei Nennstärken: Rahmen 9 und Zeichnung 6,4. Jede Waagerechte ist typografisch auf 0,875 korrigiert, genau wie das O von Inter Tight. |
| Kein Favicon/Avatar-Master (Kunde, Viewport) | `app-icon.svg`: 512er-Kachel, rx 112, Marke 62,5 %. |
| Lockup-Metrik, optische Mitte (Handwerk, Dotglobe) | Marke = 1,52 × Versalhöhe. Abstand = 0,80 × Versalhöhe (≈ 1,9 × Buchstabenabstand). Die Versalmitte sitzt auf dem **Flächenschwerpunkt** der Marke, nicht auf der Box-Mitte. |
| Gestapelte Variante mit zu viel Luft (Wordmark) | Geschlossener Block: Marke, darunter JAGA, darunter GLOBAL auf JAGA-Breite gebracht (≈ 67 %). Die Unterzeile ist auf dieselbe Breite justiert. |

**Nicht übernommen:**
- 23,4°-Achsneigung (Dotglobe): Diagonalen verschmieren bei 16 px, und das gekippte Zeichen wirkte unruhig. Getestet in Iteration 3.
- Perspektivischer Orbit-Äquator (J-Orbit): Er bringt bei kleinen Größen zwei Linien statt einer.
- Viewport-Ecken im Logo: Sie bleiben ein sekundäres Gestaltungselement der Marke außerhalb des Logos.
- Eigener Kleinschnitt unter 48 px (Dotglobe): Er widerspricht der Regel „identische Marke in allen Dateien". Stattdessen ist die Geometrie selbst auf 16 px ausgelegt.
- Kompakt-Lockup auf Versalhöhe (Wortmarke): Das J wäre dort kaum noch lesbar. Für die Navigation gilt die Mindestgröße unten.

## Konstruktion (Raster H = 64 Einheiten = Außendurchmesser)

- **Ring:** Außenkreis r 32. Die Innenkontur ist eine Ellipse 23 × 24,125. Daraus ergeben sich Flanken 9,0 (H/7,1) und Pole 7,875. Die Flanke ist exakt so stark wie die O-Flanke der Wortmarke im Lockup.
- **J-Achse:** senkrechter Schaft bei x = 36,5, Stärke 6,4 (H/10). Er beginnt im Ringmaterial. Der Bogen hat einen Mittellinienradius von 8,8. Das Endstück ist waagerecht abgeschnitten, wie beim J von Inter Tight. Der Bogenboden ist auf 5,6 verjüngt (elliptische Strichführung, 0,875). x = 36,5 legt den Flächenschwerpunkt des J auf die Mitte (32,65).
- **Äquator:** Stärke 5,6 (= 6,4 × 0,875), auf y = 32. Er beginnt im Ring. Der Knock-out ist 5,4 breit, links und rechts vom J.
- **Abstände:** Endstück zum Äquator 5,1. Bogen zum Ring 4,6 (an der engsten Stelle, öffnet sofort). Endstück zum Ring 5,4. Bogeninnenraum 11,2 breit. Alles ≥ H/14.
- **Mastersystem:** Alle Dateien liegen im 512er-App-Icon-Raum (1 Einheit = 5, Marke von 96 bis 416). Der Pfad der Marke ist darum in jeder Datei **zeichengleich**. Nur viewBox, Farbe und Typografie ändern sich. Er ist ein einziger, per Boolean vereinigter Flächenpfad, ohne Strokes und ohne Transforms.
- `build.py` erzeugt alles parametrisch, Parameter in `M`, `L` und `ST`. Am Ende prüft das Skript identische Pfade, svgcheck, Farben und Fill-only. Die Geometrie liegt in `geom.py`, Iterationen und Prüfrenders in `work/`.

## Proportionen

- **Horizontal** (`logo-*.svg`): Marke = 1,52 × Versalhöhe. Abstand Marke → J = 0,80 × Versalhöhe. Die Wortmarke ist Inter Tight 700 in Versalien, Tracking **0,28 em**, Wortabstand +0,04 em, als Pfade. Die Versalmitte liegt 0,34 Einheiten unter der Kreismitte, auf dem Schwerpunkt.
- **Gestapelt** (`stacked-*.svg`): Marke = 2,5 × Versalhöhe von JAGA, Abstand 0,62 ×. GLOBAL ist auf JAGA-Breite gesetzt (≈ 67 %, Zeilenabstand 0,42 ×). Die Unterzeile „WEBDESIGN · NORDHORN" steht in JetBrains Mono Medium, 0,16 em, und ist auf die Blockbreite justiert.
- **App-Icon** (`app-icon.svg`): 512 × 512, Rechteck `id="bg"` in #060606 mit rx 112, Marke 320 = 62,5 % in Silber, zentriert.

## Schutzraum und Mindestgrößen

- **Schutzraum:** Ringsum frei bleibt die **halbe Höhe der Marke** (½ H), gemessen von der Außenkante des Artworks, bei allen Varianten. In diesem Bereich stehen keine Schrift, Bilder oder Kanten.
- **Marke allein:** ab 16 px (Bildschirm) bzw. 5 mm (Druck). Ab 24 px sind Knock-out und Bogen voll offen.
- **Horizontales Logo:** Markenhöhe ab 20 px (≈ 200 px Breite) bzw. 6 mm (≈ 60 mm Breite).
- **Gestapelt mit Unterzeile:** ab 200 px bzw. 35 mm Breite. Darunter die Marke oder das horizontale Logo verwenden.
- **Favicon:** `app-icon.svg` bei 16, 32 und 48 px. Bei 16 px bleibt die Silhouette aus Ring und Achse erhalten.

## Farben

| Name | Hex | RGB | Einsatz |
|---|---|---|---|
| Schwarz | `#060606` | 6 6 6 | Hintergrund; Logo auf Hell |
| Weiß | `#f2f4f7` | 242 244 247 | „JAGA" auf Dunkel |
| Silber | `#c9ced6` | 201 206 214 | Marke und „GLOBAL" auf Dunkel, App-Icon |
| Silber dunkel | `#6f7783` | 111 119 131 | nur Unterzeile (gestapelt) |

Helle Varianten sind ganz in #060606 gesetzt, damit sie auch auf Rechnung, Stempel und Fax funktionieren.
Silber-Verlauf `100°: #8d95a1 → #f0f2f6 38 % → #c9ced6 62 % → #7a828e` gibt es **nur** in `logo-dark-silver.svg`, und nur für Bildschirme.
Alle Varianten sind in reinem Schwarz bzw. Weiß geprüft (`tools/mono.py`, Renders in `work/mono-board.png`). Für Druck, Folie, Gravur und Stick gilt immer die einfarbige Fassung.

## Do / Don't

- **Do:** `*-dark` auf #060606 oder sehr dunklen Flächen verwenden, `*-light` auf Weiß oder hellen Flächen. Auf Fotos nur mit ruhiger Fläche, sonst einfarbig. Den Schutzraum einhalten. Die SVG-Master unverändert benutzen.
- **Don't:** Marke und Schrift nicht neu anordnen oder skalieren. Das J nicht drehen oder spiegeln. Den Knock-out nicht schließen. Keine Konturen, Schatten oder Glows hinzufügen. Den Verlauf nicht im Druck verwenden. Keine anderen Farben (kein Blau, kein Gold). Die Schrift nicht horizontal verzerren. Kein Silber #c9ced6 auf Weiß. Keine Unterzeile im horizontalen Logo.

## Iterationen (Sichtkontrolle, `work/`)

1. Meridian-J: Der echte Meridian geht in einen J-Bogen über (`sheet-1…5`, `r1`). Das las sich als Spazierstock bzw. Angelhaken, mit spitzem Keil am Nordpol.
2. Gekrümmter Schaft als Kreisbogen (`r2`). Er wirkte wie ein kursives J. Getestet wurden außerdem: Neigung 23,4°, Äquator vor dem J, Äquator nur links, mit dem Ring verschmolzener Bogen (`cmp-1`).
3. Gerade J-Achse (`cmp-1/2`, `r3`): Lage, Strichstärke und Ringstärke wurden verglichen. Die Strichführung ist geglättet (`r4`), der Bogen ohne Knick (`r5`). Das Lockup ist auf den Schwerpunkt ausgerichtet, der Block justiert.
4. Endkontrolle: Mark bei 16, 32 und 64 px (scale 1), App-Icon bei 16, 32 und 48 px, Mono-Board, `sheet.png`. Ergebnis: `svgcheck` 0 errors, 0 strokes, 0 transforms.
