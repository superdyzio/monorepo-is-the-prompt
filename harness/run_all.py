#!/usr/bin/env python3
"""run-all --stop-at HH:MM : queue of subject runs with PARALLEL workers (+ Exp4 thread).

- skips runs that already have a complete results/runs/<id>.json (resumable)
- queue order = priority tiers from experiments.yaml, round-robin across variants inside a tier
- on usage/rate limit (run_one exit 75) waits with backoff (5,15,40 min; max 60) and retries at most twice
- judges each valid run right after it finishes (blind judge)
- writes results/queue.json continuously and results/RUNS_DONE at the end
"""
import argparse, datetime, json, os, subprocess, sys, threading, time
from lib import CFG, MATRIX, LAB, RESULTS, rpath, now_iso, run_complete

HERE = os.path.dirname(os.path.abspath(__file__))
lock = threading.Lock()
state = {}
judges = []


def build_queue():
    q = []
    for tier in MATRIX['priority']:
        per = []
        for item in tier:
            exp, var = item.split(':')
            n = CFG[MATRIX['experiments'][exp]['n']]
            per.append([f'{exp}-{var}-{i}' for i in range(1, n + 1)])
        # round-robin within tier
        for i in range(max(len(x) for x in per)):
            for lst in per:
                if i < len(lst):
                    q.append(lst[i])
    # pre-registered extension (HYPOTHESES.md): same cells up to extension_n, same priority order
    ext = MATRIX.get('extension_n')
    if ext:
        for tier in MATRIX['priority']:
            per = []
            for item in tier:
                exp, var = item.split(':')
                n = CFG[MATRIX['experiments'][exp]['n']]
                per.append([f'{exp}-{var}-{i}' for i in range(n + 1, ext + 1)])
            for i in range(max(len(x) for x in per)):
                for lst in per:
                    if i < len(lst):
                        q.append(lst[i])
    return q


QUEUE_FILE = 'queue%s.json' % ('-' + os.environ['LAB_QUEUE_TAG'] if os.environ.get('LAB_QUEUE_TAG') else '')


def save_state():
    with lock:
        json.dump(state, open(rpath(QUEUE_FILE), 'w'), indent=2)


def stop_time(hhmm):
    h, m = map(int, hhmm.split(':'))
    now = datetime.datetime.now()
    t = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if t < now - datetime.timedelta(hours=12):
        t += datetime.timedelta(days=1)
    return t


def worker(wid, queue, stop_at):
    while True:
        with lock:
            if not queue:
                return
            run_id = queue.pop(0)
        if datetime.datetime.now() >= stop_at:
            with lock:
                state[run_id] = {'status': 'SKIPPED_DEADLINE', 'at': now_iso()}
            save_state()
            continue
        if run_complete(run_id):
            with lock:
                state[run_id] = {'status': 'DONE_EARLIER'}
            save_state()
            continue
        retries = 0
        backoff = [5 * 60, 15 * 60, 40 * 60]
        while True:
            with lock:
                state[run_id] = {'status': 'RUNNING', 'worker': wid, 'started': now_iso(), 'retries': retries}
            save_state()
            log = open(rpath('raw', run_id, 'run-one.log'), 'a')
            code = subprocess.call([os.path.join(HERE, 'run-one'), run_id], stdout=log, stderr=subprocess.STDOUT)
            log.close()
            if code == 75 and retries < 2:
                wait = min(backoff[retries], 3600)
                with lock:
                    state[run_id] = {'status': 'BACKOFF', 'until': (datetime.datetime.now() + datetime.timedelta(seconds=wait)).isoformat(timespec='seconds'), 'retries': retries + 1}
                save_state()
                print(f'[{now_iso()}] {run_id}: rate limited, backoff {wait}s', flush=True)
                time.sleep(wait)
                retries += 1
                continue
            break
        if code == 75:
            rec = {'run_id': run_id, 'complete': True, 'status': 'FAILED', 'status_reason': 'usage/rate limit after 2 retries'}
            json.dump(rec, open(rpath('runs', f'{run_id}.json'), 'w'), indent=2)
        elif code != 0 and not run_complete(run_id):
            rec = {'run_id': run_id, 'complete': True, 'status': 'FAILED', 'status_reason': f'harness exit {code} (see raw/{run_id}/run-one.log)'}
            json.dump(rec, open(rpath('runs', f'{run_id}.json'), 'w'), indent=2)
        try:
            st = json.load(open(rpath('runs', f'{run_id}.json'))).get('status')
        except Exception:
            st = 'FAILED'
        with lock:
            state[run_id] = {'status': st, 'finished': now_iso()}
        save_state()
        print(f'[{now_iso()}] {run_id}: {st}', flush=True)
        if st == 'VALID':
            jcmd = [sys.executable, os.path.join(HERE, 'judge.py'), run_id]
            jlog = open(rpath('raw', run_id, 'judge.log'), 'a')
            if os.environ.get('LAB_JUDGE_ASYNC') == '1':  # addendum 6: judge in the background, worker moves on
                with lock:
                    judges.append(subprocess.Popen(jcmd, stdout=jlog, stderr=subprocess.STDOUT))
            else:
                subprocess.call(jcmd, stdout=jlog, stderr=subprocess.STDOUT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stop-at', required=True)
    ap.add_argument('--only', help='comma separated run ids (debug)')
    ap.add_argument('--no-exp4', action='store_true')
    a = ap.parse_args()
    stop_at = stop_time(a.stop_at)
    queue = a.only.split(',') if a.only else build_queue()
    print(f'[{now_iso()}] run-all: {len(queue)} runs, PARALLEL={os.environ.get("LAB_PARALLEL") or CFG["PARALLEL"]}, stop-at {stop_at}', flush=True)
    for r in queue:
        state[r] = {'status': 'DONE_EARLIER' if run_complete(r) else 'QUEUED'}
    save_state()
    # precompute baseline task results once per baseline (avoids races between workers)
    sys.path.insert(0, HERE)
    import run_one
    for b in sorted({MATRIX['variants'][r.replace('pilot-', '').split('-')[1]]['baseline'] for r in queue}):
        run_one.baseline_green(b)
        print(f'[{now_iso()}] baseline {b} ready', flush=True)
    threads = []
    if not a.no_exp4 and os.path.exists(os.path.join(HERE, 'exp4.py')):
        t4 = threading.Thread(target=lambda: subprocess.call(
            [sys.executable, os.path.join(HERE, 'exp4.py'), '--stop-at', a.stop_at],
            stdout=open(rpath('exp4', 'exp4.log'), 'a'), stderr=subprocess.STDOUT))
        t4.start()
        threads.append(t4)
    parallel = int(os.environ.get('LAB_PARALLEL') or CFG['PARALLEL'])  # addendum 6: one queue per endpoint
    ws = [threading.Thread(target=worker, args=(i, queue, stop_at)) for i in range(parallel)]
    for w in ws:
        w.start()
    for w in ws:
        w.join()
    for j in judges:
        j.wait()
    print(f'[{now_iso()}] subject queue finished; waiting for exp4 thread', flush=True)
    for t in threads:
        t.join()
    if a.only:
        print(f'[{now_iso()}] --only batch finished (no RUNS_DONE)', flush=True)
        return
    open(rpath('RUNS_DONE'), 'w').write(now_iso() + '\n')
    print(f'[{now_iso()}] RUNS_DONE', flush=True)


if __name__ == '__main__':
    main()
