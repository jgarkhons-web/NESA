# Konzept „Raster-Globus" (dotglobe)

**Idee.** Die Welt als Punktraster: 33 Punkte sitzen exakt auf den Knoten eines Gradnetzes (16 Meridiane, Parallelkreise alle 22,5°), orthografisch projiziert auf eine Kugel, deren Nordpol um die Erdachsenneigung 23,4° zum Betrachter gekippt ist. Pixel werden zum Globus – das Raster des Webs trägt die Welt, ohne Umriss, ohne Swoosh; die Kugel entsteht allein aus Verdichtung und Verkürzung zum Rand.

**Konstruktion (Marke, R = Kugelradius).**
- Sichtbar sind alle Netzknoten, deren Blickwinkel cos θ ≥ 0,30 ist (≈ 72° um die Blickachse); am Polring (67,5° N) nur die Meridiane 0° und ±67,5°, damit nichts verklumpt. Reihen von oben: 1 · 3 · 7 · 7 · 7 · 5 · 3 = 33 Punkte, Umriss praktisch kreisrund (B:H = 1,00).
- Punktdurchmesser 0,12 R am Zentrum, zum Rand auf 0,082 R schrumpfend (Kugelschattierung); jeder Punkt ist eine Ellipse, deren radiale Achse mit der Tiefe verkürzt wird (Verhältnis 0,78 + 0,22·cos θ) – die Verkürzung einer realen Projektion, abgemildert, damit nichts unter 1/24 der Markenhöhe fällt.
- Maße in Markenhöhe H: Zentrumspunkt 1/16 H, kleinster Punkt 1/24 H, kleinste Lücke 1/24 H (Paar 45° N / 45°–67,5° O). Nur Flächen, ein einziger `<path>`, keine Strokes, keine Transformationen.
- Lockup: Markenhöhe 1,50 × Versalhöhe, Abstand Marke→Wortmarke 0,72 × Versalhöhe; die Marke ist auf ihren flächengewichteten Schwerpunkt (nicht die Bounding-Box) zur Versalhöhe zentriert. Wortmarke Inter Tight 700, Tracking 0,26 em, Wortabstand 0,60 em; dunkel: „JAGA" #f2f4f7, „GLOBAL" und Marke #c9ced6; hell: alles #060606.
- `stacked-dark.svg`: Marke 2,3 × Versalhöhe über der Wortmarke, Unterzeile „WEBDESIGN · NORDHORN" in der Mono-Hausschrift der Website (Medium), 0,16 em Tracking, #9ca2ab. `mark-silver.svg` / `logo-dark-silver.svg`: dieselbe Geometrie mit dem Silber-Verlauf der Website (nur Bildschirm).

**Kleine Größen.** Ab ca. 48 px trägt die Hauptmarke; darunter wird sie zur Textur. Deshalb `mark-small.svg`: dieselbe Kugel, dieselbe Neigung, aber nur 10 Knoten eines 45°-Netzes (Pol + drei gekrümmte Reihen à 3), runde Punkte 0,36 R; kleinste Lücke 1,06/16 H, Punkte 2,6/16 H – bei 16 px sind das 2,6-px-Punkte mit ≥ 1 px Luft. `app-icon.svg` (512 × 512, Kachel rx 112, #060606) enthält darum die kleine Marke; Favicon und Avatar kommen aus dieser Datei. Nachweis: `small-sizes.png` (16/20/24/32/48 px, nearest-neighbour vergrößert).

**Dateien.** `build.py` erzeugt alle SVGs aus den Parametern oben (Geometrie in `geom.py`, Wortmarke über `textpath.py`, Formen über `shapes.py`); `preview_small.py` baut `small-sizes.png`; Zwischenstände und verworfene J-Varianten (J als Negativform/Betonung, J als massive Meridian-Äquator-Linie – beide schwächten die Kugel) liegen in `iter/`.
