#!/usr/bin/env bash
# Starts the live demo on http://127.0.0.1:8020 (macOS / Linux). Run from anywhere.
cd "$(dirname "$0")/.."
exec .venv/bin/python -m auditlab.live --port 8020
