#!/usr/bin/env bash
# Relaunch of the Exp4 thread after the subject queue finished (see DECISIONS #20); writes RUNS_DONE when Exp4 ends.
cd "$(dirname "$0")" && unset CLAUDECODE CLAUDE_CODE_EFFORT_LEVEL
python3 exp4.py --stop-at "$1" >> ../results/exp4/exp4.log 2>&1
date -Iseconds > ../results/RUNS_DONE
