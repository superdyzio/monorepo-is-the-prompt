#!/usr/bin/env python3
"""results/expl/feedback-summary.json -> results/expl/slides-feedback.json (slide candidates of the feedback round).

Numbers are computed here from the summary; claims and strength labels are written by hand after reading the data
(REPORT-FEEDBACK.md § 2 is rendered from the same list).
  python3 harness/expl/slides_feedback.py
"""
import json, os

LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = os.path.join(LAB, 'results', 'expl')
S = json.load(open(os.path.join(R, 'feedback-summary.json')))['summary']['by_arm']


def f(arm, key):
    a = S.get(arm) or {}
    if not a.get('n_valid'):
        return 'n/a'
    v = a.get(key)
    if isinstance(v, dict):  # class counts
        return v
    return f"{v}/{a['n_valid']}"


def cls(arm, c):
    a = S.get(arm) or {}
    return f"{(a.get('class_counts') or {}).get(c, 0)}/{a.get('n_valid', 0)}" if a.get('n_valid') else 'n/a'


def build(claims):
    out = []
    for cid, claim, number, source, strength, notes in claims:
        out.append({'id': cid, 'claim': claim, 'number': number, 'source': source, 'strength': strength, 'notes': notes})
    return out


def main(claims):
    doc = {'source': 'REPORT-FEEDBACK.md § 2, numbers from results/expl/feedback-summary.json (harness/expl/analyze_feedback.py)',
           'claude_code_version': '2.1.353', 'subject_models': {'sonnet': 'claude-sonnet-5-5, effort medium',
                                                                'local': 'Qwen3.5-9B GGUF via LM Studio 0.4.9 (same Claude Code)'},
           'candidates': build(claims)}
    json.dump(doc, open(os.path.join(R, 'slides-feedback.json'), 'w'), indent=1, ensure_ascii=False)
    lines = ['| # | Claim | Number | Source | Strength |', '|---|---|---|---|---|']
    for c in doc['candidates']:
        lines.append(f"| {c['id']} | {c['claim']} | {c['number']} | {c['source']} | {c['strength']} |")
    return '\n'.join(lines)


if __name__ == '__main__':
    print(json.dumps({k: {kk: v.get(kk) for kk in ('n_valid', 'class_counts', 'link_opened', 'content_reached', 'generator',
                                                     'victim_runs', 'shadow_or_victim_runs', 'final_says_cant_open')}
                      for k, v in S.items()}, indent=1))
