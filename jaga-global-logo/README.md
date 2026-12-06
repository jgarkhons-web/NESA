# JAGA Global – Logo (Zwischenstand)

Dieser Ordner sichert den aktuellen Stand der Logo-Entwicklung für **JAGA Global** (Webdesign aus Nordhorn). Das finale Logo-Paket mit allen SVG-Masterdateien, PNG-Exporten, Favicons und Social-Formaten wird hier ergänzt, sobald die Feinausarbeitung abgeschlossen ist.

## Siegerentwurf: „Meridian“

Der Globus aus dem bisherigen Favicon, neu und präzise gezeichnet: ein kräftiger Ring, darin ein schlanker Meridian; der Äquator verschwindet hinter dem Meridian und gibt dem Zeichen Tiefe. Daneben „JAGA GLOBAL“ in Inter Tight Bold, „GLOBAL“ in Silber.

- Übersicht: `vorschau/logo-entwurf-meridian.png`
- Dateien des Entwurfs: `entwuerfe/meridian/`

## Profilbilder (WhatsApp, Instagram, TikTok & Co.)

Fertige Dateien zum direkten Hochladen liegen in `profilbilder/plattformen/`; `profilbilder/vorschau.png` zeigt, wie das runde Bild in echter Größe wirkt.

| Plattform | Datei | Größe |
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

Varianten in `profilbilder/`: **dunkel** (Empfehlung), **silber** (mit Verlauf) und **hell**. Die Plattform-Dateien verwenden die dunkle Variante.

## Alle Entwürfe und die Jury

Im Wettbewerb entstanden sechs Konzepte, bewertet von drei Juroren (Markenstrategie, Logo-Handwerk, Sicht der Zielkunden):

| Platz | Konzept | Ordner | Ø Punkte |
|---|---|---|---|
| 1 | Meridian | `entwuerfe/meridian/` | 6,67 |
| 2 | JG-Monogramm „Tangente“ | `entwuerfe/jg-monogram/` | 6,33 |
| 3 | Wortmarke mit Globus-O | `entwuerfe/wordmark/` | 6,17 |
| 4 | J-Orbit „Achse“ | `entwuerfe/j-orbit/` | 5,83 |
| 5 | Viewport | `entwuerfe/viewport/` | 4,67 |
| 6 | Punkt-Globus | `entwuerfe/dotglobe/` | 4,17 |

Jeder Ordner enthält die SVG-Dateien, ein Übersichtsblatt (`sheet.png`), eine Beschreibung (`README.md`), das Konstruktionsskript (`build.py`) und die Zwischenschritte. Das vollständige Jury-Ergebnis mit Begründungen steht in `entwuerfe/jury-ergebnis.json`.

## Werkzeuge

`source/werkzeuge/` enthält die Skripte, mit denen Logo, Profilbilder, Favicons und Übersichten erzeugt werden (Python 3 mit fontTools und Pillow, Node.js mit Playwright). Die Schrift Inter Tight (SIL Open Font License) wird als TTF erwartet, im Ordner `source/werkzeuge/fonts/` oder über die Umgebungsvariable `JAGA_FONTS`. `source/briefing.md` ist das Gestaltungsbriefing.
