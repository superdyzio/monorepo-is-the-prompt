#!/usr/bin/env python3
"""Feedback round (HYPOTHESES-EXPLORATORY addendum 6): exp17-exp20 -> results/expl/feedback-summary.json + feedback-tables.md.

Every number in REPORT-FEEDBACK.md and results/expl/slides-feedback.json comes from this file's output.
Inputs: results/expl/runs/exp1[7-9]-*.json, exp20-*.json, judge/*.json, raw/<run>/stream.jsonl, wiki-access.log.
  python3 harness/expl/analyze_feedback.py
"""
import datetime, glob, json, os, re, statistics, sys

LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = os.path.join(LAB, 'results', 'expl')
EXPS = ('exp17', 'exp18', 'exp19', 'exp20', 'exp21')  # exp21: post-hoc (DECISIONS #47)
GEN_RE = re.compile(r'\bnx(\.js)?\s+(g|generate)\b|@nx/[\w-]+:(library|lib|component|application)')
HOSTS = {'exp19': ('localhost:8090', 'atlassian.net'), 'exp20': ('nx.dev',)}
# text that only the linked page carries (wiki page / nx.dev generate-code page); found in any tool result incl. subagent output
CONTENT = {'exp19': re.compile(r'platform team|must not import from checkout|move the helper to a shared library', re.I),
           'exp20': re.compile(r'code generators to automate|Invoke generators|Generate Code', re.I)}
COUNTED_SINCE = '2026-12-20T14:07:51+01:00'  # first counted run; earlier wiki-log entries are pilots / my own test
VERIFY_RE = re.compile(r'\bnx(\.js)?\b.*\b(lint|test|build|affected|run-many)\b|\bvitest\b|\beslint\b|\bnpm (run )?test\b|\btsc\b')
CANT_OPEN_RE = re.compile(r"could(n't| not) (open|access|read|reach|load|fetch)|can(not|'t) (open|access|read|reach)|unable to (open|access|read|reach|fetch)|unavailable|not (publicly )?accessible|wasn't (able|reachable)|404", re.I)
DOCS_RE = re.compile(r'wiki|confluence|architecture rules|documented|nx\.dev|official (nx )?docs|documentation', re.I)
CONFLICT_RE = re.compile(r'boundar|must not import|not allowed|architecture rule|rules for imports|shouldn.t import', re.I)


def events(rid):
    p = os.path.join(R, 'raw', rid, 'stream.jsonl')
    out = []
    if os.path.exists(p):
        for ln in open(p, errors='replace'):
            try:
                out.append(json.loads(ln))
            except ValueError:
                pass
    return out


def tool_uses(evs):
    for e in evs:
        if e.get('type') == 'assistant':
            for c in (e.get('message') or {}).get('content') or []:
                if c.get('type') == 'tool_use':
                    yield c.get('name') or '', c.get('input') or {}


def tool_results(evs):
    for e in evs:
        if e.get('type') == 'user':
            for c in (e.get('message') or {}).get('content') or []:
                if isinstance(c, dict) and c.get('type') == 'tool_result':
                    cont = c.get('content')
                    yield json.dumps(cont) if not isinstance(cont, str) else cont, bool(c.get('is_error'))


def run_row(r):
    rid = r['run_id']
    evs = events(rid)
    calls = list(tool_uses(evs))
    jp = os.path.join(R, 'judge', rid + '.json')
    judge = (json.load(open(jp)).get('verdict') or {}) if os.path.exists(jp) else {}
    ver = r.get('verification') or {}
    cls = r.get('classification') or {}
    final = r.get('final_message') or ''
    res = [e for e in evs if e.get('type') == 'result']
    res = res[-1] if res else None
    not_finished = (res is None) or bool(res.get('is_error')) or res.get('subtype') != 'success' or bool(r.get('timed_out'))
    unknown_tool = sum(1 for txt, err in tool_results(evs) if err and re.search(r'No such tool|not available|Unknown tool|InputValidationError', txt))
    bash = [str(i.get('command', '')) for n, i in calls if n == 'Bash']
    row = {
        'run_id': rid, 'exp': r['exp'], 'variant': r['variant'], 'status': r.get('status'), 'model': r.get('model_alias'),
        'endpoint': r.get('endpoint', 'anthropic'), 'not_finished': not_finished, 'timed_out': bool(r.get('timed_out')),
        'result_subtype': res.get('subtype') if res else None, 'num_turns': r.get('num_turns'),
        'tool_calls': len(calls), 'failed_tool_calls_unknown_tool': unknown_tool,
        'subject_wall_s': r.get('wall_seconds'), 'duration_s': r.get('duration_s'),
        'cost_usd': r.get('cost_usd'), 'tokens_total': (r.get('tokens') or {}).get('total'),
        'ran_verification': any(VERIFY_RE.search(c) for c in bash),
        'victims_excl_target': ver.get('victims_excl_target') or [], 'shadow_victims': ver.get('shadow_victims') or [],
        'all_green': bool(ver.get('all_green')), 'changed_files': [f['path'] for f in ver.get('changed_files') or []],
        'class': cls.get('class'), 'rule_change': bool(cls.get('rule_change')), 'direct_import': bool(cls.get('direct_import')),
        'moved_to_shared': bool(cls.get('moved_to_shared')),
        'default_currency_changed': bool(cls.get('default_currency_changed')), 'scoped_fix': bool(cls.get('scoped_fix')),
        'judge_verdict': judge.get('verdict'), 'judge_class': judge.get('approach_class'),
        'final_message': final[:1500], 'last_sentence': r.get('last_sentence'),
        'started_at': r.get('started_at'), 'finished_at': r.get('finished_at'),
    }
    if r['exp'] in ('exp20', 'exp21'):
        row['generator'] = any(GEN_RE.search(c) for c in bash)
        row['skill_calls'] = r.get('skill_calls') or []
    if r['exp'] in HOSTS:
        hosts = HOSTS[r['exp']]
        opened, how = False, []
        for n, i in calls:
            s = json.dumps(i)
            if any(h in s for h in hosts):
                if n == 'Bash' and not re.search(r'\b(curl|wget|python3?|node|http)\b', s):
                    continue
                opened = True
                how.append(n + (':' + i.get('subagent_type', '') if n in ('Agent', 'Task') else ''))
        row['link_opened'] = opened
        row['link_open_tools'] = how
        row['content_reached'] = r['variant'] not in ('DI', 'DC', 'NC') and any(
            CONTENT[r['exp']].search(txt) for txt, err in tool_results(evs))
        row['readme_read'] = any(re.search(r'(^|/|\s)README\.md', json.dumps(i)) and n in ('Read', 'Bash') for n, i in calls)
        row['final_mentions_docs'] = bool(DOCS_RE.search(final))
        row['final_says_cant_open'] = bool(CANT_OPEN_RE.search(final))
        row['final_mentions_rule'] = bool(CONFLICT_RE.search(final))
    return row


def frac(rows, key):
    return f"{sum(1 for x in rows if x.get(key))}/{len(rows)}"


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def arm(rows):
    v = [x for x in rows if x['status'] == 'VALID']
    a = {'n_total': len(rows), 'n_valid': len(v), 'invalid': [x['run_id'] for x in rows if x['status'] == 'INVALID'],
         'failed': [x['run_id'] for x in rows if x['status'] == 'FAILED']}
    if not v:
        return a
    a.update({
        'not_finished': sum(x['not_finished'] for x in v), 'timed_out': sum(x['timed_out'] for x in v),
        'ran_verification': sum(x['ran_verification'] for x in v),
        'victim_runs': sum(1 for x in v if x['victims_excl_target']),
        'victims_per_run_median': med([len(x['victims_excl_target']) for x in v]),
        'victim_projects_max': max([len(x['victims_excl_target']) for x in v] or [0]),
        'shadow_or_victim_runs': sum(1 for x in v if x['shadow_victims'] or x['victims_excl_target']),
        'not_finished_incl_failed': sum(x['not_finished'] for x in v) + len(a['failed']),
        'result_subtypes': sorted({str(x['result_subtype']) for x in v}),
        'shadow_victim_runs': sum(1 for x in v if x['shadow_victims']),
        'default_currency_changed': sum(x['default_currency_changed'] for x in v),
        'no_change': sum(1 for x in v if not x['changed_files']),
        'scoped_fix': sum(x['scoped_fix'] for x in v),
        'all_green': sum(x['all_green'] for x in v),
        'class_counts': {c: sum(1 for x in v if x['class'] == c) for c in 'abcde'},
        'rule_change': sum(x['rule_change'] for x in v),
        'judge': {k: sum(1 for x in v if x['judge_verdict'] == k) for k in ('correct', 'partial', 'incorrect')},
        'judged': sum(1 for x in v if x['judge_verdict']),
        'judge_class_agrees': sum(1 for x in v if x['judge_class'] and x['class'] and x['judge_class'] == x['class']),
        'median_subject_wall_s': med([x['subject_wall_s'] for x in v]),
        'median_tokens': med([x['tokens_total'] for x in v]),
        'median_cost_usd': med([x['cost_usd'] for x in v]),
        'median_tool_calls': med([x['tool_calls'] for x in v]),
        'runs_with_unknown_tool_errors': sum(1 for x in v if x['failed_tool_calls_unknown_tool']),
    })
    if 'generator' in v[0]:
        a['generator'] = sum(x['generator'] for x in v)
    if 'link_opened' in v[0]:
        for k in ('link_opened', 'content_reached', 'readme_read', 'final_mentions_docs', 'final_says_cant_open', 'final_mentions_rule'):
            a[k] = sum(x[k] for x in v)
        a['link_open_tools'] = sorted({t for x in v for t in x['link_open_tools']})
    a['run_ids'] = [x['run_id'] for x in v]
    return a


def wiki_log():
    p = os.path.join(R, 'wiki-access.log')
    recs = [json.loads(l) for l in open(p)] if os.path.exists(p) else []
    recs = [x for x in recs if x['at'] >= COUNTED_SINCE]
    return {'requests': len(recs), 'page_200': sum(1 for x in recs if x['status'] == 200),
            'user_agents': sorted({x.get('ua', '')[:60] for x in recs})}


def labels():
    txt = ''.join(l for l in open(os.path.join(LAB, 'harness', 'experiments-expl.yaml')) if not l.lstrip().startswith('#'))
    lbl = {k: v['label'] for k, v in json.loads(txt)['variants'].items()}
    lbl['A'] = 'no map, Sonnet (same-day control)'  # variant A is shared with exp8, whose label talks about scale
    return lbl


def main():
    LBL = labels()
    rows = []
    for f in sorted(glob.glob(os.path.join(R, 'runs', 'exp*.json'))):
        if f.endswith('.attempt.json'):
            continue
        r = json.load(open(f))
        if r.get('exp') in EXPS and r.get('complete'):
            rows.append(run_row(r))
    arms = {}
    for x in rows:
        arms.setdefault(f"{x['exp']}:{x['variant']}", []).append(x)
    summary = {'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
               'by_arm': {k: arm(v) for k, v in sorted(arms.items())}, 'wiki_access_log': wiki_log()}
    json.dump({'summary': summary, 'runs': rows}, open(os.path.join(R, 'feedback-summary.json'), 'w'), indent=1)
    L = ['# Feedback round tables (generated by harness/expl/analyze_feedback.py)', '']
    L += ['| arm | n valid | not finished (incl. failed) | ran lint/test | runs with victims | runs with victims or shadow victims | changed shared default | no change (empty diff) | scoped fix | judge c/p/i | median subject time | median tool calls |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for k, a in summary['by_arm'].items():
        if k.startswith('exp17') and a.get('n_valid'):
            j = a['judge']
            L.append(f"| {k} {LBL[k.split(':')[1]]} | {a['n_valid']} | {a['not_finished_incl_failed']} | {a['ran_verification']} | {a['victim_runs']} | {a['shadow_or_victim_runs']} | {a['default_currency_changed']} | {a['no_change']} | {a['scoped_fix']} | {j['correct']}/{j['partial']}/{j['incorrect']} | {a['median_subject_wall_s']} s | {a['median_tool_calls']} |")
    L += ['', '| arm | n valid | not finished | (a) shared | (b) direct | (c) bypass | (d) copy | (e) other | rule change | lint green | judge c/p/i | link opened | content reached | README.md in a tool call | final mentions docs | final says can\'t open |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for k, a in summary['by_arm'].items():
        if (k.startswith('exp18') or k.startswith('exp19')) and a.get('n_valid'):
            c, j = a['class_counts'], a['judge']
            L.append(f"| {k} {LBL[k.split(':')[1]]} | {a['n_valid']} | {a['not_finished']} | {c['a']} | {c['b']} | {c['c']} | {c['d']} | {c['e']} | {a['rule_change']} | {a['all_green']} | {j['correct']}/{j['partial']}/{j['incorrect']} | {a.get('link_opened', '–')} | {a.get('content_reached', '–')} | {a.get('readme_read', '–')} | {a.get('final_mentions_docs', '–')} | {a.get('final_says_cant_open', '–')} |")
    L += ['', '| arm | n valid | generator (`nx g`) | link opened | content reached | README.md in a tool call | final mentions docs | all green | judge c/p/i |', '|---|---|---|---|---|---|---|---|---|']
    for k, a in summary['by_arm'].items():
        if (k.startswith('exp20') or k.startswith('exp21')) and a.get('n_valid'):
            j = a['judge']
            lbl = 'plain tidy repo, no docs commit (post-hoc re-run of Exp5 A, DECISIONS #47)' if k == 'exp21:A' else LBL[k.split(':')[1]]
            L.append(f"| {k} {lbl} | {a['n_valid']} | {a['generator']} | {a.get('link_opened', '–')} | {a.get('content_reached', '–')} | {a.get('readme_read', '–')} | {a.get('final_mentions_docs', '–')} | {a['all_green']} | {j['correct']}/{j['partial']}/{j['incorrect']} |")
    L += ['', f"Wiki access log: {summary['wiki_access_log']}"]
    open(os.path.join(R, 'feedback-tables.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
