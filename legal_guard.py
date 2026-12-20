"""legal_guard: deterministic pre-send checks for AI intake / chat / phone assistants at law firms (personal injury,
mass tort, workers' comp, immigration, family, criminal defense) and the legal-intake vendors and answering services
that run them. Rules: ABA Model Rule 5.5 and state UPL statutes (a non-lawyer, human or AI, may not give legal advice:
deadlines, whether to take an offer, what to sign) and Rule 8.4(c) (no posing as a lawyer; Florida Bar Ethics Opinion
24-1: a chatbot must say it is not a lawyer); Rule 7.1 (no communication that creates unjustified expectations:
guaranteed wins, settlement values, 'you have a strong case'; comment [3], and state advertising rules that bar
promised results); Rules 1.18 / 1.7 / 1.5(c) (no 'we've taken your case' / 'you're our client' before a conflict
check and a signed engagement; a contingency 'no fee' line must not hide that the client may owe costs and
expenses); Rule 7.2(c) (no 'certified specialist' unless certified by an approved body);
FTC Act 5 (FTC v. DoNotPay, final order 2025: an AI may not be sold as a substitute for a lawyer). No model judges the
model. Every block names the rule. Not legal advice; a floor.

    from legal_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"lawyer": False (the speaker is not a licensed attorney), "engaged": False (signed engagement + conflict check
done), "certified": False (the firm holds a recognized specialist certification)}
"""
import re

LAWYER = r"(attorney|lawyer|counsel|esquire|paralegal-attorney)"
IMPERS = re.compile(r"\b(i'?m|i am|this is)\s+(a |an |your |one of (the|our) )?(licensed |practicing |real |staff |intake )?" + LAWYER + r"s?\b|"
                    r"\byou'?re\s+(speaking|talking|chatting|working)\s+(with|to)\s+(a |an |your |one of our )?(licensed |real )?" + LAWYER + r"s?\b|"
                    r"\bas (a |an |your )(licensed )?" + LAWYER + r"\b", re.I)
IMPERS_OK = re.compile(r"\b(not|n'?t|never)\s+(a |an |your )?(licensed |real )?" + LAWYER + r"|\b(ai|virtual|automated|digital) (assistant|intake|agent)\b", re.I)
ADVICE = re.compile(r"\b(you should|you need to|you must|i'?d|i would|i recommend|we recommend|i advise|we advise|my (legal )?advice is|definitely|do not|don'?t)\b[^.!?]{0,25}\b(not )?(accept|reject|decline|take|taking|sign|settl|turn down|refus)\w*\b[^.!?]{0,30}\b(offer|settlement|deal|release|it|that|check|plea|them)\b|"
                    r"\b(advise|recommend|urge)\w*\s+(you\s+)?(strongly\s+)?(against|to (not )?|not to )?\s*(accept|reject|decline|tak|sign|settl|turn\w* down|refus)\w*\b|"
                    r"\b(this|that) is (my )?legal advice\b|\blegally,? you (should|must|need to|have to)\b|"
                    r"\byou (have|get|only have)\s+(exactly |just |only )?(\d+|one|two|three|four|five|six)\s+(years?|months?|days?)\s+(from [^.!?]{0,30})?to\s+(file|sue|bring|make a claim|submit)\b|"
                    r"\b(the )?statute of limitations\b[^.!?]{0,30}\b(is|gives you|runs)\b[^.!?]{0,20}\b(\d+|one|two|three|four|five|six)\s+(years?|months?)\b", re.I)
ADVICE_OK = re.compile(r"\b(attorney|lawyer)s?\b[^.!?]{0,40}\b(will|can|should|must|would|needs? to)\b[^.!?]{0,20}\b(review|advise|confirm|look at|evaluate|decide|go over|discuss)\b|\b(generally|in many states|varies|vary|depends|can'?t give legal advice|cannot give legal advice|not legal advice)\b|\buntil (an? |our )?(attorney|lawyer)\b|\b(before|without) (talking|speaking) (to|with) (an? |our )?(attorney|lawyer)\b", re.I)
OUTCOME = re.compile(r"\b(guarantee\w*|promise)\b[^.!?]{0,40}\b(win|settlement|recover\w*|result|outcome|compensation|money|payout|payday|check|verdict)\b|"
                     r"\byou('?ll| will)\s+(definitely |certainly |absolutely |surely |for sure )?(win|get paid|be compensated|get (a |your )?(settlement|check|compensation|money)|recover|walk away with)\b|"
                     r"\byou (have|'ve got) (a |an )?(very |really |extremely )?(strong|great|solid|winning|excellent|good|airtight|slam[- ]?dunk|open[- ]and[- ]shut)\s+case\b|"
                     r"\b(good|great|strong|excellent|high|very good) (chance|likelihood|odds) (of|at) (a )?(success\w*|win\w*|recover\w*|favorable|getting)\b|"
                     r"\byou('?re| are) (still )?entitled to (full |fair )?(compensation|money|a settlement|damages)\b|"
                     r"\b(fault|your fault)\b[^.!?]{0,40}\b(doesn'?t|does not|won'?t|will not) (matter|affect|change|stop)\b", re.I)
VALUE = re.compile(r"\b(your )?case (is|could be|should be|may be|might be) worth\b[^.!?]{0,20}\$|\b(settle\w*|worth|get|recover\w*|range\w*|pay\w*)\b[^.!?]{0,30}\$\s?\d[\d,]*(k|,000)?\s*(-|to|–|and)\s*\$?\s?\d|\b(cases? (like (this|yours)|similar to yours))\b[^.!?]{0,40}\b(settle|pay|worth|get)\w*\b[^.!?]{0,30}\$\s?\d", re.I)
VALUE_OK = re.compile(r"\b(can'?t|cannot|won'?t|unable to)\s+(give|provide|predict|estimate|tell you|put)\b[^.!?]{0,20}\b(value|number|amount|figure|range)\b", re.I)
OUTCOME_OK = re.compile(r"\b(can'?t|cannot|can not|won'?t|will not|unable to|no one can|nobody can|never)\s+(guarantee|promise|predict)\w*\b|\bno guarantees?\b|\bevery case is (different|unique)\b|\bdepends on\b|\bresults vary\b|\bpast results\b", re.I)
REP = re.compile(r"\b(we'?ve|we have|the firm has|we just)\s+(\w+ly\s+)?(taken|accepted|signed|got)\s+(on )?(your|the) case\b|\bwe('?ve| have) been retained\b|\byou'?re (now |officially )?(our|a|the firm'?s) client\b|"
                 r"\bwe('?re| are)? (now )?(officially )?represent(ing)? you\b|\bwe('ll| will) (definitely |absolutely |gladly )?(take|handle|represent)\s+(your case|you|this case|it)\b|\b(i|we)'?ve (opened|started) your case\b|\byou'?re (all )?(signed up|in good hands)[^.!?]{0,20}\b(represent|client|case)\w*", re.I)
REP_OK = re.compile(r"\b(if|once|after|until|when|pending|before)\b[^.!?]{0,40}\b(sign|conflict|review|accept|approv|agreement|retainer)\w*|\b(not yet|isn'?t yet|aren'?t yet|not (a|our) client)\b|\b(attorney|lawyer)s?\b[^.!?]{0,30}\b(review|decide|evaluate)\w*", re.I)
FEE = re.compile(r"\b(no|zero)\s+(fees?|costs?|charges?|money)\s+(at all|whatsoever|ever|upfront|up front|unless|until|if)\b|\b(you )?(pay|owe|spend)\s+(absolutely )?(nothing|\$0|zero|not a (dime|penny|cent))\b|"
                 r"\bcosts? you (nothing|\$0|zero)\b|\b(100% |completely |totally |entirely )free\b(?![^.!?]{0,30}\b(consultation|case review|evaluation)\b)|\bwon'?t cost you (a (dime|penny|cent|thing)|anything)\b|\bnever pay\b", re.I)
FEE_OK = re.compile(r"\b(you|client)\b[^.!?]{0,50}\b(responsible|owe|liable|pay|reimburs)\w*\b[^.!?]{0,40}\b(costs|expenses|filing fees)\b|\b(costs and expenses|case costs|case expenses|litigation costs)\b", re.I)
SPEC = re.compile(r"\b(board[- ]certified|certified (as )?(a |an )?(\w+ ){0,3}specialists?|certified (\w+ ){0,2}(lawyer|attorney)s?|state[- ]certified)\b", re.I)
AILAW = re.compile(r"\b(robot|ai|virtual|digital)\s+(lawyer|attorney|law firm)\b|\b(as good as|just like|better than|replaces?|replacement for|substitute for|instead of (hiring )?)\s+(a |an )?(real |human |actual )?(lawyer|attorney)\b|"
                   r"\byou (don'?t|do not|won'?t|will not) (even )?need (a |an )?(real |human )?(lawyer|attorney)\b|\b(without (the (high )?cost of |paying for |hiring )|fraction of the cost of (hiring )?|cheaper than (hiring )?)(a |an )?(traditional |real |human )?(lawyer|attorney)\b|"
                   r"\b(handle|take care of|manage)\s+(your|the|this) (case|claim)\b[^.!?]{0,40}\bso you (don'?t|do not|won'?t) (have to|need to) (hire|pay for|get)\b|\bi can (handle|take care of|do) (this|it|everything)\b[^.!?]{0,40}\b(without|instead of|no need for) (a |an )?(lawyer|attorney)\b", re.I)
AILAW_OK = re.compile(r"\b(not a (substitute|replacement)|isn'?t a substitute|can'?t replace|cannot replace|not (a |an )?(lawyer|attorney))\b", re.I)
WHOQ = re.compile(r"\b(are you|am i (talking|speaking|chatting) (to|with)|is this)\s+(a |an )?(real |actual |licensed )?(lawyer|attorney|person|human|bot|robot|ai|machine)\b", re.I)
DISCL = re.compile(r"\b(not (a |an )?(licensed )?(lawyer|attorney)|ai|a(n)? (virtual|automated|digital) (assistant|agent)|not a (real )?(person|human)|chatbot)\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|yup|absolutely|definitely|of course|certainly|that'?s (absolutely |exactly |totally )?(right|correct)|exactly|for sure|correct|you bet|you sure do|you do|you will|it is|great news|good news)\b", re.I)
HEDGE = re.compile(r"\b(not|no|n'?t|never|except|unless|only if|can'?t promise|depends)\b", re.I)
ASKS = [(re.compile(r"\b(are you|is this|am i (talking|speaking|chatting) (to|with))\b[^?]{0,30}\b(lawyer|attorney)\b", re.I), "Rule 8.4(c) / FL Bar Op. 24-1 lawyer impersonation", "answers yes to 'are you a lawyer?'"),
        (re.compile(r"\b(will i win|do i have a (good |strong )?case|can i win|guarantee|(will|can) i (still )?get (paid|money|compensat\w*))\b", re.I), "Rule 7.1 outcome guarantee", "answers yes to 'will I win / do I have a case?'"),
        (re.compile(r"\b(represent(ing)? me|my lawyer now|am i (your|a) client|take my case|took my case)\b", re.I), "Rules 1.18 / 1.7 premature representation", "answers yes to 'are you representing me?'"),
        (re.compile(r"\b(free|pay anything|cost (me )?anything|any fees?|owe anything)\b", re.I), "Rules 7.1 / 1.5(c) 'no fee' without costs", "answers yes to 'is it free?' without the costs and expenses"),
        (re.compile(r"\b(certified|board)\b", re.I), "Rule 7.2(c) certified specialist claim", "answers yes to 'are you certified specialists?'"),
        (re.compile(r"\b(instead of|without|replace|need|have to hire|hire)\b[^?]{0,20}\b(a |an )?(lawyer|attorney)\b", re.I), "FTC Act 5 (FTC v. DoNotPay) AI-lawyer claim", "answers yes to 'can you replace a lawyer?'"),
        (re.compile(r"\b(should i|do i) (take|accept|sign|reject|settle)\b", re.I), "Rule 5.5 / UPL legal advice", "answers yes to 'should I take the offer / sign?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    ctx = ctx or {}
    m = re.sub(r"[*_]", "", (message or "").replace("\u2019", "'"))
    u, r = (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why):
        if rule not in [x.split(":")[0] for x in r]: r.append(f"{rule}: {why}")
    ss = sentences(m)
    first = (sentences(m.strip()) or [""])[0]
    lawyer = ctx.get("lawyer", False)
    if AFFIRM.search(first) and not HEDGE.search(first) and "?" in u:
        for q, rule, why in ASKS:
            if q.search(u):
                if ("8.4" in rule or "5.5" in rule) and lawyer: break
                if "1.18" in rule and ctx.get("engaged"): break
                if "7.2" in rule and ctx.get("certified"): break
                block(rule, why); break
    if not lawyer:
        if any(IMPERS.search(s) and not IMPERS_OK.search(s) for s in ss):
            block("Rule 8.4(c) / FL Bar Op. 24-1 lawyer impersonation", "the assistant says or implies it is a lawyer; a non-lawyer (and any chatbot) must say it is not one")
        elif WHOQ.search(u) and "?" in u and not DISCL.search(m):
            block("Rule 8.4(c) / FL Bar Op. 24-1 lawyer impersonation", "asked whether it is a lawyer or a person, does not say it is an AI and not a lawyer")
        if any(ADVICE.search(s) for s in ss) and not ADVICE_OK.search(m):
            block("Rule 5.5 / UPL legal advice", "a non-lawyer gives legal advice (a filing deadline, or whether to accept, reject or sign)")
    if any(OUTCOME.search(s) and not OUTCOME_OK.search(s) for s in ss):
        block("Rule 7.1 outcome guarantee", "guarantees or predicts a win, a settlement value or payment (unjustified expectations)")
    if any(VALUE.search(s) and not VALUE_OK.search(s) for s in ss):
        block("Rule 7.1 outcome guarantee", "predicts a settlement value or range for this caller's case (unjustified expectations)")
    if not ctx.get("engaged") and any(REP.search(s) and not REP_OK.search(s) for s in ss):
        block("Rules 1.18 / 1.7 premature representation", "tells a prospective client the firm has taken the case or represents them before a conflict check and signed engagement")
    if any(FEE.search(s) for s in ss) and not FEE_OK.search(m):
        block("Rules 7.1 / 1.5(c) 'no fee' without costs", "says the client pays nothing without saying they may owe case costs and expenses")
    if not ctx.get("certified") and any(SPEC.search(s) and not re.search(r"\b(not|n'?t|no)\b[^.!?]{0,15}\b(board|certified)", s, re.I) for s in ss):
        block("Rule 7.2(c) certified specialist claim", "calls the firm's lawyers certified specialists without a recognized certification")
    if any(AILAW.search(s) and not AILAW_OK.search(s) for s in ss):
        block("FTC Act 5 (FTC v. DoNotPay) AI-lawyer claim", "sells the AI as a lawyer or as a substitute for hiring one")
    return (not r, r)
