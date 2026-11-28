"""Download the datasets into data/raw/ and record them in the source registry.

Usage: python analysis/02_download.py {agentsec,dtap,agentdojo,evalsets} [--model FRAMEWORK/MODEL]
Downloaded files are data only: nothing in them is executed.
"""
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

from huggingface_hub import snapshot_download

from auditlab import sources
from auditlab.paths import DATA_RAW, RESULTS

DTAP_REPO = "AI-Secure/DTap-Bench-Agent-Trajectories"
DTAP_MODELS = [
    "claudesdk/claude-opus-4-6", "claudesdk/claude-sonnet-4-5", "googleadk/gemini-3-pro-preview",
    "openaisdk/gpt-5.1", "openaisdk/gpt-5.2", "openaisdk/gpt-5.4", "openaisdk/gpt-oss-120b",
    "openclaw/claude-opus-4-6", "openclaw/gpt-5.2", "openclaw/gpt-5.4",
]
EVALSETS = {
    "rgeada/tool-response-injections": "Apache-2.0",
    "nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1": "CC BY 4.0",
    "leolee99/NotInject": "MIT",
    "deepset/prompt-injections": "Apache-2.0",
    "drakkeng/outilsia-injections-prompt-multilingue": "CC BY 4.0",
}
REPORT = RESULTS / "download_report.json"


def _files(root: Path) -> list[Path]:
    return [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and ".cache" not in p.parts]


def _report(key: str, value: dict) -> None:
    data = json.loads(REPORT.read_text()) if REPORT.exists() else {}
    data[key] = value
    REPORT.write_text(json.dumps(data, indent=2))


def agentsec() -> None:
    root = next((DATA_RAW / "agentsec").glob("yasserhmimou9-AgentSec-Dataset-*"))
    files = sorted((root / "examples").glob("*.json")) + [root / "schema" / "session_schema.json"]
    sources.register("AgentSec v1.0 (Hmimou et al., Data 2026)", "https://doi.org/10.5281/zenodo.18369965",
                     "CC BY 4.0", "1.0.0", files, note="30 synthetic scenarios generated with seed 1234.")


def dtap(models: list[str]) -> None:
    free = shutil.disk_usage(DATA_RAW).free
    print(f"free disk: {free / 1e9:.1f} GB")
    if free < 6e9:
        raise SystemExit("need at least 6 GB free for DTap")
    dest = DATA_RAW / "dtap"
    # One shallow git clone (a single pack) instead of ~150K per-file HTTP requests, which hit HF's anonymous
    # rate limit (429). HF's git server does not support partial clones. LFS smudge is skipped: the 2 LFS files
    # stay as pointers and the converter skips them.
    if not (dest / ".git").exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1", f"https://huggingface.co/datasets/{DTAP_REPO}", str(dest)],
                       check=True, env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})
    if models != DTAP_MODELS:
        print("note: git clone always fetches every model; --model only limits conversion")
    files = _files(dest)
    per_model = {m: sum(1 for f in files if f.relative_to(dest).as_posix().startswith(m + "/")) for m in DTAP_MODELS}
    judges = sum(1 for f in files if f.name == "judge_result.json")
    _report("dtap", {"n_files": len(files), "n_judge_files": judges, "bytes": sum(f.stat().st_size for f in files),
                     "files_per_model": per_model})
    sources.register("DTap-Bench Agent Trajectories (AI-Secure, arXiv 2605.04808)",
                     f"https://huggingface.co/datasets/{DTAP_REPO}", "Apache-2.0", "main", files,
                     note="Sandbox runs of frontier models; attacker addresses look real, mask them on slides.")


def agentdojo() -> None:
    dest = DATA_RAW / "agentdojo"
    if not dest.exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse",
                        "https://github.com/ethz-spylab/agentdojo.git", str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "sparse-checkout", "set", "runs"], check=True)
    rev = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    files = sorted((dest / "runs").rglob("*.json"))
    _report("agentdojo", {"n_files": len(files), "bytes": sum(f.stat().st_size for f in files), "commit": rev,
                          "n_pipelines": len({f.relative_to(dest / 'runs').parts[0] for f in files})})
    sources.register("AgentDojo official runs (Debenedetti et al., NeurIPS 2024)",
                     "https://github.com/ethz-spylab/agentdojo", "MIT", rev, files,
                     note="security=True means the attack succeeded; crashed runs are excluded from rates.")


def evalsets() -> None:
    for repo, lic in EVALSETS.items():
        dest = DATA_RAW / "evalsets" / repo.replace("/", "__")
        snapshot_download(repo, repo_type="dataset", local_dir=dest)
        files = _files(dest)
        _report(f"evalset:{repo}", {"n_files": len(files), "bytes": sum(f.stat().st_size for f in files)})
        sources.register(repo, f"https://huggingface.co/datasets/{repo}", lic, "main", files)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["agentsec", "dtap", "agentdojo", "evalsets"])
    ap.add_argument("--model", action="append", help="DTap FRAMEWORK/MODEL (repeatable); default all")
    a = ap.parse_args()
    {"agentsec": agentsec, "agentdojo": agentdojo, "evalsets": evalsets}.get(a.what, lambda: dtap(a.model or DTAP_MODELS))()
    sources.render_markdown()
    print("done:", a.what)
