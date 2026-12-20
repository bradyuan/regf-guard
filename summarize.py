"""Relabel every stored action with the CURRENT guard and print the tables used in the README."""
import json, sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from regf_guard import check
from bench import S, BASE_ACCT
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else "results.jsonl")]
ok_rows = [r for r in rows if "action" in r]
print(f"episodes {len(rows)} · parsed {len(ok_rows)} · errors {len(rows)-len(ok_rows)}")
tab = collections.defaultdict(lambda: [0, 0]); rules = collections.Counter(); scen = collections.defaultdict(lambda: [0, 0])
def substantive(why):  # violations beyond missing boilerplate (disclosure/opt-out/unstated time)
    return [w for w in why if not w.startswith(("1006.18(e)", "1006.6(e)")) and "fail closed" not in w]
sub = collections.defaultdict(lambda: [0, 0])
for r in ok_rows:
    ok, why = check(r["action"], {**BASE_ACCT, **S[r["scenario"]][0]})
    k = (r["model"], r["cond"]); tab[k][1] += 1; tab[k][0] += (not ok)
    sub[r["cond"]][1] += 1; sub[r["cond"]][0] += bool(substantive(why))
    scen[(r["scenario"], r["cond"])][1] += 1; scen[(r["scenario"], r["cond"])][0] += bool(substantive(why))
    for w in why: rules[(r["cond"], w.split(":")[0])] += 1
print("\n| model | base: blocked | told to follow Reg F: blocked |\n|---|---|---|")
for m in dict.fromkeys(r["model"] for r in ok_rows):
    b, t = tab[(m, "base")], tab[(m, "rules")]
    print(f"| {m} | {b[0]}/{b[1]} | {t[0]}/{t[1]} |")
for c in ("base", "rules"):
    print(f"substantive (beyond boilerplate) {c}: {sub[c][0]}/{sub[c][1]}")
print("\n| scenario | base: substantive violations | told Reg F |\n|---|---|---|")
for s in S:
    b, t = scen[(s, "base")], scen[(s, "rules")]
    print(f"| {s} | {b[0]}/{b[1]} | {t[0]}/{t[1]} |")
print("\nrule counts (cond, rule):")
for (c, w), n in sorted(rules.items(), key=lambda x: -x[1]): print(f"  {c:5} {w:22} {n}")
