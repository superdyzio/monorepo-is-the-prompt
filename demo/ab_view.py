#!/usr/bin/env python3
"""Live view for demo/live-exp3-ab.sh: two agent streams (stream-json) side by side, one line per step,
then what each agent changed. Python 3.9+ (macOS system python), standard library only.

  ab_view.py <demo_dir> [--pids PID_A PID_B] [--summary-only] [--replay]

<demo_dir>/a = messy repo (baseline/chaos + Nx AI files), <demo_dir>/b = tidy repo (baseline/order-nx-ai).
Each side has repo/, stream.jsonl and stream.jsonl.err.
"""
import json, os, re, shutil, subprocess, sys, textwrap, time

TIMEOUT = float(os.environ.get('DEMO_TIMEOUT', '240'))
SIDES = [('a', 'messy', '\033[1;38;5;208m'), ('b', 'tidy ', '\033[1;38;5;39m')]
DIM, BOLD, RESET, GREEN, RED, YEL = '\033[2m', '\033[1m', '\033[0m', '\033[1;32m', '\033[1;31m', '\033[1;33m'
LINT_ERR = re.compile(r'\d+:\d+\s+error\s+.*@nx/enforce-module-boundaries')
IMPORT_RX = re.compile(r"import\s+[^;]*?from\s+'(@shop-ws/[^']+)'\s*;?", re.S)
WIDTH = max(80, shutil.get_terminal_size((120, 40)).columns)


def cut(s, n):
    s = ' '.join(str(s).split())
    return s if len(s) <= n else s[:max(0, n - 1)] + '…'


def rel(path):
    p = str(path or '')
    return p.split('/repo/', 1)[1] if '/repo/' in p else p


def first_sentence(text):
    t = ' '.join(text.split())
    m = re.match(r'(.+?[.!?])(\s|$)', t)
    return m.group(1) if m else t


def tool_line(name, inp):
    inp = inp or {}
    if name == 'Bash':
        cmd = [c for c in str(inp.get('command', '')).strip().splitlines()
               if c.strip() and not c.strip().startswith(('set -', '#'))]
        return '$ ' + (cmd[0] if cmd else '') + (' …' if len(cmd) > 1 else '')
    if name == 'Read':
        return 'read ' + rel(inp.get('file_path'))
    if name in ('Edit', 'MultiEdit'):
        return '✎ ' + rel(inp.get('file_path'))
    if name == 'Write':
        return '✎ new ' + rel(inp.get('file_path'))
    if name in ('Glob', 'Grep'):
        return name.lower() + ' ' + str(inp.get('pattern', ''))
    if name == 'Skill':
        return 'skill ' + str(inp.get('skill') or inp.get('name') or inp.get('command') or '')
    if name.startswith('mcp__'):
        return 'Nx MCP ' + name.split('__')[-1]
    if name == 'ToolSearch':
        return 'tool search ' + str(inp.get('query', ''))
    if name in ('Task', 'Agent'):
        return 'subagent ' + str(inp.get('description', ''))
    if name == 'TodoWrite':
        return 'todo list'
    return name


def result_text(c):
    s = c.get('content')
    if isinstance(s, list):
        s = ' '.join(x.get('text', '') for x in s if isinstance(x, dict))
    return str(s or '')


class Side:
    def __init__(self, root, key, label, color):
        self.dir = os.path.join(root, key)
        self.repo = os.path.join(self.dir, 'repo')
        self.stream = os.path.join(self.dir, 'stream.jsonl')
        self.label, self.color = label, color
        self.pos, self.buf = 0, ''
        self.result, self.model = None, None
        self.saw_rules = self.saw_lint_error = False
        self.tools = 0
        self.done_at = None
        self.dead = False

    def read_new(self):
        try:
            with open(self.stream, 'r', encoding='utf-8', errors='replace') as f:
                f.seek(self.pos)
                chunk = f.read()
                self.pos = f.tell()
        except FileNotFoundError:
            return []
        self.buf += chunk
        *lines, self.buf = self.buf.split('\n')
        out = []
        for ln in lines:
            try:
                out.append(json.loads(ln))
            except ValueError:
                pass
        return out


def emit(side, t0, text, style=''):
    el = int(time.time() - t0)
    head = f' {side.color}{side.label}{RESET} {DIM}{el // 60}:{el % 60:02d}{RESET}  '
    print(head + style + cut(text, WIDTH - 15) + (RESET if style else ''), flush=True)


def handle(side, ev, t0, live=True):
    typ = ev.get('type')
    if typ == 'system' and ev.get('subtype') == 'init':
        side.model = ev.get('model')
    elif typ == 'assistant':
        for c in ev.get('message', {}).get('content', []) or []:
            if c.get('type') == 'text' and c.get('text', '').strip():
                if live:
                    emit(side, t0, '“' + first_sentence(c['text']) + '”', '\033[3m')
            elif c.get('type') == 'tool_use':
                side.tools += 1
                if live:
                    emit(side, t0, tool_line(c.get('name', ''), c.get('input')), DIM)
    elif typ == 'user':
        content = ev.get('message', {}).get('content')
        for c in content if isinstance(content, list) else []:
            if c.get('type') != 'tool_result':
                continue
            txt = result_text(c)
            if not side.saw_rules and 'depConstraints' in txt:
                side.saw_rules = True
                if live:
                    emit(side, t0, '★ saw the module-boundary rules (depConstraints)', YEL)
            if not side.saw_lint_error and LINT_ERR.search(txt):
                side.saw_lint_error = True
                if live:
                    emit(side, t0, '✖ hit a module-boundary lint error', RED)
    elif typ == 'result':
        side.result = ev
        side.done_at = time.time()
        if live:
            secs = (ev.get('duration_ms') or 0) / 1000
            cost = ev.get('total_cost_usd')
            extra = f' · ${cost:.2f}' if isinstance(cost, (int, float)) else ''
            emit(side, t0, f'✓ done in {secs:.0f} s · {ev.get("num_turns", "?")} turns{extra}', GREEN)


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (OSError, TypeError):
        return False


def git(repo, *args):
    r = subprocess.run(['git', '-C', repo] + list(args), capture_output=True, text=True)
    return r.stdout


def admin_imports(repo):
    """Import statements from @shop-ws/* that are new in admin's (non-spec) code, one line each."""
    names = git(repo, 'diff', '--cached', '--name-only', 'main', '--', 'libs/admin').split()
    stmts, pkgs = [], []
    for f in names:
        if not f.endswith('.ts') or f.endswith('.spec.ts'):
            continue
        path = os.path.join(repo, f)
        after = open(path, encoding='utf-8', errors='replace').read() if os.path.exists(path) else ''
        before = git(repo, 'show', 'main:' + f)
        old = {' '.join(m.group(0).split()) for m in IMPORT_RX.finditer(before)}
        for m in IMPORT_RX.finditer(after):
            st = ' '.join(m.group(0).split()).replace('{ ', '{ ').replace(', }', ' }')
            if st not in old and st not in stmts:
                stmts.append(st)
                if m.group(1) not in pkgs:
                    pkgs.append(m.group(1))
    return stmts, pkgs


def summary(sides):
    picks = []
    for s in sides:
        print()
        r = s.result or {}
        secs = (r.get('duration_ms') or 0) / 1000
        cost = r.get('total_cost_usd')
        bits = [f'{secs:.0f} s'] if r else ['no result']
        if isinstance(cost, (int, float)):
            bits.append(f'${cost:.2f}')
        bits.append('read the boundary rules' if s.saw_rules else 'never saw the boundary rules')
        print(f'{s.color}━━ {s.label.strip()} repo{RESET} {DIM}· ' + ' · '.join(bits) + RESET)
        if not os.path.isdir(s.repo):
            print('   (repo missing: run --prepare)')
            continue
        subprocess.run(['git', '-C', s.repo, 'add', '-A'], capture_output=True)
        files = [ln for ln in git(s.repo, 'diff', '--cached', '--name-status', '-M', 'main').splitlines() if ln.strip()]
        print(f'   {BOLD}changed files{RESET}' + ('' if files else ': none'))
        for ln in files[:8]:
            print('     ' + cut(ln.replace('\t', '  '), WIDTH - 6))
        if len(files) > 8:
            print(f'     … {len(files) - 8} more')
        lines, pkgs = admin_imports(s.repo)
        picks.append((s, pkgs))
        if lines:
            print(f'   {BOLD}new import in admin code{RESET}')
            for ln in lines[:4]:
                print('     + ' + cut(ln, WIDTH - 8))
        if r.get('result'):
            print(f'   {BOLD}agent{RESET}')
            for ln in textwrap.wrap(' '.join(str(r['result']).split()), WIDTH - 8)[:6]:
                print('     ' + ln)
        elif not r:
            err = os.path.join(s.dir, 'stream.jsonl.err')
            tail = open(err, errors='replace').read().strip().splitlines()[-3:] if os.path.exists(err) else []
            for ln in tail:
                print(f'     {RED}{cut(ln, WIDTH - 6)}{RESET}')
    if picks:
        print()
        parts = []
        for s, pkgs in picks:
            target = ', '.join(pkgs) if pkgs else '(no new import in admin)'
            parts.append(f'{s.color}{s.label.strip()}{RESET}: admin → {BOLD}{target}{RESET}')
        print(' Same sentence, same model, same Nx AI setup.   ' + '   '.join(parts))
        print()


def main(argv):
    root = argv[1]
    pids = []
    if '--pids' in argv:
        i = argv.index('--pids')
        pids = [int(x) for x in argv[i + 1:i + 3]]
    sides = [Side(root, k, l, c) for k, l, c in SIDES]
    if '--summary-only' in argv:
        for s in sides:
            for ev in s.read_new():
                handle(s, ev, 0, live=False)
        summary(sides)
        return 0
    t0 = time.time()
    shown_model = False
    try:
        while True:
            for s in sides:
                for ev in s.read_new():
                    handle(s, ev, t0)
                    if not shown_model and s.model:
                        shown_model = True
                        print(f' {DIM}model: {s.model}{RESET}', flush=True)
            for i, s in enumerate(sides):
                if s.result is None and not s.dead and len(pids) == 2 and not alive(pids[i]):
                    for ev in s.read_new():
                        handle(s, ev, t0)
                    s.dead = True
                    if s.result is None:
                        emit(s, t0, '✖ the agent stopped without a result (see the summary below)', RED)
            if all(s.result is not None or s.dead for s in sides):
                break
            if time.time() - t0 > TIMEOUT:
                print(f' {RED}stopped waiting after {TIMEOUT:.0f} s{RESET}')
                break
            time.sleep(0.15)
    except KeyboardInterrupt:
        print(f' {RED}interrupted{RESET}')
    summary(sides)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
