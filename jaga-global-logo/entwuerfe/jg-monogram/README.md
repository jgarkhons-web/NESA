# JG-Monogramm „Tangente"

**Idee.** J und G sind ein einziger Strich: Der J-Stamm steht tangential an der rechten Seite der kreisrunden G-Schale, läuft am Äquator ohne Knick in den unteren Bogen (den Haken des J) über – und dieser Bogen wird zur Schale des G, dem Globus. Der G-Sporn ist die halbe Äquatorlinie; das obere rechte Viertel bleibt offen, dort steht nur der Stamm.

**Konstruktion** (Quadrat 100 × 100, eine einzige Strichstärke 15.5 = 0.155 H):
- Schale: Außendurchmesser 100, Bogen von 3 Uhr über 6 und 9 Uhr bis exakt 12 Uhr (270°), dort senkrecht auf der Mittelachse geschnitten.
- Stamm: x 84.5–100, vom oberen Rand bis zum Äquator (y 50); Stammkopf und Terminal liegen auf derselben Oberkante.
- Sporn: y 42.25–57.75, vom Stamm bis zur Kreismitte (x 50). Spornende und Terminalschnitt liegen auf einer Senkrechten – ein impliziter Meridian, ohne eine Linie zu zeichnen.
- Ein geschlossener Pfad, fill-only, keine Überlappungen, keine Verläufe nötig. Stege 15.5, alle Gegenräume ≥ 26.75 (Minimum wäre 1/16 H = 6.25).
- Lockup: Inter Tight 700, Versalien, Tracking .3em; Marke 1.3 × Versalhöhe, auf die Versalhöhe zentriert; Abstand Marke→Wortmarke 0.6 × Versalhöhe. Strichstärke der Marke (≈ 15.1 bei Schriftgröße 100) entspricht dem Stamm des L (15.3) – Marke und Schrift haben dasselbe Gewicht.
- Farben: dunkel – Marke und GLOBAL #c9ced6, JAGA #f2f4f7; hell – alles #060606. Gestapelt mit Unterzeile „WEBDESIGN · NORDHORN" (JetBrains Mono Medium, .16em, #6f7783).

**Verhalten bei kleinen Größen.** Bei 32 px bleiben Schale, Stamm und Sporn getrennt lesbar; bei 16 px wird der Sporn zum Punkt, die Silhouette (offener Dreiviertelkreis mit Stamm) bleibt eindeutig und verwechselt sich nicht mit einem Standard-Globus-Icon. Kleinster Steg bei 16 px: 2.5 px, kleinster Gegenraum 4.3 px.

**Build.** `python3 -I build.py` erzeugt alle SVGs parametrisch (Pfade über textpath.py, Marke als berechneter Einzelpfad). `iter/` enthält die Zwischenstände: v1 Schlitz-Terminal bei 300° (las sich als „G mit Stamm"), v2 Stammverlängerung nach oben (liest sich als „d" – verworfen), Matrix Terminalwinkel × Stammhöhe, v3 = Abgabe (270°, Stamm bündig, Strich 15.5, Abstand 0.6).
