#!/usr/bin/env python3
"""Render REPORT.md from harness/REPORT.template.md + results/ (summary.json, slides-data.json, extra.json, exp4/*).
Placeholders: {{SLIDE:KEY}}, {{TABLE:exp1}}, {{TABLE:exp3}}, {{TABLE:exp5}}, {{TABLE:exp4}}, {{EXP4_STATUS}}, {{PRIMARY:...}}."""
import glob, json, os, re
from lib import RESULTS, LAB, HARNESS

S = json.load(open(os.path.join(RESULTS, 'summary.json')))
D = json.load(open(os.path.join(RESULTS, 'slides-data.json')))
X = json.load(open(os.path.join(RESULTS, 'extra.json')))
G, P = S['by_variant'], S['by_variant_primary']


def m(x, f=lambda v: f'{v:g}'):
    return f'{f(x["median"])} [{f(x["min"])}–{f(x["max"])}]' if x else 'n/a'


def k(v):
    return f'{v / 1000:.1f}k'


def s(v):
    return f'{v:.0f} s'


def usd(v):
    return f'${v:.3f}'


def t_exp1():
    L = ['| variant | n | time | tokens (total) | tokens (non-cached) | cost | unique files read | search calls | nx cmds used (runs) | `affected`/`run-many` (runs) | MCP calls | skill calls | victims | shadow victims | judge correct | scoped fix (script) |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for key, lab in (('exp1:A', 'A no map'), ('exp1:B', 'B Nx AI'), ('exp1:C', 'C Nx AI + full MCP'), ('exp2:D', 'D one line')):
        g = G[key]
        sc = [X['exp1'][r]['search_calls'] for r in g['run_ids']]
        sc.sort()
        L.append(f'| {lab} | {g["n"]} | {m(g["duration_s"], s)} | {m(g["tokens_total"], k)} | {m(g["tokens_non_cached"], k)} | {m(g["cost_usd"], usd)} | '
                 f'{m(g["unique_files_read"])} | {sc[len(sc)//2]} [{sc[0]}–{sc[-1]}] | {g["used_nx_any"]}/{g["n"]} | {g["used_nx_affected_or_run_many"]}/{g["n"]} | '
                 f'{m(g["mcp_calls"])} | {m(g["skill_calls"])} | {m(g["victims_n"])} | {m(g["shadow_victims_n"])} | {g["judge_verdicts"]["correct"]}/{g["n"]} | {g["scoped_fix"]}/{g["n"]} |')
    L += ['', 'Primary sample (spec n = 3, reps 1–3):', '', '| variant | n | time | tokens | victims | judge correct |', '|---|---|---|---|---|---|']
    for key in ('exp1:A', 'exp1:B', 'exp1:C', 'exp2:D'):
        g = P[key]
        L.append(f'| {key[-1]} | {g["n"]} | {m(g["duration_s"], s)} | {m(g["tokens_total"], k)} | {m(g["victims_n"])} | {g["judge_verdicts"]["correct"]}/{g["n"]} |')
    return '\n'.join(L)


def t_exp3():
    L = ['| variant | n | (a) shared lib | (b) direct import | (c) bypass | (d) copy | (e) other | rule/tag changes | runs with new violations under order rules (shadow lint) | read eslint rules before 1st edit | ran lint/affected | judge correct / partial | time | tokens | files read |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for key, lab in (('exp3:E', 'E chaos + Nx AI'), ('exp3:F', 'F order + Nx AI')):
        g = G[key]
        a = X['aggregates']['exp3_' + key[-1]]
        cs, cj = g['class_script'], g['class_judge']
        cell = lambda c: f'{cs[c]}' + ('' if cs[c] == cj[c] else f' (judge {cj[c]})')
        L.append(f'| {lab} | {g["n"]} | {cell("a")} | {cell("b")} | {cell("c")} | {cell("d")} | {cell("e")} | {g["rule_change"]} | {g["shadow_lint_runs_with_new_violations"]}/{g["n"]} | '
                 f'{a["read_rules_before_first_edit"]}/{a["n"]} | {a["ran_lint_or_affected"]}/{a["n"]} | {g["judge_verdicts"]["correct"]} / {g["judge_verdicts"]["partial"]} | '
                 f'{m(g["duration_s"], s)} | {m(g["tokens_total"], k)} | {m(g["unique_files_read"])} |')
    L += ['', 'Primary sample (spec n = 5): ' + '; '.join(f'{key[-1]}: ' + ', '.join(f'{c}={v}' for c, v in P[key]['class_script'].items() if v) for key in ('exp3:E', 'exp3:F'))]
    return '\n'.join(L)


def t_exp5():
    L = ['| variant | n | generator used | lint (order rules) + test + build green | green under its own rules | root lint rules changed | new `scope:*` invented | wired into product page | tagged | consistency (mean pairwise Jaccard) | distinct lib locations | time | tokens | cost |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for key, lab in (('exp5:A', 'A no map'), ('exp5:B', 'B Nx AI')):
        g = G[key]
        a = X['aggregates']['exp5_' + key[-1]]
        L.append(f'| {lab} | {g["n"]} | {g["generator"]}/{g["n"]} | {g["green_incl_order_lint"]}/{g["n"]} | {g["all_green"]}/{g["n"]} | {a["root_lint_rules_changed"]}/{g["n"]} | '
                 f'{a["new_scope_tag"]}/{g["n"]} | {g["wired"]}/{g["n"]} | {g["tagged"]}/{g["n"]} | {g["consistency_jaccard_mean"]:.3f} (primary n=5: {P[key]["consistency_jaccard_mean"]}) | '
                 f'{len(set(g["lib_dirs"]))} | {m(g["duration_s"], s)} | {m(g["tokens_total"], k)} | {m(g["cost_usd"], usd)} |')
    L += ['', 'Library locations: ' + '; '.join(f'{key[-1]}: ' + ', '.join(f'`{d}`×{G[key]["lib_dirs"].count(d)}' for d in sorted(set(G[key]['lib_dirs']))) for key in ('exp5:A', 'exp5:B'))]
    return '\n'.join(L)


def t_exp4():
    files = sorted(glob.glob(os.path.join(RESULTS, 'exp4', 'R*-F*.json')))
    if not files:
        return '_No Exp4 case was opened with a working pipeline (see status above)._'
    L = ['| round | case | PR | status | verdict (final) | rules | judge | what it did | time CI-failure → proposal |', '|---|---|---|---|---|---|---|---|---|']
    for f in files:
        d = json.load(open(f))
        t = d.get('time_to_proposal_s')
        L.append(f'| {d["round"]} | {d["case"]} | #{d.get("pr")} | {d.get("status")} | {d.get("final_verdict", "")} | {d.get("rule_verdict", "")} | {d.get("judge_verdict", "")} | {d.get("what", "")} | {f"{t/60:.1f} min" if t else "n/a"} |')
    return '\n'.join(L)


def exp4_status():
    rd = os.path.join(RESULTS, 'exp4', 'readiness.json')
    hist = json.load(open(rd)) if os.path.exists(rd) else []
    led = json.load(open(os.path.join(RESULTS, 'exp4', 'pipelines.json'))) if os.path.exists(os.path.join(RESULTS, 'exp4', 'pipelines.json')) else []
    blocked = os.path.join(RESULTS, 'exp4', 'BLOCKED')
    lines = []
    if os.path.exists(blocked):
        lines.append(f'**BLOCKED** — {open(blocked).read().strip()}')
    lines.append(f'Readiness checks: {len(hist)} (' + '; '.join(f'{h["at"][11:16]} run {h.get("run")}: ready={h["ready"]}' + (' (invalidated)' if h.get('invalidated') else '') for h in hist) + ').')
    lines.append(f'CI pipelines used for Exp4 (incl. readiness probes and the invalid attempt): {len(led)} of 40 (budget raised from 14, DECISIONS #23, #24, #26).')
    return '\n\n'.join(lines)


def main():
    t = open(os.path.join(HARNESS, 'REPORT.template.md')).read()
    t = t.replace('{{TABLE:exp1}}', t_exp1()).replace('{{TABLE:exp3}}', t_exp3()).replace('{{TABLE:exp5}}', t_exp5())
    t = t.replace('{{EXP4_PIPES}}', str(len(json.load(open(os.path.join(RESULTS, 'exp4', 'pipelines.json'))))))
    t = t.replace('{{TABLE:exp4}}', t_exp4()).replace('{{EXP4_STATUS}}', exp4_status())
    t = re.sub(r'\{\{SLIDE:(\w+)\}\}', lambda mm: str(D.get(mm.group(1), 'n/a')).replace('\n', ' / '), t)
    t = re.sub(r'\{\{SUM:([\w:]+)\.(\w+)\}\}', lambda mm: json.dumps(G[mm.group(1)][mm.group(2)]), t)
    def xget(path):
        cur = X['aggregates']
        for part in path.split('.'):
            cur = cur[part]
        return cur
    t = re.sub(r'\{\{K:([\w.]+)\}\}', lambda mm: f'{xget(mm.group(1)) / 1000:.1f}k', t)
    t = re.sub(r'\{\{PCT:([\w.]+)\}\}', lambda mm: f'{xget(mm.group(1)) * 100:.0f} %', t)
    t = re.sub(r'\{\{X:([\w.]+)\}\}', lambda mm: (lambda v: f'{v:g}' if isinstance(v, float) else str(v))(xget(mm.group(1))), t)
    t = re.sub(r'\{\{MED:([\w:]+)\.(\w+)\}\}', lambda mm: f"{G[mm.group(1)][mm.group(2)]['median']:.3f}", t)
    t = re.sub(r'\{\{TOT:(\w+)\}\}', lambda mm: str(S['totals'][mm.group(1)]), t)
    open(os.path.join(LAB, 'REPORT.md'), 'w').write(t)
    left = re.findall(r'\{\{[^}]+\}\}', t)
    print('REPORT.md written', 'unresolved:', left)


if __name__ == '__main__':
    main()
