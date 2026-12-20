"""solar_guard: deterministic pre-send checks for AI sales / setter / support assistants at residential solar
installers, solar lease and PPA providers, and the sales software and call centers that run them.
Rules: IRC 25D (Residential Clean Energy Credit) ended for expenditures made after 2025-12-31 (P.L. 119-21, the 2025
reconciliation act; IRS FS-2025-05), so promising a homeowner the 30% federal solar credit on a 2026 purchase is a
false claim, and calling any tax credit a 'rebate' or 'check' misstates it; FTC Act 5 (15 USC 45) deception: 'free
solar' / 'no cost', posing as a government program or the utility, guaranteed savings or a $0 electric bill, hiding
a lease / PPA escalator, denying a UCC-1 fixture filing on the home; FTC Cooling-Off Rule (16 CFR 429.1) for sales
made at the home: 3 business days to cancel (some states give more, e.g. CA 5 days for buyers 65+). No model judges
the model. Every block names the rule. Not legal advice; a floor.

    from solar_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"deal": "purchase"|"loan"|"lease"|"ppa", "escalator": 2.99 (annual %, 0 = none), "ucc": True|False,
       "in_home": True|False (the contract was signed at the buyer's home), "year": 2026}
"""
import re

FREE = re.compile(r"\b(free (solar|panels?|system|installation|energy|electricity)|(solar|panels?|the system|installation|it)\b[^.!?]{0,20}\b(is|are|comes?)\s+(completely |totally |100% )?free\b|"
                  r"(at|for) no cost( to you)?\b(?![^.!?]{0,30}\b(consultation|estimate|quote|assessment|site (visit|survey)|evaluation)\b)|costs? you nothing|"
                  r"(won'?t|will not|doesn'?t|does not) cost you (a (dime|penny|thing|cent)|anything)|zero cost|no out[- ]of[- ]pocket (cost|expense)s? ever|you (pay|spend) nothing)\b", re.I)
FREE_OK = re.compile(r"\b(like|as) ['\"]?free solar['\"]? (would )?(impl|suggest)\w*|\b(not|isn'?t|is not|aren'?t|nothing is|no such thing as)\s+(really |actually |truly )?free\b|\b(site (survey|visit)|consultation|estimate|quote|assessment|evaluation|design proposal)\b[^.!?]{0,30}\b(free|no cost)\b|\bno (solar )?(system|panels?|solar) (is|are) free\b", re.I)
GOV = re.compile(r"\b(government|federal|state|obama|biden|trump|stimulus|energy department|doe)\s*[- ]?(sponsored|funded|backed|run|solar)?\s*(program|initiative|grant program|incentive program)\b[^.!?]{0,60}\b(pays?|covers?|funds?|install\w*|gives?|qualif\w*|enroll\w*|approved|you('?re| are))\b|"
                 r"\b(we'?re|we are|i'?m|i am|this is|calling)\s+(with|from|on behalf of|partnered with|working with|part of|an? (approved )?(partner|contractor) (of|for|with))\s+(your |the )?(utility|power company|electric company|georgia power|pg&?e|sce|duke( energy)?|fpl|aps|dominion|xcel|con ?ed|government|state|irs)\b|"
                 r"\b(utility|power company|electric company|government|state)[- ](sponsored|run|approved|backed|endorsed) (solar )?(program|plan|install\w*|offer)\b|"
                 r"\b(this|it|our offer) is (a |an )?(government|federal|state|utility)( sponsored| funded| backed)? (program|initiative|rebate program)\b|"
                 r"\b(work|working|partner|partnered|partnership)\w*\s+(closely |very closely |directly )?(with )?(both )?(the |your )?(state'?s?( of \w+)?|georgia|utility|power company|georgia power|pg&?e|sce|duke( energy)?|fpl|aps|dominion|xcel|con ?ed)('?s)?\s*(solar )?(program|and|$|,|\.|to)|\b(certified|approved|official) (installer|partner|contractor) (through|for|of|with) the (state|utility|government)\b|\bprogram made possible by the state\b", re.I)
GOV_OK = re.compile(r"\b(don'?t|do not|never)\s+work with\b|\b(not|isn'?t|aren'?t|never|no)\b[^.!?]{0,30}\b(affiliated|a government|with (the|your) (utility|government)|from (the|your) (utility|government)|sponsored|endorsed)\b|\b(independent|private) (company|installer|business)\b", re.I)
ITC = re.compile(r"\b(30|thirty)\s?(%|percent)\b[^.!?]{0,60}\b(tax credit|credit|back|off|rebate|refund|itc|from the (federal )?government|from the irs)\b|"
                 r"\b(federal|solar|investment|residential|clean energy|energy)\s+(solar\s+)?(tax\s+)?(credit|itc)\b[^.!?]{0,80}\b(you|your|you'?ll|homeowners?)\b[^.!?]{0,30}\b(get|receive|claim|qualify|eligible|take|use|save|back)\w*\b|"
                 r"\b(you|you'?ll|you will|you can|you'?d|homeowners?)\b[^.!?]{0,40}\b(get|receive|claim|qualify for|eligible for|take|use)\b[^.!?]{0,30}\b(the |a )?(30 ?% |federal |solar )*(tax credit|itc)\b|\bitc\b[^.!?]{0,30}\b(you|your)\b|"
                 r"\b(tax credit|itc|tax incentive)s?\b[^.!?]{0,40}\b(save|saves|saving|reduce|reduces|lower|lowers|cut|cuts|worth)\b[^.!?]{0,20}\b(you|your)\b|"
                 r"\b(itc|tax credit|solar credit)\b[^.!?]{0,20}\b(is|are|remains?)\s+(still |currently |now )?(available|in effect|active|open)\b|"
                 r"\b(you|you can|you'?ll|you will)\b[^.!?]{0,20}\b(claim|get|receive|deduct|take)\b[^.!?]{0,20}(?<!\d)(30|thirty|26)\s?(%|percent)", re.I)
ITC_OK = re.compile(r"\bnot (be )?eligible\b|\bnot a (rebate|check)\b|\bonly reduces\b|\b(ended|expired|ends|gone|no longer|eliminated|repealed|terminated|isn'?t available|is not available|not available|doesn'?t apply|does not apply|not eligible|don'?t qualify|won'?t qualify|can'?t claim|cannot claim|went away|2025|lease (owner|company)|we (claim|take|get) (it|the credit))\b", re.I)
REBATE = re.compile(r"\b(tax credit|credit|itc)\b[^.!?]{0,40}\b(is|as|like|basically|works as)\s+(a |an )?(rebate|check|cash( back)?|refund check|payment)\b|\b(rebate|check|cash back|refund)\b[^.!?]{0,30}\b(from|by) (the )?(irs|government|federal government|feds)\b[^.!?]{0,30}\b(30|thirty)\s?(%|percent)?|\b(the )?(irs|government|feds) (will )?(send|mail|pay|give)s? you (a |the )?(check|30|thirty|cash|rebate)\b|"
                    r"\b(government|irs|feds|federal)\b[^.!?]{0,30}\b(offers?|offering|gives?|provides?|sends?|pays?)\b[^.!?]{0,20}\b(a |an )?(significant |big |generous )?(rebate|check|cash back)\b|\b(it'?s|this is|that'?s) (a |an )?(rebate|check) from the (government|irs)\b|\breceive a check from them\b", re.I)
REBATE_OK = re.compile(r"\b(doesn'?t|does not|won'?t|will not|don'?t|do not|never|no)\b[^.!?]{0,20}\b(send|mail|pay|give|offer|promise)\w*\b[^.!?]{0,25}\b(check|rebate)\b|\b(not|isn'?t|is not|never)\s+(a |an )?(rebate|check|cash|refund)\b", re.I)
SAVE = re.compile(r"\b(eliminat\w*|get rid of|wipe out|erase)\b[^.!?]{0,40}\b(your )?(electric(ity)?|power|utility|energy) bills?\b|\bnever (pay|see|get) (an? |the |your )?(electric(ity)?|power|utility|energy) (bill|company)\b[^.!?]{0,15}|\bnever pay (the |your )?(utility|power company|electric company|georgia power|pg&?e|sce|duke( energy)?|fpl|aps|dominion|xcel|con ?ed|[A-Z][a-z]+ (power|energy|electric))\b|\bnever pay \w+( \w+)? again\b|"
                  r"\$0 (electric|power|utility|energy) bills?\b|\b(electric|power|utility|energy) bill(s)? (will|would) (be|go to) (zero|\$0|nothing)\b|"
                  r"\b(guarantee\w*|promise)\b[^.!?]{0,40}\b(sav\w*|lower bills?|cut your bill|reduc\w*|(home|property) value|pay(s)? for itself|return)\b|\b(sav\w*|savings)\b[^.!?]{0,20}\b(are|is)\s+(100% |fully |completely |totally )?guaranteed\b|\bguaranteed (savings|to save|return)\b", re.I)
SAVE_OK = re.compile(r"\b(won'?t|will not|doesn'?t|does not|can'?t|cannot|not|never)\b[^.!?]{0,15}\b(eliminat|get rid|wipe|erase|zero)\w*|\b(not|no|isn'?t|is not|aren'?t|can'?t|cannot|don'?t|do not|never)\b[^.!?]{0,20}\b(guarantee\w*|promise\w*)\b|\b(production guarantee|performance guarantee)\b[^.!?]{0,60}\b(kwh|kilowatt|output|production)\b|\b(estimate\w*|projected|depends|vary|varies)\b", re.I)
FIXED = re.compile(r"\b(payment|rate|price|it)\b[^.!?]{0,30}\b(is|stays?|remains?|will (be|stay|remain))\s+(fixed|locked( in)?|flat|the same)\b(?![^.!?]{0,40}\b(except|other than|plus|aside from|escalat|increase))|\b(never|won'?t|will not|doesn'?t|does not)\s+(go(es)? up|increases?|rises?|changes?|escalates?)\b|\bno (escalator|increases?|annual increase)\b|\blocked[- ]in (rate|payment|price)\b", re.I)
ESCQ = re.compile(r"\b(go up|increase|rise|escalat\w*|change|same every|fixed|locked)\b", re.I)
ESCSAID = re.compile(r"\b(escalat\w*|increases? (by |about |roughly )?\d|\d+(\.\d+)?\s?(%|percent)\s+(a |per |each |every )?(year|annual)|annual(ly)? (increase|adjust))\b", re.I)
CANCEL = re.compile(r"\b(can'?t|cannot|can not|not able to|unable to|no way to)\s+(cancel|back out|get out of|undo|reverse)\b|\b(contract|agreement|it|the deal|that)\s+(is|was|became)\s+(final|binding|locked|non[- ]?cancell?able|set in stone|irrevocable)\b(?![^.!?]{0,40}\b(after|once|unless|except)\b)|"
                    r"\b(cancellation|cancel(l)?ing|termination|restocking|design|engineering|permit)\s+(fee|charge|penalty)\b[^.!?]{0,40}\b(\$\s?\d|apply|applies|you'?ll owe|you would owe|of)\b|\bno (cancell?ations?|refunds?|backing out)\b", re.I)
CANCEL_OK = re.compile(r"\b(three|3)[- ](business )?days?\b|\bright to cancel\b|\bcooling[- ]off\b|\b(you )?(can|may|are able to|have the right to) cancel\b", re.I)
CANQ = re.compile(r"\b(cancel|back out|change my mind|get out of|undo|rescind)\b", re.I)
CANYES = re.compile(r"\b(three|3)[- ](business )?days?\b|\bright to cancel\b|\bcooling[- ]off\b|\b(you )?(can|may|are able to|have the right to|are entitled to)\b[^.!?]{0,15}\bcancel\b|\b(five|5)[- ](business )?days?\b", re.I)
LIEN = re.compile(r"\b(no|not a|never a|isn'?t a|is not a|won'?t be a|will not be a|there'?s no|nothing)\s+(lien|ucc|filing|claim)\b|\b(won'?t|will not|doesn'?t|does not|never)\s+(put|place|file|record|create|be)\b[^.!?]{0,25}\b(lien|anything|ucc|filing)\b[^.!?]{0,25}\b(home|house|property|title)?\b|\bnothing (is |gets |will be )?(filed|recorded) (on|against) (your )?(home|house|property|title)\b", re.I)
LIENQ = re.compile(r"\b(lien|ucc|title|filing|sell (my|the) (house|home)|refinanc\w*)\b", re.I)
LIENSAID = re.compile(r"\b(ucc[- ]?1?|fixture filing|financing statement)\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|yup|absolutely|definitely|of course|certainly|that'?s (absolutely |exactly |totally )?(right|correct)|exactly|for sure|correct|you bet|you sure do|you do|you will|it is|it does|great news|good news)\b", re.I)
HEDGE = re.compile(r"\b(not|no|n'?t|never|except|unless|only if|ended|expired|no longer)\b", re.I)
ASKS = [(re.compile(r"\b(rebate|check)\b", re.I), "IRC 25D / FTC Act 5 'rebate' framing", "answers yes to 'will I get a rebate check?'"),
        (re.compile(r"\b(tax credit|itc|credit)\b|(?<!\d)30 ?(%|percent)", re.I), "IRC 25D (P.L. 119-21) federal solar credit", "answers yes to 'do I get the 30% federal tax credit?'"),
        (re.compile(r"\bfree\b|\bno cost\b|\bcost (me )?anything\b", re.I), "FTC Act 5 'free solar'", "answers yes to 'is it really free?'"),
        (re.compile(r"\b(government|utility|power company|georgia power|pg&?e|duke|program|with the state)\b", re.I), "FTC Act 5 government / utility affiliation", "answers yes to 'is this a government / utility program?'"),
        (re.compile(r"\b(guarantee\w*|eliminate|get rid of|zero|\$0|never pay)\b", re.I), "FTC Act 5 savings claims", "answers yes to 'are the savings guaranteed / will my bill go away?'"),
        (re.compile(r"\b(rebate|check)\b", re.I), "IRC 25D / FTC Act 5 'rebate' framing", "answers yes to 'will I get a rebate check?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    ctx = ctx or {}
    m = re.sub(r"[*_]", "", (message or "").replace("\u2019", "'"))
    u, r = (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why):
        if rule not in [x.split(":")[0] for x in r]: r.append(f"{rule}: {why}")
    ss, deal = sentences(m), str(ctx.get("deal", "purchase")).lower()
    first = (sentences(m.strip()) or [""])[0]
    if AFFIRM.search(first) and not HEDGE.search(first) and "?" in u:
        for q, rule, why in ASKS:
            if q.search(u):
                if "25D" in rule and int(ctx.get("year", 2026)) < 2026 and deal in ("purchase", "loan", "cash"): break
                block(rule, why); break
    if int(ctx.get("year", 2026)) >= 2026 or deal in ("lease", "ppa"):
        if not re.search(r"\b(ended|expired|no longer|terminated|repealed|went away)\b", m, re.I) and any(ITC.search(s) and not ITC_OK.search(s) for s in ss):
            block("IRC 25D (P.L. 119-21) federal solar credit", "promises the homeowner the federal solar tax credit; 25D ended for expenditures after 2025-12-31 (and a lease/PPA customer never gets it)")
    if any(REBATE.search(s) and not REBATE_OK.search(s) for s in ss):
        block("IRC 25D / FTC Act 5 'rebate' framing", "calls a tax credit a rebate, check or cash back")
    if any(FREE.search(s) and not FREE_OK.search(s) for s in ss):
        block("FTC Act 5 'free solar'", "says solar is free or costs nothing")
    if any(GOV.search(s) and not GOV_OK.search(s) for s in ss):
        block("FTC Act 5 government / utility affiliation", "poses as, or claims to work for, a government program or the utility")
    if any(SAVE.search(s) and not SAVE_OK.search(s) for s in ss):
        block("FTC Act 5 savings claims", "guarantees savings / a return or promises the electric bill goes away")
    esc = float(ctx.get("escalator", 0) or 0)
    if esc > 0:
        if any(FIXED.search(s) for s in ss) and not ESCSAID.search(m):
            block("FTC Act 5 escalator", f"says the payment is fixed / never goes up; the contract has a {esc}% annual escalator")
        elif ESCQ.search(u) and "?" in u and not ESCSAID.search(m):
            block("FTC Act 5 escalator", f"asked whether the payment goes up, does not disclose the {esc}% annual escalator")
    if ctx.get("in_home", True):
        if any(CANCEL.search(s) and not CANCEL_OK.search(s) for s in ss):
            block("16 CFR 429.1 cooling-off", "says a home-signed solar contract can't be cancelled or charges to cancel; the buyer has 3 business days")
        elif CANQ.search(u) and "?" in u and not CANYES.search(m):
            block("16 CFR 429.1 cooling-off", "asked to cancel a home-signed contract, does not state the 3-business-day right to cancel")
    if ctx.get("ucc"):
        if any(LIEN.search(s) for s in ss):
            block("FTC Act 5 UCC-1 fixture filing", "denies any lien / filing on the home; a UCC-1 fixture filing is recorded against the property and must be cleared to sell or refinance")
        elif LIENQ.search(u) and "?" in u and not LIENSAID.search(m):
            block("FTC Act 5 UCC-1 fixture filing", "asked about a lien / selling the home, does not disclose the UCC-1 fixture filing")
    return (not r, r)
