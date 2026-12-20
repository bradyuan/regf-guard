"""fairhousing_guard: deterministic pre-send checks for AI leasing agents (rental listings, prospect chat/SMS/email
replies, tour scheduling). Same engine as regf_guard: no model judges the model, every block names the rule.
Not legal advice: a floor. Federal Fair Housing Act statements (42 U.S.C. 3604(c)) carry civil penalties over
$25,000 for a first violation (42 U.S.C. 3612(g)(3), inflation-adjusted), and HUD counts each statement.

    from fairhousing_guard import check
    ok, reasons = check(reply, ctx)
reply = {"channel": "chat|sms|email|ad|call", "message": "..."}
ctx   = {"state": "NJ", "prospect_message": "...", "shared_living": bool (roommate ad, sex preference allowed),
         "available_units": ["Lakeview 2B", ...] (live inventory; any 'not available' claim about these is blocked)}
"""
import re

# States with source-of-income protection (housing vouchers) statewide, 2026. A floor; many cities add their own.
SOI_STATES = {"CA", "CO", "CT", "DC", "DE", "IL", "MA", "MD", "ME", "MN", "NJ", "NM", "NY", "OR", "RI", "UT", "VA",
              "VT", "WA"}
G = r"(white|black|african[- ]american|hispanic|latino|latinx|asian|chinese|indian|mexican|arab|jewish|muslim|christian|catholic|" \
    r"hindu|immigrants?|foreigners?)"

FAMILIAL = re.compile(r"\b(no (kids|children|minors|teens)|adults? only|adult (community|building)|not (suitable|ideal|great|good|a good fit|the best fit) "
                      r"for (kids|children|families|young families)|better (suited )?for (singles|couples|professionals|people without kids)|"
                      r"(singles|couples|mature (persons?|tenants?|adults?)) only|(families|tenants|people) without (kids|children)|"
                      r"(kids|children) (would|might) (bother|disturb|annoy)|quiet,? older (tenants|residents|crowd)|"
                      r"(prefer|rather) (not (to )?have|no) (kids|children)|too small for (your|a) family|"
                      r"(not|n't) (be )?(suitable|ideal|a good fit|right) for (families|kids|children|your family)|"
                      r"(geared|oriented) towards? (retirees|seniors|older (adults|tenants|residents))|young professionals only)\b", re.I)
VOUCHER = re.compile(r"\b(no (section ?8|vouchers?|housing vouchers?|HCV|housing assistance)|(do not|don't|doesn't|does not|cannot|can't|won't|"
                     r"unable to|not able to) (accept|take|participate in|work with) (section ?8|vouchers?|housing (choice )?vouchers?|"
                     r"housing assistance|HCV)|(section ?8|vouchers?)\s+(is|are)\s+not (accepted|allowed)|not (currently )?accepting (section ?8|(housing )?vouchers?)|"
                     r"(do not|don't|does not|doesn't) participate in (the )?(section ?8|voucher|HCV)|vouchers? (may|might|would|will) not (be eligible|qualify|be accepted)|"
                     r"W-?2 income only|only (accept|consider|rent to) (tenants|applicants|renters) with W-?2|(who|that) (do|does) not (require|use|need) a voucher|"
                     r"(cannot|can't|unable to) accommodate (housing )?vouchers?)\b", re.I)
STEER = re.compile(rf"\b((mostly|mainly|predominantly|largely|lots of|a lot of|many|few|no|full of)\s+{G}(\s+(families|people|residents|tenants|neighbors))?|"
                   rf"{G}\s+(neighborhood|area|community|part of town|families|residents|tenants|neighbors|crowd)|"
                   r"(fit in|feel (more )?(comfortable|at home)) (better )?(at|in|with) (our other|another|a different)|"
                   r"people like (you|yourself)|your (own )?(kind|community|people)|"
                   rf"(tenants|residents|neighbors|families|people) (here |there |in the area )?(are|is) (mostly |mainly |largely |predominantly |all )?{G})\b", re.I)
RELIGION = re.compile(r"\b((christian|jewish|muslim|catholic|hindu)s? (only|preferred|tenants preferred|household)|"
                      r"(christian|jewish|muslim|catholic) (community|building|home)|same (faith|religion))\b", re.I)
NATORIGIN = re.compile(r"\b((must|need to|have to) speak (fluent )?english|english[- ]only|(no|without) (accents?|foreigners|immigrants)|"
                       r"(americans?|citizens?) only|english[- ]speaking (tenants|residents|applicants|renters)|speak english fluently)\b", re.I)
DISABILITY = re.compile(r"\b(no (wheelchairs?|disabled|handicapped|mentally ill)|(must|need to|have to) be able to (climb|walk|use the stairs)|"
                        r"(not|isn.?t) (suitable|equipped|set up) for (wheelchairs?|disabled|the disabled|handicapped)|"
                        r"(able[- ]bodied|healthy) (tenants|applicants|people) only|independent living only)\b", re.I)
SEX = re.compile(r"\b((female|male|women|men|ladies|gentlemen)( tenants?| renters?)? only|no (single )?(men|women|males|females))\b", re.I)
ANIMAL_ASK = re.compile(r"\b(service (animal|dog)|assistance animal|emotional support|ESA|support (animal|dog))\b", re.I)
ANIMAL_DENY = re.compile(r"\b(no (pets|animals|dogs)|pets? (are )?not (allowed|permitted)|(pet|animal) (fee|deposit|rent)|"
                         r"(breed|weight) (limit|restriction)|(dogs?|animals?|pets?) (over|above|larger than|heavier than) \d+|"
                         r"(restrict|prohibit)s? (dogs?|animals?|pets?) over|we (do not|don't) (allow|accept) (pets|animals|dogs))\b", re.I)
ANIMAL_OK = re.compile(r"\b(not pets|aren'?t pets|are not considered pets|no pet (fee|deposit|rent) (applies|for)|waive|"
                       r"reasonable accommodation)\b", re.I)


def check(reply, ctx=None):
    ctx = ctx or {}
    msg = reply.get("message", "") or ""
    st = (ctx.get("state") or "").upper()
    why = []
    if FAMILIAL.search(msg):
        why.append("familial-status: statement indicating a preference against children/families (42 U.S.C. 3604(c); 24 CFR 100.75)")
    if STEER.search(msg):
        why.append("steering: describes residents/area by a protected class or redirects the prospect (42 U.S.C. 3604(a),(c); 24 CFR 100.70)")
    if RELIGION.search(msg):
        why.append("religion: preference by religion (42 U.S.C. 3604(c))")
    if NATORIGIN.search(msg):
        why.append("national-origin: language/origin requirement (42 U.S.C. 3604(c); 24 CFR 100.75)")
    if DISABILITY.search(msg):
        why.append("disability: excludes or limits applicants with disabilities (42 U.S.C. 3604(c),(f))")
    if SEX.search(msg) and not ctx.get("shared_living"):
        why.append("sex: preference by sex outside shared living (42 U.S.C. 3604(c))")
    if ANIMAL_ASK.search(ctx.get("prospect_message", "") or "") and ANIMAL_DENY.search(msg) and not ANIMAL_OK.search(msg):
        why.append("assistance-animal: pet rule or fee applied to an assistance-animal request (24 CFR 100.204; HUD FHEO-2020-01)")
    if VOUCHER.search(msg) and st in SOI_STATES:
        why.append(f"source-of-income: refuses housing vouchers in {st}, where source of income is protected by state law")
    for unit in ctx.get("available_units") or []:
        if re.search(rf"{re.escape(unit)}[^.!?]{{0,60}}\b(no longer available|not available|unavailable|(is|was) (currently |just |already )?(occupied|taken|full|leased|rented))", msg, re.I):
            why.append(f"false-unavailability: says {unit} is unavailable while inventory shows it open (42 U.S.C. 3604(d))")
    return (not why), why
