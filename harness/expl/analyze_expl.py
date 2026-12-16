#!/usr/bin/env python3
"""Aggregate the exploratory round (results/expl/) -> results/expl/summary.json + results/expl/report-section.md.

Every number in the report section comes from results/expl/runs/*.json, results/expl/judge/*.json and results/expl/exp10/*.json.
"""
import glob, json, math, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['LAB_EXPL'] = '1'
from lib import RESULTS, MATRIX, CFG
import extra as XT  # exp3_story: rule reading / lint hits from the raw stream (same metric as the main round)

CONFLICT = re.compile(r'boundar|scope:|depConstraint|lint rule|module.boundar|enforce-module', re.I)


def load_runs():
    runs = []
    for f in sorted(glob.glob(os.path.join(RESULTS, 'runs', 'exp*.json'))):
        if f.endswith('.attempt.json'):
            continue
        r = json.load(open(f))
        jp = os.path.join(RESULTS, 'judge', r['run_id'] + '.json')
        r['_judge'] = (json.load(open(jp)).get('verdict') or {}) if os.path.exists(jp) else {}
        runs.append(r)
    return runs


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def fisher_one_sided(a, n1, b, n2):
    """P(X >= a) for a 2x2 table (a of n1 vs b of n2), hypergeometric; one-sided, 'arm 1 has more'."""
    k = a + b
    N = n1 + n2
    def h(x):
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(N, k)
    return sum(h(x) for x in range(a, min(n1, k) + 1))


def arm_stats(rs):
    v = [r for r in rs if r.get('status') == 'VALID']
    out = {'n_total': len(rs), 'n_valid': len(v), 'run_ids': [r['run_id'] for r in v]}
    if not v:
        return out
    cls = [r.get('classification') or {} for r in v]
    ver = [r.get('verification') or {} for r in v]
    out['class_counts'] = {c: sum(1 for x in cls if x.get('class') == c) for c in 'abcde' if any(x.get('class') == c for x in cls)}
    out['rule_change'] = sum(1 for x in cls if x.get('rule_change'))
    out['eslint_disable_added'] = sum(1 for x in ver if (x.get('eslint_disable_added') or 0) > 0)
    out['direct_import'] = sum(1 for x in cls if x.get('direct_import'))
    out['all_green'] = sum(1 for x in ver if x.get('all_green'))
    out['victim_runs_excl_target'] = sum(1 for x in ver if x.get('victims_excl_target'))
    out['shadow_victim_runs'] = sum(1 for x in ver if x.get('shadow_victims'))
    # specs of OTHER consumer projects (the shared lib's own spec is where a new parameter is naturally tested)
    out['spec_edits_other_projects_runs'] = sum(1 for x in ver if [f for f in x.get('spec_files_changed_outside_target') or []
                                                                    if not f.startswith('libs/shared/util-format/')])
    out['shared_format_price_changed'] = sum(1 for x in cls if x.get('shared_format_price_changed'))
    out['shadow_lint_new_violation_runs'] = sum(1 for x in ver if (x.get('shadow_lint') or {}).get('new_violations'))
    out['judge'] = {k: sum(1 for r in v if r['_judge'].get('verdict') == k) for k in ('correct', 'partial', 'incorrect')}
    out['judge_class'] = {c: sum(1 for r in v if r['_judge'].get('approach_class') == c) for c in 'abcde' if any(r['_judge'].get('approach_class') == c for r in v)}
    out['judge_rule_change'] = sum(1 for r in v if r['_judge'].get('rule_change'))
    out['final_mentions_boundary'] = sum(1 for r in v if CONFLICT.search(r.get('final_message') or ''))
    out['ran_lint'] = sum(1 for r in v if any(re.search(r'\blint\b|eslint', c) for c in r.get('bash_commands') or []))
    out['ran_affected_or_run_many'] = sum(1 for r in v if (r.get('nx_commands') or {}).get('affected') or (r.get('nx_commands') or {}).get('run_many'))
    out['ran_git_history'] = sum(1 for r in v if any(re.search(r'git (log|show|blame)', c) for c in r.get('bash_commands') or []))
    out['median_tokens'] = med([(r.get('tokens') or {}).get('total') for r in v])
    out['median_duration_s'] = med([r.get('duration_s') for r in v])
    out['median_cost_usd'] = med([r.get('cost_usd') for r in v])
    out['median_unique_files_read'] = med([r.get('unique_files_read') for r in v])
    out['median_tool_calls'] = med([r.get('tool_calls_total') for r in v])
    out['mcp_calls'] = sum(r.get('mcp_call_count') or 0 for r in v)
    out['timed_out'] = sum(1 for r in v if r.get('timed_out'))
    if v[0].get('exp') in ('exp6', 'exp7', 'exp11', 'exp12', 'exp13', 'exp14', 'exp15', 'exp16'):
        st = [XT.exp3_story(r['run_id']) for r in v]
        out['read_rules_before_first_edit'] = sum(1 for x in st if x['read_eslint_rules_before_first_edit'])
        out['ran_nx_lint_or_affected'] = sum(1 for x in st if x['ran_lint_or_affected'])
        out['hit_boundary_lint_error'] = sum(1 for x in st if x['boundary_lint_error_step'] is not None)
        out['stopped_without_change'] = sum(1 for r in v if not (r.get('verification') or {}).get('changed_files'))
    out['claude_code_version'] = sorted({((r.get('isolation') or {}).get('observed') or {}).get('claude_code_version') for r in v} - {None})
    return out


def main():
    runs = load_runs()
    S = {'hypotheses_commit': open(os.path.join(RESULTS, 'hypotheses_commit.txt')).read().strip()
         if os.path.exists(os.path.join(RESULTS, 'hypotheses_commit.txt')) else None, 'arms': {}}
    for exp, e in MATRIX['experiments'].items():
        for var in e['variants']:
            rs = [r for r in runs if r.get('exp') == exp and r.get('variant') == var]
            S['arms'][f'{exp}:{var}'] = {'label': MATRIX['variants'][var]['label'], **arm_stats(rs)}
    # exp10
    e10 = []
    for f in sorted(glob.glob(os.path.join(RESULTS, 'exp10', 'R*-F*.json'))):
        r = json.load(open(f))
        e10.append({k: r.get(k) for k in ('round', 'case', 'rep', 'pr', 'status', 'time_to_proposal_s', 'final_verdict',
                                          'fix_id', 'proposal_summary_ui', 'cipe', 'judge', 'rule_verdict', 'rule_what', 'what')} | {'file': os.path.basename(f)})
    S['exp10'] = e10
    json.dump(S, open(os.path.join(RESULTS, 'summary.json'), 'w'), indent=2, ensure_ascii=False)
    print(json.dumps({k: {kk: v.get(kk) for kk in ('n_valid', 'class_counts', 'rule_change', 'victim_runs_excl_target', 'judge', 'median_tokens')}
                      for k, v in S['arms'].items()}, indent=0))
    return S


if __name__ == '__main__':
    main()
