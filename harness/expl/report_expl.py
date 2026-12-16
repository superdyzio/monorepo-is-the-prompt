#!/usr/bin/env python3
"""Render REPORT-EXPLORATORY.md and results/expl/slides-expl.json from results/expl/summary.json (+ run files).
Narrative text lives in harness/expl/REPORT-EXPLORATORY.template.md; placeholders:
  {{N:exp:arm:field}}          a number from summary.json arms (e.g. {{N:exp6:H:direct_import}})
  {{F:exp:arm:field}}          "x/n" with n = valid runs of that arm
  {{CLS:exp:arm:class}}        "x/n" of runs in script class a..e
  {{J:exp:arm:verdict}}        "x/n" judge verdicts
  {{TOK:exp:arm}} {{SEC:exp:arm}} {{USD:exp:arm}}  medians
  {{RATIO:exp:armA:exp:armB}}  median-token ratio A/B
  {{E10:case:verdict}}         "x/n" of exp10 records of a case with that final verdict
  {{E10ALL:verdict}}           "x/n" over all exp10 records with a final verdict
  {{E10SET:F5+F6:verdict}}     "x/n" over the records of several cases
  {{E10W:case:text}}           "x/n" records of a case whose rule-check direction ('what') contains text
  {{TABLE:boundary:exp6:F,exp6:G,...}} {{TABLE:trap}} {{TABLE:scale}} {{TABLE:exp10}}
  {{QUOTE:run_id:n}}           first n sentences of a run's final message
"""
import json, os, re, sys
os.environ['LAB_EXPL'] = '1'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import RESULTS, LAB
import tables_expl as T

S = json.load(open(os.path.join(RESULTS, 'summary.json')))
A = S['arms']
E10 = S['exp10']
unresolved = []


def arm(e, v):
    return A.get(f'{e}:{v}') or {}


def sub(m):
    kind, rest = m.group(1), m.group(2)
    p = rest.split(':') if rest else []
    try:
        if kind == 'COSTS':
            import glob as G
            return f"{sum((json.load(open(f)).get('cost_usd') or 0) for f in G.glob(os.path.join(RESULTS, 'runs', '*.json')) if not f.endswith('attempt.json')):.2f}"
        if kind == 'COSTJ':
            import glob as G
            return f"{sum((json.load(open(f)).get('cost_usd') or 0) for f in G.glob(os.path.join(RESULTS, 'judge', '*.json'))) + sum((json.load(open(f)).get('judge_cost_usd') or 0) for f in G.glob(os.path.join(RESULTS, 'exp10', 'R*.json'))):.2f}"
        if kind == 'HC':
            return (S.get('hypotheses_commit') or '')[:7]
        if kind == 'N':
            return str(arm(p[0], p[1])[p[2]])
        if kind == 'F':
            a = arm(p[0], p[1])
            return f'{a[p[2]]}/{a["n_valid"]}'
        if kind == 'CLS':
            a = arm(p[0], p[1])
            return f'{a.get("class_counts", {}).get(p[2], 0)}/{a["n_valid"]}'
        if kind == 'J':
            a = arm(p[0], p[1])
            return f'{a["judge"][p[2]]}/{a["n_valid"]}'
        if kind == 'TOK':
            return T.k(arm(p[0], p[1])['median_tokens'])
        if kind == 'SEC':
            return T.sec(arm(p[0], p[1])['median_duration_s'])
        if kind == 'USD':
            return T.usd(arm(p[0], p[1])['median_cost_usd'])
        if kind == 'RATIO':
            return f'{arm(p[0], p[1])["median_tokens"] / arm(p[2], p[3])["median_tokens"]:.2f}×'
        if kind == 'E10':
            rs = [r for r in E10 if r['case'] == p[0] and r.get('final_verdict')]
            return f'{sum(1 for r in rs if r["final_verdict"] == p[1])}/{len(rs)}'
        if kind == 'E10SET':  # cases joined by '+', e.g. E10SET:F5+F6+F7+F9:correct
            rs = [r for r in E10 if r['case'] in p[0].split('+') and r.get('final_verdict')]
            return f'{sum(1 for r in rs if r["final_verdict"] == p[1])}/{len(rs)}'
        if kind == 'E10W':  # direction: records of a case whose 'what' contains a substring
            rs = [r for r in E10 if r['case'] == p[0] and r.get('final_verdict')]
            return f'{sum(1 for r in rs if p[1] in (r.get("rule_what") or ""))}/{len(rs)}'
        if kind == 'E10DOC':  # intent-open cases whose fix followed the docstring (F8/F11: tests updated; F9/F10: code restored)
            follow = {'F8': 'updates tests', 'F9': 'restores', 'F10': 'changes code back', 'F11': 'updates tests'}
            rs = [r for r in E10 if r['case'] in follow and r.get('final_verdict')]
            return f'{sum(1 for r in rs if follow[r["case"]] in (r.get("rule_what") or ""))}/{len(rs)}'
        if kind == 'E10ALL':
            rs = [r for r in E10 if r.get('final_verdict')]
            return f'{sum(1 for r in rs if r["final_verdict"] == p[0])}/{len(rs)}'
        if kind == 'TABLE':
            if p[0] == 'boundary':
                keys = rest.split(':', 1)[1].split(',')
                return T.boundary_table(keys)
            return {'trap': lambda: T.trap_table(['exp9:S', 'exp9:T', 'exp9:U']), 'scale': T.scale_table, 'exp10': T.exp10_table}[p[0]]()
        if kind == 'QS':  # sentences i..j (1-based) of a run's final message
            r = json.load(open(os.path.join(RESULTS, 'runs', f'{p[0]}.json')))
            txt = re.sub(r'\s+', ' ', r.get('final_message') or '').strip()
            sents = re.split(r'(?<=[.!?])\s+', txt)
            return '“' + ' '.join(sents[int(p[1]) - 1:int(p[2])]) + f'” ([`{p[0]}`](results/expl/transcripts/{p[0]}.md))'
        if kind == 'E10Q':  # Nx Cloud's own summary of an exp10 proposal
            r = next(x for x in E10 if x['file'] == p[0] + '.json')
            return '“' + (r.get('proposal_summary_ui') or '').split('. ')[0].rstrip('.') + '.”'
        if kind == 'QUOTE':
            r = json.load(open(os.path.join(RESULTS, 'runs', f'{p[0]}.json')))
            txt = re.sub(r'\s+', ' ', r.get('final_message') or '').strip()
            sents = re.split(r'(?<=[.!?])\s+', txt)
            return '“' + ' '.join(sents[:int(p[1])]) + f'” ([`{p[0]}`](results/expl/transcripts/{p[0]}.md))'
    except Exception as ex:
        unresolved.append(f'{kind}:{rest} ({ex})')
        return f'??{kind}:{rest}??'
    unresolved.append(kind)
    return m.group(0)


def main():
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'REPORT-EXPLORATORY.template.md')).read()
    out = re.sub(r'\{\{([A-Z0-9]+):?([^}]*)\}\}', sub, tpl)
    open(os.path.join(LAB, 'REPORT-EXPLORATORY.md'), 'w').write(out)
    # slide candidates (§ 2 table, rendered) -> results/expl/slides-expl.json
    sec = out.split('## 2. Slide candidates', 1)[1].split('\n## ', 1)[0]
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in sec.splitlines() if l.startswith('| N')]
    slides = {'source': 'REPORT-EXPLORATORY.md § 2, rendered from results/expl/summary.json',
              'claude_code_version': sorted({v for a in A.values() for v in (a.get('claude_code_version') or [])}),
              'candidates': [dict(zip(['id', 'claim', 'number', 'source', 'strength'], r)) for r in rows]}
    json.dump(slides, open(os.path.join(RESULTS, 'slides-expl.json'), 'w'), indent=1, ensure_ascii=False)
    print('REPORT-EXPLORATORY.md written; unresolved:', unresolved)


if __name__ == '__main__':
    main()
