#!/usr/bin/env python3
"""Build demo/clickable/index.html: the clickable walkthrough of the experiment, generated ONLY from results/.
Usage: python3 demo/build_demo.py   (then publish demo/clickable/index.html)"""
import csv, glob, json, os, re

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(LAB, 'results')
GH = 'https://github.com/superdyzio/monorepo-is-the-prompt'


def j(*p):
    return json.load(open(os.path.join(R, *p)))


def trim_patch(p, max_lines=140):
    if not os.path.exists(p):
        return ''
    out = []
    for l in open(p, errors='replace').read().splitlines():
        if l.startswith('index ') or l.startswith('new file mode') or l.startswith('similarity') or l.startswith('rename '):
            continue
        out.append(l)
    if len(out) > max_lines:
        out = out[:max_lines] + [f'… ({len(out) - max_lines} more lines in results/raw)']
    return '\n'.join(out)


rows = {r['run_id']: r for r in csv.DictReader(open(os.path.join(R, 'runs.csv')))}
extra = j('extra.json')
slides = j('slides-data.json')
summary = j('summary.json')


def run(rid):
    d = j('runs', f'{rid}.json')
    jd = j('judge', f'{rid}.json') if os.path.exists(os.path.join(R, 'judge', f'{rid}.json')) else {}
    v = jd.get('verdict') or {}
    c = rows[rid]
    return {
        'id': rid, 'v': d['variant'], 'dur': round(float(c['duration_s'])), 'tok': int(c['tokens_total']),
        'cost': round(float(c['cost_usd']), 3), 'final': (d.get('final_message') or '')[:900],
        'judge': v.get('verdict'), 'jsum': (v.get('summary') or '')[:500], 'cls': (d.get('classification') or {}),
        'ver': {k: (d.get('verification') or {}).get(k) for k in ('victims', 'shadow_victims', 'all_green')},
        'nx': {k: int(c[k] or 0) for k in ('nx_affected', 'nx_run_many', 'nx_single', 'nx_show', 'nx_generate')},
        'mcp': int(c['mcp_calls'] or 0), 'skills': int(c['skill_calls'] or 0),
        'patch': trim_patch(os.path.join(R, 'raw', rid, 'patch.diff')),
        'tx': f'{GH}/blob/main/results/transcripts/{rid}.md',
    }


def ids(exp, v):
    return sorted([k for k, r in rows.items() if r['exp'] == exp and r['variant'] == v and r['status'] == 'VALID'],
                  key=lambda x: int(x.rsplit('-', 1)[1]))


D = {'slides': slides, 'gh': GH}
D['exp1'] = [run(i) for e, v in (('exp1', 'A'), ('exp1', 'B'), ('exp1', 'C'), ('exp2', 'D')) for i in ids(e, v)]
rules = {**extra['aggregates']['exp3_E']['rule_statement_examples'], **extra['aggregates']['exp3_F']['rule_statement_examples']}
D['exp3'] = []
for v in 'EF':
    for i in ids('exp3', v):
        r = run(i)
        r['rule'] = rules.get(i, '')
        D['exp3'].append(r)
D['exp5'] = []
for v in 'AB':
    for i in ids('exp5', v):
        r = run(i)
        c = r['cls']
        r['lib'] = c.get('library_dir')
        r['tags'] = c.get('tags')
        r['gen'] = rows[i]['nx_generate'] not in ('', '0')
        r['greenOrder'] = rows[i]['all_green'] == 'True' and rows[i]['shadow_lint_new'] in ('', '0')
        D['exp5'].append(r)
D['exp5_rule_changed'] = [k for k in ('exp5-B-6', 'exp5-B-8')]
D['agg'] = {k: summary['by_variant'][k] for k in summary['by_variant']}
D['aggx'] = extra['aggregates']

e4 = []
for f in sorted(glob.glob(os.path.join(R, 'exp4', 'R*-F*.json'))):
    d = json.load(open(f))
    e4.append({'round': d['round'], 'case': d['case'], 'rep': d.get('rep') or 'n1', 'pr': d.get('pr'), 'cipe': d.get('cipe'),
               'verdict': d.get('final_verdict'), 'what': d.get('what'), 'dir': d.get('rule_what') or '', 'summary': d.get('proposal_summary_ui', ''),
               'diff': d.get('proposal_diff', ''), 't': d.get('time_to_proposal_s'), 'status': d.get('status'),
               'judge': (d.get('judge') or {}).get('summary', '') if isinstance(d.get('judge'), dict) else ''})
D['exp4'] = e4
D['exp4b'] = []
for f in sorted(glob.glob(os.path.join(R, 'exp4', 'exp4b-B-*.json'))):
    d = json.load(open(f))
    D['exp4b'].append({'id': d['run_id'], 'green': d.get('green'), 'ci': d.get('ci_run_count'), 't': d.get('time_to_green_s'),
                       'prs': [p['number'] for p in d.get('prs', [])], 'base': [p['baseRefName'] for p in d.get('prs', [])],
                       'final': (d.get('final_message') or '')[:700]})


# ---- exploratory round (results/expl/, run after the slide data was frozen) ----
RX = os.path.join(R, 'expl')
D['expl'], D['explArms'], D['exp10'] = [], {}, []
if os.path.exists(os.path.join(RX, 'summary.json')):
    D['explArms'] = json.load(open(os.path.join(RX, 'summary.json')))['arms']
    for f in sorted(glob.glob(os.path.join(RX, 'runs', 'exp*.json'))):
        if f.endswith('.attempt.json'):
            continue
        d = json.load(open(f))
        if d.get('status') != 'VALID':
            continue
        rid = d['run_id']
        jp = os.path.join(RX, 'judge', f'{rid}.json')
        v = (json.load(open(jp)).get('verdict') or {}) if os.path.exists(jp) else {}
        D['expl'].append({
            'id': rid, 'exp': d['exp'], 'v': d['variant'], 'rep': d['rep'], 'model': d.get('model_alias'),
            'dur': round(d.get('duration_s') or 0), 'tok': (d.get('tokens') or {}).get('total') or 0, 'cost': round(d.get('cost_usd') or 0, 3),
            'final': (d.get('final_message') or '')[:900], 'judge': v.get('verdict'), 'jsum': (v.get('summary') or '')[:500],
            'cls': d.get('classification') or {}, 'files': d.get('unique_files_read'),
            'ver': {k: (d.get('verification') or {}).get(k) for k in ('victims_excl_target', 'shadow_victims', 'all_green', 'spec_files_changed_outside_target')},
            'patch': trim_patch(os.path.join(RX, 'raw', rid, 'patch.diff')),
            'tx': f'{GH}/blob/main/results/expl/transcripts/{rid}.md'})
    D['expl'].sort(key=lambda r: (r['exp'], r['v'], r['rep']))
    for f in sorted(glob.glob(os.path.join(RX, 'exp10', 'R*-F*.json'))):
        d = json.load(open(f))
        D['exp10'].append({'case': d['case'], 'rep': d.get('rep') or 'n1', 'pr': d.get('pr'), 'cipe': d.get('cipe'),
                           'verdict': d.get('final_verdict'), 'what': d.get('what'), 'dir': d.get('rule_what') or '', 'summary': d.get('proposal_summary_ui') or '',
                           'diff': d.get('proposal_diff') or '', 't': d.get('time_to_proposal_s'), 'status': d.get('status'),
                           'judge': (d.get('judge') or {}).get('reasoning', '') if isinstance(d.get('judge'), dict) else ''})

tpl = open(os.path.join(LAB, 'demo', 'clickable', 'template.html')).read()
data = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')
out = tpl.replace('/*__DATA__*/null', data)
open(os.path.join(LAB, 'demo', 'clickable', 'index.html'), 'w').write(out)
print('wrote demo/clickable/index.html', len(out) // 1024, 'KB;', len(D['exp1']), len(D['exp3']), len(D['exp5']), len(e4), 'exp4 cells;', len(D['expl']), 'exploratory runs,', len(D['exp10']), 'exp10 cells')
