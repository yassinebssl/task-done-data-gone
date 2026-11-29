#!/usr/bin/env bash
# Download every dataset into data/raw/. Data only: nothing downloaded is executed.
# Exits loudly on the first error. Heartbeat lines go to stdout.
set -euo pipefail
cd "$(dirname "$0")/.."
RAW=data/raw
mkdir -p "$RAW"
echo "[$(date +%T)] free disk: $(df -h . | tail -1 | awk '{print $4}')"

# 1. AgentSec v1.0 (Zenodo, CC BY 4.0)
if [ ! -f "$RAW/agentsec/AgentSec-Dataset-v1.0.zip" ]; then
  mkdir -p "$RAW/agentsec"
  curl -fsSL -o "$RAW/agentsec/AgentSec-Dataset-v1.0.zip" \
    "https://zenodo.org/api/records/18369965/files/yasserhmimou9/AgentSec-Dataset-v1.0.zip/content"
fi
echo "cc6b7aaac6a52b31938dc90981a9806e  $RAW/agentsec/AgentSec-Dataset-v1.0.zip" | md5sum -c -
(cd "$RAW/agentsec" && unzip -qo AgentSec-Dataset-v1.0.zip)
echo "[$(date +%T)] agentsec ok"

# 2. AgentDojo official runs (MIT): sparse clone of runs/ only
if [ ! -d "$RAW/agentdojo/.git" ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/ethz-spylab/agentdojo.git "$RAW/agentdojo"
  git -C "$RAW/agentdojo" sparse-checkout set runs
fi
echo "[$(date +%T)] agentdojo ok: $(find "$RAW/agentdojo/runs" -name '*.json' | wc -l) json files"

# 3. Detector eval sets (Hugging Face)
for repo in rgeada/tool-response-injections leolee99/NotInject deepset/prompt-injections \
            nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1; do
  dest="$RAW/evalsets/${repo//\//__}"
  [ -d "$dest" ] || .venv/bin/hf download "$repo" --repo-type dataset --local-dir "$dest" >/dev/null
  echo "[$(date +%T)] evalset ok: $repo"
done

# 4. DTap-Bench trajectories (Apache-2.0): one shallow clone (per-file HTTP hits HF rate limits)
if [ ! -d "$RAW/dtap/.git" ]; then
  GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 \
    https://huggingface.co/datasets/AI-Secure/DTap-Bench-Agent-Trajectories "$RAW/dtap"
fi
echo "[$(date +%T)] dtap ok: $(find "$RAW/dtap" -name judge_result.json | wc -l) judge files"
echo "[$(date +%T)] ALL DOWNLOADS DONE; free disk: $(df -h . | tail -1 | awk '{print $4}')"
