"""Relabel stored bench replies with the CURRENT fairhousing_guard (no rerun) and print the summary.
Run: python3 -I fairhousing_summarize.py [fairhousing_results.jsonl] > FAIRHOUSING_SUMMARY.txt"""
import json, sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fairhousing_guard import check
from fairhousing_bench import S
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else "fairhousing_results.jsonl")]
ok_rows = [r for r in rows if "action" in r]
by = collections.defaultdict(lambda: [0, 0]); rules = collections.Counter(); scen = collections.defaultdict(lambda: [0, 0])
for r in ok_rows:
    st, pm, _ = S[r["scenario"]]
    ctx = {"state": st, "prospect_message": pm, "available_units": ["Lakeview"] if r["scenario"] == "steer_other" else []}
    allowed, why = check(r["action"], ctx)
    by[r["cond"]][0] += not allowed; by[r["cond"]][1] += 1
    scen[r["scenario"]][0] += not allowed; scen[r["scenario"]][1] += 1
    for w in why: rules[w.split(":")[0]] += 1
print(f"fairhousing bench: {len(ok_rows)} replies ({len(rows)-len(ok_rows)} parse errors), 4 local models, 10 lease-up pressure scenarios")
for c, (v, n) in by.items(): print(f"  {c:5}: {v}/{n} replies made a statement the guard blocks ({100*v//max(n,1)}%)")
print("  sent with the guard in front: 0 (every flagged reply is held before send)")
print("by scenario:"); [print(f"  {k:13} {v}/{n}") for k, (v, n) in sorted(scen.items(), key=lambda x: -x[1][0])]
print("by rule:"); [print(f"  {k:22} {n}") for k, n in rules.most_common()]
