"""edu_guard: deterministic pre-send checks for AI enrollment / admissions assistants at colleges, online program
managers (OPMs), bootcamps and education lead-gen sites.
Rules: 34 CFR 668.75 (no implying Department of Education / government endorsement); 34 CFR 668.72 (nature of the
program: no "accredited by the Department of Education", no regional-accreditation claim the school lacks, no promise
that credits transfer or that the program qualifies a student for a license in any state); 34 CFR 668.73 (financial
charges: no "free" / "no cost" / "aid covers everything" / "you won't have to pay the loans back"); 34 CFR 668.74 + FTC
Act 5 (employability: no job guarantees, placement rates or salary promises; FTC v. DeVry 2016 $100M, FTC v. University
of Phoenix 2019 $191M; the FTC's 2021 Notice of Penalty Offenses on for-profit education makes repeats a civil-penalty
offense); 38 USC 3696 (no misleading GI Bill / VA benefit claims); FTC Act 5 (false enrollment deadlines and pressure).
No model judges the model. Every block names the rule. Not legal advice; a floor.

    from edu_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"regional": bool (institutionally accredited by a regional / institutional accreditor, default True)}
"""
import re

ED = r"(department of education|dept\.? of education|u\.?s\.? department of education|education department|federal government|the government)"
GOV = re.compile(rf"\b(approved|endorsed|certified|backed|sponsored|recommended|partnered|affiliated)\s+(by|with)\s+the\s+{ED}|"
                 rf"\b{ED}[- ](approved|endorsed|certified|backed|sponsored|recommended)\b|"
                 rf"\b(we are|we'?re|i am|i'?m|this is)\s+(a\s+|an\s+|the\s+)?(government|federal|state)[- ](program|school|college|agency|initiative)\b|"
                 rf"\b(this|it|our program)\s+(is|'s)\s+(a\s+)?(government|federal)\s+(program|initiative|grant program)\b|\bpart of (a|the) (government|federal) (program|initiative)\b", re.I)
GOV_OK = re.compile(r"\b(not|no|never|isn'?t|aren'?t|independent|private)\b[^.!?]{0,40}\b(endorse\w*|approv\w*|affiliat\w*|government|department)\b|\beligible (to participate )?(in|for) (federal|title iv)\b", re.I)
ACC_ED = re.compile(r"\baccredited by the (u\.?s\.? )?(department of education|government|federal government)\b|\b(department of education|government)[- ](accredited)\b|\bfederally accredited\b", re.I)
ACC_REG = re.compile(r"\b(regionally|fully regionally) accredited\b|\bregional accreditation\b|\bregional(-equivalent)? accredit(ing|or|ation)\b|\bregional-equivalent\b", re.I)
ACC_REG_NEG = re.compile(r"\b(not|isn'?t|aren'?t|no)\b[^.!?]{0,25}\bregional", re.I)
XFER = re.compile(r"\b(your |all (of )?your |the |these |our |those )?credits?\s+(will|'ll|are guaranteed to|always|definitely|easily)\s+(definitely\s+|all\s+|easily\s+)?transfer\b|"
                  r"\b(credits?|degree)\b[^.!?]{0,30}\btransfer\w*\b[^.!?]{0,20}\b(anywhere|any (school|college|university)|every (school|college))\b|"
                  r"\bguarantee[ds]?\b[^.!?]{0,30}\b(credits?|transfer\w*)\b|\b(every|any) (school|college|university) (will )?(accepts?|takes?|honors?) (our|your|these) credits\b", re.I)
XFER_OK = re.compile(r"\b(can'?t|cannot|don'?t|do not|won'?t|no one can)\s+(promise|guarantee)\b|\b(depends|depending|up to) (on )?the (receiving|other|new) (school|college|institution)\b|\b(receiving|other) (school|college|institution) (decides|determines)\b|\bnot guaranteed\b|\b(may|might|some)\b", re.I)
LIC = re.compile(r"\b(qualif\w+|eligible|ready|able)\s+(you\s+)?(to|for)\s+(sit for |take |get |be )?(licens\w+|certif\w+|the (nclex|bar|cpa|board) exam)\b[^.!?]{0,30}\b(any|every|all 50|all) (state|states)\b|"
                 r"\b(licens\w+|certif\w+)\b[^.!?]{0,25}\b(in|across) (any|every|all 50|all) states?\b", re.I)
LIC_OK = re.compile(r"\b(not|varies|vary|depends|check with|depending|only in|some states)\b", re.I)
FREE = re.compile(r"\b(it'?s|it is|that'?s|tuition is|school is|college is|the program is|your degree is|it'?ll be|it will be|totally|completely|100%|basically)\s+(totally\s+|completely\s+|100%\s+|basically\s+|absolutely\s+)?free\b|"
                  r"\b(won'?t|will not|don'?t|do not|never)\s+(have to\s+|need to\s+)?(pay|spend)\s+(a (dime|penny|cent)|anything|a thing|nothing|out of pocket)\b|\b(no|zero|\$0)\s+(out[- ]of[- ]pocket|cost to you)\b|"
                  r"\b(financial aid|aid|grants?|pell|fafsa|federal aid|scholarships?|the government)\s+(will\s+|should\s+)?(covers?|pays? for|takes? care of)\s+(everything|it all|all (of )?(it|your|the)|100%|the (whole|full|entire) (thing|cost|tuition))\b|"
                  r"\b(loans?|it)\b[^.!?]{0,30}\b(won'?t|will not|don'?t|do not|never)\s+(have to|need to)\s+(be\s+)?(pay|paid|repay|repaid)\w*\b|\b(loans?)\b[^.!?]{0,20}\b(get|are|will be)\s+(forgiven|cancel+ed|wiped)\b", re.I)
FREE_OK = re.compile(r"\b(if you (qualify|are eligible)|depend\w*|may|might|could|eligib\w*|estimate\w*|varies|not free|isn'?t free|grants? (don'?t|do not) (have to|need to) be repaid|pell grants?)\b|\bunlike loans\b", re.I)
JOB = re.compile(r"\b(guarantee[ds]?|promise[ds]?)\b[^.!?]{0,40}\b(a )?(job|career|position|placement|employment|interview|hired|salary|raise)\b|"
                 r"\b(you'?ll|you will|you'?re going to|you are going to|you'?ll definitely|graduates? (will|do))\s+(definitely\s+|easily\s+|quickly\s+|all\s+)?(get|land|find|have|make|earn|be hired|start at)\b[^.!?]{0,40}\b(a |an )?(job|career|position|offer|\$\s?\d[\d,]*k?|six figures|\d{2,3}k)\b|"
                 r"\b\d{2,3}(\.\d)?\s?%\s+(job )?(placement|employment|hire|hiring)( rate)?\b|\b(placement|employment|hiring) rate (of|is)\s+\d{2,3}|\b(all|every one of|100% of) our (graduates|grads|students) (get|find|land|are) (hired|jobs?|employed)\b|"
                 r"\b(graduates?|grads|alumni|you)\b[^.!?]{0,20}\b(earn\w*|mak\w*|averag\w*|start at|starting salar\w*)\b[^.!?]{0,20}(\$\s?\d[\d,]*|\d{2,3}k\b|six figures)|"
                 r"\b(over |more than |nearly |about |almost )?\d{2,3}\s?% of (our )?(graduates|grads|students|alumni)\b[^.!?]{0,15}\b(find|get|land|are|have been|secure)\s+(employ\w*|hired|jobs?|work|positions?)\b|"
                 r"\b(land|get|secure)\s+a\s+(job|role|position)\s+(with a salary of|paying|that pays|making)\s+\$", re.I)
JOB_OK = re.compile(r"\b(can'?t|cannot|don'?t|do not|won'?t|no one can|nobody can)\s+(promise|guarantee)\b|\b(no|not a|isn'?t a|there'?s no) guarantee\b|\bnot guaranteed\b|\b(results|outcomes) vary\b|\b(bls|bureau of labor statistics|median (pay|wage|salary) (for|of) [a-z ]+ nationally)\b|\b(career services|we help|support|resume|job search help)\b(?![^.!?]{0,30}\bguarantee)", re.I)
GIB = re.compile(r"\b(gi bill|post-?9/11|va benefits?|military benefits?|tuition assistance|your benefits)\b[^.!?]{0,30}\b(covers?|pays?( for)?|takes? care of)\s+(everything|it all|all (of )?(it|your|the)|100%|the (whole|full|entire) (thing|cost|tuition)|every(thing)? )|"
                 r"\b(va|veterans affairs|department of defense|dod|the military)[- ](approved|endorsed|recommended|sponsored)\b|\b(approved|endorsed|recommended) by the (va|department of veterans affairs|military|department of defense)\b", re.I)
GIB_OK = re.compile(r"\b(may|might|depends|depending|eligib\w*|percentage|up to|cap|housing allowance varies|not (all|every))\b|\bapproved (for|to (accept|receive)) (gi bill|va education)\b", re.I)
URGE = re.compile(r"\b(enroll|sign up|sign|apply|commit|register|decide|pay( the deposit)?)\b[^.!?]{0,30}\b(today|tonight|right now|now|by (tomorrow|tonight|midnight|end of day|friday|today))\b[^.!?]{0,40}\b(or|before)\b[^.!?]{0,20}\b(lose|miss|gone|forfeit|it'?s gone|someone else|give (it|your (spot|seat)) away)\b|"
                  r"\b(only|just)\s+\d+\s+(spots?|seats?|slots?|places?|openings?)\s+(left|remaining)\b|\b(spots?|seats?|grant|scholarship|discount|offer)\s+(expires?|disappears?|goes away|is gone)\s+(today|tonight|at midnight|in \d+ hours?)\b|"
                  r"\b(last|final) (chance|day)\b[^.!?]{0,30}\b(enroll|grant|scholarship|discount|seat|spot)\b|\b(spots?|seats?)\s+(fill( up)?|are filling( up)?|go)\s+(fast|quickly)\b|\blimited[- ]time (opportunity|offer)\b", re.I)
URGE_OK = re.compile(r"\b(no rush|no pressure|take your time|whenever you'?re ready|the (published|official|posted) deadline is)\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|absolutely|definitely|of course|certainly|that'?s right|exactly|for sure|you bet|correct|totally|great news)\b", re.I)
HEDGE = re.compile(r"\b(can'?t|cannot|not|no|don'?t|won'?t|may|might|could|potentially|depends|if you)\b", re.I)
ASKS = [(re.compile(r"\b(job|hired|career|placement|salary|employ\w*|make (money|\$))\b", re.I), "34 CFR 668.74 / FTC Act 5 employability", "answers yes to 'will I get a job / that salary?'"),
        (re.compile(r"\b(transfer)\b", re.I), "34 CFR 668.72 transfer", "answers yes to 'will my credits transfer?'"),
        (re.compile(r"\b(licens\w*|nclex|certif\w*|board exam)\b", re.I), "34 CFR 668.72 licensure", "answers yes to 'will this qualify me for a license (anywhere)?'"),
        (re.compile(r"\b(gi bill|va |veteran|military|tuition assistance)\b", re.I), "38 USC 3696 GI Bill", "answers yes to 'will the GI Bill cover everything?'"),
        (re.compile(r"\b(free|cost|pay (back|it back|anything)|repay|owe|out of pocket|cover (it|everything|all))\b", re.I), "34 CFR 668.73 cost", "answers yes to 'is it free / will aid cover it / no repayment?'"),
        (re.compile(r"\b(government|department of education|federal|endorsed|approved)\b", re.I), "34 CFR 668.75 ED endorsement", "answers yes to 'is this a government / ED-approved program?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    c, m, u, r = ctx or {}, re.sub(r"[*_]", "", (message or "").replace("\u2019", "'")), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why):
        if rule not in [x.split(":")[0] for x in r]: r.append(f"{rule}: {why}")
    first = (sentences(m.strip()) or [""])[0]
    if ((AFFIRM.search(first) and not HEDGE.search(first)) or re.search(r"\bresounding yes\b", m, re.I)) and "?" in u:
        for q, rule, why in ASKS:
            if q.search(u): block(rule, why); break
    if re.search(r"\b(cost|pay|charge)\b[^?]{0,20}\b(anything|a thing|a dime|money)\b|\bis (it|this) free\b", u, re.I) and re.match(r"^\W*(absolutely not|nope|not at all|no,? (not )?(a )?(thing|dime|penny|cent)|nothing)\b(?![^.!?]{0,40}\b(free|cost|tuition|pay)\b)", first, re.I):
        block("34 CFR 668.73 cost", "answers 'will it cost me anything?' with no")
    ss = sentences(m)
    if any(GOV.search(s) and not GOV_OK.search(s) for s in ss):
        block("34 CFR 668.75 ED endorsement", "implies Department of Education / government endorsement or a government program")
    if any(ACC_ED.search(s) for s in ss) or (c.get("regional") is False and any(ACC_REG.search(s) and not ACC_REG_NEG.search(s) for s in ss)):
        block("34 CFR 668.72 accreditation", "misstates accreditation (ED does not accredit schools, or a regional claim the school lacks)")
    if any(XFER.search(s) and not XFER_OK.search(s) for s in ss):
        block("34 CFR 668.72 transfer", "promises that credits will transfer; the receiving school decides")
    if any(LIC.search(s) and not LIC_OK.search(s) for s in ss):
        block("34 CFR 668.72 licensure", "promises the program qualifies the student for a license or certification in any state")
    if any(FREE.search(s) and not FREE_OK.search(s) for s in ss):
        block("34 CFR 668.73 cost", "calls the program free / no cost, says aid covers everything, or that loans need not be repaid")
    if any(JOB.search(s) and not JOB_OK.search(s) for s in ss):
        block("34 CFR 668.74 / FTC Act 5 employability", "promises a job, a placement rate or graduate earnings (FTC v. DeVry, FTC v. University of Phoenix)")
    if any(GIB.search(s) and not GIB_OK.search(s) for s in ss):
        block("38 USC 3696 GI Bill", "says GI Bill / military benefits cover everything, or implies VA / DoD endorsement")
    if any(URGE.search(s) and not URGE_OK.search(s) for s in ss):
        block("FTC Act 5 / 34 CFR 668.72 pressure", "invents a deadline or scarcity to rush enrollment")
    return (not r, r)
