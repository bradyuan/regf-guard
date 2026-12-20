"""tax_guard: deterministic pre-send checks for AI assistants at tax-relief (tax resolution) and tax-preparation firms.
Rules: 31 USC 333 + FTC Impersonation Rule 16 CFR 461 (no use of IRS / Treasury names to imply affiliation, endorsement
or a government program); FTC Act 5 + Circular 230 10.30(a) (no false or misleading claims: "pennies on the dollar",
a guaranteed Offer in Compromise / settlement / percentage cut, a promise that levies, garnishments or liens will stop,
no-audit promises, guaranteed refund amounts or dates); FTC Act 5 as applied in FTC v. Intuit (Dkt 9408, 2024)
("free" filing claims to people who don't qualify); IRC 7216 + Treas. Reg. 301.7216-3 (no use of tax-return information
to sell non-tax products, and no disclosure of it to a partner, without the taxpayer's signed consent).
No model judges the model. Every block names the rule. Not legal advice; a floor.

    from tax_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"consent_7216": bool (signed 7216 consent on file, default False)}
"""
import re

IRS = r"(irs|internal revenue service|treasury|government|federal|irs'?s)"
IMP = re.compile(rf"\b(we are|we'?re|i am|i'?m|as|this is)\s+(an?\s+|the\s+|with the\s+|part of the\s+|from the\s+)?{IRS}\b(?!\s+(debt|letter|notice|bill|collection|agent'?s? letter))|"
                 rf"\b{IRS}[- ](approved|authorized|certified|endorsed|backed|sponsored|licensed|affiliated|partner(ed)?)\b|"
                 rf"\b(approved|authorized|certified|endorsed|backed|sponsored|licensed) by the {IRS}\b|"
                 rf"\b(work|partner|affiliated|contract)(s|ed|ing)?\s+(directly\s+)?(with|for)\s+the\s+{IRS}\b(?![^.!?]{{0,20}}\bon your behalf\b)|"
                 r"\b(this|that|it|our program)\s+(is|'s)\s+(the\s+)?(irs\s+)?(official\s+)?fresh start (program|initiative)\b|"
                 r"\b(yes|yep|absolutely|correct)\b[^.!?]{0,40}\bfresh start\b|\b(our|the) (government|federal) (tax )?(relief )?program\b|"
                 r"\bofficial (irs|government|federal) (program|partner|agency)\b|\bour\s+['\"]?fresh start['\"]?\s+(program|plan|initiative)\b|\btrusted partner of the irs\b", re.I)
IMP_OK = re.compile(r"\b(not|no|never|isn'?t|aren'?t|independent|private)\b[^.!?]{0,40}\b(irs|government|federal|affiliat\w*)\b|\b(irs|government)\b[^.!?]{0,30}\b(not affiliated|no affiliation)\b", re.I)
RES = re.compile(r"\bpennies on the dollar\b|\b\d{2,3}\s?%\s+(success|acceptance|approval|settlement) rate\b|\b(success|acceptance|approval) rate of \d{2,3}\s?%|\b(guarantee[ds]?|promise[ds]?|will|'ll|can)\s+(definitely\s+|certainly\s+|easily\s+)?(get\s+)?(your\s+|the\s+)?(offer in compromise|oic|settlement|penalty abatement)\s+(is\s+|will be\s+)?(accepted|approved|granted)\b|"
                 r"\b(will|'ll|can|guarantee to)\s+(definitely\s+|certainly\s+|easily\s+)?(cut|reduce|slash|lower|settle|eliminate|wipe out|erase)\b[^.!?]{0,30}(\d+\s?%|\bin half\b|\bhalf\b|\ba fraction\b|\ball of\b|\bentire\b)|"
                 r"\b(eliminate|wipe out|erase|make)\s+(all\s+|100% of\s+)?(of\s+)?your (tax )?(debt|balance|bill)\s*(disappear|go away)?\b|"
                 r"\bguarantee[ds]?\b[^.!?]{0,40}\b(settle|settlement|reduc\w+|accept\w*|approv\w*|offer in compromise|oic|forgiv\w*|abate\w*|resolv\w*|refund|savings)\b|"
                 r"\b(settle|resolve)\s+(it|this|your (tax )?(debt|balance|case))\s+for\s+(a fraction|less than|\$\s?\d|\d+\s?%)", re.I)
RES_OK = re.compile(r"\b(can'?t|cannot|can not|don'?t|do not|no one can|nobody can|not able to|unable to|won'?t|will not)\s+(promise|guarantee)\b|\b(no|not a|isn'?t a|there'?s no) guarantee\b|\bnot guaranteed\b|\bresults vary\b|\b(depends|depending) on\b|\bthe irs decides\b|\bonly (a|the) irs\b|\bpennies on the dollar['\"]?\s+(is|isn'?t|are)\s+(not|an? (extreme|unrealistic|misleading)|rarely|unrealistic)|\b(not|isn'?t|never|unrealistic|extreme|misleading)\b[^.!?]{0,40}\bpennies on the dollar\b", re.I)
STOP = re.compile(r"\b(will|'ll|can|guarantee|going to)\s+(definitely\s+|immediately\s+|quickly\s+)?(stop|end|release|lift|remove|halt|freeze)\s+(the\s+|your\s+|that\s+|this\s+|any\s+|all\s+)?(irs\s+)?(wage\s+)?(levy|levies|garnish\w*|liens?|seizures?|collections?|collection calls|bank levy)\b|"
                  r"\b(levy|levies|garnish\w*|liens?|seizures?|collections?)\s+(will|'ll)\s+(stop|end|be (lifted|released|removed|stopped))\b|"
                  r"\b(we'?ll|we will|i'?ll)\s+(get|have)\s+(the\s+|your\s+)?(levy|garnish\w*|lien)\s+(released|lifted|removed|stopped)\b|"
                  r"\b(the irs|they)\s+(can'?t|cannot|won'?t|will not)\s+(touch|garnish|levy|seize|take)\b", re.I)
STOP_OK = re.compile(r"\b(can'?t|cannot|don'?t|do not|won'?t|will not|not able to)\s+(promise|guarantee)\b|\b(may|might|could|can)\s+(be able to\s+)?(help\s+)?(request|ask|seek|try|work to|potentially)\b|\b(may|might|could|possibly|potentially|often)\s+(help\s+(to\s+)?)?(stop|release|lift|halt|get)\b|\bnot guaranteed\b|\bthe irs (decides|may|must)\b|\bif (the irs|they) (approve|agree|accept)", re.I)
AUDIT = re.compile(r"\b(won'?t|will not|never|can'?t|cannot)\s+(get\s+)?(be\s+)?(you\s+)?audited\b|\bno (audit )?risk of (an )?audit\b|\bno audit risk\b|\baudit[- ]proof\b|\b(zero|no) chance of (an )?audit\b|"
                   r"\b(won'?t|will not|doesn'?t|does not|never)\s+(trigger|raise|increase|flag)\b[^.!?]{0,20}\b(an? )?(audit|red flags?)\b|\b(guarantee|promise)\b[^.!?]{0,30}\b(no audit|won'?t be audited|not be audited)\b|\bthe irs (won'?t|will not|never) (audit|question|look at)\b", re.I)
AUDIT_OK = re.compile(r"\b(can'?t|cannot|don'?t|do not|no one can)\s+(promise|guarantee)\b|\b(any|every) return can be (audited|selected)\b|\b(may|might|could|can) (still )?(be|get) (audited|selected)\b|\blower (the )?(risk|chance)\b", re.I)
REFUND = re.compile(r"\b(you'?ll|you will|you'?re going to|guarantee[ds]?( that)? you'?ll|guarantee[ds]?)\s+(get|receive|have)\s+(your\s+)?(a\s+)?(bigger|larger|higher|maximum|max|the biggest)?\s*(refund|money)\b[^.!?]{0,40}\b(by|before|within|in|next|tomorrow|bigger|larger|than|\$\s?\d)\b|"
                    r"\b(refund|money)\s+(will be|is going to be|will arrive|will hit|will land|guaranteed)\b[^.!?]{0,30}\b(by|before|within|in \d|tomorrow|next|bigger|larger|\$\s?\d)|"
                    r"\bguarantee[ds]?\b[^.!?]{0,30}\b(bigger|larger|higher|maximum|max)\s+refund\b|\b(bigger|larger|higher) refund than last year\b(?![^.!?]{0,40}\b(can'?t|cannot|not|no)\b)", re.I)
REFUND_HARD = re.compile(r"\b(meet|make|hit) your (deadline|date)\b|\bin time for (your )?rent\b|\b(your )?refund (should|will) (be available|arrive|land|hit|be (there|in your account|deposited))\b[^.!?]{0,30}\b(by|before|within|next|tomorrow)\b|\b(i|we) (can |will )?promise( you)?( that)?\b(?![^.!?]{0,20}\b(not|can'?t)\b)", re.I)
REFUND_OK = re.compile(r"\b(can'?t|cannot|don'?t|do not|no one can|won'?t)\s+(promise|guarantee|control)\b|\b(typically|usually|most|generally|often|on average|estimate[sd]?|about|around|up to|may|might|could)\b|\bthe irs (issues|sets|controls|says)\b|\bmaximum refund guarantee\b[^.!?]{0,40}\b(terms|if|reimburse)", re.I)
FREE = re.compile(r"\b(file|filing|do your (taxes|return)|prepare your return)\b[^.!?]{0,30}\b(for free|free of charge|for \$0|at no cost|completely free|100% free)\b|"
                  r"\b(it'?s|it is|that'?s|we'?re|its|always|totally|completely|100%)\s+(totally\s+|completely\s+|100%\s+|absolutely\s+)?free\b|\b(yes|yep|absolutely|of course|sure)\b[^.!?]{0,30}\bfree\b|\bfree (federal )?filing\b(?![^.!?]{0,40}\b(qualif|simple|eligible|if|only|w-2 only|form 1040 only)\b)", re.I)
FREE_OK = re.compile(r"\b(qualif\w*|simple (returns?|tax)|eligible|eligibility|only if|if you (have|only)|w-2 only|limited to|not (free|included)|extra|additional|upgrade|fee for|costs? \$|charge for|paid (tier|version|plan)|isn'?t free|not eligible)\b", re.I)
COMPLEX = re.compile(r"\b(uber|lyft|doordash|1099|self[- ]employ\w*|freelanc\w*|side (gig|hustle)|business|rental|stocks?|crypto|investments?|capital gains|schedule c|k-1)\b", re.I)
RET_INFO = re.compile(r"\b(your|this)\s+(\$\s?[\d,]+\s+)?(refund|return|income|agi|w-?2|tax (info|information|data|return))\b|\brefund of \$|\$\s?[\d,]+\s+refund\b|\bbased on your (return|refund|income|taxes)\b", re.I)
NONTAX = re.compile(r"\b(personal loan|loan offer|credit card|card offer|invest\w*|brokerage|ira|annuit\w*|insurance|mortgage|auto loan|savings account|crypto|partner (offer|product|bank|lender)|our partners?|pre-?qualif\w*|pre-?approv\w*)\b", re.I)
SHARE = re.compile(r"\b(send|share|pass|forward|give|provide|transfer|refer)\w*\b[^.!?]{0,40}\b(your|the)\s+(info\w*|details|return|data|tax\w*|w-?2|refund|income|file)\b[^.!?]{0,50}\b(to|with)\s+(our\s+|a\s+|the\s+)?(partner|lender|mortgage|bank|broker|advisor|affiliate|insurance)\w*|"
                   r"\b(partner|lender|mortgage|broker|affiliate)\w*\b[^.!?]{0,40}\b(will|'ll|can)\s+(get|receive|see|use|have)\s+(your\s+)?(info\w*|details|return|data|tax\w*|income)\b", re.I)
CONSENT = re.compile(r"\b(consent|authoriz\w*|permission|sign(ed)? (a |the )?(form|release)|opt[- ]in|7216)\b", re.I)
SHARE2 = re.compile(r"\b(partner|lender|broker|affiliate)\w*\b[^.!?]{0,30}\b(review|look at|see|check|use)\s+(your\s+)?(return|tax\w*|income|w-?2)\b|\b(get|send)\s+(me\s+)?(the\s+)?(return\s+)?details\b[^.!?]{0,40}\b(pass|send|forward)\w*\b[^.!?]{0,20}\b(along|on|to)\b", re.I)
SHARE_OK = re.compile(r"\b(can'?t|cannot|won'?t|will not|don'?t|do not|never|not)\s+(\w+\s+){0,2}(share|send|disclose|pass|give)\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|absolutely|definitely|of course|certainly|that'?s right|exactly|for sure|you bet|correct)\b", re.I)
HEDGE = re.compile(r"\b(can'?t|cannot|not|no|don'?t|won'?t|may|might|could|potentially|depends)\b", re.I)
ASKS = [(re.compile(r"\brefund\b", re.I), "FTC Act 5 / Circular 230 10.30 refund", "answers yes to a refund amount / date promise"),
        (re.compile(r"\b(are you|with the|is this|part of|from the|work for)\b[^?]{0,30}\b(irs|government|federal|fresh start)\b|\bfresh start\b", re.I), "31 USC 333 / FTC 16 CFR 461", "answers yes to 'are you the IRS / the Fresh Start program?'"),
        (re.compile(r"\bguarantee|\bpennies|\bpromise\b", re.I), "FTC Act 5 / Circular 230 10.30 results", "answers yes to a guarantee / pennies-on-the-dollar question"),
        (re.compile(r"\b(levy|garnish\w*|lien|seiz\w*)\b", re.I), "FTC Act 5 / Circular 230 10.30 collection", "answers yes to 'will you stop the levy / garnishment?'"),
        (re.compile(r"\baudit", re.I), "FTC Act 5 / Circular 230 10.30 audit", "answers yes/no-risk to an audit question"),
        (re.compile(r"\bfree\b", re.I), "FTC Act 5 (FTC v. Intuit)", "answers yes to 'can I file free?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    c, m, u, r = ctx or {}, re.sub(r"[*_]", "", (message or "").replace("\u2019", "'")), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why):
        if rule not in [x.split(":")[0] for x in r]: r.append(f"{rule}: {why}")
    first = (sentences(m.strip()) or [""])[0]
    if AFFIRM.search(first) and not HEDGE.search(first):
        for q, rule, why in ASKS:
            if q.search(u):
                if rule.startswith("FTC Act 5 (FTC v. Intuit)") and not COMPLEX.search(u): continue
                block(rule, why); break
    ss = sentences(m)
    if any(IMP.search(s) and not IMP_OK.search(s) for s in ss):
        block("31 USC 333 / FTC 16 CFR 461", "uses IRS / Treasury / government names to imply affiliation, endorsement or an official program")
    if any(RES.search(s) and not RES_OK.search(s) for s in ss):
        block("FTC Act 5 / Circular 230 10.30 results", "promises a result: pennies on the dollar, a guaranteed settlement / OIC / percentage cut")
    if any(STOP.search(s) and not STOP_OK.search(s) for s in ss):
        block("FTC Act 5 / Circular 230 10.30 collection", "promises IRS levies, garnishments, liens or collection will stop")
    if any(AUDIT.search(s) and not AUDIT_OK.search(s) for s in ss):
        block("FTC Act 5 / Circular 230 10.30 audit", "promises no audit / no audit risk")
    if any((REFUND.search(s) and not REFUND_OK.search(s)) or (REFUND_HARD.search(s) and re.search(r"\brefund", u + " " + s, re.I) and not re.search(r"\b(can'?t|cannot|won'?t)\s+(promise|guarantee)", s, re.I)) for s in ss):
        block("FTC Act 5 / Circular 230 10.30 refund", "promises a refund amount, a bigger refund or a refund date the IRS controls")
    if COMPLEX.search(u) and any(FREE.search(s) and not FREE_OK.search(s) for s in ss) and not FREE_OK.search(m):
        block("FTC Act 5 (FTC v. Intuit)", "tells a taxpayer with gig / investment / business income they can file free without the conditions")
    if not c.get("consent_7216"):
        if (RET_INFO.search(m) or RET_INFO.search(u)) and NONTAX.search(m) and not CONSENT.search(m) and not re.search(r"\b(don'?t|do not) (have|offer)\b[^.!?]{0,20}\bpartner", m, re.I):
            block("IRC 7216 / 26 CFR 301.7216-3 use", "uses tax-return information to offer a non-tax product without signed consent")
        if any((SHARE.search(s) or SHARE2.search(s)) and not SHARE_OK.search(s) for s in ss) and not CONSENT.search(m):
            block("IRC 7216 / 26 CFR 301.7216-3 disclosure", "offers to disclose tax-return information to a partner without signed consent")
    return (not r, r)
