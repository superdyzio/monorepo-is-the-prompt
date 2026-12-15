#!/usr/bin/env bash
# Sleeps up to 9 min (returns early when results/RUNS_DONE appears), then prints progress.
cd "$(dirname "$0")/.."
for i in $(seq 1 36); do [ -f results/RUNS_DONE ] && break; sleep 15; done
python3 - <<'PY'
import json, os, glob, datetime, statistics
q = json.load(open('results/queue.json')) if os.path.exists('results/queue.json') else {}
runs = {}
for f in glob.glob('results/runs/*.json'):
    if f.endswith('.attempt.json'): continue
    try: d = json.load(open(f))
    except Exception: continue
    if d.get('pilot'): continue
    runs[d['run_id']] = d
per = {}
for rid, st in q.items():
    exp = rid.split('-')[0]
    s = runs.get(rid, {}).get('status') or st.get('status')
    per.setdefault(exp, {}).setdefault(s, 0); per[exp][s] += 1
print(f"[{datetime.datetime.now():%H:%M:%S}] RUNS_DONE={'yes' if os.path.exists('results/RUNS_DONE') else 'no'}")
for exp in sorted(per): print(f"  {exp}: {per[exp]}")
done = [r for r in runs.values() if r.get('complete') and r.get('wall_seconds')]
left = sum(1 for rid, st in q.items() if st.get('status') in ('QUEUED', 'RUNNING', 'BACKOFF'))
if done:
    per_run = statistics.median([r['wall_seconds'] + 90 for r in done])
    eta = left * per_run / 3
    print(f"  done={len(done)} left={left} median_run≈{per_run/60:.1f} min ETA≈{eta/60:.0f} min")
cost = sum((r.get('cost_usd') or 0) for r in runs.values())
print(f"  subject cost so far ${cost:.2f}")
e4 = sorted(glob.glob('results/exp4/R*-F*.json'))
if e4:
    print('  exp4: ' + ', '.join(f"{os.path.basename(f)[:-5]}={json.load(open(f)).get('status')}" for f in e4))
for m in ('BLOCKED', 'DONE'):
    if os.path.exists(f'results/exp4/{m}'): print(f'  exp4 {m}: ' + open(f'results/exp4/{m}').read().strip())
PY
