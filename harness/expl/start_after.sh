#!/usr/bin/env bash
# start_after.sh <tag> <parallel> <queue-file> <ids to wait for...>
tag=$1; par=$2; qf=$3; shift 3
cd /Users/dawidperdek/repos/monorepo-is-the-prompt/harness
for id in "$@"; do
  while ! python3 -c "import json,sys; sys.exit(0 if json.load(open('../results/expl/runs/$id.json')).get('complete') else 1)" 2>/dev/null; do sleep 15; done
done
LAB_EXPL=1 LAB_PARALLEL=$par LAB_JUDGE_ASYNC=1 LAB_QUEUE_TAG=$tag python3 run_all.py --stop-at 16:05 --no-exp4 --only "$(cat $qf)"
