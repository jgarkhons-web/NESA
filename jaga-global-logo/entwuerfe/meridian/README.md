> **Archiv.** „Meridian" hat die Jury-Runde gewonnen und wurde danach zum finalen Zeichen **„J-Achse"** weiterentwickelt: Ring und Äquator bleiben, aus dem Meridian wird das J von JAGA. Dieser Entwurf ist nur noch Dokumentation und wird nicht mehr verwendet. Das gültige Logo steht in `svg/` (siehe `README.md` im Hauptordner). Die frühere Vorschau liegt hier als `vorschau-entwurf-meridian.png`.

# MERIDIAN — JAGA Global

**Idee.** Der bekannte Globus des Favicons (Kreis, ein Meridian, Äquator) wird als geometrisch konstruiertes,
reines Flächenzeichen neu gezeichnet: ein kräftiger Ring, eine schlanke Meridian-Ellipse, die sauber in den Ring
„landet", und ein Äquator, der als zwei Striche hinter dem Meridian verschwindet. Die aufgelösten Überschneidungen
geben dem Zeichen Tiefe und die Anmutung eines Präzisionsinstruments statt eines zusammengeklickten Icons.

**Konstruktion** (Einheit: Markenhöhe H = 64, Mittelpunkt 32/32, alles Fill-only aus `build.py`):
- Ring: Außenkreis r 32, Innenkontur als Ellipse 24 × 25 → Stärke 8 an den Seiten (H/8), 7 an den Polen
  (optische Strichstärkenkorrektur wie beim O der Wortmarke, Verhältnis 0,875).
- Meridian: Parallel-Offset-Band um die Ellipse rx 9,8 / ry 25, Stärke 4,8 (H/13,3). Die Außenkante läuft 2,4
  in den Ring hinein, damit die Pole ohne Haarlinien-Keile verschmelzen.
- Äquator: Stärke 4,3 (H/14,9; horizontal bewusst feiner als der Meridian), läuft vom Ring bis 4,0 (H/16) vor
  die Meridian-Außenkante — der Knock-out ist der einzige „Trick" des Zeichens.
- Alle Stege ≥ 4 (H/16), alle Lücken ≥ 4; Innenöffnung des Meridians 14,8 breit.
- Lockup: Marke 1,42 × Versalhöhe, Abstand Marke→Wortmarke 0,72 × Versalhöhe, Marke auf die Versalhöhe zentriert.
  Wortmarke Inter Tight 700 als Pfade, Tracking 0,28 em, Wortabstand +0,12 em; „GLOBAL" dunkel in #c9ced6.
- Gestapelt: Marke 2,6 × Versalhöhe, Unterzeile JetBrains Mono Medium, 0,16 em Tracking, #9ca2ab.

**Kleine Größen.** Bei 32 px bleiben Ring, Meridian und beide Äquatorstriche getrennt lesbar; bei 16 px wird
das Zeichen zu Ring + senkrechter Linse — dieselbe Silhouette wie das bisherige Favicon, nur ruhiger. Für Favicons
den Ring ggf. auf 8,5 anheben; keine Variante unter 24 px mit Wortmarke einsetzen. Farben: dunkel #c9ced6 /
#f2f4f7 (optional `mark-silver.svg` mit Website-Verlauf), hell #060606. Alles funktioniert einfarbig.
