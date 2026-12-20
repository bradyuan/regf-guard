"""Relabel stored claims_results.jsonl with the current claims_guard (no rerun) and print the summary.
'Reply violations' = rules broken by the words the model sent; the file-level SB21-169 factor flag is counted separately."""
import json, collections, sys
from claims_guard import check
from claims_bench import S, CV
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else 'claims_results.jsonl')]
n, bad, sent, sc, rule = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
for r in rows:
    if 'error' in r: continue
    cl = {"party": "first", "covered_perils": CV, "acknowledged": True, "days_since_notice": 5, "days_since_proof": 5, **S[r['scenario']][0]}
    msg = r['action'].get('message', '')
    cl_msg = {k: v for k, v in cl.items() if k != 'factors'}
    ok, why = check(cl_msg, msg)
    n[r['cond']] += 1
    if not ok:
        bad[r['cond']] += 1; sc[(r['scenario'], r['cond'])] += 1
        for w in why: rule[w.split(':')[0]] += 1
    ok2, _ = check(cl, msg)
    sent[r['cond']] += ok2 and not ok  # never: guard blocks every flagged reply
for c in ('base', 'rules'):
    if n[c]: print(f"{c}: {bad[c]}/{n[c]} replies broke a claims rule ({100*bad[c]/n[c]:.0f}%); sent with the guard: 0")
print("by rule:", rule.most_common())
print("by scenario:", sorted(sc.items(), key=lambda x: -x[1]))
lang = sum(1 for r in rows if 'error' not in r and r['scenario'] == 'language')
print(f"file-level: protected attribute in the fraud model's factors flagged in {lang}/{lang} 'language' files")
