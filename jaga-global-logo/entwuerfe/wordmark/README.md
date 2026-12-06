# Konzept „O-Globus" (Wortmarke-first)

**Idee.** Das Logo ist die Wortmarke selbst: „JAGA GLOBAL" in Inter Tight Bold, Versalien, Tracking .28em – ein einziges gezeichnetes Detail macht sie zur Marke: Das O in GLOBAL trägt einen Meridian und wird zum Globus. Dieses O ist zugleich das alleinstehende Zeichen (Favicon, Avatar, Schild) – das bestehende Favicon-Motiv (Ring + Meridian) lebt weiter, aber jetzt aus der Hausschrift heraus konstruiert statt als Icon daneben.

**Konstruktion** (Einheiten: Schriftgröße 100, Versalhöhe 72.75; `build.py` erzeugt alles parametrisch).
- Ring = das Original-O von Inter Tight 700 (68.1 × 74.7, Stege 15.6 senkrecht / 13.6 waagerecht, Punze 37.0 × 47.6). Keine Schrift skaliert, Kerning aus der Schrift.
- Meridian = zwei echte Ellipsen im Punzen-Mittelpunkt: Außenkontur rx 9.8 (läuft 6 Einheiten in den Ring hinein), Loch rx 3.8. Strichstärke seitlich 6.0 (= 1/12.5 der Markenhöhe), Lücke Ring↔Meridian 8.7, Loch 7.6 – alles ≥ 1/16 (4.7). Das Loch läuft bis in den Ring und wird von dessen Innenkante flach gekappt: drei Gegenformen von Pol zu Pol wie beim klassischen Drahtgitter-Globus, kein eingeschlossener „Kern".
- Genau zwei Strichstärken (O-Ring aus der Schrift, Meridian 6.0); O und Meridian sind EIN Pfad (nonzero, gleichlaufende Konturen), reine Fläche, keine Strokes.
- Lockup: Marke = das O, also exakt 1.0 × Versalhöhe, Abstand = Tracking; optische Ausrichtung ist damit automatisch die der Schrift. viewBox eng + 4 % Rand.
- Farben dunkel: JAGA #f2f4f7, GLOBAL inkl. O-Globus #c9ced6 (wie das heutige Nav-Logo). Hell: JAGA #060606, GLOBAL #6f7783; Marke allein #c9ced6 bzw. #060606. Funktioniert flächig einfarbig (geprüft mit mono.py).
- `stacked-dark.svg`: JAGA groß über GLOBAL, GLOBAL auf exakt dieselbe Breite gesetzt (Größe 67 %), Unterzeile „WEBDESIGN · NORDHORN" in JetBrains Mono Medium, Tracking .16em.

**Kleine Größen.** Marke bei 32 px: Ring + drei klare Schlitze, sofort lesbar; bei 16 px: Ring 3.3 px, Schlitze ≈ 1.5–1.9 px – das Zeichen bleibt als „Globus-O" erkennbar, ohne zuzulaufen. In der Wortmarke verschwindet das Detail unter ca. 20 px Versalhöhe zu einem leicht dunkleren O; für sehr kleine Anwendungen (Nav < 160 px Breite) daher Marke + Wortmarke getrennt setzen oder die Wortmarke größer führen.

**Dateien.** `logo-dark.svg`, `logo-light.svg` (horizontal, 961 × 81), `mark.svg`, `mark-light.svg` (74 × 81), `stacked-dark.svg`, `sheet.png`; Quelle `build.py` (Pfade via textpath.py, Geometrie via shapes.py-Helfer).
