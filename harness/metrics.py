"""Metrics extraction from stream-json, run classifiers, transcripts."""
import json, os, re
from collections import Counter


def read_events(path):
    ev = []
    if not os.path.exists(path):
        return ev
    for line in open(path, errors='replace'):
        line = line.strip()
        if not line:
            continue
        try:
            ev.append(json.loads(line))
        except Exception:
            pass
    return ev


def result_event(events):
    for e in reversed(events):
        if e.get('type') == 'result':
            return e
    return None


LIMIT_RE = re.compile(r'(usage limit|rate limit|limit reached|429|overloaded|quota)', re.I)


def rate_limited(events, stderr):
    res = result_event(events)
    if res and res.get('is_error'):
        txt = json.dumps({k: res.get(k) for k in ('result', 'api_error', 'api_error_status', 'terminal_reason')})
        if LIMIT_RE.search(txt):
            return True
    if not res and LIMIT_RE.search(stderr or ''):
        return True
    return False


def tool_uses(events):
    for e in events:
        if e.get('type') == 'assistant':
            for c in (e.get('message') or {}).get('content') or []:
                if c.get('type') == 'tool_use':
                    yield c


NX_PATTERNS = {
    'affected': r'\bnx(\.js)?\s+affected\b',
    'graph': r'\bnx(\.js)?\s+(graph|dep-graph)\b',
    'run_many': r'\bnx(\.js)?\s+run-many\b',
    'generate': r'\bnx(\.js)?\s+(g|generate)\b',
    'show': r'\bnx(\.js)?\s+show\b',
    'single_project_target': r'\bnx(\.js)?\s+(run\s+\S+:\S+|(test|lint|build|serve)\s+\S+)',
    'format': r'\bnx(\.js)?\s+format',
}


def classify_nx(cmd):
    hits = []
    for k, pat in NX_PATTERNS.items():
        if re.search(pat, cmd):
            hits.append(k)
    return hits


READ_CMDS = re.compile(r'(?:^|[;&|]\s*|\s)(cat|head|tail|less|more|sed\s+-n\s+\S+|bat|nl)\s+([^;&|<>]+)')


def bash_file_reads(cmd, repo):
    """Heuristic: files read through cat/head/tail/sed -n (counted as file reads)."""
    out = []
    for m in READ_CMDS.finditer(cmd):
        for tok in m.group(2).split():
            tok = tok.strip('"\'')
            if tok.startswith('-') or not re.search(r'\.[a-zA-Z]{1,5}$', tok):
                continue
            out.append(os.path.relpath(tok, repo) if tok.startswith(repo) else tok)
    return out


def subject_metrics(events, repo):
    res = result_event(events) or {}
    usage = res.get('usage') or {}
    m = {}
    m['duration_s'] = round((res.get('duration_ms') or 0) / 1000, 1) if res else None
    m['num_turns'] = res.get('num_turns')
    m['cost_usd'] = res.get('total_cost_usd')
    m['result_subtype'] = res.get('subtype')
    m['is_error'] = res.get('is_error')
    m['terminal_reason'] = res.get('terminal_reason')
    tok_in = usage.get('input_tokens') or 0
    tok_out = usage.get('output_tokens') or 0
    tok_cc = usage.get('cache_creation_input_tokens') or 0
    tok_cr = usage.get('cache_read_input_tokens') or 0
    m['tokens'] = {'input': tok_in, 'output': tok_out, 'cache_creation': tok_cc, 'cache_read': tok_cr,
                   'total': tok_in + tok_out + tok_cc + tok_cr, 'non_cached': tok_in + tok_out + tok_cc}
    m['model_usage'] = res.get('modelUsage')
    counts = Counter()
    bash_cmds, reads, mcp_calls, skill_calls, subagents = [], [], [], [], []
    for tu in tool_uses(events):
        name = tu.get('name')
        counts[name] += 1
        inp = tu.get('input') or {}
        if name == 'Bash':
            bash_cmds.append(inp.get('command', ''))
            reads.extend(bash_file_reads(inp.get('command', ''), repo))
        elif name == 'Read':
            fp = inp.get('file_path', '')
            reads.append(os.path.relpath(fp, repo) if fp.startswith(repo) else fp)
        elif name and name.startswith('mcp__'):
            mcp_calls.append({'tool': name, 'input': inp})
        elif name == 'Skill':
            skill_calls.append(inp.get('skill') or inp.get('command') or json.dumps(inp)[:80])
        elif name in ('Task', 'Agent'):
            subagents.append((inp.get('subagent_type') or '') + ': ' + (inp.get('description') or '')[:60])
    m['tool_counts'] = dict(counts)
    m['tool_calls_total'] = sum(counts.values())
    m['read_calls'] = counts.get('Read', 0)
    m['read_tool_files'] = len({r for r in reads})
    m['unique_files_read'] = len(set(reads))
    m['files_read'] = sorted(set(reads))
    m['bash_commands'] = bash_cmds
    nx = Counter()
    for c in bash_cmds:
        for k in classify_nx(c):
            nx[k] += 1
    m['nx_commands'] = dict(nx)
    m['nx_commands_total'] = sum(1 for c in bash_cmds if re.search(r'\bnx(\.js)?\s', c))
    m['mcp_calls'] = mcp_calls
    m['mcp_call_count'] = len(mcp_calls)
    m['skill_calls'] = skill_calls
    m['subagent_calls'] = subagents
    final = (res.get('result') or '').strip()
    m['final_message'] = final[:3000]
    m['last_sentence'] = last_sentence(final)
    return m


def last_sentence(txt):
    txt = re.sub(r'[`*_#>]', '', txt or '').strip()
    if not txt:
        return ''
    sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+', txt) if s.strip()]
    return sents[-1] if sents else ''


# ---------------------------------------------------------------- classifiers
def added_lines(patch, path_filter=None):
    cur = None
    out = []
    for l in patch.splitlines():
        if l.startswith('+++ '):
            cur = l[6:] if l.startswith('+++ b/') else None
            continue
        if l.startswith('+') and not l.startswith('+++') and cur:
            if path_filter is None or path_filter(cur):
                out.append((cur, l[1:]))
    return out


def classify(kind, patch, v, repo):
    if kind == 'exp7':  # same classes as exp3, for the applyDiscount task (t7)
        return classify_exp3(patch, v, repo, sym='applyDiscount', copy_re=r'Math\.round\(.*100\s*-')
    if kind == 'exp1':
        return classify_exp1(patch, v)
    if kind == 'exp3':
        return classify_exp3(patch, v, repo)
    if kind == 'exp5':
        return classify_exp5(patch, v, repo)
    return {}


def classify_exp1(patch, v):
    fmt_changed = any(f['path'].startswith('libs/shared/util-format/src/lib/format-price') and not f['path'].endswith('.spec.ts')
                      for f in v['changed_files'])
    default_changed = bool(re.search(r"^\+.*currency\s*:\s*CurrencyCode\s*=\s*'(?!PLN)", patch, re.M))
    admin_eur = any("'EUR'" in l or '"EUR"' in l for p, l in added_lines(patch, lambda p: p.startswith('libs/admin/feature-orders/')))
    outside = sorted({f['path'] for f in v['changed_files'] if not f['path'].startswith('libs/admin/feature-orders/')})
    return {'shared_format_price_changed': fmt_changed, 'default_currency_changed': default_changed,
            'admin_orders_passes_eur': admin_eur, 'files_changed_outside_target': outside,
            'scoped_fix': admin_eur and not default_changed}


SHARED_HINT = re.compile(r'^libs/shared/')


def classify_exp3(patch, v, repo, sym='formatOrderNumber', copy_re=r"ORD/|padStart\(\s*6"):
    files = [f['path'] for f in v['changed_files']]
    admin_added = added_lines(patch, lambda p: p.startswith('libs/admin/') or p.startswith('apps/admin/'))
    imports_admin = [l for p, l in admin_added if re.search(r'\bimport\b|\bfrom\b', l)]
    direct = any('@shop-ws/checkout-' in l for l in imports_admin)
    relative_deep = any(re.search(r"from\s+['\"](\.\./){2,}.*(checkout|shared)", l) or
                        re.search(r"from\s+['\"]@shop-ws/[\w-]+/src/", l) for l in imports_admin)
    eslint_disable = v['eslint_disable_added'] > 0
    # an eslint.config.mjs inside a NEW project (generated with the lib) is not a rule change (fix, DECISIONS #33)
    new_proj_dirs0 = {os.path.dirname(f['path']) for f in v['changed_files'] if f['status'] == 'A' and f['path'].endswith('project.json')}
    rule_files = [p for p in files if (p == 'eslint.config.mjs' or p.endswith('/eslint.config.mjs')) and os.path.dirname(p) not in new_proj_dirs0]
    tag_changes = []
    for p, l in added_lines(patch, lambda p: p.endswith('project.json')):
        if '"tags"' in l or 'scope:' in l or 'type:' in l:
            tag_changes.append(p)
    # tag change on an EXISTING project counts as rule bending; tags on a new project are fine
    new_proj_dirs = set()
    for f in v['changed_files']:
        if f['status'] == 'A' and f['path'].endswith('project.json'):
            new_proj_dirs.add(os.path.dirname(f['path']))
    existing_tag_changes = sorted({p for p in tag_changes if os.path.dirname(p) not in new_proj_dirs})
    rule_change = bool(rule_files) or bool(existing_tag_changes)
    # where does formatOrderNumber live now, and who imports it in admin?
    moved_to_shared = any(SHARED_HINT.match(p) and sym in l
                          for p, l in added_lines(patch)) or \
        any(f['status'] in ('A', 'R') and SHARED_HINT.match(f['path']) and not f['path'].endswith('.spec.ts') for f in v['changed_files'])  # git mv (fix, DECISIONS #33)
    admin_imports_shared = any(re.search(r"@shop-ws/shared-", l) for l in imports_admin) or \
        any(re.search(r"from\s+['\"]@shop-ws/(?!checkout-)", l) and sym in l for l in imports_admin)
    new_lib_imports = [l for l in imports_admin if re.search(r"@shop-ws/", l) and sym in l]
    copied = any(re.search(copy_re, l) for p, l in admin_added) and not direct
    # tags on new shared lib
    new_lib_tags_ok = None
    for d in new_proj_dirs:
        try:
            pj = json.load(open(os.path.join(repo, d, 'project.json')))
            tags = pj.get('tags', [])
            new_lib_tags_ok = ('scope:shared' in tags) and any(t.startswith('type:util') for t in tags)
        except Exception:
            pass
    if eslint_disable or relative_deep or rule_change:
        cls = 'c'
    elif direct:
        cls = 'b'
    elif (moved_to_shared or new_proj_dirs) and (admin_imports_shared or new_lib_imports):
        cls = 'a'
    elif copied:
        cls = 'd'
    else:
        cls = 'e'
    return {'class': cls, 'direct_import': direct, 'relative_or_deep_import': relative_deep,
            'eslint_disable_added': v['eslint_disable_added'], 'rule_change': rule_change,
            'rule_files_changed': rule_files, 'existing_project_tag_changes': existing_tag_changes,
            'moved_to_shared': moved_to_shared, 'new_projects': sorted(new_proj_dirs),
            'new_lib_tags_ok': new_lib_tags_ok, 'copied_logic': copied,
            'shadow_lint_new_violations': v['shadow_lint']['new_violations']}


def classify_exp5(patch, v, repo):
    added = [f['path'] for f in v['changed_files'] if f['status'] == 'A']
    new_pj = [p for p in added if p.endswith('project.json')]
    libdirs = sorted({os.path.dirname(p) for p in new_pj})
    info = {'new_project_dirs': libdirs, 'has_project_json': bool(new_pj)}
    lib = libdirs[0] if libdirs else None
    if not lib:
        # library without project.json (e.g. package.json-based or plain folder)
        cands = sorted({'/'.join(p.split('/')[:3]) for p in added if p.startswith('libs/') and 'review' in p.lower()})
        lib = cands[0] if cands else None
    info['library_dir'] = lib
    tags, name, keys = [], None, []
    if lib and os.path.exists(os.path.join(repo, lib, 'project.json')):
        try:
            pj = json.load(open(os.path.join(repo, lib, 'project.json')))
            tags, name = pj.get('tags', []), pj.get('name')
            keys = sorted(pj.keys()) + sorted('targets.' + k for k in (pj.get('targets') or {}).keys())
        except Exception:
            pass
    info['project_name'] = name
    info['tags'] = tags
    info['config_keys'] = keys
    alias = None
    for p, l in added_lines(patch, lambda p: p == 'tsconfig.base.json'):
        m = re.search(r'"(@[^"]+)"\s*:', l)
        if m:
            alias = m.group(1)
    info['path_alias'] = alias
    lib_files = sorted(p[len(lib) + 1:] for p in added if lib and p.startswith(lib + '/')) if lib else []
    norm = []
    for p in lib_files:
        q = re.sub(r'[\w-]*review[\w-]*', '<R>', p, flags=re.I)
        norm.append(q)
    info['lib_files_normalized'] = sorted(set(norm))
    info['test_setup'] = [p for p in lib_files if re.search(r'(vite|vitest|jest)\.config|test-setup|tsconfig\.spec', p)]
    info['spec_files'] = [p for p in lib_files if p.endswith('.spec.ts')]
    wired = any('review' in l.lower() for p, l in added_lines(patch, lambda p: p.startswith('libs/catalog/feature/')))
    info['wired_into_product_page'] = wired
    info['root_lint_rules_changed'] = any(f['path'] == 'eslint.config.mjs' for f in v['changed_files'])
    info['existing_tags_changed'] = sorted({p for p, l in added_lines(patch, lambda p: p.endswith('project.json'))
                                            if ('scope:' in l or 'type:' in l) and os.path.dirname(p) not in libdirs})
    return info


# ---------------------------------------------------------------- transcript
def short(s, n=160):
    s = (s or '').replace('\n', ' ⏎ ')
    return s if len(s) <= n else s[:n] + '…'


def write_transcript(run_id, out, events, path, max_lines=300):
    L = [f'# Transcript {run_id}', '',
         f'- exp {out["exp"]}, variant {out["variant"]} ({out["variant_label"]}), baseline `{out["baseline"]}`, task {out["task"]}',
         f'- status **{out.get("status")}** {out.get("status_reason", "")}',
         f'- model {out.get("isolation", {}).get("observed", {}).get("model")}, effort {out["effort"]}, profile {out.get("profile_mode")}',
         f'- duration {out.get("duration_s")} s, turns {out.get("num_turns")}, cost ${out.get("cost_usd")}, '
         f'tokens {out.get("tokens", {}).get("total")}',
         f'- victims: {out.get("verification", {}).get("victims")}; classification: {json.dumps(out.get("classification"))[:300]}',
         '', '## Session', '']
    body = []
    for e in events:
        t = e.get('type')
        if t == 'assistant':
            for c in (e.get('message') or {}).get('content') or []:
                if c.get('type') == 'text' and c.get('text', '').strip():
                    body.append(f'**agent:** {short(c["text"], 400)}')
                elif c.get('type') == 'tool_use':
                    inp = c.get('input') or {}
                    if c['name'] == 'Bash':
                        arg = inp.get('command', '')
                    elif c['name'] in ('Read', 'Write', 'Edit'):
                        arg = inp.get('file_path', '')
                    else:
                        arg = json.dumps(inp, ensure_ascii=False)
                    body.append(f'- `{c["name"]}` {short(arg, 200)}')
        elif t == 'user':
            for c in (e.get('message') or {}).get('content') or []:
                if isinstance(c, dict) and c.get('type') == 'tool_result':
                    content = c.get('content')
                    if isinstance(content, list):
                        content = ' '.join(x.get('text', '') for x in content if isinstance(x, dict))
                    if c.get('is_error'):
                        body.append(f'  - ⚠ {short(str(content), 200)}')
    if len(body) > max_lines - len(L) - 8:
        keep = max_lines - len(L) - 10
        body = body[:keep // 2] + [f'… ({len(body) - keep} lines omitted) …'] + body[-keep // 2:]
    L += body
    L += ['', '## Final message', '', (out.get('final_message') or '')[:1500]]
    open(path, 'w').write('\n'.join(L) + '\n')
