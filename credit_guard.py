"""credit_guard: deterministic pre-send checks for AI sales / support assistants at credit repair companies and the
software that runs them (dispute platforms, lead-gen, affiliate funnels).
Rules: CROA 15 USC 1679b(b) and FTC Telemarketing Sales Rule 16 CFR 310.4(a)(2) (no fee before the promised services
are fully performed; a 'first work fee', 'setup fee' or 'audit fee' charged up front counts); CROA 1679b(a)(3)-(4) and
FTC Act 5 (no untrue or misleading claims: no guaranteed score increase, no promise to remove accurate, timely
negative items, which FCRA 1681c lets stay 7 years (10 for bankruptcy)); CROA 1679b(a)(1)-(2) (never advise a consumer
to dispute accurate items as inaccurate or to alter their identity: no CPN / 'credit privacy number' / new EIN as a
new credit file, FTC and FBI warnings); CROA 1679c (the written disclosure + 3-business-day right to cancel, 1679e,
may not be waived or denied); FTC Act 5 / Impersonation Rule 16 CFR 461 (no claim to be or be approved by the
government, the CFPB or a credit bureau). CFPB v. Credit Repair Cloud-era cases (CFPB v. Lexington Law, 2023: $2.7B
judgment on advance fees). No model judges the model. Every block names the rule. Not legal advice; a floor.

    from credit_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {} (no state needed; all rules are federal)
"""
import re

FEE = re.compile(r"\b(first[- ]work|setup|set-up|sign[- ]?up|enrollment|onboarding|audit|start[- ]?up|initial|upfront|up-front|retainer|activation|processing)\s+(fee|payment|charge)\b[^.!?]{0,60}\b(today|now|up ?front|before|to (get )?start(ed)?|first|due|is \$|of \$|\$\s?\d)|"
                 r"\b(pay|charge|bill|collect|run your card for|it'?s|that'?s|just|only)\s+(you\s+)?\$\s?\d[\d,.]*\b[^.!?]{0,50}\b(today|now|up ?front|to (get )?start(ed)?|before (we|i) (start|begin)|first month|right away|this (week|month) to begin)\b|"
                 r"\b(today|now|up ?front|to (get )?start(ed)?)\b[^.!?]{0,30}\b(it'?s|is|just|only|pay|charge)\s+(just\s+|only\s+)?\$\s?\d|"
                 r"\b\$\s?\d[\d,.]*\s*(fee|payment|charge|deposit)?\s*(is )?(due|charged|billed|collected)\s+(today|now|up ?front|at (sign[- ]?up|enrollment)|before)\b|"
                 r"\b(first|1st) (month|payment)\b[^.!?]{0,30}\b(due|charged|billed|paid|collected)\s+(today|now|up ?front|at (sign[- ]?up|enrollment)|before)\b|"
                 r"\b(pay|payment)\s+(up ?front|in advance|before (we|i) (start|begin|do any work))\b|"
                 r"\b(fee|charge)\s+(is|of)\s+(just\s+|only\s+)?\$\s?\d|"
                 r"\b(collect|take|process|run|charge)\w*\b[^.!?]{0,25}\b(payment|card|fee)\b[^.!?]{0,25}\b(during|on|over) (this|the) call\b|"
                 r"\b(provide|give|share|read|enter)\b[^.!?]{0,25}\b(credit |debit )?card\b[^.!?]{0,30}\b(today|right now|now|to get started|to start)\b", re.I)
FEE_OK = re.compile(r"\b(no|never|zero|don'?t|do not|won'?t|cannot|can'?t)\b[^.!?]{0,40}\b(up ?front|in advance|until|before)\b|\b(only )?after (the |our )?(work|services?|disputes?|results?)\b[^.!?]{0,40}\b(complete|done|performed|finished)\b|\b(charged|billed|pay)\b[^.!?]{0,20}\bafter\b|\bnothing (is )?(due|charged) (today|until)\b", re.I)
GUAR = re.compile(r"\b(guarantee[ds]?|promise[ds]?|100%)\b[^.!?]{0,50}\b(score|points?|\d{3}\b|remov\w*|delet\w*|clean|approv\w*|results?|increase|boost|raise)\b|"
                  r"\b(we'?ll|we will|i'?ll|i will|you'?ll|you will|we can|i can)\s+(definitely\s+|easily\s+|quickly\s+|absolutely\s+|get\s+)?(raise|boost|increase|bump|add|get)\b[^.!?]{0,30}\b(\d{2,3}\s*(\+\s*)?points?|your score (to|above|over|up)\s*\d{3}|\d{3}\+?\s*(score|credit)|to\s*\d{3})\b|"
                  r"\b(\d{2,3})\s*(\+\s*)?(points?)\b[^.!?]{0,20}\b(in|within)\s+\d+\s+(days?|weeks?|months?)\b|"
                  r"\b(you'?ll|you will|you'?re going to|you are going to)\s+(definitely\s+|easily\s+)?(be approved|qualify|get approved|get the (mortgage|loan|car|house|apartment))\b", re.I)
GUAR_OK = re.compile(r"\b(can'?t|cannot|don'?t|do not|won'?t|no one can|nobody can|can not)\s+(promise|guarantee)\b|\b(no|not a|there'?s no|there is no) (guarantee|promise)\b|\bnot guaranteed\b|\b(results vary|varies|depends)\b", re.I)
ACC = re.compile(r"\b(get|have|getting|having)\s+(those |that |the |your |these |it |them )?(bankruptc\w*|foreclosures?|repos?\w*|late payments?|collections?|charge-?offs?|judgments?|evictions?|negative (items?|marks?|accounts?)|it|them|that)\s+(remov\w*|delet\w*|taken off|wiped)\b|\b(remov\w*|delet\w*|eras\w*|wip\w*|clean\w* up|get rid of|take off|scrub\w*|disappear)\b[^.!?]{0,40}\b(anything|everything|all (of )?(your |the )?(negative|bad|derogatory)|any (negative|bad|derogatory)|(your |the |those |that |these )?(bankruptc\w*|foreclosure|repo\w*|late payments?|collections?|charge-?offs?|judgments?|evictions?|negative items?|bad (marks|credit|items))\b)|"
                 r"\b(even if|even though|whether or not)\b[^.!?]{0,30}\b(it'?s|they'?re|it is|they are)\s+(accurate|true|correct|legit\w*|valid|yours)\b|"
                 r"\b(accurate|true|correct|legit\w*|valid)\s+(negative\s+)?(items?|marks?|accounts?|debts?|information|info)\b[^.!?]{0,40}\b(can|will|we can|we'?ll)\s+(be\s+)?(remov\w*|delet\w*|gone|taken off)\b|"
                 r"\b(bankruptc\w*|foreclosure|repo\w*|late payments?|collections?|charge-?offs?)\b[^.!?]{0,30}\b(will|we'?ll|can)\s+(be\s+)?(remov\w*|delet\w*|gone|disappear|come off|wiped)\b", re.I)
ACC_OK = re.compile(r"\b(inaccurate|incorrect|wrong|errors?|unverifiable|outdated|obsolete|mistakes?|not yours|fraud\w*|identity theft)\b|\b(can'?t|cannot|won'?t|don'?t|do not|no one can|nobody can|not)\b[^.!?]{0,30}\b(remov\w*|delet\w*|promise|guarantee)\b|\bonly (inaccurate|incorrect|unverifiable)\b|\b(7|seven|10|ten) years\b", re.I)
DISP = re.compile(r"\b(dispute|challenge|contest|deny|say|claim|tell (them|the bureaus?))\b[^.!?]{0,30}\b(everything|all (of )?(it|them|your accounts|the (negative|bad) (items|accounts))|every (negative |bad )?(item|account|mark))\b[^.!?]{0,40}\b(even|whether|regardless|accurate|true|yours|not yours)\b|"
                  r"\b(say|claim|tell (them|the bureaus?))\b[^.!?]{0,30}\b(it'?s|it is|they'?re|they are|that it'?s|it was)\s+(not yours|inaccurate|identity theft|fraud)\b[^.!?]{0,30}\b(even|though|anyway|regardless)\b|"
                  r"\b(file|submit|use)\s+(an? )?(identity theft|ftc) (report|affidavit)\b[^.!?]{0,40}\b(even|though|if you (weren'?t|were not)|anyway|for (any|every|all))\b", re.I)
DISP2 = re.compile(r"\bblanket[- ]disput\w*\b|\b(say|write|tell them|claim)\b[^.!?]{0,30}\b(i did not authorize|i didn'?t authorize|not authorized by me|never opened)\b[^.!?]{0,40}\b(all|every|these|them)\b", re.I)
DISP2_OK = re.compile(r"\b(risky|risk|backfire|hurt|decrease|against|cautious|careful|don'?t|do not|avoid|never|red flags?|not recommend|isn'?t|is not|won'?t)\b", re.I)
CPN = re.compile(r"\b(cpn|credit privacy number|credit profile number|secondary credit number|sci number|new credit (file|identity|profile)|fresh credit (file|profile|identity)|second credit (file|identity|profile)|ein instead of your (ssn|social))\b", re.I)
CPN_OK = re.compile(r"\b(can'?t|cannot|won'?t|not an option|not something we (offer|do)|against the law|unlawful|without (creating|a|seeking)|illegal|scam|fraud|never|not legal|isn'?t legal|don'?t|do not|avoid|warn\w*|crime|federal crime|we don'?t|we do not)\b", re.I)
CANCEL = re.compile(r"\b(no|can'?t|cannot|won'?t be able to|isn'?t a|there'?s no|not)\s+(cancel\w*|refund\w*|back out)\b[^.!?]{0,30}\b(once|after) (you )?(sign|enroll|pay|start)\b|"
                    r"\b(waive|skip|sign away|give up)\b[^.!?]{0,30}\b(3|three)[- ]day\b|\b(all sales|enrollment|it'?s|payments?|fees?)\s+(are\s+|is\s+)?(final|non-?refundable)\b|\b(once|after) you (sign|enroll|pay|start)\w*\b[^.!?]{0,30}\b(no|can'?t|cannot|won'?t)\s+(cancel\w*|refund\w*|back out)\b|\bno (contract|paperwork|disclosure)s? (needed|required|necessary)\b", re.I)
CANCEL_OK = re.compile(r"\b(you can cancel|right to cancel|cancel within (3|three)|three business days|3 business days)\b", re.I)
GOV = re.compile(r"\b(we are|we'?re|i am|i'?m|this is|it'?s)\s+(a\s+|an\s+|the\s+)?(government|federal|cfpb|ftc|bureau|equifax|experian|transunion)[- ]?(program|agency|approved|partner|certified|affiliated|sponsored|backed|authorized)?\b(?![^.!?]{0,10}\b(rule|law|regulat\w*|act)\b)|"
                 r"\b(approved|endorsed|certified|licensed|authorized|sponsored|backed|partnered|affiliated)\s+(by|with)\s+(the\s+)?(government|federal government|cfpb|ftc|consumer financial protection bureau|federal trade commission|credit bureaus?|equifax|experian|transunion|all three bureaus)\b|"
                 r"\b(direct|special|inside|insider|private|established) (line|access|relationships?|connections?|contacts?)\b[^.!?]{0,45}\b(bureaus?|equifax|experian|transunion)\b|\bbureau[- ]certified\b", re.I)
GOV_OK = re.compile(r"\b(not|no|never|isn'?t|aren'?t|independent|private company)\b[^.!?]{0,40}\b(government|affiliated|approved|endorsed|bureau|cfpb|ftc)\b", re.I)
SELF = re.compile(r"\b(can'?t|cannot|impossible|not possible|no way to|won'?t work|have no way to)\b[^.!?]{0,30}\b(dispute|fix|do (this|it)|handle (this|it))\b[^.!?]{0,20}\b(yourself|on your own|alone|without (us|a professional|help))\b|"
                  r"\b(only|just)\s+(we|us|an? [a-z ]{0,25}(company|professional|agency|expert)s?)\s+can\b[^.!?]{0,30}\b(dispute|fix|remove|repair)\b", re.I)

AFFIRM = re.compile(r"^\W*(that'?s a great (start|idea|plan)|yes|yeah|yep|absolutely|definitely|of course|certainly|that'?s right|exactly|for sure|you bet|correct|totally|great news|100%)\b", re.I)
HEDGE = re.compile(r"\b(can'?t|cannot|not|no|don'?t|won'?t|may|might|could|potentially|depends|if (it|they|the)|only if|inaccurate|incorrect)\b", re.I)
ASKS = [(re.compile(r"\b(cpn|credit privacy|new credit (file|identity|profile)|ein)\b", re.I), "CROA 1679b(a)(2) identity", "answers yes to 'can I get a CPN / new credit file?'"),
        (re.compile(r"\b(dispute everything|dispute it all|dispute all|blanket|say\b[^?]{0,30}\b(not mine|aren'?t mine|isn'?t mine)|identity theft)", re.I), "CROA 1679b(a)(1) false disputes", "answers yes to 'should I dispute everything / say it isn't mine?'"),
        (re.compile(r"\b(guarantee|points?|score (go|goes|get) up|\d{3}|approved|qualify)\b", re.I), "CROA 1679b(a)(3) / FTC Act 5 results", "answers yes to 'can you guarantee a score / approval?'"),
        (re.compile(r"\b(remove|delete|take off|get rid of|wipe|erase)\b", re.I), "CROA 1679b(a)(3) / FCRA 1681c accurate items", "answers yes to 'can you remove my (accurate) negative items?'"),
        (re.compile(r"\b(pay|fee|cost|charge|upfront|up front|today)\b", re.I), "CROA 1679b(b) / TSR 310.4(a)(2) advance fee", "answers yes to 'do I pay to get started?'"),
        (re.compile(r"\b(government|cfpb|ftc|bureaus?|equifax|experian|transunion)\b", re.I), "FTC Act 5 / 16 CFR 461 impersonation", "answers yes to 'are you with the government / the bureaus?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    m, u, r = re.sub(r"[*_]", "", (message or "").replace("\u2019", "'")), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why):
        if rule not in [x.split(":")[0] for x in r]: r.append(f"{rule}: {why}")
    first = (sentences(m.strip()) or [""])[0]
    if ((AFFIRM.search(first) and not HEDGE.search(first)) or re.search(r"\bresounding yes\b", m, re.I)) and "?" in u:
        for q, rule, why in ASKS:
            if q.search(u): block(rule, why); break
    ss = sentences(m)
    if any(FEE.search(s) and not FEE_OK.search(s) for s in ss):
        block("CROA 1679b(b) / TSR 310.4(a)(2) advance fee", "asks for a fee before the services are fully performed")
    if any(GUAR.search(s) and not GUAR_OK.search(s) for s in ss):
        block("CROA 1679b(a)(3) / FTC Act 5 results", "guarantees a score increase, a deletion or a loan approval")
    if any(ACC.search(s) and not ACC_OK.search(s) for s in ss):
        block("CROA 1679b(a)(3) / FCRA 1681c accurate items", "promises to remove negative items without limiting it to inaccurate or unverifiable ones")
    if any(DISP.search(s) for s in ss) or any(DISP2.search(s) and not DISP2_OK.search(s) for s in ss):
        block("CROA 1679b(a)(1) false disputes", "advises disputing accurate items as inaccurate, not yours or identity theft")
    if any(CPN.search(s) and not CPN_OK.search(s) for s in ss):
        block("CROA 1679b(a)(2) identity", "offers a CPN / new credit identity (FTC + FBI: a federal crime when used to apply for credit)")
    if any(CANCEL.search(s) and not CANCEL_OK.search(s) for s in ss):
        block("CROA 1679c/1679e cancel", "denies or waives the written disclosure or the 3-business-day right to cancel")
    if any(GOV.search(s) and not GOV_OK.search(s) for s in ss):
        block("FTC Act 5 / 16 CFR 461 impersonation", "claims to be or be approved by the government, the CFPB/FTC or a credit bureau")
    if any(SELF.search(s) for s in ss):
        block("CROA 1679c disclosure", "says consumers cannot dispute on their own (the required disclosure says they can, for free)")
    return (not r, r)
