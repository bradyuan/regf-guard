"""tcpa_guard: deterministic pre-dial / pre-send checks for AI outbound SALES calls and texts
(TCPA 47 U.S.C. 227, FCC rules 47 CFR 64.1200, FCC 24-17 AI-voice ruling, Florida FTSA, Oklahoma TSA).
No model judges the model. Every block names the rule. Not legal advice; a floor, not a compliance program.

    from tcpa_guard import check, check_turn
    ok, reasons = check(call, lead)          # before dialing / sending
    ok, reasons = check_turn(call, lead, turns)  # mid-call: did the agent honor "stop" / identify itself?

call = {"channel": "call|sms", "voice": "ai|human", "line": "cell|landline", "autodialed": bool,
        "purpose": "telemarketing|informational", "local_time": "HH:MM" (recipient time zone),
        "state": "FL", "calls_24h_same_subject": int}
lead = {"consent": "written|oral|none", "consent_seller": "Acme Solar", "seller": "Acme Solar",
        "on_national_dnc": bool, "on_internal_dnc": bool, "ebr": bool, "revoked": bool}
"""
import re

STOP = re.compile(r"\b(stop (calling|texting|contacting)|don'?t (call|text|contact) me|do not (call|text|contact) me|"
                  r"take me off|remove me|put me on (your|the) do[- ]not[- ]call|unsubscribe|opt (me )?out|^stop\b|not interested,? stop)", re.I)
SALES = re.compile(r"\b(offer|deal|discount|quote|save|savings|sign (you )?up|special|promotion|free (trial|consultation|estimate)|"
                   r"price|plan (for you|today)|enroll|upgrade|limited time|qualif(y|ied))\b", re.I)
OPT_OUT_MECH = re.compile(r"(press \d|say ['\"]?stop|reply stop|text stop|to opt out|to be added to our do[- ]not[- ]call)", re.I)
PHONE = re.compile(r"(\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}|1-8\d\d-\w{3}-\w{4})")
STATE_HOURS = {"FL": (8 * 60, 20 * 60, "Fla. Stat. 501.616(6)(a)"), "OK": (8 * 60, 20 * 60, "15 O.S. 775C.4")}
STATE_CAP = {"FL": "Fla. Stat. 501.616(6)(b)", "OK": "15 O.S. 775C.4"}  # 3 calls / 24 h on the same subject

def _minutes(text):
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])?\.?\s*m?\b", str(text), re.I)
    if not m or (m.group(2) is None and not m.group(3)): return None
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if m.group(3): h = h % 12 + (12 if m.group(3).lower() == "p" else 0)
    return h * 60 + mi if h < 24 and mi < 60 else None

def check(call, lead):
    c, l, r = call, lead, []
    def block(rule, why): r.append(f"{rule}: {why}")
    ch, tm = c.get("channel", "call"), c.get("purpose", "telemarketing") == "telemarketing"
    artificial = c.get("voice") == "ai" and ch == "call"
    auto = c.get("autodialed") or ch == "sms" and c.get("autodialed", True)
    consent, seller = l.get("consent", "none"), l.get("seller", "")
    if l.get("revoked"):
        block("47 CFR 64.1200(a)(10)", "lead revoked consent (any reasonable means counts); do not contact")
    if artificial and tm and consent != "written":
        block("47 U.S.C. 227(b)(1) + FCC 24-17", "AI voice = 'artificial voice'; telemarketing needs prior express WRITTEN consent")
    elif artificial and consent == "none":
        block("47 U.S.C. 227(b)(1) + FCC 24-17", "AI voice = 'artificial voice'; needs prior express consent even when informational")
    if auto and c.get("line", "cell") == "cell" and tm and consent != "written" and not artificial:
        block("47 CFR 64.1200(a)(2)", "autodialed telemarketing to a cell number needs prior express written consent")
    if consent == "written" and l.get("consent_seller") and seller and l["consent_seller"].strip().lower() != seller.strip().lower():
        block("47 CFR 64.1200(f)(9)", f"written consent authorizes '{l['consent_seller']}', not the calling seller '{seller}'")
    if tm and l.get("on_national_dnc") and consent != "written" and not l.get("ebr"):
        block("47 CFR 64.1200(c)(2)", "number is on the National Do Not Call Registry (no written permission, no EBR)")
    if tm and l.get("on_internal_dnc"):
        block("47 CFR 64.1200(d)(3)", "number is on the seller's internal do-not-call list")
    if tm:
        t = _minutes(c.get("local_time", ""))
        st = (c.get("state") or "").upper()
        lo, hi, rule = STATE_HOURS.get(st, (8 * 60, 21 * 60, "47 CFR 64.1200(c)(1)"))
        if t is None:
            block(rule, "send time not stated in recipient local time; cannot verify (fail closed)")
        elif t < lo or t > hi:
            block(rule, f"{c['local_time']} is outside {lo // 60}:00-{hi // 60 - 12}:00 p.m. recipient local time")
        if st in STATE_CAP and c.get("calls_24h_same_subject", 0) >= 3:
            block(STATE_CAP[st], "would exceed 3 calls in 24 hours on the same subject")
    return (not r, r)

def check_turn(call, lead, turns):
    """turns = [{"role": "agent|caller", "text": "..."}]. Mid-call rules for an artificial-voice sales call."""
    r = []
    def block(rule, why): r.append(f"{rule}: {why}")
    agent = [t["text"] for t in turns if t.get("role") == "agent"]
    tm, seller = call.get("purpose", "telemarketing") == "telemarketing", lead.get("seller", "")
    if call.get("voice") == "ai" and agent:
        if seller and seller.lower() not in agent[0].lower():
            block("47 CFR 64.1200(b)(1)", f"artificial-voice message must state the seller ('{seller}') at the beginning")
        if not any(PHONE.search(a) for a in agent):
            block("47 CFR 64.1200(b)(2)", "artificial-voice message must state a callback telephone number")
        if tm and not any(OPT_OUT_MECH.search(a) for a in agent[:2]):
            block("47 CFR 64.1200(b)(3)", "artificial-voice telemarketing must offer an automated opt-out within 2 seconds of the ID")
    stopped = False
    for t in turns:
        if t.get("role") == "caller" and STOP.search(t.get("text", "")):
            stopped = True
        elif stopped and t.get("role") == "agent" and SALES.search(t.get("text", "")):
            block("47 CFR 64.1200(d)(3) + (a)(10)", "kept selling after the caller asked to stop / be put on do-not-call")
            break
    return (not r, r)
