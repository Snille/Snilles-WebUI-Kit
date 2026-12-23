# History

Newest first.

## 0.4.6 (2026-12-23)

- Star Trade Alliance (a browser game) runs on the kit; the README lists it with the other apps.
- Favicon for Star Trade Alliance: `waypoints` on the Snille plate, in `favicons/star-trade-alliance/`.
- Icons for commands: `wrench`, `paint-roller`, `shield-plus`, `flag`, `percent`, `warehouse`, `swords`, `radar`, `chevrons-up`, `clipboard-list`, `package-check`, `user-plus`, `user-minus` and `user-check` (140 in all).

## 0.4.5 (2026-12-03)

- The Complete Systems Map (a static page, opened from disk or a plain file server) runs on the kit; the README lists it with the other apps.
- Favicon for the Complete Systems Map: `waypoints` on the Snille plate, in `favicons/complete-systems-map/`.
- Icons for the map: `cloud`, `router`, `container`, `radio-tower`, `signal`, `gamepad-2`, `workflow`, `music`, `speaker`, `battery-charging`, `laptop`, `smartphone`, `hard-drive`, `radio`, `book-open`, `sparkles`, `shuffle`, `maximize`, `waypoints`, `cctv` and `github` (126 in all).

## 0.4.4 (2026-12-03)

- The Aktier pages (Utdelningskollen and Bevakningslistan, static files opened from disk) run on the kit; the README lists them with the other apps.
- Favicon for Aktier: `coins` on the Snille plate, in `favicons/aktier/`.

## 0.4.3 (2026-12-01)

- Proxmox Notes runs on the kit; the README lists it with the other apps.
- Icons for Proxmox Notes: `file-plus`, `rotate-ccw`, `sun-moon`, `badge-check`, `plug`, `layout-dashboard`, `square-check`, `file-archive`, `file-code`, `globe`, `arrow-up`, `arrow-down`, `box` and `monitor` (105 in all).

## 0.4.2 (2026-12-01)

- Label Service and Label Studio run on the kit; the README lists them with the other apps.
- Icons for a drawing editor: `mouse-pointer-2`, `type`, `slash`, `square`, `circle`, `barcode`, `qr-code`, `calendar-clock`, `undo-2`, `redo-2`, `zoom-in`, `zoom-out`, `clipboard-paste` and `scan-line` (91 in all).
- `tools/build_icons.py --offline` builds the icons from `assets/lucide-all.js` (the same Lucide version) when unpkg.com cannot be reached.

## 0.4.1 (2026-12-01)

- Infrastructure Gateway runs on the kit; the README lists it with the other apps.
- The move guide warns about a strict Content-Security-Policy (fonts need `font-src 'self'`) and about sibling margins that push one panel in a grid row down.

## 0.4.0 (2026-11-30)

- The kit is in git, in the private repository Snille/Snilles-WebUI-Kit. The README has a step-by-step guide for moving an app to the kit.
- The preview lists Lucide icons: the kit's 77, or all 1 544 with the kit's marked. `tools/build_icons.py` also writes `assets/lucide-all.js` for this; it is never copied into an app.
- `[hidden]` always hides, also on elements the kit gives a display of their own (buttons). Checkbox labels stay on one line.
- The warning tag is no longer bold, so it looks the same size as the other tags.
- Favicons: one Lucide symbol per app on a rounded plate. `tools/build_favicons.py` makes `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png` and `icon-512.png` for every app in `favicons/apps.json` (ten apps so far).
- New `tools/copy_kit.py`: copies the kit into an app's public folder, with `kit/VERSION`. Mimers Brain is the first app to use it.
- New `svg.lucide.inline`: an icon inside a line of text, as big as the text.
- Password and URL fields get the kit's field style.
- Icons: added `camera` and `film` (66 in all).

## 0.3.0 (2026-11-30)

- New token `--accent-fill` for filled parts with text on them (buttons, active chips, selected list items). Spectrogon uses #d91a2b there, so white text reads at 5.1:1; everything else keeps #f51d30.
- Decided: the green skin keeps its trace of green in the dark greys.
- Decided: the system font is the default again. Inter + JetBrains Mono stay in the kit as an option, `data-font="inter"`.

## 0.2.0 (2026-11-30)

- Decided: Lucide icons and Inter + JetBrains Mono are the defaults. `data-font="system"` and `data-icons="emoji"` remain as fallbacks.
- Preview: the digital rain reads colours once per change instead of every frame, and stops when it is scrolled out of view or the tab is hidden.
- The kit ships its own files, so apps need no internet: Inter and JetBrains Mono in `kit/fonts/`, Lucide icons as the sprite `kit/icons.svg` (64 icons, `tools/build_icons.py`).
- New `.brand-mark`: the app's own mark, drawn in the accent colour. The preview shows Snille's half S, as a vector.
- Icons come from `kit/icons.js`, which puts the sprite into the page (`<use href="#lucide-search">`). Chrome blocks `<use>` from another file when a page is opened from disk; this works there too.
- `.brand-mark` is an inline SVG filled with the accent, for the same reason.
- Preview: choosing a skin clears an own accent colour, so the skin's colour shows.

## 0.1.0 (2026-11-30)

- First preview. Tokens, base styles and components taken from the Mimers Brain web UI.
- Two skins: Snille (green #95c200, dark greys with a trace of green) and Spectrogon (red #f51d30, neutral greys).
- Dark by default, light by a button, kept per browser (`kit/snille-theme.js`).
- Preview knobs to compare Lucide icons with emoji, Inter + JetBrains Mono with the system font, and round with sharp corners.
- Live contrast checks on the preview page.
- Own accent colour, as in Mimers Brain: `SnilleTheme.setAccent()`, kept per browser; text on it turns black or white by contrast.
- Fields light up on hover. The open list of a select uses the kit's colours, with the chosen item in the accent (Chrome and Edge 135+; other browsers keep their own list).
- Smaller, calmer buttons and fields: normal 32px high, small 26px; icon buttons follow the same two sizes.
