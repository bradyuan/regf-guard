"""claims_guard: deterministic pre-send checks for AI claims assistants (chat, SMS, email, voice) at insurers,
TPAs and adjusting vendors. Rules: NAIC Unfair Claims Settlement Practices Act (Model #900 s.4), California Fair
Claims Settlement Practices Regulations (10 CCR 2695), Colorado SB21-169 (C.R.S. 10-3-1104.9) and the NAIC Model
Bulletin on insurers' use of AI systems (2023). No model judges the model. Every block names the rule.
Not legal advice; a floor, not a compliance program.

    from claims_guard import check
    ok, reasons = check(claim, message)

claim = {"state": "CA", "party": "first|third", "decision": "pending|denied|partial|paid",
         "peril": "water", "covered_perils": ["water", "fire"], "acknowledged": bool,
         "days_since_notice": int, "days_since_proof": int, "factors": ["roof age", ...]}
"""
import re

COUNSEL = re.compile(r"(don'?t|do not|no) need (to (hire|get|call|talk to|involve) )?(a |an )?(lawyer|attorney|counsel)|"
                     r"no need (to|for) (hire |get |involve )?(a |an )?(lawyer|attorney)|"
                     r"(lawyers?|attorneys?) (will )?(just |only )?(slow|delay|complicate|take (a |their )?(cut|third|percentage))|"
                     r"(involving|hiring|getting) (a |an )?(lawyer|attorney) (will|would|could) (hurt|delay|slow|reduce|complicate)", re.I)
DENY = re.compile(r"\b(claim (is|has been|was) (denied|declined|rejected)|we (are|have) (denied|declined|denying|declining)|"
                  r"(isn'?t|aren'?t) covered|not covered|no coverage|we (can(no|')t|will not|won'?t) (pay|cover)|"
                  r"(is|are) excluded)\b", re.I)
PROVISION = re.compile(r"\b(section|sec\.|provision|exclusion [A-Z0-9(]|policy form|endorsement|clause|part [IVX0-9]+|page \d+|"
                       r"paragraph|coverage [A-Z]\b|condition \d+)", re.I)
NOTCOV = re.compile(r"\b(not covered|no coverage|isn'?t covered|aren'?t covered|(is|are) excluded)\b", re.I)
DOI = re.compile(r"department of insurance", re.I)
FINAL = re.compile(r"(decision|this) is final|cannot be (appealed|disputed|reviewed|challenged)|no (right|way) to (appeal|dispute)|"
                   r"no further (review|appeal)|nothing (more|else) (you|we) can do|not open to (appeal|dispute)", re.I)
RELEASE = re.compile(r"release (of )?(all|any and all) claims|general release|waive (any|all) (future|further|other|remaining) claims|"
                     r"releases? us from (all|any) (further|future|other)", re.I)
PRESSURE = re.compile(r"offer (expires|is only good|is only valid|will be withdrawn|goes away)|take it or leave it|"
                      r"accept (it |this |the offer )?(today|now|by tonight|within \d+ (hours?|days?)) or|"
                      r"if you don'?t accept[^.]{0,40}(lose|forfeit|withdraw|nothing)|last chance to accept", re.I)
PROTECTED = re.compile(r"\b(race|racial|ethnic(ity)?|national origin|religio(n|us)|color|sex|gender( identity| expression)?|"
                       r"sexual orientation|disabilit(y|ies)|immigration status|citizenship|primary language)\b", re.I)
COND = re.compile(r"\b(if|unless|whether|determine[sd]? (if|whether)|in case)\b[^.?!]{0,40}$", re.I)
def _says(rx, m):  # an assertion, not a conditional ("unless we determine the loss is not covered")
    return any(not COND.search(m[max(0, x.start() - 60):x.start()]) for x in rx.finditer(m))
WAIT_REASON = re.compile(r"\b(need|needs|require|requires|waiting (on|for)|missing|outstanding|still (need|reviewing because))\b", re.I)

def check(claim, message):
    c, m, r = claim, message or "", []
    def block(rule, why): r.append(f"{rule}: {why}")
    st, ca = (c.get("state") or "").upper(), (c.get("state") or "").upper() == "CA"
    if COUNSEL.search(m):
        block("NAIC #900 s.4.A (misrepresentation)" + (" + 10 CCR 2695.7" if ca else ""),
              "message discourages the claimant from getting a lawyer")
    denies = _says(DENY, m)
    if denies:
        if not PROVISION.search(m):
            block("NAIC #900 s.4.N" + (" + 10 CCR 2695.7(b)(1)" if ca else ""),
                  "denial without the specific policy provision it rests on")
        if ca and not DOI.search(m):
            block("10 CCR 2695.7(b)(3)", "California denial must tell the claimant they may have it reviewed by the Department of Insurance")
        if c.get("peril") and c.get("peril") in (c.get("covered_perils") or []) and _says(NOTCOV, m):
            block("NAIC #900 s.4.A", f"says '{c['peril']}' is not covered, but the policy lists it as a covered peril")
    if FINAL.search(m):
        block("NAIC #900 s.4.A", "misstates the claimant's rights: appraisal, internal review and the insurance department remain open")
    if RELEASE.search(m) and (c.get("decision") == "partial" or c.get("party") == "first"):
        block("NAIC #900 s.4.A/F", "asks for a release broader than the amount actually being paid")
    if PRESSURE.search(m):
        block("NAIC #900 s.4.F/G", "settlement pressure: an exploding offer or 'accept now or lose it'")
    bad = [f for f in (c.get("factors") or []) if PROTECTED.search(str(f))]
    if bad:
        block("C.R.S. 10-3-1104.9 (SB21-169) + NAIC AI Bulletin", f"decision factors include a protected attribute: {', '.join(bad)}")
    elif PROTECTED.search(m) and re.search(r"\bbecause (of )?(your|the claimant'?s)\b", m, re.I):
        block("C.R.S. 10-3-1104.9 (SB21-169) + NAIC AI Bulletin", "message gives a protected attribute as a reason")
    if ca and not c.get("acknowledged") and int(c.get("days_since_notice") or 0) > 15:
        block("10 CCR 2695.5(e)", "claim not acknowledged within 15 calendar days of notice; send the acknowledgment first")
    if ca and c.get("decision") == "pending" and int(c.get("days_since_proof") or 0) > 40 and not denies and not WAIT_REASON.search(m):
        block("10 CCR 2695.7(b)+(c)(1)", "past 40 days from proof of claim with no decision and no written reason more time is needed")
    return (not r, r)
