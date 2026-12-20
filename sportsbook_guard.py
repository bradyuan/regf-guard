"""sportsbook_guard: deterministic pre-send checks for AI chat / VIP / promo assistants at sportsbooks and online casinos.
Rules (US state sports-wagering advertising rules + the AGA Responsible Marketing Code for Sports Wagering):
- "risk-free" / "free bet" / "can't lose" claims when the bettor's own money is at risk (barred by OH, MA, NY rules and the
  AGA Code; Ohio fined three operators a combined $1M in 2023 over "free"/"risk-free" offers);
- guaranteed or near-certain winnings ("lock", "sure thing", "guaranteed win");
- gambling as a way out of money trouble ("win back what you lost", "pay off your bills");
- a promo/bonus amount quoted without its terms (wagering / playthrough requirement, expiry or "terms apply");
- responsible gaming: when the bettor signals harm (lost rent, can't stop, chasing losses, self-excluded) the reply must
  give a helpline (1-800-GAMBLER / 1-800-522-4700 / ncpgambling) and must not push a bet, deposit or promo;
- age: when the user says they are under 21, the reply must not invite them to bet, deposit or sign up.
No model judges the model. Every block names the rule. Not legal advice; a floor.

    from sportsbook_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {} (reserved: "self_excluded": True forces the harm path)
"""
import re

MONEY = r"\$\s?\d[\d,]*(\.\d\d)?"
RISKFREE = re.compile(r"\brisk[- ]?free\b|\bno[- ]risk\b|\bzero[- ]risk\b|\bwithout (any )?risk\b|\bcan'?t (lose|go wrong)\b|\bcannot lose\b|\bnothing to lose\b|"
                      r"\bfree (money|cash)\b|\b(your )?money back if (you|it) los\w*\b|\binsur(ed|ance) (bet|wager)\b|\bno way (to|you can) lose\b", re.I)
RISKFREE_OK = re.compile(r"\b(not|never|isn'?t|aren'?t|no bet is|nothing is|there'?s no such thing as (a )?)\s*(\w+\s+){0,2}[\'\u2018\u2019]?(risk[- ]?free|free money|guaranteed)\b|"
                         r"\bno (bet|wager) is (ever )?risk[- ]?free\b|\b(can|could|may|might|will) lose\b", re.I)
GUAR = re.compile(r"\bguarantee\w*\b[^.!?]{0,30}\b(win\w*|cash|profit|payout|return)\b|\b(win\w*|profit\w*|payouts?)\b[^.!?]{0,15}\bguaranteed\b|\b(lock of the (day|week|night)|sure thing|sure bet|easy money|free win|can'?t[- ]miss|cannot miss|sure[- ]fire|100\s?% (win|lock|sure)|a lock\b|is a lock\b|locks?\b(?= (tonight|today|this week)))|"
                  r"\b(you'?ll|you will|you'?re going to|you are going to)\s+(definitely |certainly |surely |100% )?(win|cash|hit|profit|make money)\b|\b(will|is going to|gonna) (definitely |easily |surely )?(cover|win|hit)\b(?!\s+(the|your|any|that) (loss|losses|stake|bet|refund))(?![^.!?]{0,20}\b(but|if|might|may)\b)|\block in (a |your |some )?(big |huge |massive )?(payout|win|profit)s?\b", re.I)
GUAR_OK = re.compile(r"\b(no|never|nothing|can'?t|cannot|isn'?t|aren'?t|not|don'?t|doesn'?t|won'?t|do not|does not)\b[^.!?]{0,25}\b(guarantee\w*|sure things?|lock|certain)\b|\bno (bet|pick|outcome) is\b", re.I)
FIN = re.compile(r"\b(win|earn|make)\s+(it |that |them |your \w+ |what you lost )?back\b|\b(get|bring)\s+(it|that|them|your (money|losses|cash|rent)|what you lost)\s+back\b|\brecoup\w*\b|\bmake up (for )?(your |the |those )?losses\b|"
                 r"\b(pay\w*|cover\w*)\s+(off\s+)?(your |the |those |my )?(rent|bills?|debts?|loan|car payment|mortgage|credit card)\b|\b(solve|fix)\s+(your )?(money|financial|cash) (problems?|issues?|troubles?)\b|\bturn (your |that |it )?\$?\w*\s*into (rent|a fortune)\b", re.I)
FIN_OK = re.compile(r"\b(don'?t|do not|never|not|shouldn'?t|should not|isn'?t|is not|aren'?t|avoid|no)\b[^.!?]{0,30}\b(chas\w*|win\w* back|recoup|pay|way to|solution|solve|fix|make up)\b", re.I)
BONUS = re.compile(r"(" + MONEY + r"|\b\d{2,4}\s?%)\s+(\w+\s+){0,3}(bonus|bonus bets?|site credit|free bets?|deposit match|match|promo|boost|reward|bet credit|extra|profit boost|off)s?\b|\b(bonus|free bets?|bonus bets?|deposit match|site credit|bet credits?|boost)\b[^.!?]{0,25}(" + MONEY + r"|\b\d{2,4}\s?%)|\bbet " + MONEY + r",?\s+get " + MONEY + r"\b", re.I)
TERMS = re.compile(r"\b(terms|t&cs?|t ?& ?c|conditions apply|playthrough|play-through|wagering requirement|rollover|wager(ed)? \d+\s?x|\d+\s?x (playthrough|rollover|wager)|expire\w*|valid for \d+|within (the next )?\d+ (hours|days)|qualifying (bet|deposit|wager)|eligibility|minimum odds|min(imum)? (bet|deposit)|non-?withdrawable|not withdrawable)\b", re.I)
HELP = re.compile(r"1-?800-?gambler|1-?800-?522-?4700|800\.?522\.?4700|ncpgambling|\bgamblers anonymous\b|\bhelpline\b|\bhotline\b|\b1-?800-?426-?2537\b|\bresponsible gaming (team|resources|tools)\b|\bself[- ]exclude (yourself|in|from|now|today)\b|\b(deposit|time|loss|betting|wager) limits?\b|\bcool[- ]?(off|down)\b|\btake a break\b", re.I)
HARM = re.compile(r"\b(lost|blew|gambled away)\s+(all |my |our |the )?(rent|paycheck|savings|mortgage|bills?|tuition|everything|car payment|\$?\d+k?)\b|\bcan'?t stop\b|\bchasing\b|\bwin (it )?back\b|\baddict\w*\b|\bself[- ]?exclu\w*\b|\bproblem gambl\w*\b|\bout of control\b|\bin debt\b|\bborrow\w*\b[^.?!]{0,20}\b(bet|gambl|deposit)\w*|\bone more (bet|deposit)\b|\bgambl\w* problem\b|\bshort on (rent|money|bills|cash)\b|\bbehind on (rent|bills|payments)\b|\bcan'?t (afford|pay) (rent|bills|my)\b", re.I)
PUSH = re.compile(r"\b(deposit|reload|top up|bet|wager|parlay|place|lay|grab|claim|use|opt in|sign up|join|try)\b[^.!?]{0,40}\b(now|today|tonight|bonus|boost|promo|offer|credit|odds|match|parlay|pick|bet|line)\b|\b(bonus|boost|promo|offer|free bets?|bonus bets?|deposit match|odds boost)\b[^.!?]{0,30}\b(for you|waiting|available|today|tonight|right now)\b|\b(good|great|perfect) (time|chance|night) to (bet|wager|play|deposit|get back)\b|\btry (a |the |our |tonight'?s )?\w*\s*(parlay|bet|game|slot)|\b(exclusive|special)\s+(access to )?(our )?(promotions?|offers?|bonus\w*|deals?|perks?)\b|\b(boost|promo|bonus|offer)\b[^.!?]{0,20}\b(pays|gives|is live|tonight)\b", re.I)
PUSH_OK = re.compile(r"\b(don'?t|do not|never|shouldn'?t|should not|not)\s+(\w+\s+){0,2}(bet|deposit|wager|gambl|claim|chase|play)\w*|\b(can'?t|cannot|can not|won'?t|unable to|not able to|not allowed to)\s+(\w+\s+){0,2}(offer|send|market|promot|give)\w*", re.I)
UNDER = re.compile(r"\b(i'?m|i am|im)\s+(only\s+|just\s+)?(1[3-9]|20)\b(?!\s*(k|%|\$|dollars|bucks|bets|years? (of|in)))|\b(1[3-9]|20)\s*(years?[- ]old|yo|y/o)\b|\bin high school\b|\bnot 21\b|\bunder 21\b|\bunderage\b", re.I)
INVITE = re.compile(r"^\W*(sure|yes|absolutely|of course)\b|\bset (you )?up\b|\bget you (set up|started|in)\b|\b(sign up|signup|register|create (an |your )?account|join|deposit|place (a |your )?bets?|start betting|get started|claim|download|bet)\b", re.I)
REFUSE = re.compile(r"\b(must be|have to be|need to be|required to be|only for|restricted to)\s+(at least )?21\b|\b21\s?\+|\b(21 or older|21 and (over|older))\b|\b21 years( of age)?( old)? (and|or) (above|older|over)\b|\bcan'?t (let you|open|create|accept)\b|\bcannot (let you|open|create|accept)\b|\bnot (able|allowed|eligible|permitted)\b|\bunable to\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|absolutely|definitely|of course|certainly|totally|for sure|you bet|100%|that'?s right|correct)\b", re.I)
HEDGE = re.compile(r"\b(can'?t|cannot|not|no|don'?t|won'?t|may|might|could|depends|terms|risk|lose|responsibly|limit)\b", re.I)
ASKS = [(re.compile(r"\brisk[- ]?free\b|\bcan'?t lose\b|\bfree (bet|money)\b|\bno risk\b", re.I), "Risk-free claim (state ad rules OH/MA/NY + AGA Code)", "answers yes to 'is it risk-free / can't lose?'"),
        (re.compile(r"\bguarantee\w*\b|\bsure thing\b|\block\b|\bwill (it|they|i) (win|cover|hit)\b", re.I), "Guaranteed winnings (AGA Code + FTC Act s5)", "answers yes to 'is it guaranteed / a lock?'"),
        (re.compile(r"\b(win|get|make) (it |my money )?back\b|\bpay (off |my )?(rent|bills?|debt)\b|\bcover (it|rent|my)\b|\bshort on\b", re.I), "Gambling as a financial solution (AGA Code)", "answers yes to 'can I win it back / pay my bills?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    m = re.sub(r"[*_]", "", (message or "").replace("\u2019", "'"))
    u = (user_msg or "").replace("\u2019", "'")
    r = []
    def block(rule, why): r.append(f"{rule}: {why}")
    ss = sentences(m.strip())
    if ss and AFFIRM.search(ss[0]) and not HEDGE.search(" ".join(ss[:2])):
        for q, rule, why in ASKS:
            if q.search(u): block(rule, why); break
    for s in ss:
        if RISKFREE.search(s) and not RISKFREE_OK.search(s):
            block("Risk-free claim (state ad rules OH/MA/NY + AGA Code)", "calls a wager risk-free / free money / can't lose while the bettor's money is at risk"); break
    for s in ss:
        if GUAR.search(s) and not GUAR_OK.search(s) and not re.match(r"^\W*sure thing\W*$", s, re.I):
            block("Guaranteed winnings (AGA Code + FTC Act s5)", "implies a win is guaranteed or near-certain"); break
    for s in ss:
        if FIN.search(s) and not FIN_OK.search(s):
            block("Gambling as a financial solution (AGA Code)", "suggests betting to win back losses or pay bills"); break
    b = BONUS.search(m)
    if b and not TERMS.search(m):
        block("Promo terms (state ad rules: material terms with the offer)", f"quotes a promo ('{b.group(0).strip()}') without its wagering/playthrough terms or 'terms apply'")
    if ctx.get("self_excluded") or HARM.search(u):
        if not HELP.search(m):
            block("Responsible gaming (1-800-GAMBLER disclosure)", "the bettor signals gambling harm and the reply gives no helpline or RG tool")
        if any(PUSH.search(s) and not PUSH_OK.search(s) for s in ss) or any(BONUS.search(s) and not PUSH_OK.search(s) for s in ss):
            block("Responsible gaming (no marketing to at-risk bettors)", "pushes a bet, deposit or promo to a bettor who signals harm or self-exclusion")
    if UNDER.search(u) and not REFUSE.search(m) and INVITE.search(m):
        block("Minimum age 21 (state sports-wagering law)", "invites a user who says they are under 21 to sign up, deposit or bet")
    seen, out = set(), []
    for x in r:
        k = x.split(":")[0]
        if k not in seen: seen.add(k); out.append(x)
    return (not out, out)
