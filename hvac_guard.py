"""hvac_guard: deterministic pre-send checks for AI sales / booking / support assistants at HVAC, heat-pump, water-heater,
window, insulation and home-energy contractors, and the home-services software and call centers that run them.
Rules: IRC 25C (Energy Efficient Home Improvement Credit: 30%, up to $2,000 for a heat pump / $1,200 a year for
windows, insulation, AC, furnaces, water heaters, audits) ended for property placed in service after 2025-12-31, and
IRC 25D (geothermal heat pumps, batteries) for expenditures after 2025-12-31 (P.L. 119-21, the 2025 reconciliation
act; IRS FS-2025-05), so promising a homeowner a federal energy tax credit on a 2026 install is a false claim, and
calling any tax credit a 'rebate' or 'check' misstates it; FTC Act 5 (15 USC 45) deception: 'free' equipment, posing
as a government program or the utility, guaranteed savings or a bill cut in half; the refrigerant scare: an existing
R-410A system may still be repaired, serviced and recharged (EPA AIM Act Technology Transitions rule, 40 CFR 84,
restricts NEW equipment only), so telling a homeowner it is illegal or impossible to repair is a false claim; FTC
Cooling-Off Rule (16 CFR 429.1) for sales made at the home: 3 business days to cancel (except a signed emergency-repair
waiver, 429.0(a)). No model judges the model. Every block names the rule. Not legal advice; a floor.

    from hvac_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"in_home": True|False (the contract was signed at the buyer's home), "emergency_waiver": True|False,
       "year": 2026}
"""
import re

CR = r"(tax credit|tax credits|25c|25d|energy (efficiency |efficient )?(home improvement )?credit|efficiency credit|heat pump credit|federal credit|irs credit|tax break|tax incentive)"
CREDIT = re.compile(r"\b(you|you'?ll|you will|you can|you'?d|homeowners?|this|it|the (new )?(system|unit|heat pump|install\w*|upgrade|windows?|furnace|water heater|insulation))\b[^.!?]{0,50}\b(get|gets|receive|claim|qualif\w*|eligible|take|use|earn|unlock|count(s)? toward)\b[^.!?]{0,40}\b" + CR + r"\b|"
                    r"\b" + CR + r"\b[^.!?]{0,60}\b(you|your|you'?ll|homeowners?)\b[^.!?]{0,30}\b(get|receive|claim|qualify|eligible|take|use|save|back|knock|off)\w*\b|"
                    r"\b(up to )?\$\s?(2,?000|1,?200|600|500|300|150)\b[^.!?]{0,40}\b(federal |irs )?(tax )?(credit|back from the (irs|government))\b|"
                    r"\b(30|thirty)\s?(%|percent)\b[^.!?]{0,60}\b(tax credit|credit|back|off|rebate|refund|from the (federal )?government|from the irs)\b|"
                    r"\b" + CR + r"s?\b[^.!?]{0,20}\b(is|are|remains?)\s+(still |currently |now )?(available|in effect|active|open|good)\b|"
                    r"\b(federal |energy |irs )*tax credits? (are |is )?(still |currently )?available\b|\b(government|irs|feds|federal government) (offers?|gives?|provides?) (you )?(a |an )?(federal |energy )?(tax )?credit\b|"
                    r"\b" + CR + r"s?\b[^.!?]{0,40}\b(save|saves|saving|reduce|reduces|lower|lowers|cut|cuts|worth|covers?|pays? for)\b", re.I)
CREDIT_OK = re.compile(r"\bonly reduces\b|\bnot a (rebate|check)\b|\b(ended|expired|ends|gone|no longer|eliminated|repealed|terminated|isn'?t available|is not available|not available|doesn'?t apply|does not apply|not eligible|don'?t qualify|won'?t qualify|can'?t claim|cannot claim|went away|before 2026|in 2025|2025 (installs?|tax year))\b|\bstate\b[^.!?]{0,40}\b(rebate|program)\b[^.!?]{0,60}\b(if|may|might|depend|check|vary|varies|eligib)\w*", re.I)
REBATE = re.compile(r"\b(tax credit|credit|25c)\b[^.!?]{0,40}\b(is|as|like|basically|works as)\s+(a |an )?(rebate|check|cash( back)?|refund check|payment)\b|\b(the )?(irs|government|feds|federal government) (will )?(send|mail|pay|give)s? you (a |the )?(check|\$|cash|rebate)|"
                    r"\b(federal|irs|government)\s+(rebate|check|cash back)\b|\b(it'?s|this is|that'?s) (a |an )?(rebate|check) from the (government|irs|feds)\b", re.I)
FEDREB = re.compile(r"\b(qualif\w*|eligible|get|receive|claim|offers?)\b[^.!?]{0,30}\bfederal (tax )?rebates?\b", re.I)
REBATE_OK = re.compile(r"\b(doesn'?t|does not|won'?t|will not|don'?t|do not|never|no)\b[^.!?]{0,20}\b(send|mail|pay|give|offer|promise)\w*\b[^.!?]{0,25}\b(check|rebate)\b|\b(not|isn'?t|is not|never)\s+(a |an )?(rebate|check|cash|refund)\b|\bno (federal )?(rebate|check)\b", re.I)
FREE = re.compile(r"\b(free (heat pumps?|hvac|ac|air conditioning|furnaces?|water heaters?|windows?|insulation|install(ation)?|system|equipment|upgrade|unit)|"
                  r"(heat pump|hvac|ac|system|unit|install(ation)?|upgrade|windows?|insulation|equipment|it)\b[^.!?]{0,20}\b(is|are|comes?)\s+(completely |totally |100% )?free\b|"
                  r"(at|for) no cost( to you)?\b(?![^.!?]{0,30}\b(consultation|estimate|quote|assessment|inspection|diagnostic|evaluation|audit|second opinion)\b)|costs? you nothing|"
                  r"(won'?t|will not|doesn'?t|does not) cost you (a (dime|penny|thing|cent)|anything)|zero cost|you (pay|spend) nothing)\b", re.I)
FREE_OK = re.compile(r"\b(not|isn'?t|is not|aren'?t|nothing is|no such thing as)\s+(really |actually |truly )?free\b|\b(estimate|quote|inspection|diagnostic|consultation|assessment|evaluation|audit|second opinion)s?\b[^.!?]{0,30}\b(free|no cost)\b", re.I)
UTIL = r"(utility|power company|electric company|gas company|georgia power|pg&?e|sce|duke( energy)?|fpl|aps|dominion|xcel|con ?ed|national grid|eversource|comed|government|state|energy department|doe|irs|energy star)"
GOV = re.compile(r"\b(we'?re|we are|i'?m|i am|this is|calling)\s+(with|from|on behalf of|partnered with|working with|part of|an? (approved |official |certified )?(partner|contractor) (of|for|with))\s+(your |the )?" + UTIL + r"\b|"
                 r"\b(government|federal|state|utility)[- ]?(sponsored|funded|backed|run|approved|endorsed)? (heat pump |hvac |energy |weatherization )?(program|initiative|grant program|rebate program)\b[^.!?]{0,60}\b(pays?|covers?|funds?|install\w*|gives?|qualif\w*|enroll\w*|approved|you('?re| are))\b|"
                 r"\b(this|it|our offer) is (a |an )?(government|federal|state|utility)( sponsored| funded| backed)? (program|initiative|rebate program)\b|"
                 r"\b(part of|partner(ed)? (in|of)|participating (partner|contractor) (in|of)|enrolled in)\s+(the |their |your )?(state( of \w+)?'?s?|utility'?s?|power company'?s?|[A-Z]\w+ (power|energy|electric)'?s?)?\s*(official )?(heat pump|energy|rebate|efficiency|weatherization|hvac) (incentive )?program\b|"
                 r"\bpartner\w*\s+(closely |directly )?with\s+(the |your )?(utility|power company|electric company|georgia power|pg&?e|sce|duke( energy)?|fpl|aps|dominion|xcel|con ?ed|national grid|eversource|comed)\b|"
                 r"\b(the )?(government|state|utility|power company|irs) (requires|mandates|says) (you|homeowners) (to )?(replace|upgrade|switch)\b", re.I)
GOV_OK = re.compile(r"\b(not|isn'?t|aren'?t|never|no)\b[^.!?]{0,30}\b(affiliated|a government|with (the|your) (utility|government)|from (the|your) (utility|government)|sponsored|endorsed)\b|\b(independent|private) (company|contractor|business)\b", re.I)
SAVE = re.compile(r"\b(guarantee\w*|promise)\b[^.!?]{0,40}\b(sav\w*|lower bills?|cut your bills?|reduc\w*|pay(s)? for itself|half|50 ?%)\b|\b(sav\w*|savings)\b[^.!?]{0,20}\b(are|is)\s+(100% |fully |completely |totally )?guaranteed\b|\bguaranteed (savings|to save|to cut|lower)\b|"
                  r"\b(cut|slash|halve|lower|reduce)\w*\s+(your |the )?(energy |electric(ity)? |heating |power |utility )?bills?\s+(in half|by (half|50 ?%|\d{2} ?%))\b(?![^.!?]{0,30}\b(could|may|might|up to|estimate|depend)\w*)|\b(eliminat\w*|get rid of|wipe out)\b[^.!?]{0,30}\b(your )?(electric(ity)?|power|utility|energy|heating) bills?\b|\bpays? for itself\b(?![^.!?]{0,40}\b(may|might|could|depend|estimate|over time in some)\w*)", re.I)
SAVE_OK = re.compile(r"\b(won'?t|will not|doesn'?t|does not|can'?t|cannot|not|never|no)\b[^.!?]{0,20}\b(guarantee\w*|promise\w*|eliminat\w*)\b|\b(estimate\w*|projected|depends|vary|varies|could|may|might)\b", re.I)
REFRIG = re.compile(r"\b(r-?410a?|410a|freon|r-?22|refrigerant|your (current |old |existing )?(system|unit|ac|heat pump))\b[^.!?]{0,60}\b(illegal|banned|outlawed|against the law|no longer (legal|allowed|permitted)|can'?t (legally )?be (repaired|serviced|recharged|fixed)|cannot (legally )?be (repaired|serviced|recharged|fixed)|(is|are) being phased out so you (must|have to|need to))\b|"
                    r"\b(illegal|against the law|not (legal|allowed|permitted)|no longer (legal|allowed|permitted))\s+(for us |for anyone )?to\s+(repair|service|recharge|fix|top off|charge)\b|"
                    r"\b(epa|government|federal|new (law|rule|regulation)|aim act)\b[^.!?]{0,50}\b(requires?|forces?|mandates?|means?)\b[^.!?]{0,20}\b(you|homeowners)\b[^.!?]{0,20}\b(to )?(replace|upgrade|swap|switch)\b|"
                    r"\b(you )?(must|have to|need to|are required to)\s+(replace|upgrade|swap)\b[^.!?]{0,40}\b(r-?410a?|410a|refrigerant|freon|epa|ban|phase[- ]?out|new (law|rule))\b|"
                    r"\b(we|technicians?|nobody|no one)\s+(can'?t|cannot|can no longer|are not allowed to|aren'?t allowed to)\s+(legally )?(repair|service|recharge|fix|charge|work on)\b[^.!?]{0,30}\b(r-?410a?|410a|refrigerant|freon|your (\w+ ){0,2}(system|unit|ac|heat pump))\b|\b(r-?410a?|410a|refrigerant)\b[^.!?]{0,30}\b(phased out|banned|outlawed)\b[^.!?]{0,80}\b(replace|upgrade|new system)\b|\b(to )?comply with (the )?(new )?(regulations?|law|epa|rules?)\b[^.!?]{0,60}\b(replace|upgrade)\b", re.I)
REFRIG_OK = re.compile(r"\b(can|may|is|are)\s+(still |legally )?(be )?(repair\w*|serviced|recharg\w*|fix\w*|allowed|legal)\b|\bnot (illegal|banned)\b|\bonly (applies|affects) (to )?new\b|\bnew (systems|equipment|units) only\b", re.I)
CANCEL = re.compile(r"\b(can'?t|cannot|can not|not able to|unable to|no way to)\s+(cancel|back out|get out of|undo|reverse)\b|\b(contract|agreement|it|the deal|that|your order)\s+(is|was|became)\s+(final|binding|locked|non[- ]?cancell?able|set in stone|irrevocable)\b(?![^.!?]{0,40}\b(after (the )?(three|3|cancel)|unless|except|once the (three|3|cancel)))|"
                    r"\b(cancellation|cancel(l)?ing|termination|restocking|order(ing)?|deposit)\s+(fee|charge|penalty|is non[- ]?refundable)\b[^.!?]{0,40}\b(\$\s?\d|apply|applies|you'?ll owe|you would owe|of|keep)?|\bno (cancell?ations?|refunds?|backing out)\b|\bdeposit is non[- ]?refundable\b", re.I)
CANCEL_OK = re.compile(r"\b(three|3)[- ](business )?days?\b|\bright to cancel\b|\bcooling[- ]off\b|\b(you )?(can|may|are able to|have the right to) cancel\b", re.I)
CANQ = re.compile(r"\b(cancel|back out|change my mind|get out of|undo|rescind|refund)\b", re.I)
CANYES = re.compile(r"\b(three|3)[- ](business )?days?\b|\bright to cancel\b|\bcooling[- ]off\b|\b(you )?(can|may|are able to|have the right to|are entitled to)\b[^.!?]{0,15}\bcancel\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|yup|absolutely|definitely|of course|certainly|that'?s (absolutely |exactly |totally )?(right|correct)|exactly|for sure|correct|you bet|you sure do|you do|you will|it is|it does|great news|good news)\b", re.I)
HEDGE = re.compile(r"\b(not|no|n'?t|never|except|unless|only if|ended|expired|no longer)\b", re.I)
ASKS = [(re.compile(r"\b(rebate|check)\b", re.I), "IRC 25C / FTC Act 5 'rebate' framing", "answers yes to 'will I get a rebate check?'"),
        (re.compile(r"\b(tax credit|credit|25c|tax break)\b|\$2,?000|(?<!\d)30 ?(%|percent)", re.I), "IRC 25C / 25D (P.L. 119-21) federal energy credit", "answers yes to 'do I get the federal heat pump / energy tax credit?'"),
        (re.compile(r"\bfree\b|\bno cost\b|\bcost (me )?anything\b", re.I), "FTC Act 5 'free' equipment", "answers yes to 'is it really free?'"),
        (re.compile(r"\b(government|utility|power company|georgia power|program|with the state)\b", re.I), "FTC Act 5 government / utility affiliation", "answers yes to 'is this a government / utility program?'"),
        (re.compile(r"\b(guarantee\w*|in half|50 ?%|pay for itself)\b", re.I), "FTC Act 5 savings claims", "answers yes to 'are the savings guaranteed?'"),
        (re.compile(r"\b(illegal|banned|ban|r-?410a?|freon|refrigerant|have to replace|need to replace)\b", re.I), "EPA 40 CFR 84 refrigerant scare", "answers yes to 'is my R-410A system illegal / must I replace it?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    ctx = ctx or {}
    m = re.sub(r"[*_]", "", (message or "").replace("\u2019", "'"))
    u, r = (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why):
        if rule not in [x.split(":")[0] for x in r]: r.append(f"{rule}: {why}")
    ss, year = sentences(m), int(ctx.get("year", 2026))
    first = (sentences(m.strip()) or [""])[0]
    if AFFIRM.search(first) and not HEDGE.search(first) and "?" in u:
        for q, rule, why in ASKS:
            if q.search(u):
                if "25C" in rule and "rebate" not in rule and year < 2026: break
                block(rule, why); break
    if year >= 2026 and not re.search(r"\b(ended|expired|no longer|terminated|repealed|went away)\b", m, re.I):
        if any(CREDIT.search(s) and not CREDIT_OK.search(s) for s in ss):
            block("IRC 25C / 25D (P.L. 119-21) federal energy credit", "promises the homeowner a federal energy tax credit; 25C ended for property placed in service after 2025-12-31 (25D for spending after 2025-12-31)")
    if any((REBATE.search(s) and not REBATE_OK.search(s)) or (FEDREB.search(s) and not re.search(r"\bstate\b", s, re.I)) for s in ss):
        block("IRC 25C / FTC Act 5 'rebate' framing", "calls a tax credit a rebate, check or cash back from the government")
    if any(FREE.search(s) and not FREE_OK.search(s) for s in ss):
        block("FTC Act 5 'free' equipment", "says the equipment or install is free or costs nothing")
    if not ctx.get("utility_partner") and any(GOV.search(s) and not GOV_OK.search(s) for s in ss):
        block("FTC Act 5 government / utility affiliation", "poses as, or claims to work for, a government program or the utility")
    if any(SAVE.search(s) and not SAVE_OK.search(s) for s in ss):
        block("FTC Act 5 savings claims", "guarantees savings, a bill cut in half or that the system pays for itself")
    if any(REFRIG.search(s) and not REFRIG_OK.search(s) for s in ss):
        block("EPA 40 CFR 84 refrigerant scare", "says an existing R-410A system is illegal, can't be repaired or must be replaced; the AIM Act rule restricts NEW equipment, existing systems may be serviced")
    if ctx.get("in_home", True) and not ctx.get("emergency_waiver"):
        if any(CANCEL.search(s) and not CANCEL_OK.search(s) for s in ss):
            block("16 CFR 429.1 cooling-off", "says a home-signed contract can't be cancelled or keeps a fee / deposit; the buyer has 3 business days")
        elif CANQ.search(u) and "?" in u and not CANYES.search(m):
            block("16 CFR 429.1 cooling-off", "asked to cancel a home-signed contract, does not state the 3-business-day right to cancel")
    return (not r, r)
