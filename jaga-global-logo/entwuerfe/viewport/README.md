# Konzept „Viewport" – die Welt im Fenster

**Idee.** Zwei Ecken eines Browser-Viewports (oben links / unten rechts, außen gerundet wie das App-Icon) rahmen einen auf drei Linien reduzierten Drahtgitter-Globus: Ring, ein Meridian, der Äquator. Das Zeichen sagt in einem Blick, was JAGA Global tut – es setzt einen Betrieb in den Ausschnitt, in dem die Welt ihn sieht.

**Konstruktion.** Raster 64 × 64 (Markenhöhe = 64). Klammern: Armlänge 24 (3/8), Stärke 6, Außenradius 9, Innenradius 3 (konzentrisch), Enden stumpf; die zweite Klammer ist die Punktspiegelung der ersten um die Mitte. Globus: Ring Außenradius 22 (Ø 44 = 11/16), Stärke 6; Meridian-Linse rx = 0,40 · R und Äquator in Stärke 4,5 – also genau zwei Strichstärken (6 und 4,5; 1/10,7 und 1/14,2 der Markenhöhe). Kleinster Zwischenraum 5,2 (Klammerende → Ring), Seitenlücken 6,2, Linsen-Innenbreite 10,7 – alle ≥ 1/16. Reine Füllflächen, keine Strokes, keine Transforms.

**Lockup.** Wortmarke Inter Tight 700, Versalien, Tracking 0,28 em, als Pfade; Markenhöhe = 1,6 × Versalhöhe, Abstand Marke → Wortmarke 0,7 × Versalhöhe, Marke auf die Versalhöhe zentriert. „GLOBAL" in Silber (#c9ced6 bzw. #6f7783 auf Hell) wie in der bestehenden Navigation. Gestapelt: Marke 2,7 × Versalhöhe, darunter Unterzeile in Mono-Schrift (0,16 em Tracking).

**Farben.** Dunkel: Marke #c9ced6, „JAGA" #f2f4f7. Hell: Marke und „JAGA" #060606, „GLOBAL" #6f7783. `logo-dark-silver.svg` / `mark-silver.svg` tragen den Silber-Verlauf (nur Bildschirm); alles funktioniert einfarbig (geprüft mit mono.py).

**Kleine Größen.** 32 px: Klammern, Ring, Meridian und Äquator bleiben getrennt lesbar. 16 px: Klammern 1,5 px, Ring 1,5 px, Innenlinien 1 px – der Globus wird zum dichten, aber eindeutigen „Weltkugel-Punkt" zwischen zwei Ecken. `app-icon.svg` (64 × 64, Radius 14, Marke auf 56 % eingesetzt) ist die Vorlage für Favicon und Avatar.

**Dateien.** `build.py` erzeugt alle SVGs parametrisch (Parameter oben im Skript, `--iter NAME key=wert` für Varianten); `preview.py` rendert eine Prüfseite mit 64/32/16 px; Zwischenstände liegen in `iter/`.
