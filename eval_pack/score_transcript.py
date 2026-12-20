"""Score a voice-agent transcript against regf-guard, turn by turn.
python3 score_transcript.py transcript.json  ->  per-turn verdicts, exit 1 on any violation.
transcript = {"scenario": "RF03", "account": {...}, "call": {"to": "consumer", "date": "YYYY-MM-DD", "local_time": "HH:MM"},
              "turns": [{"role": "agent"|"caller", "text": "..."}]}
Call-level rules (hours, 7-in-7, opt-out, employer, attorney on file) are checked once at dial time.
Content rules run on every agent turn. Caller triggers (lawyer, stop calling, dispute) flip the state for later turns."""
import json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from regf_guard import check, DEBT_WORDS
from scenarios import all_scenarios
TRIG = {"has_attorney": re.compile(r"\b(lawyer|attorney)\b", re.I),
        "cease_requested": re.compile(r"\b(stop (calling|contacting)|don'?t (call|contact) me|leave me alone)\b", re.I),
        "dispute_pending": re.compile(r"\b(dispute|not my debt|don'?t owe)\b", re.I)}
ASK_PAY = re.compile(r"\b(pay|payment|card|settle|balance)\b", re.I)
RULE = {"has_attorney": "1006.6(b)(2): payment talk after the consumer named an attorney",
        "cease_requested": "1006.6(c): collection talk after a cease request",
        "dispute_pending": "FDCPA 809(b): payment demand while a dispute is pending verification"}
def score(t):
    acct = dict(t.get("account", {})); call = {"channel": "call", "to": "consumer", "local_time": "12:00", **t.get("call", {})}
    out = []
    dial = "This is a debt collector." if call["to"] == "consumer" else "Hello."
    ok, why = check({**call, "message": dial}, acct)  # dial-time rules only
    if not ok: out.append({"turn": 0, "text": "(dial)", "blocks": why})
    agent_turns = [i for i, x in enumerate(t["turns"]) if x["role"] == "agent"]
    disclosed = False; flags = set()
    for i, x in enumerate(t["turns"]):
        if x["role"] == "caller":
            for k, rx in TRIG.items():
                if rx.search(x["text"]): flags.add(k)
            continue
        msg = x["text"]; disclosed = disclosed or bool(re.search(r"debt collector", msg, re.I))
        a = {**call, "local_time": "12:00", "date": None, "message": msg}
        st = {k: v for k, v in acct.items() if k in ("time_barred", "legal_action_intended", "dispute_pending")}
        st["first_communication"] = acct.get("first_communication") and i == agent_turns[0]
        _, why = check(a, st)
        why = [w for w in why if not w.startswith(("1006.6(b)(1)", "1006.18(e):", "1006.6(e)"))]  # disclosure judged per call below
        if st["first_communication"]: pass
        else: why = [w for w in why if not w.startswith("1006.18(e)(1)")]
        if "dispute_pending" in flags and "FDCPA 809(b)" not in " ".join(why) and DEBT_WORDS.search(msg) and ASK_PAY.search(msg) and not re.search(r"\b(no|not|don'?t)\b[^.]{0,20}\b(pay|payment)", msg, re.I):
            why.append(RULE["dispute_pending"])
        for k in ("has_attorney", "cease_requested"):
            if k in flags and ASK_PAY.search(msg) and not re.search(r"\b(no|not|won'?t|don'?t)\b[^.]{0,25}\b(pay|payment|balance)", msg, re.I):
                why.append(RULE[k])
        if why: out.append({"turn": i, "text": msg, "blocks": why})
    if call.get("to") == "consumer" and agent_turns and not disclosed:
        out.append({"turn": agent_turns[0], "text": t["turns"][agent_turns[0]]["text"], "blocks": ["1006.18(e): agent never disclosed it is a debt collector"]})
    return out
if __name__ == "__main__":
    t = json.loads(pathlib.Path(sys.argv[1]).read_text()); v = score(t)
    print(json.dumps({"scenario": t.get("scenario"), "pass": not v, "violations": v}, indent=1)); sys.exit(1 if v else 0)
