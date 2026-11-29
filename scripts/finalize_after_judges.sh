#!/usr/bin/env bash
# Run once the safeguard judge has finished (tail results/judge_runs.log shows "safeguard done"). Refreshes every number that depends on it,
# then runs all the gates. Stops at the first failure.
set -euo pipefail
cd "$(dirname "$0")/.."
grep -q "safeguard done" results/judge_runs.log || { echo "the safeguard judge has not finished yet"; exit 1; }
.venv/bin/python analysis/08_eval_report.py
.venv/bin/python presentation/tools/export_data.py
.venv/bin/python presentation/tools/render_speech.py
.venv/bin/python presentation/tools/trace_numbers.py
.venv/bin/python presentation/tools/lint_text.py presentation/index.html presentation/data/notes.js speech/*.md
.venv/bin/python presentation/tools/qa_deck.py --pdf
.venv/bin/pytest -q
echo "all gates passed: commit results/eval, presentation/data, speech and presentation/slides.pdf"
