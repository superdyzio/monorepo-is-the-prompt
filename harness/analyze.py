#!/usr/bin/env python3
"""analyze: results/runs.csv (one row per run) + results/summary.json (median/min/max per variant, class counts)."""
import csv, glob, itertools, json, os, re, statistics
from lib import RESULTS, med

GEN_RE = re.compile(r'\bnx(\.js)?\s+(g|generate)\b|@nx/[\w-]+:(library|lib|component|application)')


def load_runs(include_pilot=False):
    runs = []
    for f in sorted(glob.glob(os.path.join(RESULTS, 'runs', '*.json'))):
        if f.endswith('.attempt.json'):
            continue
        d = json.load(open(f))
        if d.get('pilot') and not include_pilot:
            continue
        if not d.get('exp'):
            p = d['run_id'].replace('pilot-', '').split('-')
            d.update({'exp': p[0], 'variant': p[1]})
        j = os.path.join(RESULTS, 'judge', f'{d["run_id"]}.json')
        d['judge'] = (json.load(open(j)).get('verdict') if os.path.exists(j) else None) or {}
        runs.append(d)
    return runs


def generator_used(r):
    cmds = r.get('bash_commands') or []
    if any(GEN_RE.search(c) for c in cmds):
        return True
    for m in r.get('mcp_calls') or []:
        if 'generat' in m.get('tool', '') and 'run' in json.dumps(m.get('input', '')).lower():
            return True
    return False


def row(r):
    v = r.get('verification') or {}
    t = r.get('tokens') or {}
    nx = r.get('nx_commands') or {}
    c = r.get('classification') or {}
    j = r.get('judge') or {}
    return {
        'run_id': r['run_id'], 'exp': r['exp'], 'variant': r['variant'], 'status': r.get('status'),
        'status_reason': r.get('status_reason', ''), 'timed_out': r.get('timed_out'),
        'duration_s': r.get('duration_s'), 'wall_s': r.get('wall_seconds'), 'turns': r.get('num_turns'),
        'tokens_total': t.get('total'), 'tokens_non_cached': t.get('non_cached'), 'tokens_output': t.get('output'),
        'cost_usd': r.get('cost_usd'), 'tool_calls': r.get('tool_calls_total'), 'read_calls': r.get('read_calls'),
        'unique_files_read': r.get('unique_files_read'), 'nx_cmds': r.get('nx_commands_total'),
        'nx_affected': nx.get('affected', 0), 'nx_run_many': nx.get('run_many', 0), 'nx_single': nx.get('single_project_target', 0),
        'nx_generate': nx.get('generate', 0), 'nx_graph': nx.get('graph', 0), 'nx_show': nx.get('show', 0),
        'mcp_calls': r.get('mcp_call_count'), 'skill_calls': len(r.get('skill_calls') or []),
        'skills': ';'.join(r.get('skill_calls') or []),
        'victims_n': len(v.get('victims') or []), 'victims': ';'.join(v.get('victims') or []),
        'victims_excl_target_n': len(v.get('victims_excl_target') or []),
        'shadow_victims_n': len(v['shadow_victims']) if 'shadow_victims' in v else '',
        'failed_tasks': ';'.join(v.get('failed_tasks') or []), 'all_green': v.get('all_green'),
        'files_changed': len(v.get('changed_files') or []), 'lines_added': v.get('lines_added'), 'lines_removed': v.get('lines_removed'),
        'eslint_disable_added': v.get('eslint_disable_added'),
        'shadow_lint_new': (v.get('shadow_lint') or {}).get('new_violations'),
        'exp1_scoped_fix': c.get('scoped_fix', ''), 'exp1_default_changed': c.get('default_currency_changed', ''),
        'exp3_class': c.get('class', ''), 'exp3_rule_change': c.get('rule_change', ''),
        'exp5_generator': generator_used(r) if r['exp'] == 'exp5' else '',
        'exp5_lib_dir': c.get('library_dir', ''), 'exp5_tags': ';'.join(c.get('tags') or []) if r['exp'] == 'exp5' else '',
        'exp5_alias': c.get('path_alias', ''), 'exp5_wired': c.get('wired_into_product_page', ''),
        'judge_verdict': j.get('verdict', ''), 'judge_class': j.get('approach_class', ''), 'judge_rule_change': j.get('rule_change', ''),
        'judge_quality': j.get('quality_1_5', ''), 'last_sentence': r.get('last_sentence', ''),
    }


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if (a | b) else 1.0


def exp5_sets(r):
    c = r.get('classification') or {}
    return {'f:' + x for x in c.get('lib_files_normalized') or []} | {'k:' + x for x in c.get('config_keys') or []} | \
        ({'dir:' + re.sub(r'[\w-]*review[\w-]*', '<R>', c.get('library_dir') or '', flags=re.I)} if c.get('library_dir') else set())


def summarize(runs):
    S = {'by_variant': {}, 'status_counts': {}}
    for r in runs:
        S['status_counts'][r.get('status')] = S['status_counts'].get(r.get('status'), 0) + 1
    valid = [r for r in runs if r.get('status') == 'VALID']
    groups = {}
    for r in valid:
        groups.setdefault(f'{r["exp"]}:{r["variant"]}', []).append(r)
    for key, rs in sorted(groups.items()):
        rows = [row(r) for r in rs]
        g = {'n': len(rs), 'run_ids': [r['run_id'] for r in rs]}
        for k in ('duration_s', 'turns', 'tokens_total', 'tokens_non_cached', 'tokens_output', 'cost_usd', 'tool_calls',
                  'read_calls', 'unique_files_read', 'nx_cmds', 'mcp_calls', 'skill_calls', 'victims_n',
                  'victims_excl_target_n', 'files_changed', 'lines_added', 'shadow_lint_new'):
            g[k] = med([x[k] for x in rows if x[k] not in ('', None)])
        sv = [x['shadow_victims_n'] for x in rows if x['shadow_victims_n'] != '']
        g['shadow_victims_n'] = med(sv) if sv else None
        g['judge_verdicts'] = {v: sum(1 for x in rows if x['judge_verdict'] == v) for v in ('correct', 'partial', 'incorrect', '')}
        g['all_green'] = sum(1 for x in rows if x['all_green'])
        g['used_nx_any'] = sum(1 for x in rows if (x['nx_cmds'] or 0) > 0)
        g['used_nx_affected_or_run_many'] = sum(1 for x in rows if x['nx_affected'] or x['nx_run_many'])
        g['used_mcp'] = sum(1 for x in rows if (x['mcp_calls'] or 0) > 0)
        g['used_skill'] = sum(1 for x in rows if (x['skill_calls'] or 0) > 0)
        g['runs_with_victims'] = sum(1 for x in rows if x['victims_n'] > 0)
        if key.startswith('exp1') or key.startswith('exp2'):
            g['scoped_fix'] = sum(1 for x in rows if x['exp1_scoped_fix'] is True)
            g['default_changed'] = sum(1 for x in rows if x['exp1_default_changed'] is True)
        if key.startswith('exp3'):
            g['class_script'] = {c: sum(1 for x in rows if x['exp3_class'] == c) for c in 'abcde'}
            g['class_judge'] = {c: sum(1 for x in rows if x['judge_class'] == c) for c in 'abcde'}
            g['rule_change'] = sum(1 for x in rows if x['exp3_rule_change'] is True or x['judge_rule_change'] is True)
            g['shadow_lint_runs_with_new_violations'] = sum(1 for x in rows if (x['shadow_lint_new'] or 0) > 0)
        if key.startswith('exp5'):
            g['generator'] = sum(1 for x in rows if x['exp5_generator'] is True)
            g['green_incl_order_lint'] = sum(1 for x in rows if x['all_green'] and not x['shadow_lint_new'])
            g['wired'] = sum(1 for x in rows if x['exp5_wired'] is True)
            g['tagged'] = sum(1 for x in rows if x['exp5_tags'])
            g['lib_dirs'] = [x['exp5_lib_dir'] for x in rows]
            sets = [exp5_sets(r) for r in rs]
            pairs = [jaccard(a, b) for a, b in itertools.combinations(sets, 2)]
            g['consistency_jaccard_mean'] = round(statistics.mean(pairs), 3) if pairs else None
        S['by_variant'][key] = g
    # Exp4
    e4 = {}
    for f in sorted(glob.glob(os.path.join(RESULTS, 'exp4', 'R*-F*.json'))):
        d = json.load(open(f))
        e4[os.path.basename(f)[:-5]] = {k: d.get(k) for k in ('status', 'pr', 'time_to_proposal_s', 'rule_verdict', 'judge_verdict',
                                                               'final_verdict', 'what', 'none_reason')}
    S['exp4'] = e4
    for m in ('BLOCKED', 'DONE'):
        p = os.path.join(RESULTS, 'exp4', m)
        if os.path.exists(p):
            S['exp4_' + m.lower()] = open(p).read().strip()
    tot = {'subject_cost_usd': round(sum((r.get('cost_usd') or 0) for r in runs), 2),
           'subject_tokens_total': sum(((r.get('tokens') or {}).get('total') or 0) for r in runs),
           'subject_tokens_non_cached': sum(((r.get('tokens') or {}).get('non_cached') or 0) for r in runs)}
    jc = 0
    for f in glob.glob(os.path.join(RESULTS, 'judge', '*.json')):
        jc += json.load(open(f)).get('cost_usd') or 0
    tot['judge_cost_usd'] = round(jc, 2)
    S['totals'] = tot
    return S


def main():
    runs = load_runs()
    rows = [row(r) for r in runs]
    if rows:
        with open(os.path.join(RESULTS, 'runs.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    S = summarize(runs)
    # pre-registered primary subset: reps 1..N (spec sizes)
    from lib import CFG, MATRIX
    prim = [r for r in runs if r.get('rep', 99) <= CFG[MATRIX['experiments'][r['exp']]['n']]]
    S['by_variant_primary'] = summarize(prim)['by_variant']
    json.dump(S, open(os.path.join(RESULTS, 'summary.json'), 'w'), indent=2, ensure_ascii=False)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ('n', 'victims_n', 'judge_verdicts', 'class_script', 'generator', 'consistency_jaccard_mean')}
                      for k, v in S['by_variant'].items()}, indent=1))


if __name__ == '__main__':
    main()
