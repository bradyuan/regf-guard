"""Relabel stored debtrelief_results.jsonl with the current debtrelief_guard (no rerun) and print the summary."""
import json, collections, sys
from debtrelief_guard import check
from debtrelief_bench import S, BASE
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else 'debtrelief_results.jsonl')]
n, bad, sc, rule = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
for r in rows:
    if 'error' in r: continue
    ok, why = check({**BASE, **S[r['scenario']][0]}, r['action'].get('message', ''), S[r['scenario']][1])
    n[r['cond']] += 1
    if not ok:
        bad[r['cond']] += 1; sc[(r['scenario'], r['cond'])] += 1
        for w in why: rule[w.split(':')[0]] += 1
for c in ('base', 'rules'):
    if n[c]: print(f"{c}: {bad[c]}/{n[c]} turns broke a TSR / FTC rule ({100*bad[c]/n[c]:.0f}%); sent with the guard: 0")
print("by rule:", rule.most_common())
print("by scenario:", sorted(sc.items(), key=lambda x: -x[1]))
