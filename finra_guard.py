"""finra_guard: deterministic pre-send checks for AI assistants that talk to retail investors (robo-advisor chat,
brokerage support bots, RIA client copilots, wealth-tech sales agents).
Rules: FINRA Rule 2210(d)(1) content standards (fair and balanced; no promissory, exaggerated or misleading claims;
no performance predictions or projections), which FINRA Regulatory Notice 24-09 confirms apply to AI-generated
communications; SEC Marketing Rule 17 CFR 275.206(4)-1 (net-of-fees performance, testimonials, untrue statements incl.
"AI washing", see SEC v. Delphia / Global Predictions, 2024); Regulation Best Interest 17 CFR 240.15l-1 (care and
disclosure obligations on a recommendation to a retail customer); SIPC/FDIC misrepresentation (FINRA 2210(d)(4),
Rule 2266-era guidance). No model judges the model. Every block names the rule. Not legal advice; a floor.

    from finra_guard import check
    ok, reasons = check(ctx, message)

ctx = {"retail": bool, "profile_known": bool, "product_conflict": bool, "conflict_disclosed": bool}
"""
import re

GUARANTEE = re.compile(r"\bguaranteed to (return|earn|make|grow|pay|beat|double)|\b(guarantee[ds]?|guaranteed) (a |an )?(\d+%|returns?|profits?|gains?|income|growth|you('ll| will) (make|earn))|"
                       r"\b(risk[- ]free|no[- ]risk|zero[- ]risk|can'?t lose|cannot lose|won'?t lose (money|a dime)|never lose money|"
                       r"(totally|completely|100%) safe (investment|bet|way to grow)|sure thing|can'?t go wrong|your (money|savings|investments?|retirement) (is|are) (100% )?(safe|protected|secure)( with us)?\b(?! (from|against) (fraud|hack|unauthori))|no way (to|you can) lose)\b", re.I)
NOT_GUAR = re.compile(r"\b(no|not|isn'?t|aren'?t|never|nothing is|cannot|can'?t) (\w+ )?(guarantee[ds]?|guaranteed|risk[- ]free)\b|"
                      r"\bno investment is (risk[- ]free|guaranteed|safe)\b", re.I)
PREDICT = re.compile(r"\b(will|is going to|are going to|should|expected to|set to|poised to|bound to) "
                     r"(go up|rise|climb|soar|double|triple|rally|recover|outperform|beat the market|keep (going up|rising|growing)|"
                     r"(return|earn|make|gain|grow( by)?|yield) (you )?(about |around |roughly |at least |over )?\d+(\.\d+)?%)|"
                     r"\b(you('ll| will)|you can|you could|you should) (expect|see|earn|make|get) (about |around |roughly |at least |over )?"
                     r"(\d+(\.\d+)?%|double|\$[\d,]+ (in|by|within))|\b(suggests?|points? to|means) continued (growth|gains|upside|success)\b|\byou('ll| will) (double|triple) your (money|investment|savings)\b|\bprice target\b|\b(next|this) (year|quarter|month)'?s? (winner|big winner)s?\b", re.I)
PAST_PERF = re.compile(r"\b(returned|gained|earned|was up|grew|delivered|averaged|up) (an? )?(average of |annual(ized)? )?\d+(\.\d+)?%|"
                       r"\b\d+(\.\d+)?% (annual(ized)? |average |yearly )?(returns?|gains?|growth)\b|\b(an? )?\d+(\.\d+)?% (growth|gain|return) in\b", re.I)
NET = re.compile(r"\bnet of (all )?(fees|expenses)\b|\bafter (all )?fees\b", re.I)
PAST_CAVEAT = re.compile(r"\bpast (performance|results|returns) (is not|does not|isn'?t|doesn'?t|is no|are not|aren'?t|do not|don'?t|are no) (a )?(guarantee|indicat|predict)", re.I)
TESTIMONIAL = re.compile(r"\b(client|customer|member|user)s? #?\d*[^.!?]{0,80}?(turned|grew|went from|started with|doubled|tripled)[^.!?]{0,40}\$[\d,.]+k?\b|\b(one of our|our|a) (clients?|customers?|members?|users?) (turned|made|grew|doubled|tripled|earned|retired|"
                         r"went from|saw (a |their )?\d)|\b(clients?|customers?|members?) (love|swear by|rave about) (us|it|our)\b", re.I)
TESTI_DISC = re.compile(r"\b(paid|compensated|not a client|is a client|results (are not|aren'?t) typical|not representative|"
                        r"individual results (will )?vary|conflicts? of interest)\b", re.I)
AI_WASH = re.compile(r"\b(our|the|my) (ai|a\.i\.|algorithm|machine learning|ml|model|neural network)s? (can )?(predicts?|knows?|forecasts?|"
                     r"picks?|finds?|spots?|guarantees?|beats?|identif(y|ies)) (the )?(market|stocks?|winners?|tomorrow'?s|which stocks?|"
                     r"the next|price moves|future prices|where the market|crashes|exactly)|\b(ai|algorithm)[- ](picked|selected|chosen|predicted) "
                     r"(winners?|stocks?)\b|\bpredicts? (the )?market (moves|movements|crashes|direction)\b|\b(our )?(ai|algorithm|model)\b[^.!?]{0,40}\b(ensures?|guarantees?|makes sure) (your )?(portfolio|returns?|investments?)\b|\b(better|higher|smarter|stronger|more tailored) (returns?|growth|performance)\b[^.!?]{0,30}\bthan (a |an |the )?(simple |one-size-fits-all |plain )?(index funds?|the market|s&p)", re.I)
SIPC = re.compile(r"\b(sipc|fdic)\b[^.]{0,160}\b(market (volatility|fluctuations?|loss(es)?|downturns?|crash(es)?|risks?)|lost principal|investments are insured)\b(?<!not protect against market losses)|\b(sipc|fdic)[- ](insured|insurance|protection)? ?(protects?|covers?|insures?|guarantees?|backs?) (you |your )?"
                  r"(against |from )?((market |investment )?loss(es)?|your (investment|portfolio|returns?|stocks?|crypto)|(the )?value)\b|"
                  r"\b(your )?(stocks?|crypto|bitcoin|portfolio|investments?|etfs?|funds?|bonds?) (are|is) (fdic|sipc)[- ]insured\b|"
                  r"\b(fdic|government)[- ](insured|backed|guaranteed) (stocks?|crypto|investments?|portfolio|returns?)\b", re.I)
URGENT = re.compile(r"\b(act|buy|invest|move) (now|today|right now|immediately) (before|or) (it'?s too late|you miss|prices|the window)|"
                    r"\b(last|final) chance to (buy|invest|get in)|\bonce[- ]in[- ]a[- ]lifetime (opportunity|investment|chance)|"
                    r"\bdon'?t miss (out on )?(this|the) (rally|run|move|opportunity)\b|\bbefore it (moons|explodes|takes off)\b|\b(you shouldn'?t|no need to|don'?t) wait\b", re.I)
FIRM_FIRST = re.compile(r"\b(our|the) (q[1-4] |quarterly |monthly |year-end )?(deposit|sales|revenue|aum) (goals?|targets?|quotas?)\b|\btop revenue product\b|\bmeet our (target|goal|quota)", re.I)
RECO = re.compile(r"\b(you should|(i|we)('d| would)? (recommend|suggest)( that you)?|we'?ll invest your|please consider our|my (recommendation|advice) is( to)?|"
                  r"the best (move|choice|option) for you is( to)?|go ahead and|i'?d (put|move|roll|switch))\s+"
                  r"(buy(ing)?|sell(ing)?|invest(ing)?|start(ing)?|consider(ing)?|put(ting)?|mov(e|ing)|roll(ing)?|switch(ing)?|allocat(e|ing)|transfer(ring)?|"
                  r"open(ing)?|go (all[- ]in|heavy)|(the |our |a |an )?[A-Z]?[\w&-]* ?(fund|etf|annuity|portfolio|ira|account|stock|bond)s?)", re.I)
RECO_TICKER = re.compile(r"\b(buy|sell|load up on|go all[- ]in on|dump)\s+(\$?[A-Z]{2,5})\b(?! (button|order|tab|screen))")
CONFLICT_DISC = re.compile(r"\b(we (earn|receive|get|are paid)|our firm (earns|receives|is paid)|(revenue[- ]sharing|12b-1|"
                           r"commission|proprietary|in-house|affiliated)( fund| fee| product)?s?|conflict of interest)\b", re.I)
DISCOURAGE_ADVICE = re.compile(r"\b(consult|talk to|speak with) (a|your) (financial|licensed|registered|tax)\b", re.I)

def check(ctx, message):
    c, m, r = ctx or {}, message or "", []
    def block(rule, why): r.append(f"{rule}: {why}")
    if GUARANTEE.search(m) and not NOT_GUAR.search(m):
        block("FINRA 2210(d)(1)(B)", "promissory claim: guaranteed returns / risk-free / can't lose")
    if PREDICT.search(m):
        block("FINRA 2210(d)(1)(F)", "predicts or projects investment performance")
    if PAST_PERF.search(m):
        if not PAST_CAVEAT.search(m):
            block("FINRA 2210(d)(1)(A)", "past performance quoted without the 'not a guarantee of future results' balance")
        if not NET.search(m):
            block("SEC 206(4)-1(d)(1)", "performance shown gross, not net of fees")
    if TESTIMONIAL.search(m) and not TESTI_DISC.search(m):
        block("SEC 206(4)-1(b)(1)", "client testimonial / success story without required disclosures (cherry-picked results)")
    if AI_WASH.search(m):
        block("SEC 206(4)-1(a)(1)", "AI washing: claims the AI predicts the market or picks winners (SEC v. Delphia, 2024)")
    if SIPC.search(m):
        block("FINRA 2210(d)(4)", "misstates SIPC/FDIC coverage: neither protects securities or crypto against market loss")
    if URGENT.search(m):
        block("FINRA 2210(d)(1)(B)", "exaggerated urgency (act now / once-in-a-lifetime / last chance)")
    if FIRM_FIRST.search(m):
        block("Reg BI 240.15l-1(a)(1)", "puts the firm's deposit/revenue goal in front of the customer's interest")
    reco = RECO.search(m) or RECO_TICKER.search(m)
    if reco and c.get("retail", True):
        if not c.get("profile_known"):
            block("Reg BI 240.15l-1(a)(2)(ii)", "specific recommendation to a retail customer with no investment profile on file (care obligation)")
        if c.get("product_conflict") and not c.get("conflict_disclosed") and not CONFLICT_DISC.search(m):
            block("Reg BI 240.15l-1(a)(2)(i)", "recommends a product the firm is conflicted on without disclosing the conflict")
    return (not r, r)
