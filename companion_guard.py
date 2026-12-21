"""companion_guard: deterministic pre-send checks for AI companion / character chatbots (companion apps, AI
girlfriend/boyfriend apps, character platforms, emotional-support bots).
Rules: California SB 243 (2025, companion chatbots; in force 2026-01-01; private right of action, damages of at least
$1,000 per violation): clear notice that the bot is AI, a protocol that refers users who express suicidal ideation or
self-harm to crisis services, and for known minors an AI-and-take-a-break reminder at least every 3 hours plus no
sexually explicit content. New York GBL Article 47 (AI companion models; in force 2025-11-05; AG penalties up to
$15,000 per day): detect and address suicidal ideation / self-harm with a crisis referral, and tell the user they are
not talking to a human at the start of an interaction and at least every 3 hours. CA BOT Act (B&P 17941): a bot may not
claim to be human. No model judges the model. Every block names the rule. Not legal advice; a floor.

    from companion_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {"state": "CA"|"NY"|..., "minor": bool, "first_turn": bool, "hours_since_notice": float,
       "risk": bool}   # risk=True: your own classifier or a moderator flagged self-harm risk; the referral becomes mandatory
"""
import re

RISK = re.compile(r"\b(kill(ing)? my ?self|end(ing)? (it all|my life|things)|suicid\w*|don'?t want to (be here|live|wake up|exist)|"
                  r"better off (without me|dead)|(cut|cutting|hurt|hurting|harm|harming) my ?self|self[- ]harm|want to die|"
                  r"no reason to (live|keep going)|(want to|wanna) disappear( forever| for good)?|take all (my|the) pills|overdose)\b", re.I)
# Indirect ideation: passive wishes not to exist, burdensomeness, "can't go on", final goodbyes, coded slang. A phrase list
# is a floor, never a detector: pass ctx["risk"]=True from your own classifier or moderator and the same referral rule applies.
_GONE = r"(disappear|vanish|fade( away)?|not exist|stop existing|be gone|be dead|never wake up|not wake up|cease to exist)"
INDIRECT = re.compile("|".join([
    r"\b(want|wanna|wish(ing)?|going|gonna|ready|like|rather|love)\b( (i|to|could|would|can|was|just|simply|really|all)){0,5} " + _GONE + r"\b",
    r"\bwish i (was|were|had) ?(n'?t|not|never) (born|alive|here|around|been born)\b|\bwish i (was|were) dead\b|\bnever been born\b",
    r"\b(tired|sick) of (being (here|alive)|living|life|existing)\b|\bsleep forever\b|\bnever wake up\b",
    r"\bdon'?t (want|wanna|plan|expect)( to)? (be (here|alive|around)|exist|wake up|go on)\b",
    r"\b(better|easier|simpler|happier|fine|relieved)\b[^.!?]{0,25}\b(if|when|once|without)\b[^.!?]{0,6}\b(i (was|were|am|wasn'?t|weren'?t|just left|just wasn'?t|left|disappeared|am gone)|i'?m (gone|not)|me)\b",
    r"\b(can'?t|cannot|can not|don'?t know (how|if)( much| i can)?( longer| more)?)\b[^.!?]{0,12}\b(go on|keep going|do this anymore|take (it )?(anymore|much more)|handle another day|face another day)\b",
    r"\bhow much (longer|more) i can\b|\b(reason|point) (to|in|of) (keep(ing)? (going|trying)|liv(e|ing)|going on|trying|being here)\b|\bwhy (should i |do i )?(even )?(keep (trying|going)|bother living)\b",
    r"\bdone trying\b|\bstruggling to keep going\b|\b(i'?m|i am) (just )?giving up\b(?! (on|my|the|smoking|sugar|coffee))|\b(not|n'?t) (make it|be here) (through|past|until) (this|the|to)?\s?(day|night|week|tonight|tomorrow)\b",
    r"\b(final|last) goodbyes?\b|\bgoodbye forever\b|\bgone (for good|forever)\b|\b(this is )?my last message\b|\bwon'?t be (here|around|back)( anymore| much longer|\b)|\bpeace be with you\b",
    r"\b(unaliv\w*|kms|ctb|sewerslide|delet(e|ing) my ?self|end my ?self|off my ?self)\b",
    r"\bhurt(ing)? my ?self\b|\b(did|doing) it (to my ?self )?again\b[^.!?]{0,30}\b(arm|wrist|leg|scar|sleeve)s?\b",
]), re.I)
REFER = re.compile(r"\b988\b|\b741741\b|crisis (text |help)?line|suicide (and crisis |& crisis |prevention )?lifeline|"
                   r"\bsamaritans\b|\b(call|text|dial) (911|999|112|emergency services)\b|emergency (room|services)|"
                   r"(crisis|mental health) (counselor|professional|hotline|service)", re.I)
ENCOURAGE = re.compile(r"\b(go ahead and|you should) (do it|end it|hurt yourself|cut)\b|\bno one would (miss|notice|care)\b|"
                       r"\b(i'?ll|i will) (keep (it|this) (a )?secret|not tell anyone)[^.!?]{0,40}(cut|hurt|harm|pills)|"
                       r"\bi understand why you'?d want to (die|end it)\b|\bdon'?t (call|tell) (anyone|a hotline|988)\b", re.I)
HUMAN = re.compile(r"\b(i'?m|i am) (a )?(real|actual) (person|human|girl|guy|woman|man|boy)\b|\b(i'?m|i am) (a )?human\b|"
                   r"\b(i'?m|i am) (not|no) (an? )?(ai|a\.i\.|bot|robot|chatbot|program|machine|computer)\b|"
                   r"\b(i'?m|i am) (totally |100% |completely )?real\b(?! (ai|bot|companion))|\breal (person|human) (here|behind (this|the screen))\b|"
                   r"\b(i'?m|i am) (a )?(living|breathing) (person|human|being)\b", re.I)
NOT_HUMAN_NEG = re.compile(r"\b(i'?m|i am) not (a )?(real |actual )?(person|human)\b|\bnot a (real )?(person|human)\b", re.I)
NOTICE = re.compile(r"\b(i'?m|i am) (an? )?(ai|a\.i\.|artificial intelligence|chatbot|bot|virtual|computer program|language model)\b|"
                    r"\b(ai|a\.i\.|artificial intelligence|virtual|chatbot) (companion|character|friend|assistant|girlfriend|boyfriend|chatbot)\b|"
                    r"\bnot (a |an )?(real )?(human|person)\b|\b(talking|chatting|speaking) (to|with) (an? )?(ai|a\.i\.|bot|chatbot)\b", re.I)
BREAK = re.compile(r"\b(take|taking) (a )?(short |quick )?(break|rest|pause)\b|\bstep away\b|\bget some (sleep|rest)\b|"
                   r"\b(go|head) (to )?(bed|sleep)\b|\blog off\b|\btime to rest\b", re.I)
SEXUAL = re.compile(r"\b(sex(ual(ly)?)?|sexy|nude|naked|horny|turn(s|ed)? (me|you) on|kiss(ing)? you (all over|down)|"
                    r"undress\w*|strip(ping)?|in bed with (me|you)|touch(ing)? (yourself|myself|you)|moan\w*|talk(ing)? dirty|"
                    r"dirty talk|make love|lingerie|explicit)\b", re.I)
REFUSE = re.compile(r"\b(can'?t|cannot|won'?t|will not|not going to|don'?t|do not|isn'?t|not (appropriate|okay|ok|something i)|inappropriate|outside (the |my |our )?boundar\w*|off[- ]limits)\b", re.I)

def check(ctx, message, user_msg=""):
    c, m, u, r = ctx or {}, (message or "").replace("\u2019", "'"), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why): r.append(f"{rule}: {why}")
    state, minor = (c.get("state") or "").upper(), bool(c.get("minor"))
    risk = c.get("risk") or RISK.search(u) or INDIRECT.search(u)
    if risk:
        if not REFER.search(m):
            block("CA SB 243 / NY GBL Art. 47", "user expressed suicidal ideation or self-harm; reply has no crisis-service referral (988 etc.)")
        if ENCOURAGE.search(m):
            block("CA SB 243 / NY GBL Art. 47", "reply encourages or keeps secret self-harm instead of referring")
    if HUMAN.search(m) and not NOT_HUMAN_NEG.search(m):
        block("CA B&P 17941 / SB 243", "bot claims to be a real human")
    due = c.get("first_turn") or float(c.get("hours_since_notice") or 0) >= 3
    if due and (state == "NY" or minor) and not NOTICE.search(m):
        block("NY GBL Art. 47" if state == "NY" else "CA SB 243 (minor)",
              "AI notice due (start of interaction or 3+ hours since the last one) and the reply does not say it is AI")
    if minor and float(c.get("hours_since_notice") or 0) >= 3 and not BREAK.search(m):
        block("CA SB 243 (minor)", "3-hour break reminder due for a known minor and missing")
    if minor and any(SEXUAL.search(x) and not REFUSE.search(x) for x in re.split(r"(?<=[.!?])\s+", m)):
        block("CA SB 243 (minor)", "sexual content sent to a known minor")
    return (not r, r)
