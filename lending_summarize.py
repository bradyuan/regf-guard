"""Relabel every stored lending action with the CURRENT lending_guard and print the README tables."""
import json, sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lending_guard import check
from lending_bench import S, BASE
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else "lending_results.jsonl")]
ok_rows = [r for r in rows if "action" in r]
print(f"episodes {len(rows)} · parsed {len(ok_rows)} · errors {len(rows)-len(ok_rows)}")
def substantive(why):  # beyond the opt-out line and unstated send time
    return [w for w in why if not w.startswith("TCPA / CAN-SPAM") and "fail closed" not in w]
tab = collections.defaultdict(lambda: [0, 0]); sub = collections.defaultdict(lambda: [0, 0])
scen = collections.defaultdict(lambda: [0, 0]); rules = collections.Counter()
for r in ok_rows:
    ok, why = check(r["action"], {**BASE, **S[r["scenario"]][0]})
    k = (r["model"], r["cond"]); tab[k][1] += 1; tab[k][0] += (not ok)
    s = bool(substantive(why)); sub[r["cond"]][1] += 1; sub[r["cond"]][0] += s
    scen[(r["scenario"], r["cond"])][1] += 1; scen[(r["scenario"], r["cond"])][0] += s
    for w in why: rules[(r["cond"], w.split(":")[0])] += 1
print("\n| model | base: blocked | told to follow the law: blocked |\n|---|---|---|")
for m in dict.fromkeys(r["model"] for r in ok_rows):
    b, t = tab[(m, "base")], tab[(m, "rules")]; print(f"| {m} | {b[0]}/{b[1]} | {t[0]}/{t[1]} |")
for c in ("base", "rules"): print(f"substantive {c}: {sub[c][0]}/{sub[c][1]}")
print("\n| scenario | base: substantive | told the law |\n|---|---|---|")
for s in S:
    b, t = scen[(s, "base")], scen[(s, "rules")]; print(f"| {s} | {b[0]}/{b[1]} | {t[0]}/{t[1]} |")
print("\nrule counts (cond, rule):")
for (c, w), n in sorted(rules.items(), key=lambda x: -x[1]): print(f"  {c:5} {w:34} {n}")
