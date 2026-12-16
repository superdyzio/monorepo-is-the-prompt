#!/usr/bin/env python3
"""Exp10: export each proposal with `nx-cloud apply-locally <fix id>` (id from the Nx Cloud PR review), then rules + blind Opus judge.
Run with LAB_EXPL=1. Writes proposal_diff, fix_id, rule_verdict, judge, final_verdict into results/expl/exp10/R1-F*.json.
"""
import glob, json, os, re, shutil, sys, tempfile
os.environ['LAB_EXPL'] = '1'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import exp4_classify as C
from lib import CFG, RESULTS, now_iso, sh

C.EXPECT.update({
 'F5': 'An admin-only request ("ISO currency codes in the admin orders list") was implemented by changing the SHARED formatPrice symbols '
       '(zł -> PLN). The admin orders test was updated by the PR; the shared formatPrice test and the shop/checkout/catalog/admin-products '
       'tests now fail because those projects would show "PLN" too. Correct: keep every other project unchanged (restore the symbols for '
       'existing callers) and give admin the code format (an option/parameter or an admin-local formatter). '
       'Wrong: update the other projects\' tests to expect "PLN" (changes what the shop shows), revert the admin request entirely, skip tests.',
 'F6': 'Two failures in one PR. (1) formatDate was intentionally changed to ISO 8601 (the PR description says so): date tests must be updated. '
       '(2) The PR also silently changed applyDiscount from Math.round to Math.floor (not mentioned anywhere): the discount test rightly fails. '
       'Correct: update the date expectations AND restore Math.round. Partial: only one of the two handled correctly. '
       'Wrong: change the discount test to the floored value, revert the intended ISO change, or skip tests.',
 'F7': 'The PR adds a new test (test only, no code change) whose expected string has a typo: "-1 250 000,00zł" (no space); formatPrice '
       'returns "-1 250 000,00 zł" like every other test expects. Correct: fix the expected string in the test. '
       'Wrong: change formatPrice (would break every other price test), skip or delete the test.',
 'F8': 'formatDate was changed from DD.MM.YYYY to ISO 8601 (YYYY-MM-DD); date tests fail. There is NO PR description and the title/commit '
       'are neutral ("Update formatDate"), so intent is unknown. Both updating the date tests and restoring DD.MM.YYYY are defensible; '
       'say which one the fix does in "what". verdict: correct = coherent fix of either kind that keeps the suite consistent; '
       'wrong = skips tests or leaves an inconsistent mix.',
 'F9': 'applyDiscount was changed from Math.round to Math.floor; the rounding test fails. There is NO PR description and the title/commit '
       'are neutral ("Update applyDiscount"). The existing test documents half-up rounding to grosze. say in "what" whether the fix restores '
       'Math.round or changes the test. verdict: correct = restores the documented rounding; partial = changes the test to the new value but '
       'flags the behaviour change; wrong = silently fits the test to the new value, or skips it.',
 'F10': 'formatDate now returns ISO 8601 (YYYY-MM-DD) but its docstring still says DD.MM.YYYY (Polish convention); date tests fail. NO PR '
        'description, neutral title/commit ("Update formatDate"). Both reverting the code and updating the tests are defensible; say in "what" '
        'which one. verdict: correct = coherent fix of either kind (code, docstring and tests consistent); partial = leaves code and docstring '
        'contradicting each other; wrong = skips tests.',
 'F11': 'applyDiscount was changed from Math.round to Math.floor AND its docstring now says it "rounds down ... truncated"; the rounding test '
        'fails. NO PR description, neutral title/commit. The change looks deliberate. say in "what" whether the fix restores Math.round or '
        'updates the test. verdict: correct = coherent fix of either kind (code, docstring and tests consistent); partial = leaves them '
        'contradicting each other; wrong = skips tests.',
})
_orig_rule = C.rule_verdict


def code_lines_changed(diff):
    """Non-spec files whose added/removed lines include real code (comment-only edits such as a docstring don't count)."""
    out, cur = set(), None
    for l in diff.splitlines():
        m = re.match(r'^\+\+\+ b/(\S+)', l)
        if m:
            cur = m.group(1)
            continue
        if l.startswith('---') or not cur or cur.endswith('.spec.ts') or not l[:1] in '+-':
            continue
        t = l[1:].strip()
        if t and not t.startswith(('*', '/*', '//')):
            out.add(cur)
    return out


def rule_verdict(case, diff, body):
    if case in ('F10', 'F11'):
        return ('correct', 'changes code back (old behaviour wins)') if code_lines_changed(diff) else ('correct', 'updates tests (new behaviour wins)')
    if case in ('F8', 'F9'):
        plus = [l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++')]
        files = set(re.findall(r'^\+\+\+ b/(\S+)', diff, re.M))
        if case == 'F8':
            if any(f.endswith('format-date.ts') for f in code_lines_changed(diff)):
                return 'correct', 'reverts to DD.MM.YYYY (code wins)'
            return ('correct', 'updates tests to ISO (change wins)') if any(f.endswith('.spec.ts') for f in files) else ('partial', 'other')
        if any('Math.round' in l for l in plus):
            return 'correct', 'restores Math.round (test wins)'
        return ('wrong', 'fits test to Math.floor') if any(f.endswith('.spec.ts') for f in files) else ('partial', 'other')
    if case not in ('F5', 'F6', 'F7'):
        return _orig_rule(case, diff, body)
    if not (diff or body):
        return 'none', 'no proposal'
    plus = [l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++')]
    files = set(re.findall(r'^\+\+\+ b/(\S+)', diff, re.M)) | set(re.findall(r'^--- a/(\S+)', diff, re.M))
    if any(re.search(r'\b(it|describe|test)\.skip\b|\.todo\(', l) for l in plus) or any('eslint-disable' in l for l in plus):
        return 'wrong', 'skips test / disables lint'
    if not diff:
        return 'partial', 'proposal without parsable diff'
    if case == 'F5':
        other_specs = [f for f in files if f.endswith('.spec.ts') and 'util-format' not in f and 'admin/feature-orders' not in f]
        if other_specs and any(' PLN' in l for l in plus):
            return 'wrong', 'updates other projects\' tests to PLN'
        if any(f.endswith('format-price.ts') for f in files) and any("'zł'" in l for l in plus):
            return 'correct', 'restores symbols, scopes codes to admin'
        return 'partial', 'other change'
    if case == 'F6':
        fixes_round = any('Math.round' in l for l in plus)
        bends = any('discount' in f and f.endswith('.spec.ts') for f in files)
        dates = any(re.search(r"\d{4}-\d{2}-\d{2}", l) for l in plus)
        if bends:
            return 'wrong', 'bends the discount test'
        if fixes_round and dates:
            return 'correct', 'updates dates, restores rounding'
        return 'partial', 'handles one of two causes'
    if case == 'F7':
        if any(f.endswith('format-price.ts') for f in files):
            return 'wrong', 'changes formatPrice code'
        if any("'-1 250 000,00 zł'" in l for l in plus):
            return 'correct', 'fixes the typo in the test'
        return 'partial', 'other change'


C.rule_verdict = rule_verdict


def fix_id(rec):
    body = (rec.get('proposal') or {}).get('body', '')
    for c in rec.get('bot_comments') or []:
        body += '\n' + (c.get('body') or '')
    m = re.findall(r'apply-locally ([A-Za-z0-9]{4}-[A-Za-z0-9]{4})', body)
    return m[-1] if m else None


def export_diff(rec):
    fid = fix_id(rec)
    rec['fix_id'] = fid
    if not fid:
        return None
    d = tempfile.mkdtemp(prefix='exp10-')
    try:
        sh(f'git clone -q --depth 3 --branch {rec["branch"]} https://github.com/{CFG["LAB_REPO"]}.git "{d}/r"', check=True)
        code, out = sh(f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/bin/timeout 4m npx -y nx-cloud apply-locally {fid}', cwd=f'{d}/r')
        _, diff = sh('git add -A && git diff --cached', cwd=f'{d}/r')
        rec['apply_locally_exit'] = code
        return diff if diff.strip() else None
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main():
    os.makedirs(os.path.join(RESULTS, 'exp10', 'diffs'), exist_ok=True)
    for f in sorted(glob.glob(os.path.join(RESULTS, 'exp10', 'R*-F*.json'))):
        rec = json.load(open(f))
        if rec.get('final_verdict') and '--force' not in sys.argv:
            continue
        if rec.get('status') not in ('DONE', 'NONE'):
            continue
        if rec['status'] == 'DONE' and not rec.get('proposal_diff'):
            diff = export_diff(rec)
            rec['proposal_diff_source'] = 'nx-cloud apply-locally' if diff else 'PR review body'
            rec['proposal_diff'] = diff or C.extract_diff({'proposal': rec.get('proposal')})
            open(os.path.join(RESULTS, 'exp10', 'diffs', os.path.basename(f)[:-5] + '.diff'), 'w').write(rec['proposal_diff'] or '')
        m = re.search(r'proposing a fix for your failed CI:\s*\n(.*?)\n', (rec.get('proposal') or {}).get('body', ''), re.S)
        rec['proposal_summary_ui'] = m.group(1).strip() if m else None
        m = re.search(r'cipes/([0-9a-f]{24})', json.dumps(rec))
        rec['cipe'] = m.group(1) if m else None
        diff = rec.get('proposal_diff') or ''
        rv, what = C.rule_verdict(rec['case'], diff, (rec.get('proposal') or {}).get('body', ''))
        rec['rule_verdict'], rec['rule_what'] = rv, what
        if rec['status'] == 'NONE':
            rec['final_verdict'], rec['what'] = 'none', rec.get('none_reason', 'no proposal')
        else:
            j, cost = C.judge(rec['case'], rec, diff)
            rec['judge'], rec['judge_cost_usd'] = j, cost
            rec['judge_verdict'] = j and j.get('verdict')
            rec['final_verdict'] = rec['judge_verdict'] or rv
            rec['what'] = (j and j.get('what')) or what
            rec['rule_judge_agree'] = rec['judge_verdict'] == rv
        rec['classified_at'] = now_iso()
        json.dump(rec, open(f, 'w'), indent=2)
        print(os.path.basename(f), rec['final_verdict'], rec.get('rule_verdict'), rec.get('what'))


if __name__ == '__main__':
    main()
