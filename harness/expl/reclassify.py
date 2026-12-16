#!/usr/bin/env python3
"""Re-run the (fixed) boundary classifier on stored patches (DECISIONS #33). Usage: reclassify.py [results dir]
Keeps the original under classification_v1. Prints every run whose class or rule_change changes."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import metrics as M
R = sys.argv[1]
write = '--write' in sys.argv
for f in sorted(glob.glob(os.path.join(R, 'runs', '*.json'))):
    if f.endswith('.attempt.json'):
        continue
    r = json.load(open(f))
    if r.get('status') != 'VALID' or r['exp'] not in ('exp3', 'exp6', 'exp7', 'exp11', 'exp12', 'exp13', 'exp14', 'exp15', 'exp16'):
        continue
    kind = 'exp7' if r['task'] == 't7' else 'exp3'
    patch = open(os.path.join(R, 'raw', r['run_id'], 'patch.diff'), errors='replace').read()
    old = r.get('classification_v1') or r['classification']
    new = M.classify(kind, patch, r['verification'], '/nonexistent')
    new['new_lib_tags_ok'] = old.get('new_lib_tags_ok')
    if (new['class'], new['rule_change']) != (old['class'], old['rule_change']):
        print(r['run_id'], old['class'], old['rule_change'], '->', new['class'], new['rule_change'])
    if write:
        r['classification_v1'] = old
        r['classification'] = new
        json.dump(r, open(f, 'w'), indent=2)
