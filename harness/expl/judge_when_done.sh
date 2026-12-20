#!/usr/bin/env bash
# Wait for orphaned in-flight runs (their run_all parent was restarted, DECISIONS #44) and judge each VALID one.
cd "$(dirname "$0")/.."
for id in "$@"; do
  while ! python3 -c "import json,sys; sys.exit(0 if json.load(open('../results/expl/runs/$id.json')).get('complete') else 1)" 2>/dev/null; do sleep 20; done
  if python3 -c "import json,sys; sys.exit(0 if json.load(open('../results/expl/runs/$id.json')).get('status')=='VALID' else 1)"; then
    LAB_EXPL=1 python3 judge.py "$id" >> "../results/expl/raw/$id/judge.log" 2>&1 &
  fi
done
wait
