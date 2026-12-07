# JAGA Global – Logo-Paket („J-Achse")

Offizielles Logo von **JAGA Global** (Webdesign aus Nordhorn). Dieses Paket enthält alle Masterdateien als SVG (Pfade statt Schrift), PNG-Exporte, Favicons, Profilbilder, ein Link-Vorschaubild und eine Übersicht.

Schnellstart: `index.html` im Browser öffnen oder `logo-uebersicht.png` ansehen. Das Prüfblatt mit Pixelschnitten und Anwendungsbeispielen (Schild, Fahrzeug, Browser-Tab, Signatur) liegt unter `vorschau/logo-j-achse.png`.

## Das Zeichen

Das **J von JAGA ist die Erdachse**. Der Äquator läuft als nach unten gewölbter Breitenkreis hinter dem J vorbei und ist links und rechts vom Schaft ausgespart. So steht das J vorn, und der Ring liest sich als Kugel. Das Zeichen führt das bisherige Favicon (Kreis und Äquator) fort und ersetzt dessen Meridian durch das J. Daneben steht „JAGA GLOBAL" in Inter Tight Bold, „GLOBAL" in Silber.

Konstruktion, Maße und Prüfprotokoll: `source/j-achse/README.md`.

## Dateien

| Ordner / Datei | Inhalt |
|---|---|
| `svg/logo-dark.svg`, `svg/logo-light.svg` | Primärlogo horizontal, für dunkle bzw. helle Hintergründe |
| `svg/logo-dark-silver.svg` | Horizontal mit Silber-Verlauf auf GLOBAL (nur Bildschirm, nicht für Druck/Stick) |
| `svg/stacked-dark.svg`, `svg/stacked-light.svg` | Gestapelt mit Unterzeile „WEBDESIGN · NORDHORN" (Schild, Fahrzeug, Social-Header) |
| `svg/mark.svg`, `svg/mark-light.svg` | Marke allein, ab 32 px |
| `svg/mark-16*.svg`, `svg/mark-24*.svg`, `svg/mark-32*.svg` | Kleinformen ohne Kachel, pixelgenau für 16, 20–24 und 32 px (silber für Dunkel, `-light` für Weiß) |
| `svg/wordmark-dark.svg`, `svg/wordmark-light.svg` | Wortmarke allein |
| `svg/app-icon.svg`, `svg/app-icon-square.svg` | App-Icon 512 × 512 (abgerundet bzw. randlos für iOS/Android) |
| `svg/avatar-round.svg` | Runde Avatare (Google, WhatsApp, Instagram …): Marke 79 % des Kreises |
| `svg/favicon-16/-24/-32/-48.svg`, `svg/favicon.svg` | Pixelgenaue Favicon-Schnitte mit dunkler Kachel |
| `svg/mono/*` | Einfarbig Schwarz bzw. Weiß (Druck, Gravur, Stick, Folie) |
| `png/*` | Exporte mit transparentem Hintergrund (1200 / 2400 px breit, Marke 256–1024 px) |
| `favicon/*` | `favicon.ico` (16/24/32/48), `favicon.svg`, PNGs, `apple-touch-icon.png`, `android-chrome-*.png`, `site.webmanifest` |
| `profilbilder/` | Profilbilder für WhatsApp, Instagram, TikTok, Facebook, LinkedIn, X, YouTube, Google & Co. |
| `social/og-image-1200x630.png` | Link-Vorschaubild für Website und Social Media |
| `logo-uebersicht.png`, `index.html` | Übersicht aller Varianten |
| `vorschau/` | Prüfblatt des finalen Zeichens (`logo-j-achse.png`) und Profilbild-Vorschau |
| `source/j-achse/` | Konstruktion: `build.py` (erzeugt und prüft alle SVGs), `jmark.py`, `geom.py`, `check_render.js`, Iterationen in `work/` |
| `source/werkzeuge/` | Werkzeuge für das Paket (`package.sh`, `favicon.py`, `svgcheck.py`, `check_render.js` …) |
| `entwuerfe/` | Die sechs Wettbewerbsentwürfe und das Jury-Ergebnis (Archiv) |

Alle SVGs haben eine natürliche Größe (`width`/`height`). Sie bestehen nur aus Flächen, ohne Schrift, Transforms oder überlappende Konturen. Damit eignen sie sich auch für Folienplotter, Laser und Stickprogramme. Geprüft ist das so: Jede Datei rendert mit nonzero und evenodd pixelgleich.

## Farben

| Name | Hex | Verwendung |
|---|---|---|
| Schwarz | `#060606` | Hintergrund; Logo auf hellem Grund |
| Weiß | `#f2f4f7` | „JAGA" auf dunklem Grund |
| Silber | `#c9ced6` | Marke, „GLOBAL" und Unterzeile auf dunklem Grund |
| Silber dunkel | `#6f7783` | nur sekundäre Typografie auf Hell (nicht im Logo) |

Keine weiteren Farben, keine Schatten oder Effekte. Der Silber-Verlauf ist nur in `logo-dark-silver.svg` erlaubt und nur am Bildschirm, nie auf der Marke.

## Schrift

Wortmarke: **Inter Tight Bold (700)**, Versalien, Tracking 0,28 em, optisch nachgekernt. In allen Dateien ist sie bereits in Pfade umgewandelt. Gestapelt steht GLOBAL in Inter Tight ExtraBold (800), die Unterzeile in JetBrains Mono. Beide Schriften stehen unter der SIL Open Font License.

## Regeln für die Anwendung

- **Mindestgrößen:** horizontales Logo ab **320 px** Breite bzw. 80 mm. Marke allein ab **32 px** bzw. 8 mm. Für 20–31 px `mark-24*.svg`, darunter `mark-16*.svg`. Gestapelt ab 240 px bzw. 40 mm.
- **Schutzraum:** ringsum ½ Markenhöhe.
- **Wo was:** Fahrzeug, Außenschild, Google-Titelbild, Social-Header und Messewand immer gestapelt **mit** Unterzeile. Website, Rechnung, Briefbogen und Signatur horizontal. Profilbild und Avatar: die Dateien aus `profilbilder/` bzw. `avatar-round.svg`.
- **Hintergründe:** `*-dark` auf Schwarz oder sehr dunklen Flächen, `*-light` auf Weiß oder hellen Flächen. Auf Fotos nur mit ausreichendem Kontrast, sonst die einfarbige Variante.
- **Nicht:** verzerren, drehen, umfärben, Schatten, Verläufe oder Umrandungen hinzufügen, Marke und Wortmarke neu anordnen, den Äquator gerade ziehen, die Aussparung schließen, Silber auf Weiß verwenden.

## Profilbilder für Social Media

Die Plattformen schneiden das Profilbild **rund** zu und zeigen es oft sehr klein. Deshalb steht im Profilbild nur das Zeichen, mittig und mit 79 % des Durchmessers. Einfach die passende Datei hochladen, nichts zuschneiden.

| Plattform | Datei in `profilbilder/plattformen/` | Größe |
|---|---|---|
| WhatsApp / WhatsApp Business | `whatsapp-640.png` | 640 × 640 |
| Instagram | `instagram-1080.png` | 1080 × 1080 |
| Threads | `threads-1080.png` | 1080 × 1080 |
| TikTok | `tiktok-1080.png` | 1080 × 1080 |
| Facebook | `facebook-1080.png` | 1080 × 1080 |
| LinkedIn | `linkedin-800.png` | 800 × 800 |
| X (Twitter) | `x-twitter-400.png` | 400 × 400 |
| YouTube | `youtube-800.png` | 800 × 800 |
| Google-Unternehmensprofil | `google-unternehmensprofil-720.png` / `.jpg` | 720 × 720 |
| Telegram | `telegram-640.png` | 640 × 640 |
| Pinterest | `pinterest-1080.png` | 1080 × 1080 |
| XING | `xing-1024.png` | 1024 × 1024 |
| Alles andere | `../profilbild-dunkel-1080.png` (oder `.jpg`) | 1080 × 1080 |

Varianten in `profilbilder/`: **dunkel** (Empfehlung, passt zur Website) und **hell**. Eine Silber-Variante gibt es nicht mehr, weil die Marke immer flächig bleibt. `profilbilder/vorschau.png` zeigt, wie das Bild in echter Größe wirkt.

## Favicon einbinden

```html
<link rel="icon" href="/favicon/favicon.ico" sizes="16x16 24x24 32x32 48x48">
<link rel="apple-touch-icon" href="/favicon/apple-touch-icon.png">
<link rel="manifest" href="/favicon/site.webmanifest">
<meta name="theme-color" content="#060606">
```

Die ICO-Datei enthält für 16, 24, 32 und 48 px je einen eigenen, auf Pixel ausgerichteten Schnitt. `favicon/favicon.svg` (der 32-px-Schnitt) ist für Systeme gedacht, die SVG verlangen.

## Neu erzeugen

```sh
cd source/j-achse && JAGA_FONTS=/pfad/zu/InterTight-ttf python3 build.py   # SVGs schreiben + alle Prüfungen
bash ../werkzeuge/package.sh . /tmp/jaga-paket                             # Paket bauen (inkl. svgcheck + evenodd-Test)
```

Benötigt werden Python 3 mit fontTools, skia-pathops und Pillow, außerdem Node.js mit Playwright. Inter Tight wird als TTF erwartet, im Ordner `source/werkzeuge/fonts/` oder über `JAGA_FONTS`. `package.sh` löscht sein Zielverzeichnis vorher, deshalb nie direkt in diesen Ordner bauen.

## Entwurfsprozess

Im Wettbewerb entstanden sechs Konzepte, bewertet von drei Juroren (Markenstrategie, Logo-Handwerk, Sicht der Zielkunden). Den Wettbewerb gewann **Meridian** (Ø 6,67 Punkte). Daraus entstand in drei Überarbeitungsrunden das finale Zeichen „J-Achse". Alle Entwürfe sind archiviert:

| Platz | Konzept | Ordner | Ø Punkte |
|---|---|---|---|
| 1 | Meridian (Archiv, Grundlage der J-Achse) | `entwuerfe/meridian/` | 6,67 |
| 2 | JG-Monogramm „Tangente" | `entwuerfe/jg-monogram/` | 6,33 |
| 3 | Wortmarke mit Globus-O | `entwuerfe/wordmark/` | 6,17 |
| 4 | J-Orbit „Achse" | `entwuerfe/j-orbit/` | 5,83 |
| 5 | Viewport | `entwuerfe/viewport/` | 4,67 |
| 6 | Punkt-Globus | `entwuerfe/dotglobe/` | 4,17 |

Das vollständige Jury-Ergebnis steht in `entwuerfe/jury-ergebnis.json`, die Kritikrunden der Überarbeitung in `source/j-achse/README.md`.

## Rechte und Markenschutz

Das Logo wurde eigens für JAGA Global entworfen und gehört dem Unternehmen. Die Schriftform basiert auf Inter Tight (SIL Open Font License). Diese Lizenz erlaubt ausdrücklich, in Pfade umgewandelte Buchstaben in Logos zu verwenden. Ein Einzelbuchstabe im Kreis gilt bei Markenämtern oft als wenig unterscheidungskräftig. Deshalb die Empfehlung, **„JAGA GLOBAL" als kombinierte Wort-/Bildmarke** (horizontales Logo) beim DPMA anzumelden und das Zeichen nicht allein als Bildmarke. Vorher sollte eine Recherche nach älteren, ähnlichen Marken erfolgen.
