"""Export presentation/slides.pdf: one headless Firefox screenshot per slide (fresh profile, --no-remote, so the
user's own Firefox is never touched), then Pillow joins them. Usage: .venv/bin/python presentation/export_pdf.py"""
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

P = Path(__file__).resolve().parent
n = (P / "index.html").read_text().count('<section class="slide')
with tempfile.TemporaryDirectory() as tmp:
    prof, shots = Path(tmp) / "prof", []
    prof.mkdir()
    for i in range(1, n + 1):
        out = Path(tmp) / f"s{i:02d}.png"
        subprocess.run(["firefox", "--headless", "--no-remote", "-profile", str(prof), "--window-size=1920,1080",
                        "--screenshot", str(out), f"file://{P / 'index.html'}?still#{i}"],
                       timeout=90, capture_output=True, check=False)
        if not out.exists():
            raise SystemExit(f"slide {i}: no screenshot")
        shots.append(Image.open(out).convert("RGB"))
        print(f"slide {i}/{n} ok", flush=True)
    shots[0].save(P / "slides.pdf", save_all=True, append_images=shots[1:], resolution=96)
d = (P / "slides.pdf").read_bytes()
pages = len(re.findall(rb"/Type\s*/Page[^s]", d))
print(f"slides.pdf: {pages} pages for {n} slides", "OK" if pages == n else "MISMATCH")
