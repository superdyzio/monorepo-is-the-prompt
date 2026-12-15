#!/usr/bin/env bash
# run-all.sh --stop-at HH:MM [--only id,id] [--no-exp4]
unset CLAUDECODE CLAUDE_CODE_EFFORT_LEVEL
cd "$(dirname "$0")" && exec python3 run_all.py "$@"
