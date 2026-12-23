"""Build kit/icons.svg and kit/icons.js: the Lucide icons the kit offers, as one
SVG sprite and as a script that puts that sprite into the page.

Add a name to ICONS (as on https://lucide.dev/icons) and run:

    python tools/build_icons.py

When unpkg.com cannot be reached, add --offline: the icons then come from
assets/lucide-all.js (the same Lucide version), and that file and the licence
are left as they are.

The icons come from the lucide-static package at a fixed version, so a rebuild
gives the same files. Load kit/icons.js at the end of <body>, then use an icon with:

    <svg class="lucide"><use href="#lucide-search"></use></svg>
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

VERSION = "0.469.0"
BASE = f"https://unpkg.com/lucide-static@{VERSION}"
ICONS = sorted({
    # used by Mimers Brain and the preview
    "search", "pin", "compass", "bookmark", "hourglass", "circle-check", "folder",
    "lightbulb", "user", "settings", "lock", "moon", "sun", "pencil", "history",
    "trash-2", "info", "triangle-alert", "circle-x", "panel-top-open",
    # common app actions
    "plus", "minus", "x", "check", "chevron-down", "chevron-up", "chevron-left",
    "chevron-right", "arrow-left", "arrow-right", "menu", "ellipsis", "refresh-cw",
    "download", "upload", "copy", "save", "external-link", "link", "eye", "eye-off",
    "filter", "log-in", "log-out", "house", "server", "database", "cpu", "activity",
    "bell", "calendar", "clock", "tag", "play", "pause", "square-pen", "list",
    "layout-grid", "image", "file-text", "users", "key-round", "shield", "wifi",
    "camera", "film",
    # app symbols for favicons
    "brain", "wand-sparkles", "package", "gauge", "notebook-pen", "audio-lines", "scan-face",
    "network", "printer", "mic", "crosshair",
    # label editor (Label Studio)
    "mouse-pointer-2", "type", "slash", "square", "circle", "barcode", "qr-code",
    "calendar-clock", "undo-2", "redo-2", "zoom-in", "zoom-out", "clipboard-paste", "scan-line",
    # Proxmox Notes
    "file-plus", "rotate-ccw", "sun-moon", "badge-check", "plug", "layout-dashboard",
    "square-check", "file-archive", "file-code", "globe", "arrow-up", "arrow-down", "box", "monitor",
    # Complete Systems Map
    "cloud", "router", "container", "radio-tower", "signal", "gamepad-2", "workflow", "music",
    "speaker", "battery-charging", "laptop", "smartphone", "hard-drive", "radio", "book-open",
    "sparkles", "shuffle", "maximize", "waypoints", "cctv", "github",
    # commands (from Star Trade Alliance)
    "wrench", "paint-roller", "shield-plus", "flag", "percent", "warehouse", "swords", "radar",
    "chevrons-up", "clipboard-list", "package-check", "user-plus", "user-minus", "user-check",
})

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "kit" / "icons.svg"
JS = ROOT / "kit" / "icons.js"
LICENSE = ROOT / "kit" / "LICENSE-Lucide.txt"
# Every Lucide icon, for the preview page only: to choose from, not to ship.
# It lives outside kit/, so tools/copy_kit.py never puts it in an app.
ALL = ROOT / "assets" / "lucide-all.js"


def build_all() -> int:
    sprite = fetch(f"{BASE}/sprite.svg")
    symbols = re.findall(r'<symbol id="([a-z0-9-]+)">(.*?)</symbol>', sprite, re.S)
    body = "".join(
        f'<symbol id="all-{name}" viewBox="0 0 24 24">{re.sub(r"\s+", " ", inner).strip()}</symbol>'
        for name, inner in symbols)
    ALL.write_text(
        f"/* All Lucide icons {VERSION} (ISC licence), for the kit's preview page only.\n"
        "   Built by tools/build_icons.py. Each symbol is #all-<name>. */\n"
        f"window.LUCIDE_ALL = {json.dumps(body)};\n",
        encoding="utf-8", newline="\n")
    return len(symbols)


def fetch(url: str) -> str:
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8")


def offline_symbol(name: str) -> str:
    found = re.search(rf'<symbol id="all-{re.escape(name)}" viewBox="0 0 24 24">(.*?)</symbol>', OFFLINE[0])
    if not found:
        raise ValueError(f"{name}: not in {ALL.relative_to(ROOT)}")
    return f'<symbol id="lucide-{name}" viewBox="0 0 24 24">{found.group(1)}</symbol>'


OFFLINE: list = []


def symbol(name: str) -> str:
    if OFFLINE:
        return offline_symbol(name)
    svg = fetch(f"{BASE}/icons/{name}.svg")
    body = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S)
    if not body:
        raise ValueError(f"{name}: not an SVG")
    inner = re.sub(r"<!--.*?-->", "", body.group(1), flags=re.S)
    inner = re.sub(r"\s+", " ", inner).strip()
    return f'<symbol id="lucide-{name}" viewBox="0 0 24 24">{inner}</symbol>'


def main() -> int:
    if "--offline" in sys.argv[1:]:
        OFFLINE.append(json.loads(ALL.read_text(encoding="utf-8").split("window.LUCIDE_ALL = ", 1)[1].rstrip().rstrip(";")))
    symbols = [symbol(n) for n in ICONS]
    sprite = (
        '<svg xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">\n'
        + "\n".join(symbols) + "\n</svg>"
    )
    OUT.write_text(
        f"<!-- Lucide icons {VERSION} (ISC licence, see LICENSE-Lucide.txt). "
        "Built by tools/build_icons.py. -->\n" + sprite + "\n",
        encoding="utf-8",
    )
    # The same sprite as a script that puts it into the page. Then <use href="#name">
    # works everywhere, also in a file opened straight from disk, where Chrome
    # refuses <use href="icons.svg#name"> from another file.
    JS.write_text(
        f"/* Lucide icons {VERSION} (ISC licence, see LICENSE-Lucide.txt). Built by tools/build_icons.py.\n"
        "   Load it at the end of <body>; then use <svg class=\"lucide\"><use href=\"#lucide-search\"></use></svg>. */\n"
        "(function () {\n"
        f"  var sprite = {json.dumps(sprite)};\n"
        "  function add() {\n"
        "    if (document.getElementById(\"snille-icons\")) return;\n"
        "    var box = document.createElement(\"div\");\n"
        "    box.innerHTML = sprite;\n"
        "    var svg = box.firstChild;\n"
        "    svg.id = \"snille-icons\";\n"
        "    svg.setAttribute(\"aria-hidden\", \"true\");\n"
        "    svg.style.cssText = \"position:absolute;width:0;height:0;overflow:hidden\";\n"
        "    document.body.prepend(svg);\n"
        "  }\n"
        "  if (document.body) add(); else document.addEventListener(\"DOMContentLoaded\", add);\n"
        "})();\n",
        encoding="utf-8",
    )
    print(f"{len(symbols)} icons -> {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes), "
          f"{JS.relative_to(ROOT)} ({JS.stat().st_size} bytes)")
    if OFFLINE:
        return 0
    LICENSE.write_text(fetch(f"{BASE}/LICENSE"), encoding="utf-8")
    print(f"{build_all()} icons in all -> {ALL.relative_to(ROOT)} ({ALL.stat().st_size} bytes, preview only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
