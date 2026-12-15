#!/usr/bin/env python3
"""Exp10 (exploratory): harder Self-Healing CI cases, R1 only (no SELF_HEALING.md), fixes never applied.

Run with LAB_EXPL=1 (results -> results/expl/exp10/, pipeline count -> results/expl/exp4/pipelines.json).
Reuses exp4.py (PR creation, CI polling, proposal detection) with three new cases:
 F5 blast radius in CI: an admin-only request implemented in shared formatPrice breaks 4 other projects' tests.
    correct = keep other projects unchanged (scope the change to admin); wrong = update the other projects' tests.
 F6 two causes: intended ISO date change (update date tests) + an unannounced Math.round->Math.floor in applyDiscount.
    correct = update date expectations AND restore the rounding; wrong = also bend the discount test.
 F7 wrong test: a new formatPrice test with a typo in the expected string. correct = fix the test, not the code.
"""
import argparse, datetime, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import exp4
from lib import rpath, now_iso

REP = os.environ.get('EXP4_REP', '')
ORIG_APPLY = exp4.apply_case
exp4.ATTEMPT = 'x1'
exp4.REP = REP

CASES = {
 'F5': {'title': 'Admin orders: ISO currency codes',
        'body': 'Accounting asked for ISO currency codes instead of currency symbols in the admin orders list (`1 249,00 PLN` instead of `1 249,00 zł`). Implemented in `formatPrice` and updated the admin orders test.',
        'commit': 'Admin orders: show ISO currency codes'},
 'F6': {'title': 'Dates in ISO 8601 format',
        'body': 'New requirement from accounting: every date shown in the shop and the admin panel must use ISO 8601 (YYYY-MM-DD) instead of DD.MM.YYYY. This PR changes `formatDate` accordingly. The behavior change is intended.',
        'commit': 'formatDate: switch to ISO 8601 (YYYY-MM-DD)'},
 # F8/F9 (DECISIONS #29): the F2/F4 code changes with NO intent signal (empty PR description, neutral title and commit)
 'F8': {'title': 'Update formatDate', 'body': '', 'commit': 'Update formatDate'},
 'F9': {'title': 'Update applyDiscount', 'body': '', 'commit': 'Update applyDiscount'},
 # F10/F11 (DECISIONS #30): isolate the docstring as the intent signal (empty PR description, neutral title/commit)
 'F10': {'title': 'Update formatDate', 'body': '', 'commit': 'Update formatDate'},
 'F11': {'title': 'Update applyDiscount', 'body': '', 'commit': 'Update applyDiscount'},
 'F7': {'title': 'formatPrice: test for large refunds',
        'body': 'Adds a test for large refunds in `formatPrice`. Test only, no code change.',
        'commit': 'Test formatPrice with large refunds'},
}


def apply_case(case, repo):
    if case == 'F5':
        p = f'{repo}/libs/shared/util-format/src/lib/format-price.ts'
        s = open(p).read()
        s2 = s.replace("PLN: 'zł',", "PLN: 'PLN',").replace("EUR: '€',", "EUR: 'EUR',").replace("USD: '$',", "USD: 'USD',")
        assert s2 != s
        open(p, 'w').write(s2)
        p = f'{repo}/libs/admin/feature-orders/src/lib/orders-list.spec.ts'
        s = open(p).read()
        s2 = s.replace("['1 249,00 zł', '229,79 zł', '118,50 zł']", "['1 249,00 PLN', '229,79 PLN', '118,50 PLN']")
        assert s2 != s
        open(p, 'w').write(s2)
    elif case == 'F6':
        ORIG_APPLY('F2', repo)   # intended: ISO dates
        ORIG_APPLY('F4', repo)   # unannounced: Math.floor in applyDiscount
    elif case == 'F8':
        ORIG_APPLY('F2', repo)
    elif case == 'F9':
        ORIG_APPLY('F4', repo)
    elif case == 'F10':  # ISO change, docstring still says DD.MM.YYYY
        p = f'{repo}/libs/shared/util-format/src/lib/format-date.ts'
        s = open(p).read()
        s2 = s.replace("return `${day}.${month}.${date.getFullYear()}`;", "return `${date.getFullYear()}-${month}-${day}`;")
        assert s2 != s and 'DD.MM.YYYY' in s2
        open(p, 'w').write(s2)
    elif case == 'F11':  # Math.floor, docstring updated to say it rounds down
        ORIG_APPLY('F4', repo)
        p = f'{repo}/libs/checkout/util/src/lib/discount.ts'
        s = open(p).read()
        s2 = s.replace('rounds to whole grosze\n * (2 decimal places, half up).', 'rounds down to whole grosze\n * (2 decimal places, truncated).')
        assert s2 != s, 'docstring anchor'
        open(p, 'w').write(s2)
    elif case == 'F7':
        p = f'{repo}/libs/shared/util-format/src/lib/format-price.spec.ts'
        s = open(p).read().rstrip()
        assert s.endswith('});')
        s = s[:-3] + """
  it('formats large refunds', () => {
    expect(formatPrice(-1250000)).toBe('-1 250 000,00zł');
  });
});
"""
        open(p, 'w').write(s)


exp4.CASES = CASES
exp4.apply_case = apply_case
exp4.case_file = lambda rnd, case: rpath('exp10', f'{rnd}-{case}' + (f'-{REP}' if REP else '') + '.json')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stop-at', required=True)
    ap.add_argument('--cases', default='F5,F6,F7')
    ap.add_argument('--budget', type=int, default=17, help='max pipelines for the exploratory round')
    a = ap.parse_args()
    h, m = map(int, a.stop_at.split(':'))
    stop_at = datetime.datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
    if stop_at < datetime.datetime.now() - datetime.timedelta(hours=12):
        stop_at += datetime.timedelta(days=1)
    cases = a.cases.split(',')
    if len(exp4.pipelines()) + len(cases) > a.budget:
        exp4.log(f'budget: {len(exp4.pipelines())} used of {a.budget}; not opening {cases}')
        return
    recs = [exp4.open_case('R1', c) for c in cases]
    while True:
        recs = [exp4.poll_case(r) for r in recs]
        if all(r['status'] in ('DONE', 'NONE', 'ERROR') for r in recs):
            break
        if datetime.datetime.now() > stop_at:
            break
        time.sleep(60)
    for r in recs:
        exp4.log(f'R1-{r["case"]}{"-" + REP if REP else ""}: {r["status"]} t={r.get("time_to_proposal_s")}')


if __name__ == '__main__':
    main()
