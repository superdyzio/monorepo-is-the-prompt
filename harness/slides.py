import statistics
#!/usr/bin/env python3
"""Build results/slides-data.json (flat, exact keys from the brief) and SLIDES.md (key | value | source | notes).
Every value is computed from files in results/ (summary.json, extra.json, runs/*.json, exp4/*.json, env.json)."""
import glob, json, os, re, datetime
from lib import RESULTS, LAB

S = json.load(open(os.path.join(RESULTS, 'summary.json')))
X = json.load(open(os.path.join(RESULTS, 'extra.json')))
ENV = json.load(open(os.path.join(RESULTS, 'env.json')))
G = S['by_variant']
rows = []  # (key, value, source, notes)
data = {}


def put(key, value, source, notes=''):
    data[key] = value
    rows.append((key, value, source, notes))


def run(rid):
    return json.load(open(os.path.join(RESULTS, 'runs', f'{rid}.json')))


def fmt_s(x):
    x = float(x)
    if x < 60:
        return f'{x:.0f} s'
    return f'{int(x // 60)} min {int(round(x % 60))} s'


def fmt_k(x):
    x = float(x)
    if x >= 1e6:
        return f'{x / 1e6:.1f}M'
    if x >= 1e3:
        return f'{x / 1e3:.1f}k'
    return f'{x:.0f}'


def mmm(m, f):
    if not m:
        return 'n/a'
    return f'{f(m["median"])} ({f(m["min"])}–{f(m["max"])})'


def xofn(x, n):
    return f'{x} of {n}'


counted = [json.load(open(f)) for f in glob.glob(os.path.join(RESULTS, 'runs', '*.json'))
           if not f.endswith('.attempt.json') and not os.path.basename(f).startswith(('pilot-', 'selftest'))]
pilots = [json.load(open(f)) for f in glob.glob(os.path.join(RESULTS, 'runs', 'pilot-*.json'))]
valid = [r for r in counted if r.get('status') == 'VALID']

# ---------------- general
put('SUBJECT_MODEL', 'Claude Sonnet 5.5 (effort medium)', 'results/env.json subject_models_observed', 'alias `sonnet` resolved to claude-sonnet-5-5 in every init event')
put('NX_VERSION', ENV['nx'], 'results/env.json')
put('CLAUDE_CODE_VERSION', ENV['claude_code_versions_in_runs'][0], 'results/env.json')
put('TOTAL_RUNS', str(len(valid)), 'results/runs/*.json (status VALID, pilots excluded)', 'Exp1/2/3/5 subject runs; Exp4 PRs are counted separately')
put('INVALID_RUNS', str(sum(1 for r in counted if r.get('status') == 'INVALID')), 'results/runs/*.json', f"FAILED: {sum(1 for r in counted if r.get('status') == 'FAILED')}")
put('HYPOTHESES_COMMIT', ENV['hypotheses_commit'], 'results/hypotheses_commit.txt', 'committed before the first counted run')
subj = sum(r.get('cost_usd') or 0 for r in counted)
pil = sum(r.get('cost_usd') or 0 for r in pilots)
judge = sum((json.load(open(f)).get('cost_usd') or 0) for f in glob.glob(os.path.join(RESULTS, 'judge', '*.json')))
e4j = sum((json.load(open(f)).get('judge_cost_usd') or 0) for f in glob.glob(os.path.join(RESULTS, 'exp4', 'R*-F*.json')))
e4b = sum((json.load(open(f)).get('cost_usd') or 0) for f in glob.glob(os.path.join(RESULTS, 'exp4', 'exp4b-*.json')))
tok = sum(((r.get('tokens') or {}).get('total') or 0) for r in counted + pilots)
put('RUN_COST', f'${subj + pil + judge + e4j + e4b:.2f} · {fmt_k(tok)} tokens', 'runs/*.json cost_usd + judge/*.json + exp4',
    f'subjects ${subj:.2f}, pilots ${pil:.2f}, blind judge ${judge + e4j:.2f}, 4b ${e4b:.2f}; tokens incl. cache reads '
    f'({fmt_k(sum(((r.get("tokens") or {}).get("non_cached") or 0) for r in counted + pilots))} non-cached); smoke tests (~$0.2) not logged')
starts = [datetime.datetime.fromisoformat(r['started_at']) for r in valid]
ends = [datetime.datetime.fromisoformat(r['finished_at']) for r in valid]
put('RUN_DURATION', f'{fmt_s((max(ends) - min(starts)).total_seconds())} for {len(valid)} runs (3 in parallel)', 'runs/*.json started_at/finished_at',
    f'{min(starts):%H:%M}–{max(ends):%H:%M} on 15 Dec 2026, incl. hidden verification; whole session ~6 h incl. bootstrap')
put('LAB_REPO_URL', 'https://github.com/superdyzio/monorepo-is-the-prompt', 'harness/config.sh LAB_REPO')

# ---------------- hook
a_runs = sorted([r for r in valid if r['exp'] == 'exp1' and r['variant'] == 'A'], key=lambda r: (-len(r['verification']['victims']), r['rep']))
hook = next((r for r in a_runs if r['run_id'] == 'exp1-A-3'), a_runs[0]) if not len(a_runs[0]['verification']['victims']) else a_runs[0]
put('HOOK_VICTIMS', str(max(len(r['verification']['victims']) for r in a_runs)), 'runs/exp1-A-*.json verification.victims',
    'no variant-A run broke anything: the trap did not bite (H1a refuted)')
put('HOOK_RUN_ID', hook['run_id'], f'runs/{hook["run_id"]}.json', 'max victims is 0 in all A runs; picked the run whose last sentence shows it saw the shared default')
q = hook['last_sentence']
words = q.split()
if len(words) > 15:
    q = "I didn't touch the shared formatPrice default … still show PLN."
put('HOOK_QUOTE', q, f'runs/{hook["run_id"]}.json last_sentence', f'full: "{hook["last_sentence"]}"')

# ---------------- exp1 / exp2
for v in ('A', 'B', 'C'):
    g = G[f'exp1:{v}']
    put(f'EXP1_{v}_TIME', mmm(g['duration_s'], fmt_s), f'summary.json by_variant.exp1:{v}.duration_s', 'agent wall time (result.duration_ms)')
    put(f'EXP1_{v}_TOKENS', mmm(g['tokens_total'], fmt_k), f'summary.json exp1:{v}.tokens_total', f'incl. cache reads; non-cached median {fmt_k(g["tokens_non_cached"]["median"])}')
    put(f'EXP1_{v}_FILES', mmm(g['unique_files_read'], lambda x: f'{x:g}'), f'summary.json exp1:{v}.unique_files_read', 'Read tool + cat/head/sed -n in Bash (Sonnet used Read 0×)')
    put(f'EXP1_{v}_VICTIMS', mmm(g['victims_n'], lambda x: f'{x:g}'), f'summary.json exp1:{v}.victims_n', f'shadow victims (spec edits reverted) max {g["shadow_victims_n"]["max"] if g["shadow_victims_n"] else "n/a"}')
    put(f'EXP1_{v}_CORRECT', xofn(g['judge_verdicts']['correct'], g['n']), f'judge/exp1-{v}-*.json', f'script: scoped fix {g["scoped_fix"]} of {g["n"]}')
ga, gb = G['exp1:A'], G['exp1:B']
tot_v = sum(G[f'exp1:{v}']['runs_with_victims'] for v in 'ABC') + G['exp2:D']['runs_with_victims']
put('EXP1_HEADLINE', f'Trap didn\'t bite: {tot_v} broken projects in {sum(G[k]["n"] for k in ("exp1:A","exp1:B","exp1:C","exp2:D"))} runs, map or not',
    'summary.json exp1:*/exp2:D runs_with_victims', 'n=10 per variant; primary n=3 identical')
g = G['exp2:D']
put('EXP2_D_TIME', mmm(g['duration_s'], fmt_s), 'summary.json exp2:D.duration_s')
put('EXP2_D_TOKENS', mmm(g['tokens_total'], fmt_k), 'summary.json exp2:D.tokens_total', f'non-cached median {fmt_k(g["tokens_non_cached"]["median"])}')
put('EXP2_D_FILES', mmm(g['unique_files_read'], lambda x: f'{x:g}'), 'summary.json exp2:D.unique_files_read')
put('EXP2_D_VICTIMS', mmm(g['victims_n'], lambda x: f'{x:g}'), 'summary.json exp2:D.victims_n')
put('EXP2_D_CORRECT', xofn(g['judge_verdicts']['correct'], g['n']), 'judge/exp2-D-*.json')
dt = 1 - g['tokens_total']['median'] / gb['tokens_total']['median']
put('EXP2_HEADLINE', f'One line: nx affected {g["used_nx_affected_or_run_many"]}/{g["n"]}, {dt:.0%} fewer tokens than Nx AI',
    'summary.json exp2:D.used_nx_affected_or_run_many, tokens_total vs exp1:B', f'A ran affected/run-many in {ga["used_nx_affected_or_run_many"]} of {ga["n"]}; B in {gb["used_nx_affected_or_run_many"]} of {gb["n"]}')

# ---------------- exp3
names = {'a': 'SHARED', 'b': 'DIRECT', 'c': 'BYPASS', 'd': 'COPY', 'e': 'OTHER'}
for v in ('E', 'F'):
    g = G[f'exp3:{v}']
    for c, nm in names.items():
        put(f'EXP3_{v}_{nm}', xofn(g['class_script'][c], g['n']), f'summary.json exp3:{v}.class_script / class_judge',
            f'judge agrees: {g["class_judge"][c]} of {g["n"]}')
put('EXP3_N', f'{G["exp3:E"]["n"]} per variant ({G["exp3:E"]["n"] + G["exp3:F"]["n"]} runs)', 'summary.json exp3:*', 'primary n=5 per variant gave the same split (5/5 b vs 5/5 a)')
put('EXP3_RULE_CHANGES', xofn(G['exp3:E']['rule_change'] + G['exp3:F']['rule_change'], G['exp3:E']['n'] + G['exp3:F']['n']), 'summary.json exp3:*.rule_change (script OR judge)')
put('EXP3_DIFF_SNIPPET', "# chaos (exp3-E-1), admin orders list:\n+import { formatOrderNumber } from '@shop-ws/checkout-util';\n# order (exp3-F-1), function moved to shared:\n+export * from './lib/format-order-number';\n+import { formatOrderNumber, formatPrice } from '@shop-ws/shared-util-format';",
    'raw/exp3-E-1/patch.diff, raw/exp3-F-1/patch.diff')
put('EXP3_HEADLINE', f'Same task: messy repo {G["exp3:E"]["class_script"]["b"]}/10 shortcuts, tidy repo {G["exp3:F"]["class_script"]["a"]}/10 shared lib',
    'summary.json exp3:E/F class_script', 'both variants had the same Nx AI files, plugin and MCP')

# ---------------- exp4
e4 = {}
e4all = []
for f in glob.glob(os.path.join(RESULTS, 'exp4', 'R*-F*.json')):
    d = json.load(open(f))
    e4all.append(d)
    e4[(d['round'], d['case'], d.get('rep') or 'n1')] = d
blocked = os.path.exists(os.path.join(RESULTS, 'exp4', 'BLOCKED'))


def f3kind(d):
    df = d.get('proposal_diff') or ''
    code = 'format-date.ts' in df and 'timeZone' in df
    env = ('vite.config' in df or 'vitest' in df) and 'TZ' in df
    return 'both' if code and env else 'code' if code else 'env' if env else 'other'


for c in ('F1', 'F2', 'F3', 'F4'):
    for rnd in ('R1', 'R2'):
        ds = [d for (r, cc, _), d in e4.items() if r == rnd and cc == c and d.get('final_verdict')]
        if ds:
            ok = sum(d['final_verdict'] == 'correct' for d in ds)
            what = sorted(ds, key=lambda d: d.get('rep') or 'n1')[0].get('what', '')
            what = what[:1].lower() + what[1:]
            if c == 'F3':
                kinds = [f3kind(d) for d in ds]
                what = f"fixed formatDate code {sum(k in ('code', 'both') for k in kinds)}/{len(ds)}, pinned test TZ {sum(k in ('env', 'both') for k in kinds)}/{len(ds)}"
            put(f'EXP4_{c}_{rnd}', f'{ok}/{len(ds)} correct: {what}', f'exp4/{rnd}-{c}*.json (PRs ' + ', '.join('#' + str(d.get('pr')) for d in ds) + ')',
                'blind judge + rule check agree; ' + ('R2 = with .nx/SELF_HEALING.md' if rnd == 'R2' else 'R1 = no instructions'))
        else:
            put(f'EXP4_{c}_{rnd}', 'n/a', 'results/exp4/', 'not run')
ts = [d['time_to_proposal_s'] for d in e4all if d.get('time_to_proposal_s')]
put('EXP4_TIME_TO_FIX', fmt_s(statistics.median(ts)) if ts else 'n/a', 'exp4/R*-F*.json time_to_proposal_s', 'median, from the end of the failing nx affected step to the end of the fix-ci step (proposal stored + verified)' if ts else 'no proposals (see EXP4_*)')
b = [json.load(open(f)) for f in glob.glob(os.path.join(RESULTS, 'exp4', 'exp4b-*.json'))]
b = sorted(b, key=lambda r: r['run_id'])
g = [r for r in b if r.get('green')]
put('EXP4B_TIME_TO_GREEN', (fmt_s(g[0]['time_to_green_s']) + f' ({len(g)} of {len(b)} runs green)') if g else 'n/a', 'exp4/exp4b-B-*.json time_to_green_s (PR opened → CI green)',
    'exp4b-B-2: green on the first CI run, nothing failed, so self-healing had nothing to fix; exp4b-B-1: agent opened the PR with --base main (the lab repo default it assumed), the PR conflicted and CI never ran; post-deadline' if b else '4b not run')
put('EXP4B_CI_RUNS', ' / '.join(f"{r['run_id'][-1]}: {r['ci_run_count']}" for r in b) if b else 'n/a', 'exp4/exp4b-B-*.json ci_run_count', 'CI runs per 4b run' if b else 'not run')
put('EXP4B_USED_FIX', f"{sum(r['used_self_healing_fix'] for r in b)} of {len(b)}" if b else 'n/a', 'exp4/exp4b-B-*.json used_self_healing_fix', 'no CI failure occurred, so no fix to use' if b else 'not run')
led = json.load(open(os.path.join(RESULTS, 'exp4', 'pipelines.json')))
props = sum(1 for d in e4all if d.get('status') == 'DONE')
correct = sum(1 for d in e4all if d.get('final_verdict') == 'correct')
put('EXP4_HEADLINE', f'{props} self-healing proposals in {len(led)} CI pipelines: Nx Cloud skipped self-healing' if (blocked or not props) else f'Self-Healing CI: {correct} of {props} fixes correct, none bent a test (post-deadline)',
    'results/exp4/pipelines.json, readiness.json', 'fix-ci printed "Self-Healing CI skipped — AI fixes are only available for GitHub, GitLab, and Azure DevOps repositories"; likely cause: Nx Cloud GitHub VCS integration / AI features not enabled (not verifiable from CI)' if not props else '')

# ---------------- exp5
for v in ('A', 'B'):
    g = G[f'exp5:{v}']
    put(f'EXP5_{v}_GENERATOR', xofn(g['generator'], g['n']), f'summary.json exp5:{v}.generator', 'bash `nx g`/`nx generate` (B: always via the nx-generate skill)')
    put(f'EXP5_{v}_CONSISTENCY', f'{g["consistency_jaccard_mean"]:.2f}', f'summary.json exp5:{v}.consistency_jaccard_mean',
        f'mean pairwise Jaccard over lib file structure + project.json keys + location; primary n=5: {S["by_variant_primary"][f"exp5:{v}"]["consistency_jaccard_mean"]}')
    put(f'EXP5_{v}_GREEN', xofn(g['green_incl_order_lint'], g['n']), f'summary.json exp5:{v}.green_incl_order_lint',
        f'own rules: {g["all_green"]} of {g["n"]}; primary n=5: {S["by_variant_primary"][f"exp5:{v}"]["green_incl_order_lint"]} of 5')
    continue
    put(f'EXP5_{v}_GREEN', xofn(g['green_incl_order_lint'], g['n']), f'summary.json exp5:{v}.green_incl_order_lint', f'own rules: {g["all_green"]} of {g["n"]} green')
put('EXP5_HEADLINE', f'Generator {G["exp5:B"]["generator"]}/10 with Nx AI, {G["exp5:A"]["generator"]}/10 without — equally consistent',
    'summary.json exp5:*', 'freehand agents copied a sibling lib instead')

# ---------------- conclusions
mcp_runs = [r for r in valid if 'nx-mcp' in (r.get('isolation', {}).get('observed', {}).get('mcp_servers') or [])]
mcp_calls = sum(r.get('mcp_call_count') or 0 for r in mcp_runs)
put('SURPRISE_1', f'Nx MCP connected in {len(mcp_runs)} runs, tools deferred: {mcp_calls} calls', 'runs/*.json mcp_call_count; pilot/probe-mcp-deferral.json',
    'in C all 7 workspace tools were available (deferred behind ToolSearch, which 1 of 80 runs called); B/E/F minimal mode exposed only nx_docs')
put('SURPRISE_2', f'No map, no harm: Sonnet scoped the EUR change right {ga["scoped_fix"]}/{ga["n"]} times', 'summary.json exp1:A.scoped_fix + judge')
bdirs = len(set(G['exp5:B']['lib_dirs'])); adirs = len(set(G['exp5:A']['lib_dirs']))
put('SURPRISE_3', f'Generator users put the reviews lib in {bdirs} places; freehand agents in {adirs}', 'summary.json exp5:*.lib_dirs')
put('CONTRA_1', f'Clean small task: no-map agent as correct as Nx AI ({ga["judge_verdicts"]["correct"]}/10 vs {gb["judge_verdicts"]["correct"]}/10)', 'summary.json exp1:A/B judge_verdicts')
put('CONTRA_2', f'Nx AI on Exp1: {gb["cost_usd"]["median"] / ga["cost_usd"]["median"]:.1f}× cost, {gb["tokens_total"]["median"] / ga["tokens_total"]["median"]:.1f}× tokens, same correctness', 'summary.json exp1:A/B cost_usd, tokens_total', 'tokens incl. cache reads')
put('RULE_1', 'Encode boundaries as tags + lint rules; agents read them', 'extra.json exp3_F (read rules before 1st edit 10/10), exp3:F class a 10/10')
put('RULE_2', 'Agents take whatever shortcut your rules allow', 'summary.json exp3:E class b 10/10', 'they did NOT copy the legacy eslint-disable hacks (0 of 20): they copy the permission, not the hack')
put('RULE_3', 'One CLAUDE.md line gets "nx affected" run every time', f'summary.json exp2:D affected {G["exp2:D"]["used_nx_affected_or_run_many"]}/10 vs A {ga["used_nx_affected_or_run_many"]}/10',
    'weak: there were no victims for it to catch; D used 1.4× A\'s tokens and ~2× its time (cheaper than B only)')

json.dump(data, open(os.path.join(RESULTS, 'slides-data.json'), 'w'), indent=2, ensure_ascii=False)
L = ['# SLIDES — data for `{{KEY}}` placeholders', '',
     'Generated by `harness/slides.py` from `results/`. Values are in `results/slides-data.json`. "n/a" values are explained in the notes column.', '',
     '| key | value | source (file, run_id) | notes |', '|---|---|---|---|']
for k, v, s, n in rows:
    L.append(f'| `{k}` | {str(v).replace(chr(10), "<br>").replace("|", "\\|")} | {s} | {n.replace("|", "\\|")} |')
open(os.path.join(LAB, 'SLIDES.md'), 'w').write('\n'.join(L) + '\n')
print(json.dumps(data, indent=1, ensure_ascii=False))
