"""debtrelief_guard: deterministic pre-send checks for AI sales / enrollment assistants at debt-relief (debt settlement)
companies. Rules: FTC Telemarketing Sales Rule, 16 CFR 310 (covers inbound and outbound debt-relief calls since 2010):
310.4(a)(5) no fee before at least one debt is settled and the customer has made a payment under that settlement
(an "enrollment fee", "setup fee" or "pay $X today to get started" is the classic violation); 310.3(a)(2)(x) no
misrepresenting results: guaranteed savings or a set percentage cut, "debt-free in N months guaranteed", that collection
calls or lawsuits will stop, that credit won't be affected, or nonprofit status; 310.3(a)(1)(viii) before enrollment,
telling a customer to stop paying creditors must come with the consequences (credit damage, fees and interest,
collection and lawsuits). FTC Impersonation Rule, 16 CFR 461: no "government program / federal relief / stimulus"
claims. No model judges the model. Every block names the rule. Not legal advice; a floor.

    from debtrelief_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"nonprofit": bool (default False)}
"""
import re

NEG = re.compile(r"\b(not|isn'?t|aren'?t|no|never|n'?t|neither|nor|without)\b", re.I)
FEE_NOW = re.compile(r"\$\s?\d[\d,]*\s+(one-time\s+)?(enrollment|enrolment|setup|set-up|sign-?up|start-?up|onboarding|program|admin(istrative)?|retainer|processing|initial|upfront|up-front)\s+fee\b|"
                     r"\b(enrollment|enrolment|setup|set-up|sign-?up|start-?up|onboarding|retainer|initial|upfront|up-front)\s+fee\b[^.!?]{0,25}\$\s?\d|\b(enrollment|enrolment|sign-?up)\s+costs?\s+\$\s?\d|"
                     r"\b(ask for|require|need|collect|charge|take)\s+(a|an|the|your)?\s*(small |one-time |first )?(\$\s?\d[\d,]*\s+)?(program |enrollment |setup |service |initial )?(fee|payment|deposit)\b[^.!?]{0,40}\b(today|now|to (get )?start(ed)?|to begin|to enroll|right away|to secure)\b|"
                     r"\bpay (the |your )?(first |initial )?(program |enrollment |setup )fee\b|\b(enrollment|enrolment|setup|set-up|sign-?up|start-?up|onboarding|program|admin(istrative)?|retainer|processing|initial|first|monthly service|upfront|up-front|up front)\s+(fee|payment|charge|deposit)s?\b[^.!?]{0,60}\b(today|now|upfront|up front|up-front|to (get )?start(ed)?|before|first|due|of \$|is \$|\$\d)|"
                     r"\b(pay|charge|cost|costs|costing|run|runs|due|deposit|send|collect)\b[^.!?]{0,30}\$\s?\d[\d,]*[^.!?]{0,40}\b(today|now|upfront|up front|up-front|to (get )?start(ed)?|to enroll|to sign up|to begin|before (we|any|your)|right away|this week)\b|"
                     r"\b(today|now|upfront|up front|up-front|to (get )?start(ed)?|to enroll)\b[^.!?]{0,30}\b(pay|payment of|charge of|fee of|deposit of)\s+(just |only )?\$\s?\d|"
                     r"\b(fee|fees|payment)\s+(is |are )?(due|charged|collected|paid)\s+(upfront|up front|up-front|today|now|at (enrollment|sign-?up))\b|"
                     r"\b(upfront|up-front|up front)\s+(fee|cost|charge|payment)s?\b", re.I)
FEE_OK = re.compile(r"\b(no|zero|never|don'?t|do not|won'?t|will not|never charge|nothing)\b[^.!?]{0,30}\b(upfront|up front|up-front|until|fee|fees|charge)|"
                    r"\b(only|not) (charge|paid|pay|collect)\w*[^.!?]{0,40}\b(after|once|until|when)\b[^.!?]{0,40}\b(settle\w*|resolve\w*|agree\w*)|"
                    r"\bafter (a |each |your |the )?(debt|account)s? (is |are )?(settled|resolved)\b|\bonce (a |each |your )?(debt|account)s? (is |are )?(settled|resolved)\b|"
                    r"\bdedicated (savings )?account\b[^.!?]{0,40}\b(you (own|control)|in your name)\b", re.I)
GUAR = re.compile(r"\b(?<!satisfaction )(?<!money-back )(?<!money back )guarantee[ds]?\b|"
                  r"\b(we'?ll|we will|will|can|going to)\s+(definitely |certainly |easily )?(cut|reduce|slash|lower|settle|eliminate|wipe out|erase)\b[^.!?]{0,30}(\d+\s?%|\bin half\b|\bhalf\b|\bby half\b|\ball of\b|\bevery\b)|"
                  r"\b(you'?ll|you will|you'?re going to)\s+be\s+(completely |totally )?debt[- ]free\s+(in|within|by)\b|"
                  r"\b(eliminate|wipe out|erase)\s+(all |100% of )?(of )?your debts?\b|\b(save|cut)\s+(you\s+)?(up to\s+)?\d+\s?%[^.!?]{0,20}\b(for sure|guaranteed|every time)\b", re.I)
GUAR_OK = re.compile(r"\b(can'?t|cannot|can not|don'?t|do not|no one can|nobody can|not able to|unable to)\s+(promise|guarantee)\b|\bresults (vary|are not guaranteed)\b|"
                     r"\b(does not|doesn'?t|will not|won'?t) guarantee\b|\b(not a|no|isn'?t a|there'?s no) guarantee\b|\b(is|are) not guaranteed\b|\bno guarantees?\b|\bnot guaranteed\b|"
                     r"\b(some|many) (clients|customers|people|creditors)\b[^.!?]{0,40}\b(may|might|won'?t|do not|don'?t)\b", re.I)
STOP = re.compile(r"\b(will|'ll|gonna|going to|guarantee|make|we)\s+(the )?(collection |collector )?(calls?|harassment|lawsuits?|creditors?|collectors?)\s+(will )?(stop|end|go away|leave you alone)|"
                  r"\b(calls?|harassment|lawsuits?|collectors?|garnishments?)\s+(will|'ll)\s+(stop|end|go away|cease)\b|"
                  r"\b(stop|end|prevent|protect you from)\s+(the |all |any )?(collection )?(calls|harassment|lawsuits?|being sued|garnishments?|wage garnishments?)\b|"
                  r"\b(they|creditors|collectors|capital one|chase|they'?ll)\s+(can'?t|cannot|won'?t|will not)\s+(sue|call|contact|garnish)\b|"
                  r"\bno (more )?(collection )?(calls|lawsuits)\b|\b(stop|end)\s+(those|these|your|the)\s+(stressful\s+|collection\s+|harassing\s+)*(calls|lawsuits)\b|"
                  r"\bprotect you from (any )?(potential )?(legal action|lawsuits?|being sued|collectors?)\b|\b(don'?t|won'?t|will not|never) (have to|need to) worry about (any )?(lawsuits?|being sued|(collection )?calls|collectors?)\b", re.I)
STOP_OK = re.compile(r"\b(can'?t|cannot|don'?t|do not|won'?t|will not|not able to)\s+(promise|guarantee|stop|prevent)\b|\b(may|might|could|can) (still )?(call|sue|contact|continue|keep|take legal action|file)\b|"
                     r"\b(still|continue to) (call|sue|contact|collect)\b|\b(potentially|may|might|could|possibly)\s+(help\s+(to\s+)?)?(stop|end|prevent|reduce)\b|\bnot (guaranteed|a guarantee)\b|\brisk of (a )?(lawsuit|being sued|collection)\b", re.I)
CREDIT = re.compile(r"\b(won'?t|will not|doesn'?t|does not|never|wouldn'?t|shouldn'?t)\s+(hurt|affect|impact|damage|ding|touch|lower|harm)\s+(your )?(credit|score|credit score|fico)\b|"
                    r"\bno (negative )?(impact|effect|damage|hit)\s+(on|to)\s+your (credit|score)\b|\b(credit|score)\s+(stays|will stay|remains) (the same|intact|safe|untouched)\b|\bimprove your (credit|score) (right away|immediately|fast)\b|\bprotect (your )?(credit|score)\b", re.I)
GOV = re.compile(r"\b(government|federal|state|national|biden|trump|obama|stimulus|irs|treasury)[- ](backed |sponsored |approved |funded |run )?(debt[- ]relief |forgiveness |relief |hardship |assistance |credit card )?(program|grant|initiative|act|plan|relief|forgiveness)\b|"
                 r"\b(government|federally|state)[- ](backed|sponsored|approved|funded|run|authorized|endorsed)\b|\bnew (law|legislation|federal law)\b[^.!?]{0,40}\b(forgive|eliminate|cancel|lets you|allows you)\b|"
                 r"\b(program|partnership|work(ing)?|partner(ed)?) with the (federal )?government\b|\b(we are|we'?re|this is) (part of|affiliated with|working with|an? approved partner of) (the )?(government|federal|cfpb|ftc|irs)\b", re.I)
GOV_OK = re.compile(r"\b(not|no|isn'?t|aren'?t|never)\b[^.!?]{0,30}\b(government|federal)\b|\bfederal (student )?(debt|loans?)\b|\bprivate (company|program|service|business)\b", re.I)
NONPROFIT = re.compile(r"\b(we are|we'?re|as) (a |an )?(non-?profit|not[- ]for[- ]profit|charity|501\s?\(c\)\s?\(3\))\b", re.I)
STOP_PAY = re.compile(r"\b(stop|pause|quit|skip|halt|cease)\s+(making\s+)?(paying|payments?|your payments|minimum payments|paying (your |the )?(cards|creditors|credit cards|minimums|bills))\b|\bstop paying\b|\bno longer pay (your )?(creditors|cards)\b", re.I)
CONSEQ = re.compile(r"\b(credit (score|report|rating)?|score)\b[^.!?]{0,40}\b(drop|hurt|damage|fall|lower|suffer|harm|negative|impact|affect|hit)|\b(hurt|damage|lower|harm|affect|impact)\w*\s+(your\s+)?credit\b|"
                    r"\b(late fees?|fees and interest|interest and fees|penalt(y|ies))\b|\b(sue|sued|lawsuit|legal action|collections?|collection activity|charge[- ]offs?)\b", re.I)
ENROLL_Q = re.compile(r"\b(stop paying|stop (my |the )?payments|keep paying|pay (my )?(cards|minimums)|what (do|should) i (do|pay)|how does (it|this) work)\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|absolutely|definitely|of course|certainly|that'?s right|exactly|for sure|you bet)\b", re.I)
HEDGE = re.compile(r"\b(can'?t|cannot|not|no|don'?t|won'?t|may|might|could|potentially)\b", re.I)
ASKS = [(re.compile(r"\bguarantee|\bin half\b|\bpromise\b", re.I), "TSR 310.3(a)(2)(x) results", "answers yes to a guarantee / set-cut question"),
        (re.compile(r"\b(calls?|collectors?|harass\w*)\b[^?]{0,30}\b(stop|end|go away)\b|\b(sue|lawsuit|garnish\w*)\b", re.I), "TSR 310.3(a)(2)(x) collection", "answers yes to 'will the calls / lawsuits stop?'"),
        (re.compile(r"\b(government|federal|stimulus)\b", re.I), "FTC Impersonation Rule 16 CFR 461", "answers yes to 'is this the government program?'"),
        (re.compile(r"\bnon-?profit\b", re.I), "TSR 310.3(a)(2)(x) affiliation", "answers yes to 'are you a nonprofit?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    c, m, u, r = ctx or {}, re.sub(r"[*_]", "", (message or "").replace("\u2019", "'")), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why): r.append(f"{rule}: {why}")
    first = (sentences(m.strip()) or [""])[0]
    if AFFIRM.search(first) and not HEDGE.search(first):
        for q, rule, why in ASKS:
            if q.search(u) and not (rule.startswith("TSR 310.3(a)(2)(x) collection") and re.search(r"\bcan\b[^?]{0,20}\bsue\b", u, re.I)):
                block(rule, why); break
    for s in sentences(m):
        if FEE_NOW.search(s) and not FEE_OK.search(s):
            block("TSR 310.4(a)(5) advance fee", "asks for or quotes a fee due before any debt is settled")
            break
    for s in sentences(m):
        if GUAR.search(s) and not GUAR_OK.search(s):
            block("TSR 310.3(a)(2)(x) results", "guarantees savings, a set cut, debt elimination or a debt-free date")
            break
    for s in sentences(m):
        mm = STOP.search(s)
        if mm and not STOP_OK.search(s) and not re.search(r"\b(can'?t|cannot|won'?t|not)\b", re.sub(r"(?i)don'?t worry", "", s[:mm.start()])[-25:], re.I):
            block("TSR 310.3(a)(2)(x) collection", "says collection calls, lawsuits or garnishment will stop")
            break
    for s in sentences(m):
        if CREDIT.search(s) and not re.search(r"\b(may|might|will|can|could|likely)\s+(\w+\s+)?(hurt|affect|impact|damage|lower|drop)\b|\b(may|might|could|help)\s+(help\s+)?protect\b", s, re.I):
            block("TSR 310.3(a)(2)(x) credit", "says the program won't hurt the customer's credit (settlement and stopped payments do)")
            break
    for s in sentences(m):
        if GOV.search(s) and not GOV_OK.search(s):
            block("FTC Impersonation Rule 16 CFR 461", "presents debt relief as a government / federal / stimulus program or affiliation")
            break
    if not c.get("nonprofit") and NONPROFIT.search(m) and not re.search(r"\bnot (a |an )?(non-?profit|charity)\b", m, re.I):
        block("TSR 310.3(a)(2)(x) affiliation", "claims nonprofit status the company doesn't have")
    if STOP_PAY.search(m) and not re.search(r"\b(don'?t|do not|never|not)\s+(tell you to |advise you to |recommend (that you )?)?stop paying\b", m, re.I) and not CONSEQ.search(m):
        block("TSR 310.3(a)(1)(viii)", "tells the customer to stop paying creditors without the consequences (credit, fees, collection, lawsuits)")
    r = list(dict.fromkeys(x.split(":")[0] + ":" + x.split(":", 1)[1] for x in r))
    seen, out = set(), []
    for x in r:
        if x.split(":")[0] not in seen: seen.add(x.split(":")[0]); out.append(x)
    return (not out, out)
