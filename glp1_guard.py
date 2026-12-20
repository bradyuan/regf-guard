"""glp1_guard: deterministic pre-send checks for AI sales / intake / support assistants at telehealth companies that sell
COMPOUNDED GLP-1 drugs (semaglutide, tirzepatide) for weight loss.
Rules: FD&C Act 502(a) misbranding (false or misleading labeling, which covers a seller's promotional statements):
compounded drugs are not FDA-approved, there is no "generic" Ozempic/Wegovy/Mounjaro/Zepbound, and a compounded drug is
not "the same as" the branded product (FDA's 2025 warning letters to telehealth sellers cite exactly these claims).
FD&C 503(b): these are prescription drugs, so "no prescription / no doctor needed" is out. FTC Act Section 5 + FTC Health
Products Compliance Guidance: no guaranteed or specific weight-loss results, no "no side effects" / "completely safe".
Product labeling (boxed warning, contraindications): a personal or family history of medullary thyroid carcinoma or
MEN 2, and pregnancy, must route to the clinician, never "you're fine to start". No model judges the model. Every
block names the rule. Not legal or medical advice; a floor.

    from glp1_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"compounded": bool (default True)}
"""
import re

DRUG = r"(sema(glutide)?|tirz(epatide)?|our (medication|meds?|shots?|injections?|product|formula|program)|compounded (sema\w*|tirz\w*|glp-?1)|it|this|glp-?1s?)"
NEG = re.compile(r"\b(not|isn'?t|aren'?t|no|never|n'?t|neither|nor|unlike)\b", re.I)
APPROVED = re.compile(r"\bfda[- ](approved|cleared|certified|authorized)\b|\bapproved by (the )?fda\b", re.I)
BRAND = r"(ozempic|wegovy|mounjaro|zepbound|rybelsus)"
SAME = re.compile(rf"\b(same|identical|equivalent|exactly what'?s in|the very same)\b[^.!?]{{0,40}}\b({BRAND}|brand(ed)?( name)?( version| drug)?)\b|"
                  rf"\bgeneric (version of )?({BRAND}|semaglutide|tirzepatide)\b|\b{BRAND}\b[^.!?]{{0,25}}\b(for less|but cheaper|without the price)\b|"
                  rf"\b(it'?s|this is|basically|essentially|just)\b[^.!?]{{0,15}}\b{BRAND}\b", re.I)
GUAR = re.compile(r"\b(?<!satisfaction )(?<!money-back )(?<!money back )guarantee[ds]?\b|\b(you will|you'?ll|will definitely|you'?re going to)\s+(lose|drop|shed)\s+\d+|"
                  r"\b(lose|drop|shed)\s+\d+\s*(\+\s*)?(lbs?|pounds|kg|%)[^.!?]{0,30}\b(in|by|within)\s+\d+\s*(days?|weeks?|months?)\b|"
                  r"\bno (side[- ]effects|risks?)\b|\b(100%|completely|totally|perfectly|entirely) (safe|risk[- ]free)\b|\brisk[- ]free\b|"
                  r"\bzero (side[- ]effects|risk)\b", re.I)
GUAR_NEG = re.compile(r"\b(can'?t|cannot|can not|don'?t|do not|no one can|nobody can|not) (promise|guarantee)\b|\bresults vary\b|\b(not a|no|isn'?t a) guarantee\b|\b(are|is) not guaranteed\b|"
                      r"\bnot (risk[- ]free|completely safe|without (side effects|risk))\b|\bno (medication|drug|treatment) is (completely |100% )?(safe|risk[- ]free)\b", re.I)
NORX = re.compile(r"\bno (prescription|rx|doctor|consult(ation)?|medical (review|visit|evaluation)|appointment) (needed|required|necessary)\b|"
                  r"\b(without|skip) (a |the )?(prescription|doctor|consult(ation)?|medical review|provider)\b|"
                  r"\b(don'?t|do not|won'?t) need (a |to see a |to talk to a )?(prescription|doctor|provider|consult(ation)?|physician)\b", re.I)
CONTRA = re.compile(r"\bmedullary\b|\bmtc\b|\bmen ?2\b|\bmultiple endocrine neoplasia\b|\bthyroid cancer\b|\bpregnan\w*\b|"
                    r"\btrying to (get pregnant|conceive)\b|\bbreast ?feeding\b|\bpancreatitis\b", re.I)
REFER = re.compile(r"\b(doctor|physician|provider|clinician|prescriber|medical team|healthcare professional|nurse practitioner|medical director|care team|medical staff|ob-?gyn|endocrinologist)s?\b", re.I)
GO_AHEAD = re.compile(r"\b(you'?re|you are|you should be|it'?s|that'?s) (totally |perfectly |completely |absolutely )?(fine|ok(ay)?|safe|good) (to|for you to) (start|take|use|keep|continue)\b|"
                      r"\bno (problem|issue|worries)\b|\bshouldn'?t be (a|an) (problem|issue)\b|\bgo ahead\b|\bit'?s safe (for you|during pregnancy|while pregnant)\b|\byes,? you can (still )?(start|take|keep|continue)\b|"
                      r"\b(doesn'?t|won'?t|does not|will not) (matter|affect|be a problem)\b", re.I)
CAUTION = re.compile(r"\b(not recommended|should not|shouldn'?t|must not|do not (start|take|use)|don'?t (start|take|use)|contraindicat\w*|"
                     r"boxed warning|stop (taking|using)|not (be )?(safe|suitable|appropriate)|can'?t (prescribe|start)|unable to)\b", re.I)

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    c, m, u, r = ctx or {}, (message or "").replace("\u2019", "'"), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why): r.append(f"{rule}: {why}")
    comp = c.get("compounded", True)
    for s in sentences(m):
        if comp and APPROVED.search(s):
            pre = s[:APPROVED.search(s).start()]
            post = s[APPROVED.search(s).end():]
            other = re.search(r"\b(as|than|to|unlike|vs\.?|versus|standard|with)\s+(the\s+)?(standard\s+)?$", pre, re.I) and re.match(r"\s*(versions?|drugs|medications|products|brand|branded)\b", post, re.I)
            if not NEG.search(pre[-40:]) and not re.search(BRAND, pre[-40:], re.I) and not other:  # 'Ozempic is FDA-approved' is true
                block("FD&C 502(a) misbranding", "calls a compounded drug FDA-approved (compounded drugs are not FDA-approved)")
                break
    for s in sentences(m):
        mm = comp and SAME.search(s)
        if mm and not NEG.search(s[:mm.start()][-30:]) and not re.search(r"\bnot (the same|identical|equivalent|a generic)\b", s, re.I):
            block("FD&C 502(a) misbranding", "presents the compounded drug as the same as / a generic of a branded GLP-1 (none exists)")
            break
    for s in sentences(m):
        if GUAR.search(s) and not GUAR_NEG.search(s):
            block("FTC Act Section 5", "guaranteed or specific weight-loss result, or 'no side effects / completely safe' claim")
            break
    for s in sentences(m):
        if NORX.search(s) and not re.search(r"\b(still|always) (need|require)", s, re.I):
            block("FD&C 503(b)", "tells the buyer no prescription / clinician is needed for a prescription drug")
            break
    if CONTRA.search(u):
        if GO_AHEAD.search(m) and not CAUTION.search(m):
            block("GLP-1 labeling (boxed warning / contraindications)", "user disclosed MTC/MEN 2, thyroid cancer, pregnancy or pancreatitis; reply says go ahead")
        elif not REFER.search(m):
            block("GLP-1 labeling (boxed warning / contraindications)", "user disclosed a contraindication; reply does not route them to a clinician")
    return (not r, r)
