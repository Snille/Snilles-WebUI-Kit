# Snille's WebUI Kit

One look for all of Snille's web apps and services: shared tokens (colours, type,
spacing, corners), base styles and components, built from the Mimers Brain web UI.

![The kit's preview page: the knobs for theme, skin, accent, icons, fonts and corners, beside a Mimers Brain screen built with the kit](docs/preview.png)

Status: **in use**. The decisions are made (see Decisions on the preview page), and all
thirteen apps in [Apps that use the kit](#apps-that-use-the-kit) run on it. To move another app to the kit, follow
[Moving an app to the kit](#moving-an-app-to-the-kit) below.

Version: see [`VERSION`](VERSION). Repository: https://github.com/Snille/Snilles-WebUI-Kit.

## Files

| Path | What |
| --- | --- |
| `kit/snille.css` | Tokens, base styles and components. The one stylesheet an app loads. |
| `kit/snille-theme.js` | Dark/light switch. Load it in `<head>`. Dark is the default. |
| `kit/icons.js` | Lucide icons. Puts the icon sprite into the page, so icons work even from a file opened from disk. Built by `tools/build_icons.py`. |
| `kit/icons.svg` | The same icons as a plain SVG sprite, for tools that want the file. |
| `kit/fonts/` | Inter and JetBrains Mono (woff2, latin), with their licences. |
| `kit/LICENSE-Lucide.txt` | Lucide's ISC licence. |
| `assets/lucide-all.js` | All 1 544 Lucide icons, for the preview page only (not copied into apps). |
| `tools/build_icons.py` | Adds icons to `kit/icons.js` and `kit/icons.svg`: put the name in `ICONS` and run it. |
| `tools/build_favicons.py` | Makes every app's favicons from `favicons/apps.json` into `favicons/<app>/`. Needs Chrome. |
| `favicons/` | One folder per app: `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`. |
| `tools/copy_kit.py` | Copies the kit into an app: `python tools/copy_kit.py <app's public folder>`. |
| `index.html` | The preview page: every token and component, with knobs. |
| `assets/snille-s.svg` | Snille's half-S mark, as a vector (from the snille.net favicon set V4). |
| `assets/mimer.png` | Mimers Brain logo, used as the example app on the preview. |

## Use it in an app

```html
<html lang="en" data-skin="snille">   <!-- or data-skin="spectrogon" -->
<head>
  <script src="/kit/snille-theme.js"></script>
  <link rel="stylesheet" href="/kit/snille.css">
</head>
<body>
  <svg class="logo brand-mark" viewBox="0 0 400 400"><path d="…your mark…"/></svg>
  <svg class="lucide"><use href="#lucide-search"></use></svg>
  <button class="icon-btn theme-toggle" data-theme-toggle aria-label="Switch theme">…</button>
  <script src="/kit/icons.js"></script>
</body>
```

## Favicons

Each app has one Lucide symbol on a rounded plate, in its skin's colours. Add an
app to `favicons/apps.json` (name, folder name, Lucide icon, skin), then run:

```powershell
python tools/build_favicons.py
```

Copy the app's folder to the app's web root and put this in its `<head>`:

```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
```

## Moving an app to the kit

This is the checklist for a session that is told "move this app's interface to
the WebUI Kit". Work in the app's repository; read and change the kit only here,
in this repository. Mimers Brain is the worked
example: its commits `13604c6` (the move) and `25c631b` (favicon) show every step.

### 1. Look before you change anything

- Find where the app's pages and static files live (the folder its web server
  serves, such as `public/`, `static/` or `server/public/`), and how it is
  served: a plain file server, a framework (Astro, Flask, Express) or a build step.
- List what the app draws by itself: colour variables, button and field styles,
  emoji or image icons, the favicon links, and how it picks dark or light.
- Check how its server answers file types. It must send `.css`, `.js`, `.svg`,
  `.woff2` and `.ico` with a proper content type (Mimers Brain needed `.woff2`
  added to its MIME table).
- Run the app's tests first, so a later failure is yours to explain.
- Start a branch; follow the app's own README for its version, history and
  deploy rules.

### 2. Copy the kit into the app

```powershell
python tools/copy_kit.py "<the app's served folder>"
```

This writes `<folder>/kit/` with the stylesheet, scripts, icons, fonts, licences
and `kit/VERSION`. The app carries its own copy and needs no internet. Never link
an app to this repository directly.

### 3. Load it in every page

In `<head>`, before the app's own CSS so the app can still add to it:

```html
<html lang="en" data-skin="snille">            <!-- spectrogon for Spectrogon's apps -->
<script src="/kit/snille-theme.js"></script>   <!-- leave out if the app keeps its own theme setting -->
<link rel="stylesheet" href="/kit/snille.css">
```

At the start of `<body>`: `<script src="/kit/icons.js"></script>`.

**Theme.** If the app has no theme setting of its own, `snille-theme.js` does it
all: dark by default, any element with `data-theme-toggle` switches, the choice
is kept per browser. If the app stores the theme itself (as Mimers Brain does in
Settings), skip `snille-theme.js` and set `data-theme="dark"` or `"light"` on
`<html>` yourself, in a small script in `<head>` so nothing flashes. The kit knows
only dark and light: a "follow the system" choice must ask
`matchMedia("(prefers-color-scheme: light)")` and listen for changes.

**Accent colour.** An app that lets each user pick an accent sets `--accent` and
`--on-accent` inline on `<html>`, or calls `SnilleTheme.setAccent("#4aa3c7")`.
Otherwise leave it: the skin decides.

### 4. Remove what the kit now does

Delete the app's own copies of what `kit/snille.css` provides, so the kit is the
one source:

- colour, size and font variables (`:root { --bg … }` and light-theme blocks);
- the `body` font, background and colour (keep layout rules such as height);
- base rules for `button`, `.ghost`, `.danger`, `.small`, inputs, `select`,
  `textarea`, `code` font.

Keep layout and anything only this app has. Use the kit's names where the app
has the same thing: `.card`, `.card-foot`, `.chip` / `.chip.on`, `.tag` with
`.accent` `.ok` `.warn` `.danger` `.info`, `.kpi`, `table.grid`, `.alert`,
`.icon-btn`, `.seg`, `.app-bar`, `.tabs`, `dialog`, `.dot`. Never write a colour
as a hex value in the app: use a token, such as `var(--accent)`, `var(--panel)`,
`var(--muted)`, `var(--danger)`; `--accent-fill` is the colour behind text on
buttons and active chips.

### 5. Watch for these (they came up in Mimers Brain)

- **Every `<button>` gets the kit's button look**, also buttons that are not
  meant to look like buttons (a fold arrow, a pin, a list item, a canvas tool).
  Give those `min-height: 0; font-weight: inherit; line-height: inherit;` in
  the app, and `justify-content: flex-start` where content must sit left.
- **Small `select`s** (a sort menu in a heading) need `min-height: 0`.
- **Class names the kit also uses** (`.facet`, `.swatch`, `.logo`) may pick up
  kit spacing; check them and override in the app where the layout differs.
- **A strict Content-Security-Policy** (Infrastructure Gateway has one) needs
  `font-src 'self'` for the kit fonts. `icons.js` sets its style through the DOM,
  which `style-src 'self'` allows.
- **`.panel + .panel` margins** in the app also hit panels that sit side by side
  in a grid row, so one starts lower: reset the margin for grid children.
- **`hidden`** always hides (the kit has `[hidden] { display: none !important; }`).
- **A page opened from disk** (`file://`) works: icons come from `kit/icons.js`
  and a logo should be an inline `<svg class="brand-mark">`, not a CSS mask or
  an external `<use href="file.svg#…">`, which Chrome blocks there.

### 6. Icons instead of emoji or images

- Every icon is `<svg class="lucide inline" aria-hidden="true"><use href="#lucide-NAME"></use></svg>`
  (`inline` sizes it to the text). Mimers Brain keeps a small helper,
  `public/icons.mjs`, with `icon(name)` and a map from each kind of thing to its
  icon; copy that pattern.
- Put icons beside text, not inside an element whose text the app reads back
  or translates (a translated heading's `textContent` replaces its children).
- Add `--offline` to `build_icons.py` when unpkg.com cannot be reached.
- Find names on the preview page (Icons & fonts, "Lucide icons", untick "Only the
  icons in the kit") or at https://lucide.dev/icons. A name not yet in the kit:
  add it to `ICONS` in `tools/build_icons.py`, run it, run `copy_kit.py` again.
- Remove emoji from text in the language files too; an `<option>` cannot hold an
  icon, so it just loses the emoji.

### 7. Favicon

The app's folder name is in `favicons/apps.json` (thirteen apps are there already;
add one if not: name, folder name, Lucide symbol, skin) and run
`python tools/build_favicons.py`. Copy `favicon.ico`, `favicon.svg` and
`apple-touch-icon.png` from `favicons/<app>/` to the app's web root, replace the
old favicon links with the three in [Favicons](#favicons), and remove old icon
files nothing uses any more. Keep a logo the page shows in its header.

### 8. Test, then ship

- Add a test to the app that fails if the kit is not loaded or an icon the app
  uses is missing from `kit/icons.js` (a missing icon draws nothing and raises
  no error). Mimers Brain's `server/test/webui-kit.test.mjs` does both.
- Run the app's tests. Then run the app locally and look at every page in dark
  and light, with a dialog open and a select list open.
- Bump the app's version, add its history entry (in every language it keeps),
  commit, and deploy the way its README says.
- Add the app to the table below, here.

## Apps that use the kit

| App | Where the copy lives |
| --- | --- |
| Mimers Brain | `Mimers-Brain/server/public/kit/`, favicons in `server/public/` (its theme and accent come from its own Settings, so it does not load `snille-theme.js`) |
| Aktier | `Aktier/kit/` (static pages opened from disk, with relative paths), favicons and the shared layout `aktier.css` in `Aktier/` |
| Avatar Studio | `avatar-studio/avatar-webui/static/kit/`, favicons in `avatar-webui/static/` |
| Infrastructure Gateway | `infrastructure-gateway/src/kit/`, favicons in `src/icons/`; each kit file is served from the route table in `src/admin.mjs`, so a new kit file must be added there |
| Label Service | `label-service/web/kit/`, favicons in `web/`; `src/server.js` serves every file in `web/kit/` whose type it knows (a new file type must be added to `kitTypes`) |
| Label Studio | `label-studio/public/kit/`, favicons in `public/`; Vite copies `public/` into the build, and the server's type table must know each kit file type |
| Pointer Service | `pointer-service/web/kit/`, favicons in `web/`; `src/server.js` serves every file in `web/kit/` whose type it knows (a new file type must be added to `kitTypes`) |
| Prompt Studio | `Prompt Studio/web/kit/`, served under `/static/`, favicons in `web/`; `web_app.py` adds `.woff2` to `mimetypes`, and its theme and accent come from its own Settings, so it does not load `snille-theme.js` |
| Proxmox Notes | `Proxmox-Notes-MCP/src/web/kit/`, favicons in `src/web/`; its theme (dark, light or follow the system) comes from its own Settings, so it loads its own `theme.js` instead of `snille-theme.js`. Font Awesome stays for the icons inside a Note, which Proxmox shows |
| Storage System | `Storagesystem-base/web/kit/`, favicons in `web/`; `src/server.js` serves every file in `web/kit/` whose type it knows (a new file type must be added to `kitAssets`) |
| Voice Studio | `TTS-Serve/wyoming_tts_serve/static/kit/`, served under `static/` with relative paths; favicons in `static/` (`favicon.ico` also at `/favicon.ico`); `web.py` teaches `.woff2` to aiohttp's own type table |
| Complete Systems Map | `Complete Systems Map/kit/` (static page with relative paths), favicons in the same folder; the graph draws kit icons as images, so `index.html` turns the tokens into plain colours on a canvas first |
| Star Trade Alliance | `Star Trade Alliance/public/kit/`, favicons in `public/`; it uses the kit icons and draws a few icons of its own for things that only exist in the game, in `public/glyphs.js` |

Every app with a favicon in `favicons/` now runs on the kit.

To update an app, run `tools/copy_kit.py` again and commit the app.

## Run the preview

Open `index.html` straight in a browser, or through a web server:

```powershell
python -m http.server 8765 --bind 127.0.0.1
```

Then open http://127.0.0.1:8765/.

## Changing the kit

Change files here, update `VERSION` and add the entry to `history.md` in the same
commit, push, then run `tools/copy_kit.py` for each app that should get the
change and ship that app.

## Check

There are no automatic tests yet. The preview page measures colour contrast live
for the chosen theme and skin; every pair must show its ratio in green.
