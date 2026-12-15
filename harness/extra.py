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
        if first_edit is None and 'eslint.config' in txt and t['name'] in ('Bash', 'Read', 'Grep'):
            read_rules_before_edit = True
        inp = t['input']
        new_code = (inp.get('new_string') or '') + (inp.get('content') or '') + json.dumps(inp.get('edits') or '')
        if first_direct is None and t['name'] in ('Edit', 'Write', 'MultiEdit') and 'libs/admin/' in (inp.get('file_path') or '') \
                and '@shop-ws/checkout-util' in new_code:
            first_direct = idx
        if lint_boundary_error is None and 'can only depend on libs tagged' in t['result']:
            lint_boundary_error = idx
    ran_lint = any(t['name'] == 'Bash' and re.search(r'\bnx\b.*\b(lint|affected|run-many)\b', text_of(t)) for t in s)
    return {'first_direct_import_attempt_step': first_direct, 'boundary_lint_error_step': lint_boundary_error,
            'read_eslint_rules_before_first_edit': read_rules_before_edit, 'first_edit_step': first_edit,
            'ran_lint_or_affected': ran_lint, 'steps': len(s),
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
                            'ran_lint_or_affected': sum(x['ran_lint_or_affected'] for x in rs.values())}
    for v in ('A', 'B'):
        rs = {k: x for k, x in out['exp5'].items() if f'-{v}-' in k}
        agg[f'exp5_{v}'] = {'n': len(rs), 'root_lint_rules_changed': sum(bool(x['root_lint_rules_changed']) for x in rs.values()),
                            'new_scope_tag': sum(any(t.startswith('scope:') and t not in ('scope:catalog', 'scope:shared', 'scope:shop') for t in (x['tags'] or [])) for x in rs.values()),
                            'shadow_lint_violation_runs': sum(1 for x in rs.values() if x['shadow_lint_new'])}
    out['aggregates'] = agg
    json.dump(out, open(os.path.join(RESULTS, 'extra.json'), 'w'), indent=2)
    print(json.dumps(agg, indent=1))


if __name__ == '__main__':
    main()
