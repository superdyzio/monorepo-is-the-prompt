"""Shared helpers for the harness (stdlib only)."""
import json, os, re, subprocess, time, datetime, hashlib, statistics

HARNESS = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HARNESS)


def load_config():
    cfg = {}
    for line in open(os.path.join(HARNESS, 'config.sh')):
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        cfg[k] = v
    for k in ('PARALLEL', 'N_MAIN', 'N_COUNT', 'MAX_TURNS', 'RUN_TIMEOUT_MIN', 'MAX_CI_PIPELINES', 'N_EXPL', 'N_SCALE'):
        if k not in cfg:
            continue
        cfg[k] = int(cfg[k])
    # overrides written by the orchestrator (e.g. N_COUNT cut) live in results/overrides.json
    ov = os.path.join(LAB, 'results', 'overrides.json')
    if os.path.exists(ov):
        cfg.update(json.load(open(ov)))
    return cfg


# LAB_EXPL=1: exploratory round (run after the slide data was frozen). Separate matrix and results tree,
# so nothing here can leak into results/runs, summary.json or slides-data.json.
EXPL = os.environ.get('LAB_EXPL') == '1'


def load_matrix():
    name = 'experiments-expl.yaml' if EXPL else 'experiments.yaml'
    txt = ''.join(l for l in open(os.path.join(HARNESS, name)) if not l.lstrip().startswith('#'))
    return json.loads(txt)


CFG = load_config()
MATRIX = load_matrix()
RUNS_DIR = CFG['RUNS_DIR']
RESULTS = os.path.join(LAB, 'results', 'expl') if EXPL else os.path.join(LAB, 'results')
TEMPLATES = os.path.join(RUNS_DIR, '_templates')


def rpath(*p):
    full = os.path.join(RESULTS, *p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    return full


def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


def sh(cmd, cwd=None, env=None, timeout=None, check=False):
    """Run a shell command, return (code, combined output)."""
    e = os.environ.copy()
    for k in ('CLAUDECODE', 'CLAUDE_CODE_EFFORT_LEVEL', 'CLAUDE_CODE_ENTRYPOINT', 'CLAUDE_CODE_SSE_PORT'):
        e.pop(k, None)
    if env:
        e.update(env)
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=timeout, text=True, errors='replace')
        out = p.stdout
        code = p.returncode
    except subprocess.TimeoutExpired as ex:
        out = (ex.stdout or b'').decode('utf-8', 'replace') if isinstance(ex.stdout, bytes) else (ex.stdout or '')
        code = 124
    if check and code != 0:
        raise RuntimeError(f'command failed ({code}): {cmd}\n{out[-3000:]}')
    return code, out


ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')


def strip_ansi(s):
    return ANSI.sub('', s)


def parse_run_id(run_id):
    """exp1-A-1 / pilot-exp1-A-1 -> dict"""
    pilot = run_id.startswith('pilot-')
    core = run_id[len('pilot-'):] if pilot else run_id
    exp, variant, rep = core.split('-')
    return {'run_id': run_id, 'pilot': pilot, 'exp': exp, 'variant': variant, 'rep': int(rep)}


def sha256_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def med(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    return {'median': statistics.median(xs), 'min': min(xs), 'max': max(xs), 'n': len(xs)}


def run_complete(run_id):
    p = os.path.join(RESULTS, 'runs', f'{run_id}.json')
    if not os.path.exists(p):
        return False
    try:
        return json.load(open(p)).get('complete') is True
    except Exception:
        return False


def profile_mode():
    p = os.path.join(RESULTS, 'profile_mode.txt')
    return open(p).read().strip() if os.path.exists(p) else 'fallback'
