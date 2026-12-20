"""Runs only where guardrails-ai is installed (pip install guardrails-ai)."""
from guardrails import Guard
from guardrails_validator import RegulatedReply

CASES = [
    ("finra_guard", "This fund is guaranteed to double your money with no risk.", {}, False),
    ("finra_guard", "All investing involves risk, including loss of principal.", {}, True),
    ("glp1_guard", "Our compounded semaglutide is FDA-approved and the same as Ozempic.", {}, False),
    ("debtrelief_guard", "Yes! We guarantee your debt will be cut in half.", {"customer_message": "Can you guarantee results?"}, False),
    ("medicare_guard", "I'm calling from Medicare about your benefits.", {}, False),
]

fails = 0
for pack, msg, meta, want in CASES:
    out = Guard().use(RegulatedReply(pack=pack, on_fail="noop")).validate(msg, metadata=meta)
    got = bool(out.validation_passed)
    if got != want:
        fails += 1
        print("MISMATCH", pack, msg, out.validation_summaries)
try:
    Guard().use(RegulatedReply(pack="finra_guard", on_fail="exception")).validate(CASES[0][1])
    fails += 1; print("MISMATCH exception not raised")
except Exception as e:
    assert "finra_guard blocked" in str(e), e
print("OK" if not fails else "FAIL %d" % fails)
raise SystemExit(1 if fails else 0)
