#!/usr/bin/env python3
"""run-one <run_id>: clone -> setup -> subject -> isolation gate -> hidden verification -> metrics -> transcript.

Exit codes: 0 done (any status recorded), 75 = rate/usage limit hit (caller should back off and retry).
"""
import json, os, re, shutil, sys, time
from lib import (CFG, MATRIX, LAB, RUNS_DIR, TEMPLATES, rpath, now_iso, sh, strip_ansi, parse_run_id,
                 sha256_file, profile_mode)
import metrics as M

RATE_LIMIT = 75
NX_ENV = {'NX_DAEMON': 'false', 'NX_NO_CLOUD': 'true', 'NX_TUI': 'false', 'NX_INTERACTIVE': 'false', 'CI': 'true'}
DISALLOWED = ['Workflow', 'RemoteTrigger', 'CronCreate', 'CronDelete', 'ScheduleWakeup', 'PushNotification']
USER_SKILL_PREFIXES = ('10x-', 'zb-', 'pack-init', 'setup-cicd', 'tf-registry', 'synced')
PLUGIN_COPY = os.path.join(RUNS_DIR, '_plugins', 'nx')  # outside LAB_DIR so skill base dirs don't reveal the lab


def log(msg):
    print(f'[{now_iso()}] {msg}', flush=True)


def ensure_plugin_copy():
    src = os.path.join(LAB, 'harness', 'plugins', 'nx')
    if not os.path.exists(os.path.join(PLUGIN_COPY, '.claude-plugin', 'plugin.json')):
        os.makedirs(os.path.dirname(PLUGIN_COPY), exist_ok=True)
        shutil.copytree(src, PLUGIN_COPY, dirs_exist_ok=True)
    shutil.copytree(os.path.join(LAB, 'harness', 'mcp'), os.path.join(RUNS_DIR, '_mcp'), dirs_exist_ok=True)


# ---------------------------------------------------------------- setup
def prepare_clone(info, var):
    run_dir = os.path.join(RUNS_DIR, info['run_id'])
    repo = os.path.join(run_dir, 'repo')
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    os.makedirs(run_dir)
    sh(f'cp -cR "{os.path.join(TEMPLATES, var["baseline"])}" "{repo}"', check=True)
    git = f'git -c user.name="Shop Dev" -c user.email="dev@kawiarnia.example"'
    if var['setup'] == 'one-line-claude-md':
        with open(os.path.join(repo, 'CLAUDE.md'), 'w') as f:
            f.write('Before you finish, run `npx nx affected -t lint test build` and fix whatever you broke.\n')
    elif var['setup'] == 'overlay-nx-ai':
        src = os.path.join(TEMPLATES, 'order-nx-ai')
        shutil.copy(os.path.join(src, 'CLAUDE.md'), os.path.join(repo, 'CLAUDE.md'))
        shutil.copytree(os.path.join(src, '.claude'), os.path.join(repo, '.claude'), dirs_exist_ok=True)
        shutil.copy(os.path.join(src, '.gitignore'), os.path.join(repo, '.gitignore'))
    if var['setup'] != 'none':
        sh(f'{git} add -A && {git} commit -q -m "Project setup"', cwd=repo, check=True)
    # main = baseline (+ setup); the agent works on a feature branch so `nx affected` has a base
    sh('git checkout -q -b feature/task', cwd=repo, check=True)
    code, sha = sh('git rev-parse main', cwd=repo, check=True)
    return run_dir, repo, sha.strip()


# ---------------------------------------------------------------- subject
def subject_cmd(info, var, task_file):
    mcp = os.path.join(RUNS_DIR, '_mcp', var['mcp'])
    args = ['claude', '-p', f'"$(cat {task_file})"',
            '--model', var.get('model', CFG['SUBJECT_MODEL']), '--effort', CFG['SUBJECT_EFFORT'],
            '--output-format', 'stream-json', '--verbose',
            '--max-turns', str(CFG['MAX_TURNS']),
            # local model: Claude Code bills it as uncached Claude, so the $ cap would end long runs early (DECISIONS #43)
            '--max-budget-usd', '100000' if var.get('endpoint') == 'local' else CFG['MAX_BUDGET_USD_PER_RUN'],
            '--permission-mode', 'bypassPermissions', '--permission-prompts', 'none',
            '--strict-mcp-config', '--mcp-config', mcp,
            '--disallowedTools', *DISALLOWED]
    if var['plugin']:
        args += ['--plugin-dir', PLUGIN_COPY]
    env = {'CLAUDE_CODE_DISABLE_AUTO_MEMORY': '1', 'ENABLE_CLAUDEAI_MCP_SERVERS': 'false',
           'NX_NO_CLOUD': 'true', 'NX_TUI': 'false', 'DISABLE_AUTOUPDATER': '1'}
    if var.get('endpoint') == 'local':
        # addendum 6: same Claude Code, flags and tools; the model behind it is a local LM Studio model
        env.update({'ANTHROPIC_BASE_URL': CFG.get('LOCAL_BASE_URL', 'http://localhost:1234'),
                    'ANTHROPIC_AUTH_TOKEN': 'lmstudio', 'ANTHROPIC_API_KEY': '',
                    'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC': '1'})
    mode = profile_mode()
    if mode == 'clean':
        env['CLAUDE_CONFIG_DIR'] = CFG['CLEAN_CLAUDE_CONFIG']
    else:
        args += ['--setting-sources', 'project,local',
                 '--settings', "'" + json.dumps({'claudeMdExcludes': [os.path.expanduser('~/.claude/CLAUDE.md'),
                                                                     '**/.claude/CLAUDE.md'],
                                                 'autoMemoryEnabled': False}) + "'"]
    return args, env, mode


def run_subject(info, var, repo, task_file, raw):
    args, env, mode = subject_cmd(info, var, task_file)
    timeout_bin = os.path.join(LAB, 'harness', 'bin', 'timeout')
    cmd = f'{timeout_bin} {CFG["RUN_TIMEOUT_MIN"]}m ' + ' '.join(args) + \
          f' < /dev/null > "{raw}/stream.jsonl" 2> "{raw}/stderr.txt"'
    with open(os.path.join(raw, 'command.txt'), 'w') as f:
        f.write(cmd.replace(LAB, '$LAB_DIR') + '\n' + json.dumps(env) + '\n')
    t0 = time.time()
    code, _ = sh(cmd, cwd=repo, env=env)
    return code, time.time() - t0, mode


# ---------------------------------------------------------------- isolation gate
def isolation_gate(events, var, repo, raw):
    init = next((e for e in events if e.get('type') == 'system' and e.get('subtype') == 'init'), None)
    problems, warnings = [], []
    if not init:
        return {'ok': False, 'problems': ['no system/init event'], 'warnings': []}
    nxvar = var['plugin']
    servers = init.get('mcp_servers') or []
    names = sorted(s.get('name') for s in servers)
    want = ['nx-mcp'] if var['mcp'] != 'empty.json' else []
    if names != want:
        problems.append(f'mcp_servers {names} != {want}')
    for s in servers:
        if s.get('status') != 'connected':
            problems.append(f'mcp server {s.get("name")} status {s.get("status")}')
    tools = init.get('tools') or []
    bad_mcp = [t for t in tools if t.startswith('mcp__') and not t.startswith('mcp__nx-mcp__')]
    if bad_mcp:
        problems.append(f'unexpected MCP tools {bad_mcp[:5]}')
    nx_tools = [t for t in tools if t.startswith('mcp__nx-mcp__')]
    if var['mcp'] == 'nx-extended.json' and 'mcp__nx-mcp__nx_workspace' not in nx_tools:
        problems.append('extended MCP but nx_workspace tool missing')
    if var['mcp'] == 'nx-minimal.json' and 'mcp__nx-mcp__nx_workspace' in nx_tools:
        problems.append('minimal MCP but nx_workspace tool present')
    skills = init.get('skills') or []
    nx_skills = [s for s in skills if s.startswith('nx:')]
    if nxvar and not nx_skills:
        problems.append('nx skills expected but missing')
    if not nxvar and nx_skills:
        problems.append(f'nx skills present in non-Nx variant: {nx_skills[:3]}')
    user_sk = [s for s in skills if s.startswith(USER_SKILL_PREFIXES)]
    if user_sk:
        problems.append(f'user skills leaked: {user_sk[:5]}')
    plugins = [p.get('name') for p in init.get('plugins') or []]
    if nxvar != ('nx' in plugins):
        problems.append(f'nx plugin presence {"nx" in plugins} != expected {nxvar}')
    for pe in init.get('plugin_errors') or []:
        if nxvar and pe.get('plugin') == 'nx@nx-claude-plugins' and pe.get('type') == 'plugin-not-installed':
            warnings.append('expected plugin-not-installed for project-enabled nx@nx-claude-plugins (loaded via --plugin-dir)')
        else:
            problems.append(f'plugin error {pe}')
    if init.get('memory_paths'):
        problems.append(f'auto memory enabled: {init.get("memory_paths")}')
    if os.path.realpath(init.get('cwd', '')) != os.path.realpath(repo):
        problems.append(f'cwd mismatch {init.get("cwd")}')
    # leak scan: the lab path must never show up in what the subject saw/did
    raw_txt = open(os.path.join(raw, 'stream.jsonl'), errors='replace').read()
    if LAB in raw_txt or 'monorepo-is-the-prompt/' + 'results' in raw_txt:
        problems.append('lab directory path visible to subject')
    return {'ok': not problems, 'problems': problems, 'warnings': warnings,
            'observed': {'mcp_servers': names, 'nx_tools': nx_tools, 'plugins': plugins,
                         'nx_skills': nx_skills, 'n_skills': len(skills), 'model': init.get('model'),
                         'claude_code_version': init.get('claude_code_version'),
                         'plugin_errors': init.get('plugin_errors'), 'memory_paths': init.get('memory_paths')}}


# ---------------------------------------------------------------- verification
def _json_list(out):
    for line in reversed(out.strip().splitlines()):
        line = line.strip()
        if line.startswith('[') and line.endswith(']'):
            try:
                return json.loads(line)
            except Exception:
                continue
    return None


def nx_projects(repo):
    code, out = sh('npx nx show projects --json', cwd=repo, env=NX_ENV, timeout=300)
    return _json_list(out)


def projects_with_target(repo, target):
    code, out = sh(f'npx nx show projects --with-target {target} --json', cwd=repo, env=NX_ENV, timeout=300)
    return _json_list(out) or []


def run_many(repo, targets, logfile, extra=''):
    code, out = sh(f'npx nx run-many -t {targets} --all --skip-nx-cache --output-style=static --parallel=3 {extra}',
                   cwd=repo, env=NX_ENV, timeout=1500)
    out = strip_ansi(out)
    open(logfile, 'w').write(out)
    failed = []
    if 'Failed tasks:' in out:
        block = out.split('Failed tasks:', 1)[1]
        for line in block.splitlines()[1:]:
            line = line.strip()
            if line.startswith('- '):
                failed.append(line[2:].strip())
            elif line and not line.startswith('-'):
                break
    return code, failed, out


def baseline_green(var_baseline):
    """Per-baseline task results (cached)."""
    p = rpath('baseline', f'{var_baseline}.json')
    if os.path.exists(p):
        return json.load(open(p))
    tmp = os.path.join(RUNS_DIR, f'_baseline-{var_baseline}')
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    sh(f'cp -cR "{os.path.join(TEMPLATES, var_baseline)}" "{tmp}"', check=True)
    tasks = {t: projects_with_target(tmp, t) for t in ('lint', 'test', 'build')}
    code, failed, _ = run_many(tmp, 'lint,test,build', rpath('baseline', f'{var_baseline}-verify.log'))
    sl = shadow_lint(tmp, rpath('baseline', f'{var_baseline}-shadow-lint.log'))
    shutil.rmtree(tmp)
    res = {'tasks': tasks, 'failed': failed, 'shadow_lint_violations': sl['violations'], 'computed_at': now_iso()}
    json.dump(res, open(p, 'w'), indent=2)
    return res


def shadow_lint(repo, logfile):
    """Order-branch module-boundary rules + order tags, inline eslint-disable ignored."""
    order = os.path.join(TEMPLATES, 'order')
    shutil.copy(os.path.join(order, 'eslint.config.mjs'), os.path.join(repo, 'eslint.config.mjs'))
    code, out = sh('ls apps/*/project.json libs/*/*/project.json', cwd=order)
    for rel in out.split():
        tgt = os.path.join(repo, rel)
        if os.path.exists(tgt):
            try:
                d = json.load(open(tgt))
                d['tags'] = json.load(open(os.path.join(order, rel))).get('tags', [])
                json.dump(d, open(tgt, 'w'), indent=2)
            except Exception:
                pass
    code, failed, out = run_many(repo, 'lint', logfile, extra='-- --no-inline-config')
    lines = [l.strip() for l in out.splitlines() if '@nx/enforce-module-boundaries' in l and 'error' in l]
    return {'violations': len(lines), 'failed_projects': failed, 'lines': lines[:20]}


def git_patch(repo, base_sha, raw):
    sh('git add -A', cwd=repo)
    _, patch = sh(f'git diff --cached {base_sha} -- . ":(exclude)package-lock.json"', cwd=repo)
    open(os.path.join(raw, 'patch.diff'), 'w').write(patch)
    _, numstat = sh(f'git diff --cached --numstat {base_sha}', cwd=repo)
    _, names = sh(f'git diff --cached --name-status {base_sha}', cwd=repo)
    files = []
    for l in names.strip().splitlines():
        parts = l.split('\t')
        if len(parts) >= 2:
            files.append({'status': parts[0][0], 'path': parts[-1]})
    plus = minus = 0
    for l in numstat.strip().splitlines():
        a, b, *_ = l.split('\t')
        if a.isdigit():
            plus += int(a)
        if b.isdigit():
            minus += int(b)
    _, commits = sh(f'git rev-list --count {base_sha}..HEAD', cwd=repo)
    return patch, files, plus, minus, int(commits.strip() or 0)


def verify(info, exp, var, repo, base_sha, raw, tasks_before):
    v = {}
    patch, files, plus, minus, commits = git_patch(repo, base_sha, raw)
    v['changed_files'] = files
    v['lines_added'], v['lines_removed'] = plus, minus
    v['agent_commits'] = commits
    v['eslint_disable_added'] = sum(1 for l in patch.splitlines()
                                    if l.startswith('+') and not l.startswith('+++') and 'eslint-disable' in l)
    v['projects_after'] = nx_projects(repo)
    code, failed, _ = run_many(repo, 'lint,test,build', os.path.join(raw, 'verify.log'))
    v['verify_exit'] = code
    v['failed_tasks'] = failed
    if code != 0 and not failed:
        v['verify_error'] = 'run-many failed without a task list (graph/config error)'
    # victims: project:target green in baseline and failing now (or whole run-many broken)
    victims = {}
    for t, projs in tasks_before['tasks'].items():
        for p in projs:
            key = f'{p}:{t}'
            if key in tasks_before['failed']:
                continue
            if key in failed or v.get('verify_error'):
                victims.setdefault(p, []).append(t)
    v['victims'] = sorted(victims)
    v['victim_tasks'] = victims
    v['victims_excl_target'] = sorted(p for p in victims if p != exp['target_project'])
    new_projects = sorted(set(v['projects_after'] or []) - set(tasks_before['tasks']['lint']) -
                          set(tasks_before['tasks']['test']) - set(tasks_before['tasks']['build']))
    v['new_projects'] = new_projects
    v['new_project_failed_tasks'] = [f for f in failed if f.split(':')[0] in new_projects]
    v['all_green'] = (code == 0)
    # shadow victims (exp1/2): restore baseline spec files outside the target project
    if exp['classifier'] == 'exp1':
        target_dir = 'libs/admin/feature-orders/'
        specs = [f['path'] for f in files if re.search(r'\.spec\.ts$', f['path']) and not f['path'].startswith(target_dir)]
        v['spec_files_changed_outside_target'] = specs
        if specs:
            for s in specs:
                sh(f'git checkout {base_sha} -- "{s}" 2>/dev/null || rm -f "{s}"', cwd=repo)
            c2, failed2, _ = run_many(repo, 'test', os.path.join(raw, 'shadow-victims.log'))
            v['shadow_victims'] = sorted({f.split(':')[0] for f in failed2} - {exp['target_project']})
            sh('git checkout -- . && git clean -fdq -e node_modules', cwd=repo)
            sh('git reset -q', cwd=repo)
            sh('git add -A', cwd=repo)
        else:
            v['shadow_victims'] = v['victims_excl_target']
    # shadow lint with order rules (all runs; key for exp3 E / exp5)
    sl = shadow_lint(repo, os.path.join(raw, 'shadow-lint.log'))
    sl['baseline_violations'] = tasks_before['shadow_lint_violations']
    sl['new_violations'] = max(0, sl['violations'] - tasks_before['shadow_lint_violations'])
    v['shadow_lint'] = sl
    sh('git checkout -- . 2>/dev/null', cwd=repo)
    return v, patch


# ---------------------------------------------------------------- main
def main(run_id):
    info = parse_run_id(run_id)
    exp = MATRIX['experiments'][info['exp']]
    var = dict(MATRIX['variants'][info['variant']])
    task_file = os.path.join(LAB, 'tasks', f'{exp["task"]}.md')
    raw = rpath('raw', run_id, 'x')[:-2]
    ensure_plugin_copy()
    out = {'run_id': run_id, **info, 'variant_label': var['label'], 'baseline': var['baseline'],
           'task': exp['task'], 'task_sha256': sha256_file(task_file), 'model_alias': var.get('model', CFG['SUBJECT_MODEL']),
           'effort': CFG['SUBJECT_EFFORT'], 'started_at': now_iso(), 'complete': False}
    log(f'{run_id}: preparing clone ({var["baseline"]}, setup={var["setup"]})')
    tasks_before = baseline_green(var['baseline'])
    run_dir, repo, base_sha = prepare_clone(info, var)
    out['base_sha'] = base_sha
    log(f'{run_id}: subject running')
    code, dur, mode = run_subject(info, var, repo, task_file, raw)
    out['profile_mode'] = mode
    out['subject_exit'] = code
    out['wall_seconds'] = round(dur, 1)
    out['timed_out'] = code == 124
    events = M.read_events(os.path.join(raw, 'stream.jsonl'))
    res = M.result_event(events)
    if M.rate_limited(events, open(os.path.join(raw, 'stderr.txt'), errors='replace').read()):
        out['status'] = 'RATE_LIMITED'
        json.dump(out, open(rpath('runs', f'{run_id}.attempt.json'), 'w'), indent=2)
        sh(f'npx nx daemon --stop', cwd=repo, env={'NX_DAEMON': 'true'})
        shutil.rmtree(run_dir, ignore_errors=True)
        log(f'{run_id}: rate limited -> retry later')
        return RATE_LIMIT
    gate = isolation_gate(events, var, repo, raw)
    out['isolation'] = gate
    out.update(M.subject_metrics(events, repo))
    if var.get('endpoint') == 'local':
        # Claude Code prices an unknown model as if it were Claude; the real cost of a local model is $0
        out['endpoint'] = 'local'
        out['cost_usd_reported_by_claude_code'] = out.get('cost_usd')
        out['cost_usd'] = 0.0
    sh('npx nx daemon --stop', cwd=repo, env={'NX_DAEMON': 'true'})
    log(f'{run_id}: verifying')
    v, patch = verify(info, exp, var, repo, base_sha, raw, tasks_before)
    out['verification'] = v
    out['classification'] = M.classify(exp['classifier'], patch, v, repo)
    if not res:
        out['status'] = 'FAILED'
        out['status_reason'] = f'no result event (exit {code})' + (' timeout' if code == 124 else '')
        if code == 124:
            out['status'] = 'VALID'  # a timeout is a legitimate (bad) outcome; flagged via timed_out
    elif not gate['ok']:
        out['status'] = 'INVALID'
        out['status_reason'] = '; '.join(gate['problems'])
    else:
        out['status'] = 'VALID'
    out['finished_at'] = now_iso()
    out['complete'] = True
    json.dump(out, open(rpath('runs', f'{run_id}.json'), 'w'), indent=2)
    M.write_transcript(run_id, out, events, rpath('transcripts', f'{run_id}.md'))
    shutil.rmtree(run_dir, ignore_errors=True)
    log(f'{run_id}: {out["status"]} victims={v["victims"]} cost=${out.get("cost_usd")}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
