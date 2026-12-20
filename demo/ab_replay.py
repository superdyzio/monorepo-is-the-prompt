#!/usr/bin/env python3
"""Fallback for demo/live-exp3-ab.sh --replay: re-emit a recorded agent run (results/raw/<run>/stream.jsonl)
at roughly its recorded pace, and apply the run's recorded patch.diff to the demo repo before the final event.

  ab_replay.py <results/raw/RUN_DIR> <repo>      (stream goes to stdout)
"""
import json, os, subprocess, sys, time

SPEED = float(os.environ.get('REPLAY_SPEED', '1'))


def main(run_dir, repo):
    lines = [ln for ln in open(os.path.join(run_dir, 'stream.jsonl'), encoding='utf-8') if ln.strip()]
    total = 30.0
    for ln in lines:
        try:
            ev = json.loads(ln)
        except ValueError:
            continue
        if ev.get('type') == 'result' and ev.get('duration_ms'):
            total = ev['duration_ms'] / 1000
    step = total / max(1, len(lines)) / SPEED
    for ln in lines:
        try:
            ev = json.loads(ln)
        except ValueError:
            ev = {}
        if ev.get('type') == 'result':
            patch = os.path.join(run_dir, 'patch.diff')
            if os.path.exists(patch):
                subprocess.run(['git', '-C', repo, 'apply', '--whitespace=nowarn', patch], check=False)
        sys.stdout.write(ln if ln.endswith('\n') else ln + '\n')
        sys.stdout.flush()
        time.sleep(step)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
