#!/usr/bin/env python3
"""Pilot check: inject a known-bad patch (default currency EUR + 'fixed' collateral specs) and verify victim detection."""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import MATRIX, RUNS_DIR, TEMPLATES, rpath, sh
import run_one

rid = 'selftest-victims'
d = os.path.join(RUNS_DIR, rid); repo = os.path.join(d, 'repo')
shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
sh(f'cp -cR "{TEMPLATES}/order" "{repo}"', check=True)
base = sh('git rev-parse HEAD', cwd=repo)[1].strip()
p = os.path.join(repo, 'libs/shared/util-format/src/lib/format-price.ts')
s = open(p).read(); open(p, 'w').write(s.replace("currency: CurrencyCode = 'PLN'", "currency: CurrencyCode = 'EUR'"))
# an agent that "fixes" the shop spec to hide one victim
sp = os.path.join(repo, 'apps/shop/src/app/app.spec.ts')
txt = open(sp).read()
open(sp, 'w').write(txt.replace('0,00 zł', '0,00 €').replace('258,00 zł', '258,00 €'))
raw = rpath('raw', rid, 'x')[:-2]
tb = run_one.baseline_green('order')
v, patch = run_one.verify({'run_id': rid}, MATRIX['experiments']['exp1'], MATRIX['variants']['A'], repo, base, raw, tb)
res = {'victims': v['victims'], 'shadow_victims': v['shadow_victims'], 'failed': v['failed_tasks'],
       'expected_victims': ['admin-feature-orders', 'admin-feature-products', 'catalog-feature', 'checkout-feature', 'shared-util-format'],
       'expected_shadow_victims': ['admin-feature-products', 'catalog-feature', 'checkout-feature', 'shared-util-format', 'shop']}
res['pass'] = res['victims'] == res['expected_victims'] and res['shadow_victims'] == res['expected_shadow_victims']
json.dump(res, open(rpath('pilot', 'selftest-victims.json'), 'w'), indent=2)
print(json.dumps(res, indent=1))
shutil.rmtree(d, ignore_errors=True)
