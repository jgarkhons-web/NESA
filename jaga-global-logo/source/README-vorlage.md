# JAGA Global – Logo-Paket

Offizielles Logo von **JAGA Global** (Webdesign aus Nordhorn). Dieses Paket enthält alle Masterdateien (SVG, Pfade statt Schrift), fertige PNG-Exporte, Favicons, Social-Media-Formate und eine Übersicht.

Schnellstart: `index.html` im Browser öffnen oder `logo-uebersicht.png` ansehen.

{{DESIGN}}

## Dateien

| Ordner / Datei | Inhalt |
|---|---|
| `svg/logo-dark.svg` | Primärlogo horizontal, für dunkle Hintergründe |
| `svg/logo-light.svg` | Primärlogo horizontal, für helle Hintergründe |
| `svg/logo-dark-silver.svg` | Horizontal mit Silber-Verlauf (nur Bildschirm, nicht für Druck/Stick) |
| `svg/stacked-dark.svg`, `svg/stacked-light.svg` | Gestapelte, zentrierte Variante (quadratische Flächen, Schilder, Social) |
| `svg/mark.svg`, `svg/mark-light.svg` | Marke allein (dunkel / hell) |
| `svg/wordmark-dark.svg`, `svg/wordmark-light.svg` | Wortmarke allein |
| `svg/app-icon.svg` | App-Icon / Avatar-Vorlage (512 × 512, schwarzer Grund, abgerundet) |
| `svg/mono/*` | Einfarbige Varianten in reinem Schwarz bzw. Weiß (Druck, Gravur, Stick, Folie) |
| `png/*` | Exporte mit transparentem Hintergrund (1200 / 2400 px breit, Marke 256–1024 px) |
| `favicon/*` | `favicon.svg`, `favicon.ico` (16/32/48), PNG-Größen, `apple-touch-icon.png`, `site.webmanifest` |
| `profilbilder/` | Profilbilder für WhatsApp, Instagram, TikTok, Facebook, LinkedIn, X, YouTube, Google & Co. (siehe unten) |
| `social/og-image-1200x630.png` | Link-Vorschaubild für Website und Social Media |
| `logo-uebersicht.png` | Übersichtsblatt aller Varianten |
| `source/` | Konstruktionsskript (`build.py`) und Jury-/Prüfprotokoll des Entwurfsprozesses |

## Farben

| Name | Hex | Verwendung |
|---|---|---|
| Schwarz | `#060606` | Hintergrund; Logo auf hellem Grund |
| Weiß | `#f2f4f7` | Wortmarke auf dunklem Grund |
| Silber | `#c9ced6` | Marke und Akzent auf dunklem Grund |
| Silber dunkel | `#6f7783` | Marke und Akzent auf hellem Grund |

Das Logo ist bewusst auf Schwarz / Weiß / Silber begrenzt. Keine weiteren Farben, keine Schatten, keine Effekte (Ausnahme: `logo-dark-silver.svg` auf Bildschirmen).

## Schrift

Wortmarke: **Inter Tight** (Bold, Versalien, Tracking .3em), in allen Dateien bereits in Pfade umgewandelt – es muss keine Schrift installiert sein. Für Fließtext und Unterzeilen auf Website und Drucksachen: Inter Tight bzw. JetBrains Mono (beide SIL Open Font License, frei nutzbar).

## Regeln für die Anwendung

{{RULES}}

- **Hintergründe**: `*-dark` auf Schwarz oder sehr dunklen Flächen, `*-light` auf Weiß oder hellen Flächen. Auf Fotos nur mit ausreichendem Kontrast, sonst die einfarbige Variante.
- **Nicht**: verzerren, drehen, umfärben, Schatten/Verläufe/Umrandungen hinzufügen, Marke und Wortmarke neu anordnen, Schrift austauschen.

## Profilbilder für Social Media

Alle Plattformen schneiden das Profilbild **rund** zu und zeigen es oft sehr klein (in der WhatsApp-Chatliste etwa 49 px). Deshalb steht im Profilbild nur das Zeichen, mittig und mit Luft zum Rand; der Name steht ohnehin neben dem Bild. Einfach die passende Datei hochladen, nichts zuschneiden.

| Plattform | Datei in `profilbilder/plattformen/` | Größe |
|---|---|---|
| WhatsApp / WhatsApp Business | `whatsapp-640.png` | 640 × 640 |
| Instagram | `instagram-1080.png` | 1080 × 1080 |
| Threads | `threads-1080.png` | 1080 × 1080 |
| TikTok | `tiktok-1080.png` | 1080 × 1080 |
| Facebook (Seite und Profil) | `facebook-1080.png` | 1080 × 1080 |
| LinkedIn (Profil und Unternehmensseite) | `linkedin-800.png` | 800 × 800 |
| X (Twitter) | `x-twitter-400.png` | 400 × 400 |
| YouTube | `youtube-800.png` | 800 × 800 |
| Google-Unternehmensprofil (Maps) | `google-unternehmensprofil-720.png` oder `.jpg` | 720 × 720 |
| Telegram | `telegram-640.png` | 640 × 640 |
| Pinterest | `pinterest-1080.png` | 1080 × 1080 |
| XING | `xing-1024.png` | 1024 × 1024 |
| Alles andere | `profilbild-dunkel-1080.png` (oder `.jpg`) | 1080 × 1080 |

Varianten im Ordner `profilbilder/`: **dunkel** (Empfehlung, passt zur Website), **silber** (mit Silber-Verlauf, wirkt edler, ideal für Instagram und TikTok) und **hell** (heller Grund, falls ein Konto bewusst hell auftreten soll). Pro Marke überall dieselbe Variante verwenden, damit das Profil auf allen Kanälen sofort wiedererkannt wird. `profilbilder/vorschau.png` zeigt, wie das Bild in echter Größe wirkt.

## Favicon einbinden

```html
<link rel="icon" href="/favicon/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/favicon/apple-touch-icon.png">
<link rel="manifest" href="/favicon/site.webmanifest">
<meta name="theme-color" content="#060606">
```

## Rechte

Das Logo wurde eigens für JAGA Global entworfen und gehört dem Unternehmen. Die Schriftform basiert auf Inter Tight (SIL Open Font License), die die Nutzung von in Pfade umgewandelten Buchstaben in Logos ausdrücklich erlaubt. Eine Markenanmeldung beim DPMA (Wort-/Bildmarke) ist möglich und empfehlenswert, sobald das Logo im Geschäftsverkehr eingesetzt wird; eine Recherche nach älteren ähnlichen Marken sollte vorher erfolgen.
