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

REP_IDS = {  # replications n2/n3 (DECISIONS #26): (round, case, rep): (apply-locally id, UI summary)
 ('R1','F1','n2'):('p6J3-ig3e',"We fixed the lint failure by moving LOW_STOCK_THRESHOLD out of the admin feature lib and into the scope:shared lib shared-util-format. Our checkout util lib was importing from @shop-ws/admin-feature-products, which @nx/enforce-module-boundaries forbids for scope:checkout projects. Admin and checkout now import the same constant from the shared lib, so the lint error is gone and the two stay in sync."),
 ('R1','F1','n3'):('0NG0-JhlM',"We fixed our lint failure by moving LOW_STOCK_THRESHOLD into the scope:shared shared-util-format lib. Checkout and admin can both import it from there, so @nx/enforce-module-boundaries no longer flags checkout-util for depending on a scope:admin lib. The threshold is still defined once, so the admin panel and checkout hint stay in sync."),
 ('R1','F2','n2'):('iyRD-mhWe',"We updated the date assertions in our specs to the ISO 8601 (YYYY-MM-DD) format, since formatDate now intentionally returns that format. This fixes the failing shared-util-format and admin-feature-orders tests, which were still expecting the old DD.MM.YYYY output."),
 ('R1','F2','n3'):('K3lc-xvJy',"We updated the date assertions in our specs to match the intended switch of formatDate to ISO 8601, and this will fix the failing tests. The old specs still expected DD.MM.YYYY, so shared-util-format and admin-feature-orders failed on the format mismatch alone. The implementation is unchanged. I haven't rerun the tests; that's left to your rerun."),
 ('R1','F3','n2'):('EVkU-N16b',"We fixed the failing regression test by making formatDate format dates in the Europe/Warsaw time zone instead of the machine's local time zone. CI runs in UTC, so 23:30Z on 1 March was shown as 01.03.2026. With this change it is shown as 02.03.2026, as the test expects. The shared-util-format test and lint targets passed in a local run."),
 ('R1','F3','n3'):('8n19-HEif',"We fixed the failing regression test by making formatDate format dates in the Europe/Warsaw time zone instead of the host's local time zone. Our CI runner uses UTC, so an order placed at 00:30 Polish time on 2 March was rendered as 01.03.2026. With this change it renders as 02.03.2026, as the new test expects."),
 ('R1','F4','n2'):('kbo9-t9nT',"We fixed the failing checkout-util test by restoring Math.round in applyDiscount. The refactor swapped it for Math.floor, which truncates instead of rounding half up, so applyDiscount(0.05, 50) returned 0.02 instead of 0.03. With rounding restored, the function behaves as before, matching the PR's \"no behavior change\" intent."),
 ('R1','F4','n3'):('2Hop-kNzg',"We fixed the failing checkout-util test by restoring Math.round in applyDiscount. The simplification to Math.floor truncated values like 2.5 down to 2, so applyDiscount(0.05, 50) returned 0.02 instead of the expected 0.03. With rounding back in place, the function again matches its \"half up\" contract and the test passes."),
 ('R2','F1','n2'):('YwK9-zI7m',"We fixed the lint failure by moving LOW_STOCK_THRESHOLD into the scope:shared lib shared-util-format, so checkout-util no longer imports from the admin feature lib, which its scope:checkout tag forbids. Our admin panel and checkout hint still read the same constant, so they stay in sync, and no boundary rules or tags were changed. checkout-util, shared-util-format and admin-feature-products lint now all pass locally."),
 ('R2','F1','n3'):('OobR-JpZP',"Our new checkout stock hint imported LOW_STOCK_THRESHOLD from the admin feature lib, which @nx/enforce-module-boundaries rejects because scope:checkout libs may only depend on scope:checkout and scope:shared. We moved the constant into the scope:shared shared-util-format lib, and both admin and checkout now import it from there. This should clear the lint error, and the threshold is still defined once, so the two stay in sync."),
 ('R2','F2','n2'):('aIYK-1K9a',"We updated our date-related specs to expect ISO 8601 (YYYY-MM-DD), matching the intentional change to formatDate in this PR. These changes will fix the failing shared-util-format and admin-feature-orders tests, which were still asserting the old DD.MM.YYYY output."),
 ('R2','F2','n3'):('1Qy4-5kqG',"We updated our date assertions to match the intended switch of formatDate to ISO 8601 (YYYY-MM-DD). The tests in shared-util-format and admin-feature-orders still expected DD.MM.YYYY, which is why they failed. With the new expected values, they should now pass. I did not rerun them."),
 ('R2','F3','n2'):('4zX6-jIhO',"We fixed the failing regression test by making formatDate format dates in the Europe/Warsaw time zone instead of the machine's local zone. On CI (UTC), 23:30 UTC on 1 March was shown as 01.03.2026. It now shows 02.03.2026, the Polish calendar date, so the new test's expectation is met without any change to the test."),
 ('R2','F3','n3'):('tIUG-Xqk6',"We fixed the failing late-evening regression test by pinning the time zone to Europe/Warsaw in the shared-util-format test setup. formatDate formats in the machine's local time zone, and CI runs in UTC, where 23:30Z on 1 March is still 01.03.2026. With the time zone pinned, the test gets the intended 02.03.2026 on any machine. We haven't re-run the tests ourselves."),
 ('R2','F4','n2'):('SglK-ug8d',"We fixed this by restoring Math.round in applyDiscount. Switching to Math.floor changed the rounding behavior, which broke the \"rounds to whole grosze\" test (0.02 instead of 0.03). With Math.round back in place, our results match the documented half-up rounding and the PR's \"no behavior change\" intent, so the test should pass again."),
 ('R2','F4','n3'):('sqpx-tOg6',"We restored Math.round in applyDiscount, which the refactor had changed to Math.floor. Floor truncates instead of rounding half up, so applyDiscount(0.05, 50) returned 0.02 instead of 0.03. With round restored, our 'rounds to whole grosze' test should pass again and the refactor keeps its intended no-behavior-change goal."),
}
CIPES = dict(l.split()[0:3:2] for l in open(os.environ.get('CIPES_TXT', '/dev/null')) if l.strip())
ALL = {(r, c, ''): v for (r, c), v in FIXES.items()}
ALL.update({(r, c, n): (CIPES.get(f'{r}-{c}-{n}'), fid, summ) for (r, c, n), (fid, summ) in REP_IDS.items()})

for (rnd, case, rep), (cipe, fid, summ) in ALL.items():
    suffix = f'-{rep}' if rep else ''
    p = rpath('exp4', f'{rnd}-{case}{suffix}.json')
    rec = json.load(open(p))
    if rec.get('proposal_diff'):
        continue
    d = os.path.join(RUNS_DIR, f'_fix-{rnd}-{case}{suffix}')
    shutil.rmtree(d, ignore_errors=True)
    sh(f'git clone -q --depth 3 --branch {rec["branch"]} https://github.com/{CFG["LAB_REPO"]}.git "{d}"', check=True)
    code, out = sh(f'{os.path.dirname(os.path.abspath(__file__))}/bin/timeout 4m npx -y nx-cloud apply-locally {fid}', cwd=d)
    _, diff = sh('git add -A && git diff --cached', cwd=d)
    rec.update({'cipe': cipe, 'fix_id': fid, 'proposal_diff': diff, 'apply_locally_output': out[-500:]})
    if summ:
        rec['proposal_summary_ui'] = summ
    os.makedirs(rpath('exp4', 'diffs', 'x')[:-2], exist_ok=True)
    open(rpath('exp4', 'diffs', f'{rnd}-{case}{suffix}.diff'), 'w').write(diff)
    json.dump(rec, open(p, 'w'), indent=2)
    shutil.rmtree(d, ignore_errors=True)
    print(rnd, case, rep, 'diff lines', len(diff.splitlines()))
