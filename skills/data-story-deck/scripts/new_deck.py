"""Copy the starter deck into a new folder and build it once, so you start from a working deck.

Usage: python new_deck.py <target-folder>      (target must not exist or be empty)
Then edit results/, src/slides.html, speech/templates/*.md and the CONFIG + collect() blocks of build.py, and run build.py again.
"""
import shutil
import subprocess
import sys
from pathlib import Path

STARTER = Path(__file__).resolve().parents[1] / "assets" / "starter"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    dest = Path(sys.argv[1]).expanduser().resolve()
    if dest.exists() and any(dest.iterdir()):
        print(f"{dest} is not empty: pick a new folder")
        return 1
    shutil.copytree(STARTER, dest, dirs_exist_ok=True)
    r = subprocess.run([sys.executable, str(dest / "build.py")], cwd=dest)
    print(f"\nstarter deck ready in {dest}\nopen: python -m http.server 8030 -d {dest}  ->  http://127.0.0.1:8030/index.html   (keys: arrows, p presenter, f fullscreen)")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
