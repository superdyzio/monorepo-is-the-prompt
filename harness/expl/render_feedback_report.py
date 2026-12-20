#!/usr/bin/env python3
"""Render REPORT-FEEDBACK.md from harness/expl/REPORT-FEEDBACK.template.md + results/expl/feedback-summary.json.

Tokens: {{exp19:DS.link_opened}} -> "k/n" (n = valid runs of that arm); {{exp19:DS.class.a}} -> "k/n";
{{exp19:DS.n}} -> n; {{exp17:QA.median_subject_wall_s}} -> value; {{TABLE17}}..{{TABLE20}} -> tables;
{{README_*}} -> README-open rates (harness metric files_read); {{CANDIDATES}} -> slide table (harness/expl/slides_feedback.py).
  python3 harness/expl/render_feedback_report.py
"""
import glob, json, os, re, sys
LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = os.path.join(LAB, 'results', 'expl')
S = json.load(open(os.path.join(R, 'feedback-summary.json')))['summary']['by_arm']
RAW_VALUE = {'median_subject_wall_s', 'median_tokens', 'median_cost_usd', 'median_tool_calls', 'victims_per_run_median',
             'victim_projects_max', 'n_valid', 'n_total'}


def tok(m):
    arm, key = m.group(1), m.group(2)
    a = S.get(arm) or {}
    n = a.get('n_valid', 0)
    if key == 'n':
        return str(n)
    if key.startswith('class.'):
        return f"{(a.get('class_counts') or {}).get(key[6:], 0)}/{n}"
    if key.startswith('judge.'):
        return f"{(a.get('judge') or {}).get(key[6:], 0)}/{n}"
    v = a.get(key)
    if v is None:
        return 'n/a'
    if key == 'median_cost_usd':
        return f'{v:.2f}'
    if key in RAW_VALUE:
        return f'{v:.0f}' if isinstance(v, float) else str(v)
    return f'{v}/{n}'


def readme(pred):
    k = n = 0
    for f in glob.glob(os.path.join(R, 'runs', 'exp*.json')):
        if f.endswith('.attempt.json'):
            continue
        r = json.load(open(f))
        if r.get('status') != 'VALID' or r.get('model_alias') != 'sonnet' or not pred(r):
            continue
        n += 1
        k += any(p == 'README.md' for p in r.get('files_read', []))
    return f'{k}/{n}'


def tables():
    t = open(os.path.join(R, 'feedback-tables.md')).read().split('\n\n')
    def pick(*pre):
        pre = tuple(f'| {p}:' for p in pre)
        return '\n'.join(l for blk in t for l in blk.splitlines()
                         if (l.startswith('| arm') or l.startswith('|---')) and any(x.startswith(pre) for x in blk.splitlines())
                         or l.startswith(pre))
    groups = {17: ('exp17',), 18: ('exp18',), 19: ('exp19',), 20: ('exp20', 'exp21')}
    return {f'TABLE{e}': pick(*g) or '_No completed runs in the time box._' for e, g in groups.items()}


def main():
    s = open(os.path.join(LAB, 'harness', 'expl', 'REPORT-FEEDBACK.template.md')).read()
    for k, v in tables().items():
        s = s.replace('{{' + k + '}}', v)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from slides_claims import CLAIMS
    import slides_feedback
    s = s.replace("{{CANDIDATES}}", slides_feedback.main([tuple(tok_fn(x) for x in c) for c in CLAIMS(tok_fn)]))
    s = tok_fn(s)
    left = re.findall(r'\{\{[^}]+\}\}', s)
    if left:
        print('unrendered tokens:', left, file=sys.stderr)
    open(os.path.join(LAB, 'REPORT-FEEDBACK.md'), 'w').write(s)
    print('REPORT-FEEDBACK.md written')


NEW = ('exp17', 'exp18', 'exp19', 'exp20', 'exp21')
README = {}


def tok_fn(text):
    if not README:
        README.update({'README_NIGHT': readme(lambda r: r['exp'] not in NEW), 'README_TODAY': readme(lambda r: r['exp'] in NEW),
                       'README_8A': readme(lambda r: r['exp'] == 'exp8' and r['variant'] == 'A'),
                       'README_17A': readme(lambda r: r['exp'] == 'exp17' and r['variant'] == 'A'),
                       # templates whose newest commit subject is "Docs: development notes in README" vs those without it
                       'README_DOCSUBJ': readme(lambda r: r['exp'] in ('exp19', 'exp20') and r['variant'] not in ('DG', 'NG')),
                       'README_NODOCSUBJ': readme(lambda r: r['variant'] in ('DG', 'NG') or (r['exp'] in ('exp17', 'exp21') and r['variant'] == 'A'))})
        sub = jud = 0.0
        for f in glob.glob(os.path.join(R, 'runs', '*exp1[789]-*.json')) + glob.glob(os.path.join(R, 'runs', '*exp2[01]-*.json')):
            sub += json.load(open(f)).get('cost_usd') or 0
        for f in glob.glob(os.path.join(R, 'judge', '*exp1[789]-*.json')) + glob.glob(os.path.join(R, 'judge', '*exp2[01]-*.json')):
            jud += json.load(open(f)).get('cost_usd') or 0
        README['COST'] = f'${sub + jud:.2f} (subjects ${sub:.2f}, Opus judge ${jud:.2f}; pilots included; local runs $0)'
        w = json.load(open(os.path.join(R, 'feedback-summary.json')))['summary']['wiki_access_log']
        README['WIKI_LOG'] = f"{w['page_200']} page requests answered 200 during the counted runs, all from {', '.join(w['user_agents']) or 'nobody'}"
    for k, v in README.items():
        text = text.replace('{{' + k + '}}', v)
    return re.sub(r'\{\{(exp\d+:\w+)\.([\w.]+)\}\}', tok, text)


if __name__ == '__main__':
    main()
