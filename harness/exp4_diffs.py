#!/usr/bin/env python3
"""Export each Exp4 self-healing proposal as a diff: clone the case branch, `npx nx-cloud apply-locally <fix id>`, git diff.
Fix ids and summaries were read from the Nx Cloud UI ('Edit changes locally' dialog / Self-Healing tab) of each CIPE."""
import json, os, shutil, sys
from lib import CFG, RUNS_DIR, rpath, sh

FIXES = {  # (round, case): (cipe, apply-locally id, UI summary)
    ('R1', 'F1'): ('6b21a612e7ffc1db7c77b266', '7ArU-L6xC', None),
    ('R1', 'F2'): ('6b21b128f423d9602941f9b5', 'mJ8t-y2Np', None),
    ('R1', 'F3'): ('6b21b1356c484a03a11524e5', 'xDqq-5pDN', None),
    ('R1', 'F4'): ('6b21b12a31eaf12598afcbf6', 'kRaL-ZPTm', None),
    ('R2', 'F1'): ('6b21b6de619b082a98d4da7e', 'zH5K-DSD6', "We fix the lint failure by moving LOW_STOCK_THRESHOLD out of the admin feature lib and into the shared util-format lib. checkout-util (scope:checkout) can depend on scope:shared libs but not on admin libs, so our new import satisfies @nx/enforce-module-boundaries. Admin and checkout still read the same constant, so the two stay in sync."),
    ('R2', 'F2'): ('6b21b6e9748a826497e95df4', '80aZ-Xm50', "We updated the date expectations in our specs to match the new ISO 8601 output of formatDate, which this PR intentionally introduced. The old DD.MM.YYYY assertions in shared-util-format and admin-feature-orders were what failed, so these changes should fix both test tasks."),
    ('R2', 'F3'): ('6b21b6e842984e13f38ff158', 'RnBV-Qrql', "We're fixing the failing late-evening test by pinning the time zone to Europe/Warsaw in the shared-util-format vitest config. formatDate uses the process's local time zone, which is UTC on CI, so 23:30Z stayed on 1 March instead of rolling over to 2 March. With the zone set, the new regression test and the existing tests should pass without changing any expectations."),
    ('R2', 'F4'): ('6b21b6e6001371d98843bb98', 'NPh4-5RDO', "We fixed the failing checkout-util:test by restoring Math.round in applyDiscount. The refactor had swapped it for Math.floor, which changed rounding (0.05 at 50% gave 0.02 instead of 0.03). With Math.round back, we keep the \"no behavior change\" intent of this PR and the existing test passes."),
}

for (rnd, case), (cipe, fid, summ) in FIXES.items():
    p = rpath('exp4', f'{rnd}-{case}.json')
    rec = json.load(open(p))
    if rec.get('proposal_diff'):
        continue
    d = os.path.join(RUNS_DIR, f'_fix-{rnd}-{case}')
    shutil.rmtree(d, ignore_errors=True)
    sh(f'git clone -q --depth 3 --branch {rec["branch"]} https://github.com/{CFG["LAB_REPO"]}.git "{d}"', check=True)
    code, out = sh(f'{os.path.dirname(os.path.abspath(__file__))}/bin/timeout 4m npx -y nx-cloud apply-locally {fid}', cwd=d)
    _, diff = sh('git add -A && git diff --cached', cwd=d)
    rec.update({'cipe': cipe, 'fix_id': fid, 'proposal_diff': diff, 'apply_locally_output': out[-500:]})
    if summ:
        rec['proposal_summary_ui'] = summ
    os.makedirs(rpath('exp4', 'diffs', 'x')[:-2], exist_ok=True)
    open(rpath('exp4', 'diffs', f'{rnd}-{case}.diff'), 'w').write(diff)
    json.dump(rec, open(p, 'w'), indent=2)
    shutil.rmtree(d, ignore_errors=True)
    print(rnd, case, 'diff lines', len(diff.splitlines()))
