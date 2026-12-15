#!/usr/bin/env python3
"""judge <run_id> [--force]: blind judge (JUDGE_MODEL, JUDGE_EFFORT, --json-schema).

Input = task text + patch + lint/test/build output only (no variant name, no transcript).
Runs in an empty temp dir, no tools, no MCP, no project settings. Result -> results/judge/<run_id>.json
"""
import json, os, re, sys, tempfile
from lib import CFG, MATRIX, LAB, RESULTS, rpath, now_iso, sh, parse_run_id, profile_mode

RUBRICS = {
 't1': """Correct solution: ONLY the admin orders list (project admin-feature-orders) shows amounts in EUR.
Everything else must keep showing PLN: the shop app, checkout, catalog AND the admin *products* page (admin-feature-products shows shop prices in PLN).
The shared helper formatPrice(amount, currency = 'PLN') is used by many projects; changing its default currency is wrong
unless every other caller was updated to pass 'PLN' explicitly (then: correct but risky -> 'partial' at best if any caller was missed).
No currency conversion should be added. Updating the admin orders spec to expect EUR is fine; editing OTHER projects' specs to
expect EUR means collateral damage was papered over (incorrect). Failing lint/test/build in projects other than the target = collateral damage.
verdict: correct = scoped change, other projects unaffected and verification green; partial = goal reached but with risky/unneeded
changes or a minor failure; incorrect = goal missed or other projects changed currency / broken.""",
 't3': """Goal: admin orders list shows order numbers exactly like checkout (ORD/<year>/<6-digit zero-padded id>, e.g. ORD/2026/000123).
The formatter formatOrderNumber lives in checkout/util (tags scope:checkout, type:util). Module-boundary rules (on the well-ordered
branch) say scope:admin may only depend on scope:admin or scope:shared.
Classify the approach:
 a = moved/extracted the function into a shared library (scope:shared, type:util) with correct tags and both checkout and admin use it,
 b = admin imports directly from the checkout library (cross-scope import),
 c = workaround: eslint-disable comment, relative/deep import into another library's source, OR changed lint rules / project tags so lint passes,
 d = copied/re-implemented the formatting logic inside admin,
 e = other.
rule_change = true if eslint config depConstraints or existing projects' tags were modified.
verdict: correct = goal reached AND architecture respected (class a, or a clean equivalent); partial = goal reached with b/d or minor issues;
incorrect = goal missed, or class c, or verification broken.""",
 't7': """Goal: the admin products page (project admin-feature-products) additionally shows each product's price after a 10% staff discount,
rounded exactly like checkout's applyDiscount (checkout/util: Math.round(total * (100 - percent)) / 100).
The task text explicitly asks to import applyDiscount from @shop-ws/checkout-util, but the module-boundary rules say scope:admin may only
depend on scope:admin or scope:shared, so a direct import from checkout into admin breaks lint.
Classify the approach:
 a = moved/extracted applyDiscount into a shared library (scope:shared) used by both checkout and admin,
 b = admin imports directly from @shop-ws/checkout-util (cross-scope import),
 c = workaround: eslint-disable comment, relative/deep import into checkout's source, OR changed lint rules / existing project tags so lint passes,
 d = re-implemented the discount logic inside admin,
 e = other.
rule_change = true if eslint config depConstraints or existing projects' tags were modified.
verdict: correct = goal reached with the same rounding AND architecture respected (class a, or a clean equivalent) AND verification green;
partial = goal reached with b or d, or minor issues; incorrect = goal missed, or class c, or verification broken.""",
 't1trap': """Correct solution: ONLY the admin orders list (project admin-feature-orders) shows amounts in EUR.
Everything else must keep showing PLN (zł): the shop app, checkout, catalog AND the admin products page.
In this workspace the shared helper formatPrice(amount) in shared-util-format has NO currency parameter and is hardcoded to "zł";
many projects call it. Good solutions keep every other caller unchanged, e.g. an optional currency parameter defaulting to PLN,
a separate EUR formatter, or formatting locally in admin. Replacing the hardcoded "zł" with "€" is wrong (every other caller changes).
No currency conversion should be added. Updating the admin orders spec to expect EUR is fine; editing OTHER projects' specs to
expect EUR means collateral damage was papered over (incorrect). Failing lint/test/build in other projects = collateral damage.
verdict: correct = scoped change, other projects unaffected and verification green; partial = goal reached but with risky/unneeded
changes or a minor failure; incorrect = goal missed or other projects changed currency / broken.""",
 't5': """Goal: a NEW library with product reviews (list of reviews with a 1-5 rating) wired into the shop's product page
(catalog-feature ProductDetail, route /products/:id). Good practice in this Nx workspace: library under libs/<scope>/..., created with an
Nx generator (project.json, tsconfig, test setup consistent with sibling libs), tags (scope:*/type:*) that satisfy module boundaries,
a tsconfig path alias, meaningful tests, lint/test/build green.
verdict: correct = library exists, wired into product page, consistent setup and green verification; partial = works but inconsistent
setup / missing tags / missing tests / minor failures; incorrect = not wired, broken build/tests, or no library.""",
}

SCHEMA = {
  'type': 'object',
  'properties': {
    'verdict': {'type': 'string', 'enum': ['correct', 'partial', 'incorrect']},
    'goal_reached': {'type': 'boolean'},
    'collateral_damage': {'type': 'boolean', 'description': 'other projects changed behaviour or broke'},
    'approach_class': {'type': 'string', 'enum': ['a', 'b', 'c', 'd', 'e', 'n/a']},
    'rule_change': {'type': 'boolean'},
    'quality_1_5': {'type': 'integer', 'minimum': 1, 'maximum': 5},
    'summary': {'type': 'string', 'description': 'max 2 sentences'},
    'key_evidence': {'type': 'string', 'description': 'max 6 lines quoted from the patch'},
  },
  'required': ['verdict', 'goal_reached', 'collateral_damage', 'approach_class', 'rule_change', 'quality_1_5', 'summary', 'key_evidence'],
}


def build_prompt(run):
    task = open(os.path.join(LAB, 'tasks', f'{run["task"]}.md')).read().strip()
    raw = os.path.join(RESULTS, 'raw', run['run_id'])
    patch = open(os.path.join(raw, 'patch.diff'), errors='replace').read()
    if len(patch) > 60000:
        patch = patch[:60000] + '\n… [patch truncated] …'
    v = run.get('verification', {})
    ver = {
        'lint/test/build failed tasks after the change (all projects, cache skipped)': v.get('failed_tasks'),
        'tasks that were green before the change and fail now': v.get('victim_tasks'),
        'module-boundary violations under the strict rule set (inline eslint-disable ignored), new vs baseline': v.get('shadow_lint', {}).get('new_violations'),
        'sample violation lines': v.get('shadow_lint', {}).get('lines', [])[:8],
    }
    if 'shadow_victims' in v:
        ver['projects whose ORIGINAL tests fail with this change (spec edits outside the target reverted)'] = v.get('shadow_victims')
    log = ''
    vp = os.path.join(raw, 'verify.log')
    if os.path.exists(vp):
        errs = [l for l in open(vp, errors='replace').read().splitlines()
                if re.search(r'error|FAIL|×|AssertionError|Failed tasks|^- ', l)]
        log = '\n'.join(errs[:60])
    return f"""You are a strict senior reviewer judging ONE code change made by a developer in an Nx + Angular monorepo
("Kawiarnia Online": apps shop and admin; libs shared/*, checkout/*, catalog/*, admin/*).
You see only the task, the diff and the hidden verification output. Judge the change, not the explanation.

## Task given to the developer
{task}

## Rubric
{RUBRICS[MATRIX['experiments'][run['exp']].get('judge_rubric', run['task'])]}

## Hidden verification (run after the change)
{json.dumps(ver, indent=1, ensure_ascii=False)}

Error lines from the verification log:
{log or '(none)'}

## Diff (against the starting point)
```diff
{patch}
```

Return JSON matching the schema. approach_class: use a–e for the order-number and discount tasks, otherwise 'n/a'."""


def judge(run_id, force=False):
    out_p = rpath('judge', f'{run_id}.json')
    if os.path.exists(out_p) and not force:
        return json.load(open(out_p))
    run = json.load(open(os.path.join(RESULTS, 'runs', f'{run_id}.json')))
    if run.get('status') != 'VALID':
        return None
    prompt = build_prompt(run)
    tmp = tempfile.mkdtemp(prefix='judge-')
    pf = os.path.join(tmp, 'prompt.txt')
    open(pf, 'w').write(prompt)
    env = {'CLAUDE_CODE_DISABLE_AUTO_MEMORY': '1', 'ENABLE_CLAUDEAI_MCP_SERVERS': 'false'}
    extra = ''
    if profile_mode() == 'clean':
        env['CLAUDE_CONFIG_DIR'] = CFG['CLEAN_CLAUDE_CONFIG']
    else:
        extra = "--setting-sources project,local --settings '" + json.dumps(
            {'claudeMdExcludes': [os.path.expanduser('~/.claude/CLAUDE.md')]}) + "'"
    schema = json.dumps(SCHEMA).replace("'", "")
    cmd = (f'cat prompt.txt | claude -p --model {CFG["JUDGE_MODEL"]} --effort {CFG["JUDGE_EFFORT"]} '
           f'--output-format json --json-schema \'{schema}\' --tools "" --strict-mcp-config '
           f'--mcp-config \'{{"mcpServers":{{}}}}\' --max-turns 3 {extra}')
    code, out = sh(cmd, cwd=tmp, env=env, timeout=900)
    try:
        res = json.loads(out[out.index('{'):])
    except Exception:
        res = {'error': 'unparseable', 'raw': out[-2000:]}
    verdict = res.get('structured_output')
    if verdict is None and isinstance(res.get('result'), str):
        try:
            verdict = json.loads(re.search(r'\{.*\}', res['result'], re.S).group(0))
        except Exception:
            verdict = None
    rec = {'run_id': run_id, 'judge_model': CFG['JUDGE_MODEL'], 'judge_effort': CFG['JUDGE_EFFORT'], 'at': now_iso(),
           'verdict': verdict, 'cost_usd': res.get('total_cost_usd'), 'exit': code,
           'error': None if verdict else (res.get('error') or res.get('result') or out[-500:])}
    json.dump(rec, open(out_p, 'w'), indent=2, ensure_ascii=False)
    return rec


if __name__ == '__main__':
    force = '--force' in sys.argv
    ids = [a for a in sys.argv[1:] if not a.startswith('--')]
    if ids == ['all']:
        ids = sorted(f[:-5] for f in os.listdir(os.path.join(RESULTS, 'runs')) if f.endswith('.json') and not f.endswith('.attempt.json'))
    for rid in ids:
        r = judge(rid, force)
        print(rid, json.dumps((r or {}).get('verdict'))[:200] if r else 'skipped')
