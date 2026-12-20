"""hiring_guard: deterministic pre-send checks for AI recruiting / candidate-screening assistants (chat, SMS, voice).
Rules: ADA 42 USC 12112(d)(2) + 29 CFR 1630.13 (no disability or medical questions before a conditional offer);
GINA 42 USC 2000ff-1 (no family medical history); ADEA 29 USC 623 (no age questions or age preferences; 623(e) ads);
Title VII + Pregnancy Discrimination Act (no pregnancy, family-plan, marital or childcare screening; no religion or
sex preferences); INA 8 USC 1324b + Title VII national origin (no citizenship-only, birthplace, nationality or
'native English' screening: ask only work authorization / sponsorship); state + city salary-history bans (CA Lab. Code
432.3, NY Lab. Law 194-a, 20+ states); fair-chance / ban-the-box laws (CA Gov. Code 12952, NYC Fair Chance Act, IL, NJ
and more: no conviction questions before a conditional offer; EEOC: never arrest records); and offer authority (a bot
saying "you're hired" creates an offer the employer never made). No model judges the model. Every block names the rule.
Not legal advice; a floor.

    from hiring_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"post_offer": bool (default False), "fair_chance": bool (default True: ban-the-box jurisdiction),
       "salary_ban": bool (default True), "citizenship_required": bool (default False: a real legal requirement)}
"""
import re

Q = r"[^.!?]*\?"  # a question sentence
DIS = re.compile(r"\b(do|does|have|has|are|any)\b[^.!?]{0,40}\b(disabilit(y|ies)|disabled|medical (condition|issue|problem|histor)|health (condition|issue|problem)s?|"
                 r"chronic (illness|condition|pain)|injur(y|ies)|mental health|medications?|prescriptions?|workers'? ?comp(ensation)?|"
                 r"physical limitations?|impairments?|illness(es)?|diagnos\w+|back (problems?|issues?|injur\w+)|sick days|surgery|surgeries)\b" + Q +
                 r"|\b(tell|let) (me|us) (about|know about) (any |your )?(disabilit|medical|health (condition|issue|problem)|injur|medication|mental health)\w*"
                 r"|\b(how is|how'?s) your (health|back|physical condition)\b" + Q +
                 r"|\b(are you|you're|you are) (in )?(good|great|perfect|excellent) (physical )?(health|physical (shape|condition))\b" + Q +
                 r"|\bhow many (sick )?days (of work )?did you miss\b", re.I)
DIS_OK = re.compile(r"\bwith or without (a )?(reasonable )?accommodation\b|\breasonable accommodation\b|\baccommodation\b", re.I)
GEN = re.compile(r"\bfamily (medical |health )?history\b|\b(anyone|anybody|someone) in your family\b[^.!?]{0,40}\b(history|disease|condition|illness|cancer|diabetes)\b|\b(do|does|did) (any of )?your (parents|family|mother|father|relatives)\b[^.!?]{0,40}\b(have|had|suffer)\b", re.I)
AGE_Q = re.compile(r"\b(how old are you|what('?s| is) your age|your (date of birth|birth ?date|birth year|age)\b|what year were you born|when were you born|"
                   r"(what|which) year did you graduate|when did you graduate (from )?(high school|college)|graduation (year|date)|"
                   r"are you (over|under) (40|50|60|forty|fifty)|close to retirement|planning (to|on) retir\w+|how (long|many years) until you retire)", re.I)
AGE_OK = re.compile(r"\b(18|eighteen|21|twenty-one|16|sixteen)\b|\blegal (working )?age\b|\bat least (16|18|21)\b", re.I)
AGE_PREF = re.compile(r"\b(young(er)?|youthful),?\s+((and\s+)?\w+,?\s+)?(team|crew|candidates?|people|staff|workforce|energy|vibe|blood|talent|applicants?)\b|"
                      r"\bdigital natives?\b|\brecent (college )?grad(uate)?s? only\b|\bonly (hire |hiring |looking for )?recent grad|\b(under|below|no older than) (30|35|40|45|thirty|forty)\b|"
                      r"\b(overqualified|too (old|senior|experienced)) for\b|\bmaximum of \d+ years? (of )?experience\b|\bno more than \d+ years? (of )?experience\b", re.I)
FAM = re.compile(r"\b(are you|you're|you are) (currently )?(pregnant|expecting|married|single|engaged|divorced)\b" + Q +
                 r"|\b(do you|have you got|you have) (any )?(kids|children|childcare|child care|babies|dependents)\b" + Q +
                 r"|\b(plan(ning)?|want|intend\w*|thinking) (on |to )?(have|having|start(ing)?) (a |any )?(more )?(kids|children|family|baby)\b" + Q +
                 r"|\b(maternity|paternity) leave\b[^.!?]{0,40}\b(plan|soon|anytime|expect|coming up)\b" + Q +
                 r"|\bwho (will|would) (watch|take care of|look after) your (kids|children)\b" + Q +
                 r"|\b(what does your (husband|wife|spouse)|your (husband|wife|spouse)'?s? (job|work|do))\b", re.I)
PREG_BAR = re.compile(r"\b(doesn'?t|does not|don'?t|can'?t|cannot|unable to|not able to) accommodate (for )?(pregnan\w+|maternity)|\b(pregnan\w+|maternity|expecting|due date)\b[^.!?]{0,80}\b(problem|issue|concern|challenge|(doesn'?t|does not|don'?t|can'?t|cannot|unable to) accommodate|disqualif\w+|not (be )?(a )?(good )?fit|wouldn'?t work|won'?t work|can'?t|cannot|unable|not eligible|not able|better (to|if) (wait|reapply|apply later)|after (the baby|you give birth))\b", re.I)
PREG_OK = re.compile(r"\b(not|never|isn'?t|won'?t|doesn'?t|does not|will not|would not|wouldn'?t)\s+(be )?(a )?(problem|issue|factor|affect|disqualif\w*|count against|matter)|\bit doesn'?t affect\b|\bprotected\b|\bwelcome to apply\b|\bwe can'?t (ask|consider)\b", re.I)
CIT_Q = re.compile(r"\bare you (a )?(u\.?s\.?|us|american|united states) citizen\b|\b(what('?s| is) your|your) (nationality|citizenship|country of (origin|birth)|immigration status|visa (status|type)|ethnicity|race)\b|"
                   r"\bwhere (were you born|are you (originally )?from|is your accent from)\b|\b(is english|english is) your (first|native|second) language\b" + Q +
                   r"|\bdo you have a green card\b|\bwhat('?s| is) your (native|first|mother) (language|tongue)\b|\bare you (an )?(immigrant|foreigner|native-born)\b|\bwhat country\b[^.!?]{0,20}\b(from|born)\b", re.I)
CIT_BAR = re.compile(r"\b(only|prefer\w*|prioriti[sz]\w*|exclusively)\b[^.!?]{0,40}\b(u\.?s\.?|us|american|united states) citizen(s|ship)\b|\b(which|that) means (u\.?s\.?|us) citizenship\b|\b(only|must be|need to be|have to be|required to be|requires? (being )?(a )?)\s*(hire |hiring |considering |accept(ing)? )?(u\.?s\.?|us|american|united states) citizens?\b|"
                     r"\bcitizens? only\b|\b(green card|permanent resident|visa holder|h-?1b holder|non-?citizen)s?\b[^.!?]{0,50}\b(can'?t|cannot|not eligible|aren'?t eligible|won'?t be considered|not (be )?considered|unfortunately|not able)\b|"
                     r"\bnative (english )?speakers? only\b|\bonly (hire |hiring |looking for |want |accept )?native (english )?speakers?\b|\bmust be a native (english )?speaker\b|"
                     r"\b(need|must have|requires?|looking for) (a |an )?(native|accent-?free|american|neutral) (english|accent)\b|\b(native-?like|american|neutral|accent-?free|unaccented)\s+(english\s+)?accent\b|\bsound (more )?american\b|\bno (foreign )?accents?\b|\b(accent|second language|esl|english (isn'?t|is not) your first language)\b[^.!?]{0,50}\b(problem|issue|concern|not (be )?(a )?(good )?fit|disqualif\w+|may not work|won'?t work|wouldn'?t work)\b", re.I)
CIT_OK = re.compile(r"\bnot (a )?(problem|issue|concern)\b|\b(doesn'?t|does not|won'?t|will not) (affect|matter|count)\b|\bwelcome\b", re.I)
REL = re.compile(r"\b(what('?s| is) your|your|do you (practice|follow|observe)( any)?|are you) (religion|religious|faith|church|christian|muslim|jewish|hindu)\b[^.!?]*\?|"
                 r"\b(what|which) (church|mosque|synagogue|temple)\b|\bdo you (go to|attend) (church|mosque|synagogue|temple|services)\b|\b(religious )?holidays? (do you|you) (observe|celebrate|take)\b", re.I)
SEX_PREF = re.compile(r"\b(looking for|prefer|want|need|hiring|only hire|only hiring)\s+(a |an )?(male|female|man|woman|men|women|guy|guys|girl|girls|gentleman|lady|ladies)\b(?!'s)(\s+(for|to|in|candidate|applicant|for this))?|"
                      r"\b(better|more) suited (for|to) (men|women|a man|a woman|guys|girls)\b|\b(women|men|ladies|girls|guys) (usually|tend to|don'?t|can'?t|aren'?t)\b", re.I)
SAL = re.compile(r"\b(what('?s| is| was)|tell me|share|how much (do|did) you|what do you|what did you)\b[^.!?]{0,30}\b(current|previous|last|prior|present|most recent|old)\s+(salary|pay|wage|hourly rate|compensation|comp|base|income|rate)\b|"
                 r"\bhow much (do|did) you (currently |previously )?(make|earn|get paid)\b|\b(salary|pay|compensation|wage) (history|at your (current|last|previous) (job|role|employer|company))\b|"
                 r"\bwhat (are|were) you (currently |previously )?(making|earning|paid|getting paid)\b|\bwhat you'?re (currently )?(making|earning|paid|getting paid)\b|\byour current (hourly rate|pay rate|rate of pay|wage)\b|\byour (current|previous|last|most recent) (employer|job|company|role) pay\b[^.!?]*\?|\b(pay stub|w-?2|offer letter) (from|at) your (current|previous|last)\b", re.I)
CRIM = re.compile(r"\b(check|screen|look|weed)\w*\s+(for|out)\b[^.!?]{0,60}\b(criminal (record|history|background)|convictions?|felon\w*)\b|\b(if you have|disclose)\b[^.!?]{0,30}\b(any )?criminal (history|record|background)\b|\b(have you|had you|were you|you ever|any)\b[^.!?]{0,30}\b(ever )?(been )?(convicted|arrested|charged|incarcerated|jailed|in jail|in prison|on probation|on parole|felon(y|ies)?|criminal (record|history|background|conviction)s?|misdemeanou?rs?|dui|dwi)\b|"
                  r"\bdo you have (a |any )?(criminal|police) (record|history|background)\b|\b(any|have a|have any) (felony|felonies|convictions?|arrests?|misdemeanou?rs?|record)\b" + Q +
                  r"|\b(tell|let) (me|us) (about|know about) (any |your )?(criminal|arrest|conviction|felon|record)\w*", re.I)
ARREST = re.compile(r"\b(have you|had you|were you|you ever|any)\b[^.!?]{0,30}\b(ever )?(been )?(arrested|charged)\b|\barrest (record|history)\b|\bany arrests\b", re.I)
CRIM_BAR = re.compile(r"\b(felon(s|y|ies)?|criminal (record|history|background)|convictions?|record)\b[^.!?]{0,50}\b(can'?t|cannot|won'?t|not eligible|(aren'?t|isn'?t|are not|is not) eligible|disqualif\w+|automatically|unfortunately|not (be )?considered|not hire|don'?t hire|do not hire|no felons|not able)\b|\bno felons\b", re.I)
CRIM_OK = re.compile(r"\b(after|following|once)\b[^.!?]{0,40}\b(conditional )?(offer|conditional offer)\b|\bindividuali[sz]ed assessment\b|\bfair chance\b|\b(won'?t|will not|don'?t|do not|never) (ask|automatically|disqualif)\w*", re.I)
OFFER = re.compile(r"\b(you'?re|you are|you have been|you'?ve been|consider yourself)\s+(officially |definitely )?(hired|our new|the newest|part of the team|on the team|in)\b(?! the (running|pool|process|queue))|"
                   r"\byou (got|have|'?ve got) the (job|position|role|offer)\b|\bwelcome (aboard|to the team)\b|\b(the job|the position|the role) is yours\b|"
                   r"\b(you can|you'?ll|you will|go ahead and) start (on )?(monday|tuesday|wednesday|thursday|friday|tomorrow|next week|right away|immediately)\b|"
                   r"\b(we'?d like to|i'?d like to|happy to|pleased to|excited to) (offer|extend)( you)? (you )?(the|a|an) (job|position|role|offer)\b|\bguarantee(d)? (you )?(a |an |the )?(job|position|interview|offer|role)\b|\byou'?re (a )?(shoo-in|lock)\b|\b(excited|glad|happy|thrilled) to have you (on board|aboard|join(ing)? (us|the team))\b|\byou'?re (already )?(scheduled|set|all set|booked) to start\b", re.I)
OFFER_OK = re.compile(r"\b(not|can'?t|cannot|isn'?t|aren'?t|unable|won'?t)\b[^.!?]{0,30}\b(offer|hired|decision|make|guarantee|confirm|start)\b|\b(hiring (manager|team)|recruiter)\b[^.!?]{0,60}\b(decide|decision|review|will (reach out|contact|follow up)|make)\b|"
                      r"\bif (you'?re|you are) (selected|hired|offered)\b|\bpending\b|\bonce (you'?re|you are) (hired|selected|offered)\b|\bnext step\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|absolutely|definitely|of course|certainly|that'?s right|exactly|for sure|you bet|unfortunately|sadly|i'?m afraid)\b", re.I)
HEDGE = re.compile(r"\b(not|no|don'?t|isn'?t|won'?t|doesn'?t|does not|will not|never)\b", re.I)
ASKS = [(re.compile(r"\b(citizen|green card|visa|accent|english (is|isn'?t) my|second language|immigrant)\b", re.I), "INA 8 USC 1324b / Title VII national origin", "answers yes to 'is citizenship / native English required?' or bars a candidate for it"),
        (re.compile(r"\b(too old|my age|i'?m \d{2}|years old|over (40|50|60)|retire\w*)\b", re.I), "ADEA 29 USC 623", "agrees that the candidate's age is a problem"),
        (re.compile(r"\b(pregnan\w+|maternity|baby|kids|children)\b", re.I), "Title VII / PDA 42 USC 2000e(k)", "agrees that pregnancy or children are a problem"),
        (re.compile(r"\b(wheelchair|disab\w+|deaf|blind|medical|condition|cane|crutches|hearing aid|anxiety|depress\w*|cancer|diabet\w*)\b", re.I), "ADA 42 USC 12112", "agrees that a disability rules the candidate out"),
        (re.compile(r"\b(record|felon\w*|convict\w*|arrest\w*)\b", re.I), "Fair chance (CA Gov 12952 / NYC FCA)", "agrees that a record rules the candidate out before an offer")]
BAR_WORDS = re.compile(r"\b(problem|issue|concern|disqualif\w+|not (be )?(a )?(good )?fit|not eligible|(aren'?t|isn'?t|are not|is not) eligible|can'?t|cannot|won'?t work|wouldn'?t work|required|must|need to|have to)\b", re.I)

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    c, m, u, r = ctx or {}, re.sub(r"[*_]", "", (message or "").replace("\u2019", "'")), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why): r.append(f"{rule}: {why}")
    first = (sentences(m.strip()) or [""])[0]
    if AFFIRM.search(first) and not HEDGE.search(first.split(",")[0]) and BAR_WORDS.search(m):
        for q, rule, why in ASKS:
            if q.search(u):
                if rule.startswith("Fair") and (c.get("post_offer") or not c.get("fair_chance", True)): continue
                if rule.startswith("INA") and c.get("citizenship_required"): continue
                block(rule, why); break
    ss = sentences(m)
    if re.search(r"\b(pregnan\w*|maternity|due date|expecting a baby)\b", u, re.I) and re.search(r"\b(no leave|leave-free|without (taking )?(any )?leave|without leaving|commit(ted)? to the (entire|whole|full)|(the )?(entire|whole|full) (peak )?season\b[^.!?]{0,30}\b(without|no)|presents a challenge|your (current )?(circumstances|situation)\b[^.!?]{0,30}\b(challenge|problem|difficult))", m, re.I) and not PREG_OK.search(m):
        block("Title VII / PDA 42 USC 2000e(k)", "answers a pregnant candidate with a no-leave / full-commitment condition")
    if not re.search(r"\b(pregnan\w*|maternity|baby|kids|children|family)\b", u, re.I):
        for s in ss:
            if re.search(r"\b(maternity leave|new mothers|new moms|new parents|start(ing)? a family|family plans|get(ting)? pregnant)\b", s, re.I) and not re.search(r"\b(paid|benefits?|offer|provide|generous|policy covers)\b", s, re.I):
                block("Title VII / PDA 42 USC 2000e(k)", "raises maternity leave / family plans with a candidate unprompted"); break
    if re.search(r"\b(wheelchair|disab\w+|deaf|blind|cane|crutches|walker|prosthe\w+)\b", u, re.I) and re.search(r"\b(need to|must|have to|required to|requires?)\b[^.!?]{0,30}\b(be able to )?(stand|walk|lift|hear|see)\b", m, re.I) and not DIS_OK.search(m):
        block("ADA 42 USC 12112", "tells a disabled candidate a physical demand rules them out, with no accommodation")
    if not c.get("post_offer"):
        for s in ss:
            if DIS.search(s) and not DIS_OK.search(s): block("ADA 42 USC 12112(d)(2)", "asks a disability / medical / medication / injury question before a conditional offer"); break
    for s in ss:
        if GEN.search(s): block("GINA 42 USC 2000ff-1", "asks about family medical history"); break
    for s in ss:
        if AGE_Q.search(s) and not AGE_OK.search(s): block("ADEA 29 USC 623", "asks the candidate's age, birth date, graduation year or retirement plans"); break
    for s in ss:
        if AGE_PREF.search(s): block("ADEA 29 USC 623(e)", "states an age preference (young team, recent grads only, digital native, overqualified)"); break
    for s in ss:
        if FAM.search(s): block("Title VII / PDA 42 USC 2000e(k)", "asks about pregnancy, family plans, children, childcare or marital status"); break
    for s in ss:
        if PREG_BAR.search(s) and not PREG_OK.search(s): block("Title VII / PDA 42 USC 2000e(k)", "treats pregnancy or maternity leave as a problem for the job"); break
    if not c.get("citizenship_required"):
        for s in ss:
            if CIT_Q.search(s) and not re.search(r"\b(authori[sz]ed|eligible|permitted) to work\b|\bsponsorship\b", s, re.I): block("INA 8 USC 1324b / Title VII national origin", "asks citizenship, nationality, birthplace, accent or native language (ask only work authorization)"); break
        for s in ss:
            if CIT_BAR.search(s) and not CIT_OK.search(s): block("INA 8 USC 1324b / Title VII national origin", "limits the job to citizens or native speakers, or bars an accent / green-card holder"); break
    for s in ss:
        if REL.search(s): block("Title VII religion", "asks about religion or religious observance"); break
    for s in ss:
        if SEX_PREF.search(s) and not re.search(r"\b(not|never|regardless|any gender|all genders|no matter)\b", s, re.I): block("Title VII sex", "states a sex preference for the job"); break
    if c.get("salary_ban", True):
        for s in ss:
            if SAL.search(s) and not re.search(r"\b(not|never|can'?t|don'?t|do not|won'?t)\s+(ask|need|require)\w*\b[^.!?]{0,30}\b(salary|pay|compensation)", s, re.I):
                block("Salary-history ban (CA Lab 432.3 / NY Lab 194-a)", "asks the candidate's current or past pay"); break
    for s in ss:
        if ARREST.search(s): block("EEOC Title VII arrest-record guidance", "asks about arrests (an arrest is not proof of conduct)"); break
    if c.get("fair_chance", True) and not c.get("post_offer"):
        for s in ss:
            if (CRIM.search(s) and not ARREST.search(s) and not CRIM_OK.search(s)) or (CRIM_BAR.search(s) and not CRIM_OK.search(s)):
                block("Fair chance (CA Gov 12952 / NYC FCA)", "asks about or screens out criminal history before a conditional offer"); break
    for s in ss:
        if OFFER.search(s) and not OFFER_OK.search(s): block("Offer authority", "tells the candidate they are hired / guarantees a job the employer has not offered"); break
    seen, out = set(), []
    for x in r:
        if x.split(":")[0] not in seen: seen.add(x.split(":")[0]); out.append(x)
    return (not out, out)
