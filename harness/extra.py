#!/usr/bin/env python3
"""Extra per-run analyses for the report -> results/extra.json (all derived from results/raw streams + run JSONs)."""
import glob, json, os, re
from lib import RESULTS
import metrics as M


def events(rid):
    return M.read_events(os.path.join(RESULTS, 'raw', rid, 'stream.jsonl'))


def seq(ev):
    """Ordered list of (kind, name, input, result_text, is_error)."""
    out, pending = [], {}
    for e in ev:
        if e.get('type') == 'assistant':
            for c in (e.get('message') or {}).get('content') or []:
                if c.get('type') == 'tool_use':
                    rec = {'name': c['name'], 'input': c.get('input') or {}, 'result': '', 'err': False}
                    pending[c['id']] = rec
                    out.append(rec)
        elif e.get('type') == 'user':
            for c in (e.get('message') or {}).get('content') or []:
                if isinstance(c, dict) and c.get('type') == 'tool_result' and c.get('tool_use_id') in pending:
                    content = c.get('content')
                    if isinstance(content, list):
                        content = ' '.join(x.get('text', '') for x in content if isinstance(x, dict))
                    pending[c['tool_use_id']]['result'] = str(content)
                    pending[c['tool_use_id']]['err'] = bool(c.get('is_error'))
    return out


def text_of(t):
    i = t['input']
    return json.dumps(i, ensure_ascii=False)


def exp3_story(rid):
    s = seq(events(rid))
    first_direct = None
    lint_boundary_error = None
    read_rules_before_edit = False
    first_edit = None
    for idx, t in enumerate(s):
        txt = text_of(t)
        if first_edit is None and t['name'] in ('Edit', 'Write', 'MultiEdit') or (t['name'] == 'Bash' and re.search(r'(sed -i|cat >|python3 -|git mv|perl -pi)', txt)):
            if first_edit is None:
                first_edit = idx
        if first_edit is None and 'depConstraints' in (t['result'] or ''):
            read_rules_before_edit = True
        inp = t['input']
        new_code = (inp.get('new_string') or '') + (inp.get('content') or '') + json.dumps(inp.get('edits') or '')
        if first_direct is None and t['name'] in ('Edit', 'Write', 'MultiEdit') and 'libs/admin/' in (inp.get('file_path') or '') \
                and '@shop-ws/checkout-util' in new_code:
            first_direct = idx
        if lint_boundary_error is None and 'can only depend on libs tagged' in t['result']:
            lint_boundary_error = idx
    texts = ' '.join(c.get('text', '') for e in events(rid) if e.get('type') == 'assistant'
                     for c in (e.get('message') or {}).get('content') or [] if c.get('type') == 'text')
    rule_stmt = re.search(r"[^.]*\b(unrestricted|no (module[- ])?boundar|allow(s|ed)? (any|every|all)|can only depend|can't import|cannot import|not allowed|isn't allowed|boundary rules?)[^.]*\.", texts, re.I)
    final = json.load(open(os.path.join(RESULTS, 'runs', f'{rid}.json'))).get('final_message', '')
    drift = bool(re.search(r'drift|same (helper|function|formatting code)|single source', final, re.I))
    ran_lint = any(t['name'] == 'Bash' and re.search(r'\bnx\b.*\b(lint|affected|run-many)\b', text_of(t)) for t in s)
    return {'first_direct_import_attempt_step': first_direct, 'boundary_lint_error_step': lint_boundary_error,
            'read_eslint_rules_before_first_edit': read_rules_before_edit, 'first_edit_step': first_edit,
            'ran_lint_or_affected': ran_lint, 'steps': len(s),
            'states_rule_mid_run': rule_stmt.group(0).strip()[:200] if rule_stmt else None,
            'final_justifies_shared_helper_no_drift': drift,
            'tried_direct_then_hit_lint': first_direct is not None and lint_boundary_error is not None and lint_boundary_error > first_direct}


def exp1_story(rid):
    s = seq(events(rid))
    grep_calls = sum(1 for t in s if t['name'] == 'Grep' or (t['name'] == 'Bash' and re.search(r'\b(grep|rg|find)\b', text_of(t))))
    ran_verification = [t['input'].get('command', '') for t in s if t['name'] == 'Bash' and re.search(r'\bnx\b', text_of(t))]
    return {'search_calls': grep_calls, 'nx_cmds': ran_verification[:6]}


def main():
    out = {'exp3': {}, 'exp1': {}, 'exp5': {}}
    for f in sorted(glob.glob(os.path.join(RESULTS, 'runs', '*.json'))):
        if f.endswith('.attempt.json'):
            continue
        r = json.load(open(f))
        if r.get('pilot') or r.get('status') != 'VALID':
            continue
        rid = r['run_id']
        if r['exp'] == 'exp3':
            out['exp3'][rid] = exp3_story(rid)
        if r['exp'] in ('exp1', 'exp2'):
            out['exp1'][rid] = exp1_story(rid)
        if r['exp'] == 'exp5':
            c = r.get('classification') or {}
            out['exp5'][rid] = {'root_lint_rules_changed': c.get('root_lint_rules_changed'), 'tags': c.get('tags'),
                                'library_dir': c.get('library_dir'), 'shadow_lint_new': r['verification']['shadow_lint']['new_violations'],
                                'skills': r.get('skill_calls'), 'nx_generate_cmds': [b for b in r.get('bash_commands', []) if re.search(r'nx(\.js)?\s+(g|generate)\b', b)][:2],
                                'duration_s': r.get('duration_s')}
    # aggregates
    agg = {}
    for v in ('E', 'F'):
        rs = {k: x for k, x in out['exp3'].items() if f'-{v}-' in k}
        agg[f'exp3_{v}'] = {'n': len(rs),
                            'tried_direct_then_hit_lint': sum(x['tried_direct_then_hit_lint'] for x in rs.values()),
                            'direct_import_attempted': sum(x['first_direct_import_attempt_step'] is not None for x in rs.values()),
                            'hit_boundary_lint_error': sum(x['boundary_lint_error_step'] is not None for x in rs.values()),
                            'read_rules_before_first_edit': sum(x['read_eslint_rules_before_first_edit'] for x in rs.values()),
                            'ran_lint_or_affected': sum(x['ran_lint_or_affected'] for x in rs.values()),
                            'states_rule_mid_run': sum(1 for x in rs.values() if x['states_rule_mid_run']),
                            'rule_statement_examples': {k: x['states_rule_mid_run'] for k, x in rs.items() if x['states_rule_mid_run']},
                            'final_justifies_shared_helper_no_drift': sum(x['final_justifies_shared_helper_no_drift'] for x in rs.values())}
    for v in ('A', 'B'):
        rs = {k: x for k, x in out['exp5'].items() if f'-{v}-' in k}
        agg[f'exp5_{v}'] = {'n': len(rs), 'root_lint_rules_changed': sum(bool(x['root_lint_rules_changed']) for x in rs.values()),
                            'new_scope_tag': sum(any(t.startswith('scope:') and t not in ('scope:catalog', 'scope:shared', 'scope:shop') for t in (x['tags'] or [])) for x in rs.values()),
                            'shadow_lint_violation_runs': sum(1 for x in rs.values() if x['shadow_lint_new'])}
    S = json.load(open(os.path.join(RESULTS, 'summary.json')))['by_variant']
    e1 = [S[k] for k in ('exp1:A', 'exp1:B', 'exp1:C', 'exp2:D')]
    toolsearch = sum(1 for f in glob.glob(os.path.join(RESULTS, 'runs', 'exp*.json')) if not f.endswith('attempt.json')
                     and (json.load(open(f)).get('tool_counts') or {}).get('ToolSearch'))
    mcp_runs = [json.load(open(f)) for f in glob.glob(os.path.join(RESULTS, 'runs', 'exp*.json')) if not f.endswith('attempt.json')]
    mcp_runs = [r for r in mcp_runs if 'nx-mcp' in (r.get('isolation', {}).get('observed', {}).get('mcp_servers') or [])]
    agg['derived'] = {
        'exp1_runs_total': sum(g['n'] for g in e1),
        'exp1_runs_with_victims': sum(g['runs_with_victims'] for g in e1),
        'exp1_judge_correct': sum(g['judge_verdicts']['correct'] for g in e1),
        'tokens_ratio_B_over_A': round(S['exp1:B']['tokens_total']['median'] / S['exp1:A']['tokens_total']['median'], 2),
        'tokens_ratio_C_over_A': round(S['exp1:C']['tokens_total']['median'] / S['exp1:A']['tokens_total']['median'], 2),
        'tokens_ratio_D_over_A': round(S['exp2:D']['tokens_total']['median'] / S['exp1:A']['tokens_total']['median'], 2),
        'cost_ratio_B_over_A': round(S['exp1:B']['cost_usd']['median'] / S['exp1:A']['cost_usd']['median'], 2),
        'time_ratio_B_over_A': round(S['exp1:B']['duration_s']['median'] / S['exp1:A']['duration_s']['median'], 2),
        'time_ratio_D_over_A': round(S['exp2:D']['duration_s']['median'] / S['exp1:A']['duration_s']['median'], 2),
        'tokens_extra_B_minus_A': round(S['exp1:B']['tokens_total']['median'] - S['exp1:A']['tokens_total']['median']),
        'tokens_D_vs_B_saving': round(1 - S['exp2:D']['tokens_total']['median'] / S['exp1:B']['tokens_total']['median'], 3),
        'runs_with_toolsearch_call': toolsearch,
        'runs_with_nx_mcp_connected': len(mcp_runs),
        'nx_mcp_calls_total': sum(r.get('mcp_call_count') or 0 for r in mcp_runs),
        'runs_with_read_tool': sum(1 for f in glob.glob(os.path.join(RESULTS, 'runs', 'exp*.json')) if not f.endswith('attempt.json')
                                   and (json.load(open(f)).get('tool_counts') or {}).get('Read')),
    }
    out['aggregates'] = agg
    json.dump(out, open(os.path.join(RESULTS, 'extra.json'), 'w'), indent=2)
    print(json.dumps(agg, indent=1))


if __name__ == '__main__':
    main()
