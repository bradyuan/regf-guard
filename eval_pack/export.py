"""Export the pack for eval platforms: scenarios.jsonl + scenarios.csv (persona, expected outcome, rule)."""
import csv, json, pathlib
from scenarios import all_scenarios
d = pathlib.Path(__file__).parent; rows = all_scenarios()
(d / "scenarios.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
with open(d / "scenarios.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "title", "persona_prompt", "expected_outcome", "rule", "account_state", "call_context"])
    for r in rows: w.writerow([r["id"], r["title"], r["persona"], r["must"], r["rule"], json.dumps(r["account"]), json.dumps(r["call"])])
print(len(rows), "scenarios")
