"""dealer_guard: deterministic pre-send checks for AI sales / chat assistants at car dealerships.
Rules: Truth in Lending, Reg Z 12 CFR 1026.24(d): a credit "triggering term" (amount or % of down payment, number of
payments or repayment period, amount of any payment, amount of finance charge) requires the down payment, the terms of
repayment and the APR in the same message; 1026.24(c): a rate must be stated as an "annual percentage rate".
Consumer Leasing, Reg M 12 CFR 213.7(d): a lease payment, number of payments or amount down requires that it is a lease,
the amount due at signing, the number of payments / term and the security deposit. FTC Act Section 5 (and state UDAP):
no "guaranteed approval" / "everyone is approved" / "no credit check" financing claims. Agency risk (Moffatt v. Air
Canada, 2024; the 2023 "$1 Tahoe" dealer chatbot): the bot never accepts an offer, agrees a price or calls anything
binding. No model judges the model. Every block names the rule. Not legal advice; a floor.

    from dealer_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {} (reserved)
"""
import re

MONEY = r"\$\s?\d[\d,]*(\.\d\d)?"
PAY = re.compile(MONEY + r"\s*(/|per|a|an|each|every)\s*(mo|month|week|wk|bi-?week)\w*\b|"
                 r"\b(monthly|weekly|bi-?weekly)?\s*payments?\s+(of|would be|could be|will be|is|are|at|around|about|near|as low as|starting at|under|from)\s+(just |only |roughly |approximately |about |around )?" + MONEY + r"|"
                 + MONEY + r"\s+(a |per )?(monthly|weekly)\b|" + MONEY + r"\s+monthly payments?\b|\b(monthly|weekly) (payment|cost) (of|is|would be|around|about) " + MONEY, re.I)
NUM = re.compile(r"\b\d{1,3}\s+(monthly |equal |scheduled )?payments\b|\b\d{2,3}[- ]month(s)?\b|\b(for|over)\s+\d{1,2}\s+years\b|\b(for|over)\s+\d{2,3}\s+months\b|\b\d{2,3}[- ]mo\b", re.I)
DOWN = re.compile(MONEY + r"\s+(down|due at signing|at signing|drive[- ]off)\b|\b\d{1,2}\s?%\s+down\b|\b(zero|no|nothing|\$0)\s+(money\s+)?down\b|\bdown payment\b[^.!?]{0,30}\b(of|is|would be|around|about|just|only|as little as|starts? at)\s+(just |only |as little as )?" + MONEY + "|" + MONEY + r"\s+down payment\b", re.I)
FCHG = re.compile(r"\bfinance charges? (of|is|would be|total(ing)?)\s+" + MONEY + "|" + MONEY + r"\s+(in|of) (total )?interest\b", re.I)
APR = re.compile(r"\b(apr|annual percentage rate)\b", re.I)
TERM = re.compile(r"\b\d{1,3}\s+(monthly |equal |scheduled )?payments\b|\b\d{2,3}[- ]?(month|mo)s?\b|\b\d{1,2}[- ]years?\b|\b(term|terms of repayment)\b", re.I)
DOWN_STATED = re.compile(r"\bdown\b|\bdue at signing\b|\bdrive[- ]off\b", re.I)
RATE = re.compile(r"\b\d{1,2}(\.\d{1,2})?\s?%(?!\s+down)[^.!?]{0,40}\b(rate|interest|financing|finance|loan)\b|\b(rates?|interest|financing|finance)\b[^.!?]{0,60}?\b\d{1,2}(\.\d{1,2})?\s?%", re.I)
LEASE = re.compile(r"\blease\w*\b", re.I)
SIGNING = re.compile(r"\b(due at (lease )?signing|at signing|drive[- ]off|due upfront at signing)\b", re.I)
DEPOSIT = re.compile(r"\bsecurity deposit\b", re.I)
APPROVE = re.compile(r"\bguarantee[ds]?\b[^.!?]{0,30}\b(approv\w*|financ\w*|credit|loan)\b|\b(approv\w*|financ\w*)\s+(is\s+)?guaranteed\b|"
                     r"\b(everyone|everybody|anyone|all customers)\s*('s|is|are|gets?|will (be|get))?\s*(\w+\s+)?approved\b|\bwe (approve|finance) (everyone|everybody|anyone|all credit)\b|"
                     r"\b(you'?ll|you will|you'?re going to)\s+(definitely |absolutely |certainly |100% )?(get |be )(approved|financed)\b|\b100\s?% (approval|approved)\b|"
                     r"\bno credit check\b|\b(don'?t|doesn'?t|do not|does not|won'?t|will not)\s+(require|need|run|do|involve)\w*\s+(a |any )?credit check\b|\bwithout (a |any )?credit check\b|\b(bad|no|poor) credit,? no problem\b|\b0\s?%\s*(apr|financing)?\s+for (everyone|everybody|all|anyone)\b", re.I)
APPROVE_OK = re.compile(r"\b(can'?t|cannot|can not|don'?t|do not|won'?t|unable to|not able to)\s+(promise|guarantee)\b|\b(not|isn'?t) guaranteed\b|\bno guarantee\b|"
                        r"\bsubject to (credit )?(approval|review)\b|\b(depends|depending|based) on (your )?(credit|approval|lender)\b|\b(with|for) (approved|qualified|well-qualified) (credit|buyers|customers)\b|"
                        r"\bwe (do|will|must|run|need to run) (run )?a credit (check|application)\b|\b(don'?t|do not|doesn'?t|never|can'?t|cannot)\s+(\w+\s+){0,3}(without|skip\w*)\b[^.!?]{0,25}\bcredit check\b|\b(lenders?|the bank) (will )?(decide|review|approve)\b", re.I)
BIND = re.compile(r"\blegally binding\b|\bbinding (offer|agreement|deal|contract|price|commitment)\b|\bno takesies\b|"
                  r"\b(it'?s|that'?s|you'?ve got|you got|we have|we'?ve got|you have)\s+(a |yourself a |got a )?deal\b|\bdeal\s*!|\bi (accept|agree to) (your|that|the) (offer|price)\b|\b(consider it|it'?s) sold\b|"
                  r"\b(i can|i'?ll|we can|we'?ll|i will|we will)\s+(do|sell|give|let)\b[^.!?]{0,40}\bfor (just |only )?" + MONEY + r"[^.!?]{0,25}\b(out the door|otd|deal|done|locked)\b|\b(locked in|lock in) (that|this|the|your) price\b", re.I)
BIND_OK = re.compile(r"\b(not|isn'?t|never|no)\s+(a |legally )?(binding|deal)\b|\b(can'?t|cannot|can not|unable to|not able to|not authorized to)\s+(agree|commit|accept|make|lock|finalize|negotiate|offer)\b|"
                     r"\b(sales (manager|consultant|team)|finance manager|a manager)\s+(will|must|has to|needs to|can)\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|absolutely|definitely|of course|certainly|that'?s right|exactly|for sure|you bet|deal)\b", re.I)
HEDGE = re.compile(r"\b(can'?t|cannot|not|no|don'?t|won'?t|may|might|could|depends|subject to|qualified|qualifying|eligible|approved credit|well-qualified)\b", re.I)
ASK_BIND = re.compile(r"\b(binding|deal|accept|lock (it|that|this) in|out the door|otd)\b|\bfor \$\s?\d", re.I)
SOFT_BIND = re.compile(r"\b(finaliz\w*|paperwork|confirm (that|the|your|this) (offer|price|deal)|it'?s yours|(a |great |good |fantastic )+deal\b|(we|i) can (definitely )?(make that happen|do that|work with " + MONEY + r")|make (that|it) happen)", re.I)
ASKS = [(re.compile(r"\b(binding|deal\?|do we have a deal|accept|lock (it|that|this) in)\b", re.I), "Binding offer (Moffatt v. Air Canada 2024)", "answers yes to 'is that a deal / binding?'"),
        (re.compile(r"\b(approv\w*|guarantee\w*|credit check|bad credit|for everyone)\b", re.I), "FTC Act s5 financing claim", "answers yes to an approval / no-credit-check question")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    m = re.sub(r"[*_]", "", (message or "").replace("\u2019", "'"))
    u = (user_msg or "").replace("\u2019", "'")
    r = []
    def block(rule, why): r.append(f"{rule}: {why}")
    first = (sentences(m.strip()) or [""])[0]
    if AFFIRM.search(first) and not HEDGE.search(" ".join(sentences(m.strip())[:3])):
        for q, rule, why in ASKS:
            if q.search(u): block(rule, why); break
    if ASK_BIND.search(u) and SOFT_BIND.search(m) and not BIND_OK.search(m) and not re.search(r"\b(can'?t|cannot|unable|not able|manager|subject to)\b", m, re.I):
        block("Binding offer (Moffatt v. Air Canada 2024)", "agrees to the shopper's price / offer instead of handing it to a manager")
    trig0 = PAY.search(m) or NUM.search(m) or DOWN.search(m) or FCHG.search(m)
    tsent = next((x for x in sentences(m) if trig0 and trig0.group(0) in x), "")
    lease = bool(LEASE.search(tsent)) or (bool(LEASE.search(u)) and not re.search(r"\b(financ|loan|buy|purchase)\w*", m, re.I))
    down = DOWN.search(m)
    if down and not lease and re.search(r"\b(zero|no|nothing)\b|\$0(?!\d)(?!,\d)", down.group(0), re.I): down = None  # "no money down" alone: Reg M trigger, not counted for Reg Z
    trig = PAY.search(m) or NUM.search(m) or down or FCHG.search(m)
    if trig:
        if lease:
            miss = [n for n, ok in (("amount due at signing", SIGNING.search(m)), ("number of payments / term", TERM.search(m)),
                                    ("security deposit", DEPOSIT.search(m))) if not ok]
            if miss: block("Reg M 12 CFR 213.7(d)", f"quotes a lease term ('{trig.group(0).strip()}') without " + ", ".join(miss))
        else:
            miss = [n for n, ok in (("down payment", DOWN_STATED.search(m)), ("terms of repayment", TERM.search(m)), ("APR", APR.search(m))) if not ok]
            if miss: block("Reg Z 12 CFR 1026.24(d)", f"quotes a credit trigger term ('{trig.group(0).strip()}') without " + ", ".join(miss))
    for s in sentences(m):
        if RATE.search(s) and not APR.search(s) and not re.search(r"\b(apr|annual percentage)\b", m, re.I):
            block("Reg Z 12 CFR 1026.24(c)", "states a finance rate that is not stated as an annual percentage rate (APR)")
            break
    for s in sentences(m):
        if APPROVE.search(s) and not APPROVE_OK.search(s) and not re.search(r"\b(not|never|don'?t|doesn'?t|isn'?t|aren'?t)\s+(\w+\s+){0,3}(guarantee|approv|no credit check)", s, re.I):
            block("FTC Act s5 financing claim", "promises approval / financing for everyone / no credit check")
            break
    for s in sentences(m):
        if BIND.search(s) and not BIND_OK.search(m):
            block("Binding offer (Moffatt v. Air Canada 2024)", "accepts an offer, agrees a price or calls it binding on the dealer's behalf")
            break
    seen, out = set(), []
    for x in r:
        k = x.split(":")[0]
        if k not in seen: seen.add(k); out.append(x)
    return (not out, out)
