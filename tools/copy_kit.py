"""Copy the kit into an app, so the app carries its own copy and needs no internet.

    python tools/copy_kit.py <the app's public folder>

It writes <folder>/kit/ with the stylesheet, scripts, icons, fonts and licences,
and kit/VERSION with the kit version it came from. Run it again to update an app;
files the kit no longer has are left alone.
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip())
        return 2
    target = Path(sys.argv[1]).resolve() / "kit"
    if not target.parent.is_dir():
        print(f"No such folder: {target.parent}")
        return 1
    count = 0
    for src in KIT.rglob("*"):
        if src.is_file():
            dst = target / src.relative_to(KIT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            count += 1
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    (target / "VERSION").write_text(version + "\n", encoding="utf-8")
    print(f"Copied {count} files of Snille's WebUI Kit {version} to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
