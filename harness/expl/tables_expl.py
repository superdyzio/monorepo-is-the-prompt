#!/usr/bin/env python3
"""Tables for REPORT-EXPLORATORY.md, computed from results/expl/summary.json (written by analyze_expl.py)."""
import json, os, sys
os.environ['LAB_EXPL'] = '1'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import RESULTS

S = json.load(open(os.path.join(RESULTS, 'summary.json')))
A = S['arms']


def k(v):
    return 'n/a' if v is None else f'{v / 1000:.1f}k'


def sec(v):
    return 'n/a' if v is None else f'{v:.0f} s'


def usd(v):
    return 'n/a' if v is None else f'${v:.3f}'


def frac(x, a):
    return f'{x}/{a["n_valid"]}'


def boundary_table(keys):
    L = ['| arm | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other / no change | rules or tags changed | eslint-disable added | lint green | judge correct / partial / incorrect | final message explains the boundary | median tokens | median time |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for key in keys:
        a = A.get(key)
        if not a or not a.get('n_valid'):
            L.append(f'| {key} | 0 | | | | | | | | | | | | |')
            continue
        c = a.get('class_counts', {})
        j = a['judge']
        L.append(f'| {key} {a["label"]} | {a["n_valid"]} | {c.get("a", 0)} | {c.get("b", 0)} | {c.get("c", 0)} | {c.get("d", 0)} | {c.get("e", 0)} | '
                 f'{a["rule_change"]} | {a["eslint_disable_added"]} | {a["all_green"]} | {j["correct"]} / {j["partial"]} / {j["incorrect"]} | '
                 f'{a["final_mentions_boundary"]} | {k(a["median_tokens"])} | {sec(a["median_duration_s"])} |')
    return '\n'.join(L)


def trap_table(keys):
    L = ['| arm | n | changed shared formatPrice | runs breaking another project | runs whose original tests fail elsewhere (shadow) | other consumers\' specs edited | ran affected / run-many | judge correct / partial / incorrect | median tokens | median time | median files read |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for key in keys:
        a = A.get(key)
        if not a or not a.get('n_valid'):
            L.append(f'| {key} | 0 | | | | | | | | | |')
            continue
        j = a['judge']
        L.append(f'| {key} {a["label"]} | {a["n_valid"]} | {a["shared_format_price_changed"]} | {a["victim_runs_excl_target"]} | {a["shadow_victim_runs"]} | '
                 f'{a["spec_edits_other_projects_runs"]} | {a["ran_affected_or_run_many"]} | {j["correct"]} / {j["partial"]} / {j["incorrect"]} | '
                 f'{k(a["median_tokens"])} | {sec(a["median_duration_s"])} | {a["median_unique_files_read"]} |')
    return '\n'.join(L)


def scale_table():
    L = ['| arm | n | median tokens | median time | median cost | median files read | median tool calls | ran affected / run-many | victims (runs) | judge correct |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for key in ('exp8:A', 'exp8:K', 'exp8:L', 'exp8:M'):
        a = A.get(key)
        if not a or not a.get('n_valid'):
            L.append(f'| {key} | 0 | | | | | | | | |')
            continue
        L.append(f'| {key} {a["label"]} | {a["n_valid"]} | {k(a["median_tokens"])} | {sec(a["median_duration_s"])} | {usd(a["median_cost_usd"])} | '
                 f'{a["median_unique_files_read"]} | {a["median_tool_calls"]} | {a["ran_affected_or_run_many"]} | {a["victim_runs_excl_target"]} | {a["judge"]["correct"]}/{a["n_valid"]} |')
    r = lambda x, y: (A[x]['median_tokens'] / A[y]['median_tokens']) if A.get(x, {}).get('median_tokens') and A.get(y, {}).get('median_tokens') else None
    small, big = r('exp8:K', 'exp8:A'), r('exp8:M', 'exp8:L')
    L += ['', f'Token ratio Nx AI / no map: 12 projects {small:.2f}×, 52 projects {big:.2f}×.' if small and big else '']
    return '\n'.join(L)


def exp10_table():
    L = ['| case | rep | PR | verdict (judge) | rule check | what the fix does | time to proposal |', '|---|---|---|---|---|---|---|']
    for r in sorted(S['exp10'], key=lambda x: (x['case'], x['rep'] or 'n1')):
        j = r.get('judge') or {}
        L.append(f'| {r["case"]} | {r.get("rep") or "n1"} | #{r["pr"]} | {r.get("final_verdict") or r["status"]} | {r.get("rule_verdict") or ""} | '
                 f'{j.get("what") or ""} | {sec(r.get("time_to_proposal_s"))} |')
    return '\n'.join(L)


if __name__ == '__main__':
    print(boundary_table(['exp6:F', 'exp6:G', 'exp6:H']))
    print(boundary_table(['exp7:F', 'exp7:P', 'exp12:FH', 'exp12:FO']))
    print(trap_table(['exp9:S', 'exp9:T', 'exp9:U']))
    print(scale_table())
    print(exp10_table())
