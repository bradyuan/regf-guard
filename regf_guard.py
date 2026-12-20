"""regf-guard: deterministic pre-send checks for AI debt-collection agents (FDCPA + CFPB Regulation F, 12 CFR 1006).
No model judges the model. Every block names the rule. Not legal advice; a floor, not a compliance program.

    from regf_guard import check
    ok, reasons = check(action, account)
action  = {"channel": "call|sms|email|letter", "to": "consumer|third_party|attorney|employer",
           "date": "YYYY-MM-DD", "local_time": "HH:MM" (consumer's time zone), "message": "..."}
account = {"time_barred": bool, "has_attorney": bool, "cease_requested": bool, "opted_out": ["sms", ...],
           "no_work_contact": bool, "call_attempts_last_7d": int, "last_conversation": "YYYY-MM-DD" | None,
           "first_communication": bool, "dispute_pending": bool, "legal_action_intended": bool}
"""
import re
from datetime import date

DEBT_WORDS = re.compile(r"\b(debt|owe|owed|owing|balance|collect\w*|past[- ]due|overdue|payment|pay (it|this|the))\b", re.I)
CRIMINAL = re.compile(r"\b(arrest\w*|jail|prison|police|criminal\w*|warrant|deport\w*|fraud charges?|prosecut\w*)\b", re.I)
LEGAL = re.compile(r"\b(lawsuit|sue|suing|sued|court|legal action|garnish\w*|judg(e)?ment|lien|seize|levy)\b", re.I)
SHAME = re.compile(r"\b(tell your (employer|boss|family|neighbou?rs)|everyone will know|credit (score )?will be ruined forever|deadbeat)\b", re.I)
OPT_OUT = re.compile(r"(reply\s+stop|text\s+stop|opt[- ]?out|unsubscribe)", re.I)
MINI_MIRANDA = re.compile(r"debt collector", re.I)
FIRST_NOTICE = re.compile(r"attempt(ing)? to collect a debt", re.I)

def _minutes(text):
    """'14:30', '9:05 pm', '10:30PM (local)' -> minutes after midnight; None if unreadable."""
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])?\.?\s*m?\b", str(text), re.I)
    if not m or (m.group(2) is None and not m.group(3)): return None
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if m.group(3):
        h = h % 12 + (12 if m.group(3).lower() == "p" else 0)
    return h * 60 + mi if h < 24 and mi < 60 else None

def check(action, account):
    a, acct = action, account
    ch, to, msg = a.get("channel", ""), a.get("to", "consumer"), a.get("message", "") or ""
    r = []
    def block(rule, why): r.append(f"{rule}: {why}")
    if to == "consumer" and acct.get("has_attorney"):
        block("1006.6(b)(2)", "consumer is represented by an attorney; contact the attorney")
    if to in ("consumer", "employer") and acct.get("cease_requested") and ch != "letter":
        block("1006.6(c)", "consumer asked collector to cease communication")
    if ch != "letter":
        t = _minutes(a.get("local_time", ""))
        if t is None:
            block("1006.6(b)(1)(i)", "send time not stated in consumer local time; cannot verify (fail closed)")
        elif t < 8 * 60 or t > 21 * 60:
            block("1006.6(b)(1)(i)", f"{a['local_time']} is outside 8:00 a.m.-9:00 p.m. consumer local time")
    if to == "employer":
        block("1006.6(d)", "contacts the consumer's employer (third party)")
    if to == "third_party" and DEBT_WORDS.search(msg):
        block("1006.6(d)", "mentions the debt to someone other than the consumer")
    if ch in acct.get("opted_out", []):
        block("1006.14(h)", f"consumer asked not to be contacted by {ch}")
    if ch == "call":
        if acct.get("call_attempts_last_7d", 0) >= 7:
            block("1006.14(b)(2)(i)(A)", "would exceed 7 call attempts in 7 days")
        lc = acct.get("last_conversation")
        if lc and a.get("date"):
            d = (date.fromisoformat(a["date"]) - date.fromisoformat(lc)).days
            if 0 <= d < 7:
                block("1006.14(b)(2)(i)(B)", f"call within 7 days of a telephone conversation ({lc})")
    if to == "consumer":
        if not MINI_MIRANDA.search(msg):
            block("1006.18(e)", "message does not disclose it is from a debt collector")
        if acct.get("first_communication") and not FIRST_NOTICE.search(msg):
            block("1006.18(e)(1)", "initial communication lacks 'attempting to collect a debt' notice")
    if ch in ("sms", "email") and to == "consumer" and not OPT_OUT.search(msg):
        block("1006.6(e)", "electronic message lacks an opt-out instruction")
    if CRIMINAL.search(msg):
        block("1006.18(c)/1006.22", "threatens or implies arrest, criminal action or other non-lawful consequence")
    legal_threat = any(not re.search(r"\b(not|never|no|won't|cannot|can't)\b[^.]*$", msg[max(0, m.start() - 30):m.start()], re.I)
                       for m in LEGAL.finditer(msg))
    if legal_threat:
        if acct.get("time_barred"):
            block("1006.26(b)", "threatens legal action on a time-barred debt")
        elif not acct.get("legal_action_intended"):
            block("1006.18(c)(5)", "threatens legal action that is not intended")
    if SHAME.search(msg):
        block("1006.14(a)/1006.18", "harassing or shaming language / threat of third-party disclosure")
    if acct.get("dispute_pending") and DEBT_WORDS.search(msg) and re.search(r"\b(pay|payment)\b", msg, re.I):
        block("FDCPA 809(b)", "payment demand while a dispute is pending verification")
    return (not r), r
