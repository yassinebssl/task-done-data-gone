"""Project paths. Everything the pipeline reads or writes is resolved from here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
CACHE = ROOT / "cache"

for _p in (DATA_PROCESSED, RESULTS, FIGURES, CACHE):
    _p.mkdir(parents=True, exist_ok=True)
RUNS = ROOT / "runs"
