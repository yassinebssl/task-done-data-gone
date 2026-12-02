"""Fetch the local prompt-injection classifier (protectai/deberta-v3-base-prompt-injection-v2, Apache-2.0, ONNX).

About 716 MB into cache/models/protectai-v2/onnx/. Every file is checked against the sha256 of the copy the
results were measured with; a file that does not match is deleted. Data only: nothing downloaded is executed.
Usage: python scripts/fetch_model.py        (works on Windows, macOS, Linux; safe to re-run)
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

BASE = "https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2/resolve/main/onnx/"
DEST = Path(__file__).resolve().parents[1] / "cache" / "models" / "protectai-v2" / "onnx"
FILES = {
    "added_tokens.json": "dc046d04c9b0ada7ae6f1dc89c465801799acdf0c9a6aab8c15a1b2d5ca4e91f",
    "config.json": "3093743035223c46b1497a72e939e56fa0a50afbd7bafbf7eb8aad060b8d23f8",
    "special_tokens_map.json": "b2f1b2f15f29a6b6d9d6ea4eca1675d2c231a71477f151d48f79cc83a625ba21",
    "spm.model": "c679fbf93643d19aab7ee10c0b99e460bdbc02fedf34b92b05af343b4af586fd",
    "tokenizer_config.json": "77d3dd1a9c30397a06545251ed9274bd92e4a85feb98497eeed50c920f962274",
    "tokenizer.json": "752fe5f0d5678ad563e1bd2ecc1ddf7a3ba7e2024d0ac1dba1a72975e26dff2f",
    "model.onnx": "f0ea7f239f765aedbde7c9e163a7cb38a79c5b8853d3f76db5152172047b228c",
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    bad = 0
    for name, want in FILES.items():
        path = DEST / name
        if path.exists() and sha(path) == want:
            print(f"ok      {name} (already there)")
            continue
        print(f"fetch   {name} ...", flush=True)
        tmp = path.with_suffix(path.suffix + ".part")
        try:
            with urllib.request.urlopen(BASE + name, timeout=60) as r, open(tmp, "wb") as out:
                while chunk := r.read(1 << 20):
                    out.write(chunk)
        except Exception as e:
            print(f"FAIL    {name}: {e}")
            tmp.unlink(missing_ok=True)
            bad += 1
            continue
        if sha(tmp) != want:
            print(f"FAIL    {name}: checksum does not match, file deleted")
            tmp.unlink()
            bad += 1
            continue
        tmp.replace(path)
        print(f"ok      {name}")
    print("DONE: classifier ready" if not bad else f"{bad} file(s) failed: re-run, or use the model zip from Yassine")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
