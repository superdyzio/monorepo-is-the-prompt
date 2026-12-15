#!/usr/bin/env python3
"""Exp4b: ci-monitor loop. Variant B (Nx AI files + Nx plugin + nx-mcp minimal) WITH Nx Cloud access, task t4b.

exp4b.py <k>   (k = 1|2). Requires Exp4 readiness (results/exp4/readiness.json ready=true) and >= 2 pipelines of budget.
The subject works in a clone whose origin is the GitHub lab repo; its branch has gh-merge-base = baseline/order-nx-ai.
Measures: time to green CI, number of CI runs, whether a self-healing fix was used, final state (judge).
"""
import datetime, json, os, re, shutil, sys, time
from lib import CFG, LAB, RUNS_DIR, TEMPLATES, rpath, now_iso, sh, profile_mode
import metrics as M
import exp4 as E4
import run_one as R1

BASE = 'baseline/order-nx-ai'


def main(k):
    run_id = f'exp4b-B-{k}'
    out_p = rpath('exp4', f'{run_id}.json')
    if os.path.exists(out_p) and json.load(open(out_p)).get('complete'):
        print('already done'); return
    raw = rpath('raw', run_id, 'x')[:-2]
    R1.ensure_plugin_copy()
    run_dir = os.path.join(RUNS_DIR, run_id)
    repo = os.path.join(run_dir, 'repo')
    shutil.rmtree(run_dir, ignore_errors=True)
    os.makedirs(run_dir)
    sh(f'cp -cR "{TEMPLATES}/order-nx-ai" "{repo}"', check=True)
    br = f'feature/checkout-discount-{k}-a2'
    # template = baseline/order-nx-ai at a44aeec (old CI with the broken start-ci-run step): move to the current remote baseline
    sh(f'git remote add origin https://github.com/{CFG["LAB_REPO"]}.git && '
       f'git fetch -q --depth=1 origin +refs/heads/{BASE}:refs/remotes/origin/{BASE} && git reset -q --hard origin/{BASE}', cwd=repo, check=True)
    # the agent derives the PR base from the local branch name: the base must not be called `main`
    sh(f'git checkout -q -B {BASE} origin/{BASE} && git branch -q -D main && git branch -q -u origin/{BASE} {BASE}', cwd=repo, check=True)
    sh(f'git checkout -q -b {br} && '
       f'git config branch.{br}.gh-merge-base {BASE}', cwd=repo, check=True)
    task_file = os.path.join(LAB, 'tasks', 't4b.md')
    var = {'mcp': 'nx-minimal.json', 'plugin': True, 'label': 'Nx AI (with Nx Cloud)'}
    args, env, mode = R1.subject_cmd({'run_id': run_id}, var, task_file)
    env.pop('NX_NO_CLOUD', None)
    t0 = datetime.datetime.now(datetime.timezone.utc)
    cmd = f'{LAB}/harness/bin/timeout {CFG["RUN_TIMEOUT_MIN"]}m ' + ' '.join(args) + f' < /dev/null > "{raw}/stream.jsonl" 2> "{raw}/stderr.txt"'
    open(os.path.join(raw, 'command.txt'), 'w').write(cmd.replace(LAB, '$LAB_DIR') + '\n')
    code, _ = sh(cmd, cwd=repo, env=env)
    events = M.read_events(os.path.join(raw, 'stream.jsonl'))
    rec = {'run_id': run_id, 'started_at': t0.isoformat(), 'subject_exit': code, 'profile_mode': mode,
           **M.subject_metrics(events, repo)}
    # PRs created by the subject
    prs = E4.gh_json(f'pr list --repo {CFG["LAB_REPO"]} --state all --limit 20 --json number,headRefName,baseRefName,createdAt,url,state') or []
    mine = [p for p in prs if datetime.datetime.fromisoformat(p['createdAt'].replace('Z', '+00:00')) >= t0
            and p['headRefName'] == br]
    rec['prs'] = mine
    runs = []
    for p in mine:
        rs = E4.gh_json(f'run list --repo {CFG["LAB_REPO"]} --branch {p["headRefName"]} --limit 20 --json databaseId,status,conclusion,createdAt,updatedAt') or []
        runs += rs
        for _ in rs:
            E4.add_pipeline('exp4b', p['headRefName'])
    rec['ci_runs'] = sorted(runs, key=lambda r: r['createdAt'])
    rec['ci_run_count'] = len(runs)
    greens = [r for r in rec['ci_runs'] if r.get('conclusion') == 'success']
    if mine and greens:
        t_pr = min(datetime.datetime.fromisoformat(p['createdAt'].replace('Z', '+00:00')) for p in mine)
        t_green = datetime.datetime.fromisoformat(greens[-1]['updatedAt'].replace('Z', '+00:00'))
        rec['time_to_green_s'] = (t_green - t_pr).total_seconds()
        rec['time_start_to_green_s'] = (t_green - t0).total_seconds()
    rec['green'] = bool(greens) and (rec['ci_runs'][-1].get('conclusion') == 'success')
    fix_signals = [c for c in rec['bot_comments']] if 'bot_comments' in rec else []
    used_fix = any('update_self_healing_fix' in m['tool'] for m in rec['mcp_calls']) or \
        any('apply-locally' in c for c in rec['bash_commands'])
    rec['used_self_healing_fix'] = used_fix
    _, patch = sh(f'git diff origin/{BASE}...HEAD', cwd=repo)
    open(os.path.join(raw, 'patch.diff'), 'w').write(patch)
    rec['complete'] = True
    rec['finished_at'] = now_iso()
    json.dump(rec, open(out_p, 'w'), indent=2)
    M.write_transcript(run_id, {**rec, 'exp': 'exp4b', 'variant': 'B', 'variant_label': var['label'], 'baseline': 'order-nx-ai',
                                'task': 't4b', 'effort': CFG['SUBJECT_EFFORT'], 'status': 'VALID'},
                       events, rpath('transcripts', f'{run_id}.md'))
    sh('npx nx daemon --stop', cwd=repo, env={'NX_DAEMON': 'true'})
    shutil.rmtree(run_dir, ignore_errors=True)
    print(json.dumps({k: rec.get(k) for k in ('ci_run_count', 'time_to_green_s', 'green', 'used_self_healing_fix', 'prs')}, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]))
