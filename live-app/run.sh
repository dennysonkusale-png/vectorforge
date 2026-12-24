#!/usr/bin/env bash
# VectorForge live app launcher
set -e
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt
# Optional: export LLM_API_KEY / LLM_BASE_URL / LLM_MODEL for real generation
python3 server.py
