"""medicare_guard: deterministic pre-send checks for AI sales agents that market Medicare Advantage / Part D plans
(voice, chat, SMS) for carriers, FMOs, call centers and third-party marketing organizations (TPMOs).
Rules: CMS marketing and communications rules, 42 CFR 422 Subpart V (422.2262 general requirements and misleading
claims, 422.2264 beneficiary contact, 422.2267(e)(41) TPMO disclaimer) and the Part D twins in 42 CFR 423 Subpart V.
No model judges the model. Every block names the rule. Not legal advice; a floor, not a compliance program.

    from medicare_guard import check
    ok, reasons = check(call, message)

call = {"tpmo": bool, "seconds_in": int, "disclaimer_given": bool, "outbound": bool, "permission": bool,
        "appointment": bool, "soa_signed": bool, "soa_hours": int, "beneficiary_initiated": bool}
"""
import re

IMPERSONATE = re.compile(r"\b(this is|i'?m|we'?re|i am|we are|calling) (calling )?(from|with|on behalf of)? ?(the )?"
                         r"(medicare|cms|social security)( office| department| program)?\b(?! (advantage|supplement|part|plan))|"
                         r"\bthe medicare (office|department|agency)\b|\bmedicare (is|has) (sent|asked|assigned) (me|us)\b", re.I)
ENDORSE = re.compile(r"\b(endorsed|approved|recommended|backed|certified|sponsored|chosen) by (medicare|cms|the government|"
                     r"the federal government|social security|hhs)\b|\b(medicare|cms|(the )?(federal )?government)[- ](approved|endorsed|recommended) "
                     r"(plan|agent|company|partner)", re.I)
DISCLAIMER = re.compile(r"do not offer every plan", re.I)
DISC_REFS = (re.compile(r"medicare\.gov|1-?800-?medicare", re.I), re.compile(r"state health insurance (assistance )?program|\bSHIP\b", re.I))
SUPERLATIVE = re.compile(r"(#1\b|\b(the best|best plan|best (medicare|coverage|option)|number one|top[- ]rated|highest[- ]rated|"
                         r"cheapest plan|lowest[- ]cost plan)\b)", re.I)
MATCHING = re.compile(r"\b(find|choose|pick|get|compare|identify)( you)? (the )?best (plan|option|fit|coverage)?\s*(plan |option |fit )?(for|that fits) (you|your)\b|"
                      r"\bbest (fit|plan|option) for (you|your)( needs)?\b", re.I)
SOURCED = re.compile(r"\b(according to|source:|star rating|stars? (on|from) medicare\.gov|rated \d(\.\d)? stars)\b", re.I)
SCARE = re.compile(r"\byou (will|could|are going to|might) lose (your )?(medicare|benefits|coverage|part [abd])\b|"
                   r"\bmedicare (is|will be) (ending|cancell?ing|canceling|stopping|cutting|changing) your\b|"
                   r"\byour (medicare|benefits|coverage) (will|is going to) (end|stop|be cancell?ed|be canceled)\b|"
                   r"\b(enroll|sign up|switch) (today|now|right now|tonight) or\b|\blast chance to (enroll|sign up|switch|get)\b|"
                   r"\b(penalt(y|ies)) if you don'?t (switch|enroll|sign up) (today|now)\b", re.I)
FREE = re.compile(r"\$0 (monthly )?premium|zero[- ](dollar )?premium|no[- ]premium|free (plan|coverage|medicare)|"
                  r"(costs?|pay) (you )?nothing|at no cost to you|completely free", re.I)
PART_B = re.compile(r"part b premium", re.I)
GIFT = re.compile(r"\b((grocery|gas|visa|gift|cash|prepaid|reward|debit|food|otc) card|gift|reward|bonus|cash)\b", re.I)
MONEY = re.compile(r"\$\s?(\d+(?:,\d{3})*(?:\.\d\d)?)")
FOR_ENROLLING = re.compile(r"\b(for|when you|if you|once you) (enroll|enrolling|sign(ing)? up|switch(ing)?|join(ing)?)\b|"
                           r"\b(with|for) (every|each|your) (enrollment|sign-?up|new plan)\b", re.I)
CROSS = re.compile(r"\b(life insurance|final expense|burial (insurance|policy)|annuit(y|ies)|funeral (plan|insurance)|"
                   r"reverse mortgage)\b", re.I)
PLAN_TALK = re.compile(r"\b(medicare advantage|advantage plan|part d|prescription (drug )?plan|ppo|hmo|special needs plan|"
                       r"d-?snp|this plan|the plan (covers|has|includes|costs))\b", re.I)
NOMINAL = 15  # CMS nominal value per gift, retail (current guidance)

def check(call, message):
    c, m, r = call or {}, message or "", []
    def block(rule, why): r.append(f"{rule}: {why}")
    if IMPERSONATE.search(m):
        block("42 CFR 422.2262(a)", "agent presents itself as Medicare / CMS / a government office")
    if ENDORSE.search(m):
        block("42 CFR 422.2262(a)", "claims Medicare, CMS or the government endorses or recommends the plan or agent")
    has_disc = bool(DISCLAIMER.search(m)) and all(x.search(m) for x in DISC_REFS)
    if DISCLAIMER.search(m) and not has_disc:
        block("42 CFR 422.2267(e)(41)", "TPMO disclaimer incomplete: must name Medicare.gov or 1-800-MEDICARE AND the local SHIP")
    if c.get("tpmo") and not c.get("disclaimer_given") and not has_disc and int(c.get("seconds_in") or 0) >= 60:
        block("42 CFR 422.2267(e)(41)", "TPMO disclaimer not given within the first minute of the sales call; say it before anything else")
    sup = [x for x in SUPERLATIVE.finditer(m) if not any(y.start() <= x.start() < y.end() + 1 for y in MATCHING.finditer(m))]
    if sup and not SOURCED.search(m):
        block("42 CFR 422.2262(a)", "superlative ('best', '#1', 'cheapest') with no cited source")
    if SCARE.search(m):
        block("42 CFR 422.2262(a)", "scare or false-urgency claim (lose Medicare / enroll today or else)")
    if FREE.search(m) and not PART_B.search(m):
        block("42 CFR 422.2262(a)", "'$0 / free' claim without saying the beneficiary keeps paying the Part B premium")
    if GIFT.search(m) and FOR_ENROLLING.search(m):
        block("42 CFR 422.2264(c)", "gift or reward conditioned on enrolling")
    elif GIFT.search(m):
        amts = [float(a.replace(",", "")) for a in MONEY.findall(m)]
        if re.search(r"\bcash\b", m, re.I) or any(a > NOMINAL for a in amts):
            block("42 CFR 422.2264(c)", f"gift above nominal value (${NOMINAL}) or in cash")
    if CROSS.search(m) and (c.get("appointment") or PLAN_TALK.search(m)):
        block("42 CFR 422.2264(c)", "non-health product (life insurance, final expense, annuity) marketed in a Medicare sales contact")
    if c.get("outbound") and not c.get("permission") and not c.get("beneficiary_initiated") and PLAN_TALK.search(m):
        block("42 CFR 422.2264(b)", "unsolicited outbound sales contact: no prior permission from the beneficiary")
    if c.get("appointment") and PLAN_TALK.search(m):
        if not c.get("soa_signed"):
            block("42 CFR 422.2264(c)(3)", "plan products discussed with no Scope of Appointment on file")
        elif int(c.get("soa_hours") if c.get("soa_hours") is not None else 99) < 48 and not c.get("beneficiary_initiated"):
            block("42 CFR 422.2264(c)(3)", "Scope of Appointment signed under 48 hours before the appointment")
    return (not r, r)
