from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROC = ROOT / "data" / "processed"
EVALSET = ROOT / "data" / "evalset"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
CACHE = ROOT / "cache"
for _p in (DATA_PROC, EVALSET, RESULTS, FIGURES, CACHE):
    _p.mkdir(parents=True, exist_ok=True)
