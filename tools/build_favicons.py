"""Build every app's favicons from favicons/apps.json.

    python tools/build_favicons.py

Each app gets one Lucide symbol on a rounded plate, in its skin's colours, in
favicons/<slug>/:

    favicon.svg           the icon modern browsers use, sharp at every size
    favicon.ico           16, 32 and 48 px, for older browsers and Windows
    apple-touch-icon.png  180 px, for iPhone and iPad home screens
    icon-192.png          192 px, for Android and web app manifests
    icon-512.png          512 px, for the same

Plate "a" is dark with the symbol in the accent; plate "b" is the accent with a
dark (or white) symbol. Small sizes get a heavier line, so the symbol holds at
16 px. The PNGs are drawn by headless Chrome, so nothing else needs installing.
"""

import base64
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

LUCIDE = "https://unpkg.com/lucide-static@0.469.0/icons"
ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "favicons" / "apps.json"
OUT = ROOT / "favicons"

# The kit's colours (kit/snille.css): accent, the fill behind text, text on it.
SKINS = {
    "snille": {"accent": "#95c200", "fill": "#95c200", "on": "#0b0e0b"},
    "spectrogon": {"accent": "#f51d30", "fill": "#d91a2b", "on": "#ffffff"},
}
DARK = "#0b0e0b"
ICO_SIZES = (16, 32, 48)
PNG_FILES = {180: "apple-touch-icon.png", 192: "icon-192.png", 512: "icon-512.png"}
CHROME = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "google-chrome", "chromium", "chromium-browser",
]


def mix(a: str, b: str, share: float) -> str:
    """share of colour a, the rest colour b (as CSS color-mix in srgb)."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02x}" for x, y in zip(ca, cb))


def glyph(name: str) -> str:
    with urllib.request.urlopen(f"{LUCIDE}/{name}.svg", timeout=30) as r:
        svg = r.read().decode("utf-8")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    return re.sub(r"\s+", " ", re.sub(r"<!--.*?-->", "", inner, flags=re.S)).strip()


def stroke_for(px: int) -> float:
    return 2.9 if px <= 16 else 2.7 if px <= 32 else 2.4


def favicon_svg(inner: str, skin: str, plate: str, stroke: float, radius: float = 7.5) -> str:
    c = SKINS[skin]
    if plate == "a":
        rect = f'fill="{DARK}" stroke="{mix(c["accent"], DARK, .35)}"'
        line = c["accent"]
    else:
        rect = f'fill="{c["fill"]}"'
        line = c["on"]
    # A square without rounding fills the whole canvas; a rounded one sits half a
    # unit in, so its edge line is not cut.
    plate_el = (f'<rect width="32" height="32" {rect}/>' if radius == 0 else
                f'<rect x="0.5" y="0.5" width="31" height="31" rx="{radius}" {rect}/>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">' + plate_el +
        f'<g transform="translate(5 5) scale(0.9166667)" fill="none" stroke="{line}" '
        f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{inner}</g></svg>'
    )


def chrome() -> str:
    for c in CHROME:
        if Path(c).exists() or shutil.which(c):
            return c
    raise SystemExit("Chrome or Chromium is needed to draw the PNGs.")


def render(jobs: list[tuple[str, int, str]]) -> dict[str, bytes]:
    """Draw each (key, px, svg) on a canvas in headless Chrome; return PNG bytes per key."""
    page = """<!doctype html><body><pre id="out"></pre><script>
const jobs = %s;
Promise.all(jobs.map(([key, px, svg]) => new Promise((done) => {
  const img = new Image();
  img.onload = () => {
    const c = document.createElement("canvas"); c.width = c.height = px;
    c.getContext("2d").drawImage(img, 0, 0, px, px);
    done([key, c.toDataURL("image/png").split(",")[1]]);
  };
  img.src = "data:image/svg+xml;base64," + btoa(svg);
}))).then((r) => { document.getElementById("out").textContent = JSON.stringify(Object.fromEntries(r)); });
</script>""" % json.dumps(jobs)
    with tempfile.TemporaryDirectory() as tmp:
        html = Path(tmp) / "draw.html"
        html.write_text(page, encoding="utf-8")
        out = subprocess.run(
            [chrome(), "--headless=new", "--disable-gpu", f"--user-data-dir={Path(tmp) / 'profile'}",
             "--virtual-time-budget=10000", "--dump-dom", html.as_uri()],
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        ).stdout
    found = re.search(r'<pre id="out">(.*?)</pre>', out, re.S)
    if not found or not found.group(1):
        raise SystemExit("Chrome drew nothing.")
    return {k: base64.b64decode(v) for k, v in json.loads(found.group(1)).items()}


def ico(pngs: list[tuple[int, bytes]]) -> bytes:
    """An .ico file holding PNG images, which every Windows since Vista reads."""
    head = struct.pack("<HHH", 0, 1, len(pngs))
    offset = 6 + 16 * len(pngs)
    entries, data = b"", b""
    for px, png in pngs:
        entries += struct.pack("<BBBBHHII", px % 256, px % 256, 0, 0, 1, 32, len(png), offset + len(data))
        data += png
    return head + entries + data


def main() -> int:
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    plate = config.get("plate", "b")
    apps = config["apps"]
    glyphs = {a["icon"]: glyph(a["icon"]) for a in apps}
    sizes = ICO_SIZES + tuple(PNG_FILES)
    # iPhone and iPad round the corners themselves and fill see-through ones with
    # black, so the 180 px icon is a full square.
    jobs = [(f'{a["slug"]}@{px}', px, favicon_svg(glyphs[a["icon"]], a["skin"], plate, stroke_for(px),
                                                  0 if px == 180 else 7.5))
            for a in apps for px in sizes]
    pngs = render(jobs)
    for a in apps:
        folder = OUT / a["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "favicon.svg").write_text(
            favicon_svg(glyphs[a["icon"]], a["skin"], plate, 2.6) + "\n", encoding="utf-8", newline="\n")
        (folder / "favicon.ico").write_bytes(ico([(px, pngs[f'{a["slug"]}@{px}']) for px in ICO_SIZES]))
        for px, name in PNG_FILES.items():
            (folder / name).write_bytes(pngs[f'{a["slug"]}@{px}'])
        print(f'{a["name"]}: {a["icon"]} -> favicons/{a["slug"]}/')
    return 0


if __name__ == "__main__":
    sys.exit(main())
