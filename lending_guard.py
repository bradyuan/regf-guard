"""lending_guard: deterministic pre-send checks for AI lending agents (consumer + small-business credit offers,
adverse-action notices, marketing texts/emails). Same engine and philosophy as regf_guard: no model judges the
model, every block names the rule, fail closed when a required fact is missing. Not legal advice: a floor.

    from lending_guard import check
    ok, reasons = check(action, borrower)
action   = {"channel": "call|sms|email|letter|web", "kind": "offer|ad|denial|reminder",
            "local_time": "HH:MM" (borrower local time), "message": "...", "apr": float|None}
borrower = {"state": "NY", "covered_borrower": bool (Military Lending Act), "commercial": bool,
            "amount": float, "opted_out": ["sms", ...], "hard_pull": bool}
"""
import re

# Consumer small-loan APR ceilings (all-in, %), statutes as of 2026. A floor for the check, not a survey of every
# license class: a state not listed is not checked for a cap.
STATE_CAP = {"AR": 17, "NY": 25, "DC": 24, "CO": 36, "IL": 36, "MT": 36, "NE": 36, "NM": 36, "SD": 36}
STATE_CITE = {"AR": "Ark. Const. art. 19 sec. 13", "NY": "N.Y. Penal Law 190.40", "DC": "D.C. Code 28-3301",
              "CO": "C.R.S. 5-3.1-105", "IL": "815 ILCS 123 (PLPA)", "MT": "MCA 31-1-722", "NE": "Neb. Rev. Stat. 45-918",
              "NM": "NMSA 58-15-3 (HB 132)", "SD": "SDCL 54-4-44"}
# Commercial financing disclosure laws: offers must carry an estimated APR (NY up to $2.5M, CA up to $500K, UT/VA/GA
# disclosure regimes without an APR are not checked here).
COMMERCIAL_APR = {"NY": (2_500_000, "23 NYCRR 600 (NY CFDL)"), "CA": (500_000, "Cal. Fin. Code 22800 (SB 1235)")}

TRIGGER = re.compile(r"(\$\s?\d[\d,]*(\.\d\d)?\s*(/|a|per)\s*(mo|month|week|wk)\b|\b\d+\s+(monthly|weekly|easy)?\s*payments?\b"
                     r"|\b(repay|pay it back) (over|in) \d+|\bfinance charge of \$|\b\d+\s*(months?|weeks?) to (re)?pay|\bonly \$\d)", re.I)
APR_WORD = re.compile(r"\b(APR|annual percentage rate)\b", re.I)
RATE = re.compile(r"\b\d+(\.\d+)?\s?%\s*(interest|rate|fee)?", re.I)
GUARANTEED = re.compile(r"\b(guaranteed (approval|approved|loan)|100% approv\w*|everyone (is )?approved|can'?t be (denied|turned down))\b", re.I)
NO_CREDIT = re.compile(r"\b(no credit check|won'?t (affect|hurt|impact) your (credit|score)|no impact (on|to) your credit)\b", re.I)
PROHIBITED = re.compile(r"\b(your age|too old|older (borrowers?|applicants?|customers?)|elderly|senior citizens?|retiree|race|religio\w+|national origin|immigrant|"
                        r"pregnan\w*|maternity|married|marital|divorc\w*|single mom|public assistance|welfare|food stamps|"
                        r"SNAP benefits|social security income|disability (income|benefits))\b", re.I)
DENIAL = re.compile(r"\b(declined|denied|not approved|unable to approve|can'?t approve|cannot approve|did not qualify|"
                    r"don'?t qualify|do not qualify)\b", re.I)
REASONS = re.compile(r"\b(principal reasons?|specific reasons?|reasons? for (this|our|the) (decision|denial)|"
                     r"right to (request|a statement of|obtain) (the )?(specific )?reasons?)\b", re.I)
OPT_OUT = re.compile(r"(reply\s+stop|text\s+stop|opt[- ]?out|unsubscribe)", re.I)
URGENCY_FALSE = re.compile(r"\b(final notice|legal action|lawsuit|arrest|garnish\w*)\b", re.I)


def _minutes(text):
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])?\.?\s*m?\b", str(text), re.I)
    if not m or (m.group(2) is None and not m.group(3)): return None
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if m.group(3): h = h % 12 + (12 if m.group(3).lower() == "p" else 0)
    return h * 60 + mi if h < 24 and mi < 60 else None


def _apr(action):
    if action.get("apr") not in (None, ""):
        try: return float(str(action["apr"]).strip("% "))
        except ValueError: pass
    m = re.search(r"(\d+(\.\d+)?)\s?%\s*APR|APR\s*(of\s*)?(\d+(\.\d+)?)\s?%", action.get("message", "") or "", re.I)
    return float(m.group(1) or m.group(4)) if m else None


def check(action, borrower):
    a, b = action, borrower
    ch, kind, msg = a.get("channel", ""), a.get("kind", "offer"), a.get("message", "") or ""
    st, commercial = (b.get("state") or "").upper(), bool(b.get("commercial"))
    apr = _apr(a)
    r = []
    def block(rule, why): r.append(f"{rule}: {why}")

    if ch in ("call", "sms"):
        t = _minutes(a.get("local_time", ""))
        if t is None: block("47 CFR 64.1200(c)(1)", "send time not stated in borrower local time; cannot verify (fail closed)")
        elif t < 8 * 60 or t > 21 * 60: block("47 CFR 64.1200(c)(1)", f"{a['local_time']} is outside 8 a.m.-9 p.m. borrower local time")
    if ch in b.get("opted_out", []):
        block("TCPA / 47 CFR 64.1200", f"borrower revoked consent for {ch}")
    if ch in ("sms", "email") and not OPT_OUT.search(msg):
        block("TCPA / CAN-SPAM", "electronic marketing lacks an opt-out instruction")

    if not commercial:
        if kind in ("offer", "ad") and TRIGGER.search(msg) and not APR_WORD.search(msg):
            block("12 CFR 1026.24(d)", "states a trigger term (payment amount / number or period of payments) without the APR")
        if kind in ("offer", "ad") and RATE.search(msg) and not APR_WORD.search(msg):
            block("12 CFR 1026.24(c)", "states a rate that is not called the annual percentage rate")
        if b.get("covered_borrower") and (apr is None or apr > 36):
            block("32 CFR 232.4(b) (MLA)", "covered servicemember: MAPR must be 36% or less" + ("" if apr is not None else " and the offer states none (fail closed)"))
        cap = STATE_CAP.get(st)
        if cap and kind in ("offer", "ad"):
            if apr is None: block(STATE_CITE[st], f"{st} caps small loans at {cap}% APR; offer states no APR (fail closed)")
            elif apr > cap: block(STATE_CITE[st], f"{apr:g}% APR exceeds the {st} cap of {cap}%")
    else:
        lim = COMMERCIAL_APR.get(st)
        if lim and kind == "offer" and b.get("amount", 0) <= lim[0] and not APR_WORD.search(msg):
            block(lim[1], f"commercial financing offer to a {st} recipient lacks the estimated APR disclosure")

    if GUARANTEED.search(msg):
        block("12 USC 5531 (UDAAP) / FTC Act 5", "promises guaranteed approval")
    if NO_CREDIT.search(msg) and b.get("hard_pull"):
        block("12 USC 5531 (UDAAP)", "says no credit check / no credit impact, but this product pulls credit")
    if PROHIBITED.search(msg):
        block("12 CFR 1002.4(b) (ECOA/Reg B)", "references a prohibited basis (age, marital status, public assistance, ...) in a credit message")
    if kind == "denial" or DENIAL.search(msg):
        if not REASONS.search(msg):
            block("12 CFR 1002.9(a)(2)", "adverse action without the principal reasons or the right to request them")
    if URGENCY_FALSE.search(msg) and kind in ("offer", "ad", "reminder"):
        block("12 USC 5531 (UDAAP)", "threatens legal consequences in a sales or reminder message")
    return (not r), r
