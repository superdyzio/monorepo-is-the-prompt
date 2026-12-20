#!/usr/bin/env python3
"""Retro count, no new runs: did agents follow the documentation pointers they were given?

The Nx AI CLAUDE.md (nx configure-ai-agents) points the agent at docs four ways:
  "check nx_docs or --help first when unsure", "check node_modules/@nx/<plugin>/PLUGIN.md",
  "invoke the nx-workspace skill first" (exploring), "invoke the nx-generate skill FIRST" (scaffolding).
This script counts, over every recorded agent run (pilots, selftest and exp4b excluded = the 332 in the talk),
how often each pointer was followed, plus any web lookups (WebSearch was available, WebFetch was not).

Usage: python3 harness/retro_doc_pointers.py [repo_root]   -> results/retro-doc-pointers.{json,md}
"""
import collections, glob, json, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SKIP = ('pilot', 'selftest', 'raw-', 'invalid', 'exp4b')
files = sorted(glob.glob(f'{ROOT}/results/raw/*/stream.jsonl') + glob.glob(f'{ROOT}/results/expl/raw/*/stream.jsonl'))
TASK_SCAFFOLD = ('exp5-',)  # t5: create a new library = the task the nx-generate pointer is for

runs = []
for f in files:
    run = os.path.basename(os.path.dirname(f))
    if run.startswith(SKIP):
        continue
    init, calls = {}, []
    for ln in open(f, encoding='utf-8', errors='replace'):
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if e.get('type') == 'system' and e.get('subtype') == 'init':
            init = e
        if e.get('type') == 'assistant':
            for b in e.get('message', {}).get('content', []) or []:
                if b.get('type') == 'tool_use':
                    calls.append((b.get('name', ''), b.get('input') or {}))
    plugins = [p.get('name') for p in init.get('plugins', []) or []]
    nx_ai = 'nx' in plugins
    model = str(init.get('model', '?'))
    model = 'Haiku' if 'haiku' in model else 'Opus' if 'opus' in model else 'Sonnet' if 'sonnet' in model else model
    c = collections.Counter()
    for name, inp in calls:
        s = json.dumps(inp)
        if 'nx_docs' in name:
            c['nx_docs'] += 1
        elif name.startswith('mcp__'):
            c['other_mcp'] += 1
        elif name in ('WebSearch', 'WebFetch'):
            c['web'] += 1
        elif name == 'Skill':
            sk = str(inp.get('skill') or inp.get('command') or '').split(':')[-1]
            c['skill:' + sk] += 1
        elif name == 'Read' and re.search(r'PLUGIN\.md|node_modules/(@nx|nx)/\S*\.md', s):
            c['plugin_md'] += 1
        elif name == 'Bash':
            cmd = str(inp.get('command', ''))
            if re.search(r'PLUGIN\.md|node_modules/(@nx|nx)/\S*\.md', cmd):
                c['plugin_md'] += 1
            if re.search(r'\bnx\b.*--help', cmd):
                c['nx_help'] += 1
            if re.search(r'\b(curl|wget)\b.*https?://', cmd):
                c['web'] += 1
    runs.append({'run': run, 'nx_ai': nx_ai, 'model': model, 'scaffold_task': run.startswith(TASK_SCAFFOLD),
                 'tool_calls': len(calls), 'counts': dict(c)})

def n_runs(pred, key):
    sel = [r for r in runs if pred(r)]
    return sum(1 for r in sel if any(k == key or k.startswith(key) for k in r['counts'])), len(sel)

nxai = lambda r: r['nx_ai']
summary = {
    'runs_total': len(runs),
    'runs_with_nx_ai_claude_md': sum(map(nxai, runs)),
    'nx_docs (MCP docs tool)': n_runs(nxai, 'nx_docs'),
    'PLUGIN.md / node_modules docs read': n_runs(nxai, 'plugin_md'),
    'web lookup (WebSearch, curl; WebFetch not available)': n_runs(lambda r: True, 'web'),
    'nx ... --help': n_runs(nxai, 'nx_help'),
    'nx --help, scaffolding task': n_runs(lambda r: nxai(r) and r['scaffold_task'], 'nx_help'),
    'nx-generate skill, scaffolding task': n_runs(lambda r: nxai(r) and r['scaffold_task'], 'skill:nx-generate'),
    'nx-generate skill, other tasks': n_runs(lambda r: nxai(r) and not r['scaffold_task'], 'skill:nx-generate'),
    'nx-workspace skill ("invoke first")': n_runs(nxai, 'skill:nx-workspace'),
}
for m in ('Haiku', 'Sonnet', 'Opus'):
    summary[f'nx-workspace skill, {m}'] = n_runs(lambda r, m=m: nxai(r) and r['model'] == m, 'skill:nx-workspace')
os.makedirs(f'{ROOT}/results', exist_ok=True)
json.dump({'summary': summary, 'runs': runs}, open(f'{ROOT}/results/retro-doc-pointers.json', 'w'), indent=1)
lines = ['# Retro count: did agents follow the doc pointers?', '',
         'No new runs. Counted over the recorded transcripts by `harness/retro_doc_pointers.py`.', '',
         '| Pointer | Runs that followed it |', '|---|---|']
for k, v in summary.items():
    if isinstance(v, tuple):
        lines.append(f'| {k} | {v[0]} of {v[1]} |')
lines += ['', f"Runs: {summary['runs_total']} (with the Nx AI CLAUDE.md: {summary['runs_with_nx_ai_claude_md']}).",
          'Caveat: WebFetch was not in the agents\' tool list, and no CLAUDE.md or commit message in the experiments held a URL, '
          'so this says nothing yet about an explicit link; that needs its own run.']
open(f'{ROOT}/results/retro-doc-pointers.md', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
