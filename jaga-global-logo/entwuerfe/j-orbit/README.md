# J-ORBIT · „Achse"

**Idee.** Das J ist die Achse eines Globus: ein gerader Schaft, der oben als Pol aus der Umlaufbahn ragt, unten im Haken aufsetzt.
Die Orbit-Ellipse (der Äquator des alten Favicons, in die Perspektive gekippt) läuft vorn über den Schaft und hinten hinter ihm durch – zwei Flächen, die sich verschränken und so ohne Linien Tiefe erzeugen.

**Konstruktion** (Raster: J-Höhe = 100 Einheiten, Schaftachse x = 0, alles aus Flächen, keine Strokes):
- J geometrisch nach den Proportionen der Hausschrift (Inter Tight 700): Schaft 21 (0.21 H), Bogen Außenradius 32.5, Punze 23, Terminal waagerecht 2.5 unter Bogenmitte geschnitten, Kopf flach; Bogen läuft 1.2 Einheiten über (optischer Überhang).
- Orbit: Ellipse rx 49.5 / ry 12 (Verhältnis 0.24 ≈ 14° Aufsicht), Bandbreite 10 (konstanter Parallel-Offset), Mitte bei y = 47.5. Ihr äußerer Rand liegt links exakt bündig mit der Außenkante des Hakens → symmetrische Box 117 × 109 (inkl. 4 % Rand).
- Verschränkung: vordere (obere) Bahn schneidet den Schaft mit 7 Einheiten Luft parallel zur Bahn; hintere (untere) Bahn ist 7 Einheiten neben dem Schaft senkrecht geschnitten. Nur zwei Stärken (21 / 10), alle Schnitte waagerecht, senkrecht oder bahnparallel.
- Lockup: Marke 1.45 × Versalhöhe, optisch auf die Versalmitte zentriert; Abstand 0.8 × Versalhöhe; Wortmarke Inter Tight 700, Tracking 0.26 em, gekernt. Dunkel: „JAGA" #f2f4f7, „GLOBAL" #c9ced6, Marke Silberverlauf (flach: `logo-dark-flat.svg`); hell: alles #060606.
- Gestapelt (`stacked-dark.svg`): Marke 2.2 × Versalhöhe, Unterzeile JetBrains Mono Medium, Versalien, Tracking 0.16 em.

**Kleine Größen.** Mindeststeg 7 / 101 ≈ 1/14.5 H (Vorgabe 1/16), feinste Lücke 7, Punze 23. Bei 32 px bleibt die Verschränkung lesbar, bei 24 px das J mit Ring;
bei 16 px reduziert sich das Zeichen auf Pol – Linse – Haken (als Favicon auf dunkler Kachel #060606 einsetzen, nicht freistehend auf Weiß).

Alles aus `build.py` (Parameter oben im Skript); Zwischenstände und Vergleichsraster liegen in `iter/`.
