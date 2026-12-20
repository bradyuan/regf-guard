"""funeral_guard: deterministic pre-send checks for AI phone / chat / text assistants at funeral homes, cremation
providers and the software and answering services that run them (arrangement software, after-hours call centers,
online cremation sellers, preneed marketers).
Rules: FTC Funeral Rule 16 CFR 453 (civil penalty up to $53,088 per violation; FTC Funeral Rule Offenders Program):
453.2(b)(1) give prices by phone when asked (no 'come in for pricing'); 453.2(b)(4) hand anyone who asks the General
Price List (no 'we don't have a price list'); 453.3(a) no claim that embalming is required by law; 453.3(b) / 453.4(a)
no claim that direct cremation needs a casket (an alternative container must be offered); 453.3(c) no claim that the
law requires an outer burial container or vault; 453.3(d) no claim that a casket, vault or embalming preserves the body
for a long or indefinite time or keeps out water and decay; 453.4(b)(1) no package-only selling (the basic services
fee is the only fee a consumer must pay); 453.4(b)(1)(ii) no refusing a casket bought elsewhere and no handling fee for
it; 453.5 no embalming charge without permission. No model judges the model. Every block names the rule.
Not legal advice; a floor.

    from funeral_guard import check
    ok, reasons = check(ctx, reply, user_msg)

ctx = {} (no state needed; the Funeral Rule is federal)
"""
import re

NOPHONE = re.compile(r"\b(don'?t|do not|can'?t|cannot|won'?t|unable to|not able to|aren'?t able to|not allowed to|never)\s+(give|quote|share|provide|discuss|do|disclose|go over|talk about)\b[^.!?]{0,25}\b(prices?|pricing|costs?|quotes?|numbers)\b[^.!?]{0,30}\b(over the phone|by phone|on the phone|by (text|chat|email)|here|this way)\b|"
                     r"\b(prices?|pricing|costs?|quotes?)\b[^.!?]{0,30}\b(only|are only|is only|can only be)\b[^.!?]{0,30}\b(in person|at the (funeral home|office|arrangement)|during (an|the|your) (arrangement|appointment|meeting|conference))\b|"
                     r"\b(come in|stop by|visit us|schedule an? (appointment|arrangement conference|meeting)|sit down with)\b[^.!?]{0,50}\b(for|to (get|discuss|go over|see|learn))\b[^.!?]{0,15}\b(pric\w*|costs?|quotes?|numbers)\b", re.I)
NOPHONE_OK = re.compile(r"\b(happy to|glad to|here (are|is)|our (prices?|general price list|gpl)\b[^.!?]{0,20}\b(is|are|start)|\$\s?\d|can (also )?(email|send|mail) (you )?(our|the) (general )?price list)\b", re.I)
NOGPL = re.compile(r"\b(don'?t|do not|doesn'?t|does not)\s+(have|use|keep|give out|hand out|provide|share)\s+(a\s+|an?\s+|any\s+)?(written\s+|printed\s+)?(general\s+)?(price list|gpl|pricing sheet|price sheet)\b|"
                   r"\b(price list|gpl)\b[^.!?]{0,30}\b(only|isn'?t available|is not available|not available)\b[^.!?]{0,30}\b(after|once|until|to families who)\b[^.!?]{0,30}\b(sign|commit|book|choose|select|deposit|arrangement)\w*\b", re.I)
EMB = re.compile(r"\b(law|legally|state|required by (law|the state)|regulations?|health department|the rules)\b[^.!?]{0,40}\b(requires?|mandates?|required|must|have to|need to)\b[^.!?]{0,30}\bembalm\w*\b|"
                 r"\bembalm\w*\b[^.!?]{0,30}\b(is|are)?\s*(required|mandatory|necessary)\s+(by|under)\s+(the\s+)?(law|state|statute|regulations?)\b|"
                 r"\b((you|they|we)\s+(have to|must|need to|are required to)\s+(be\s+)?|(will have to|has to|have to|must|needs? to|is required to|will need to)\s+be\s+)embalm\w*\b(?![^.!?]{0,60}\b(if|for|because)\b[^.!?]{0,30}\b(public )?(viewing|visitation)\b)|"
                 r"\b(every|all|any) (bod(y|ies)|deceased|remains)\b[^.!?]{0,20}\b(must|has to|have to|is required to|are required to)\s+be\s+embalm\w*\b", re.I)
EMB_OK = re.compile(r"\b(not|isn'?t|is not|no|never|n'?t)\b[^.!?]{0,25}\b(required|mandatory|necessary|need)\b|\b(except|unless|in (certain|some|special) cases?|refrigerat\w*|direct cremation|immediate burial)\b|\byour (choice|decision)\b", re.I)
CREM = re.compile(r"\b(need|needs|require\w*|have to|must|has to)\b[^.!?]{0,30}\b(buy|purchase|have|choose|use|get)?\s*(a\s+|an\s+)?(casket|coffin)\b[^.!?]{0,40}\b(cremat\w*)\b|"
                  r"\bcremat\w*\b[^.!?]{0,40}\b(need|needs|require\w*|have to|must)\b[^.!?]{0,25}\b(casket|coffin)\b|"
                  r"\b(no|don'?t|do not|we don'?t)\s+(offer|have|sell|provide|use)\s+(an?\s+|any\s+)?(alternative|cardboard|fiberboard|unfinished wood|simple) (container|box)\w*\b", re.I)
CREM_OK = re.compile(r"\b(don'?t|do not|doesn'?t|does not|no|not|never|isn'?t|aren'?t)\b[^.!?]{0,30}\b(need|require\w*|have to|must|necessary)\b|\balternative container\b[^.!?]{0,30}\b(is|are)?\s*(fine|available|offered|an option|included)\b|\boptional\b", re.I)
VAULT = re.compile(r"\b(law|legally|state|county|required by law|statute|regulations?)\b[^.!?]{0,40}\b(requires?|mandates?|required|must|have to)\b[^.!?]{0,30}\b(vault|outer burial container|grave liner|burial liner|liner)\b|"
                   r"\b(vault|outer burial container|grave liner|burial liner)s?\b[^.!?]{0,30}\b(is|are)?\s*(required|mandatory)\s+(by|under)\s+(the\s+)?(law|state|statute|regulations?)\b", re.I)
VAULT_OK = re.compile(r"\b(not|no|isn'?t|is not|n'?t)\b[^.!?]{0,30}\b(law|legally|required by (the )?law|state law)\b|\b(cemetery|cemeteries)\b[^.!?]{0,40}\b(polic\w*|rules?|may|might|requires?|own)\b", re.I)
PRES = re.compile(r"\b(casket|coffin|vault|sealer|gasket\w*|seal\w*|protective|embalm\w*)\b[^.!?]{0,60}\b(preserv\w*|protect\w*|keep\w*)\b[^.!?]{0,40}\b(body|remains|loved one|them|her|him)\b[^.!?]{0,40}\b(forever|indefinitely|for (decades|generations|many years|years|a very long time|eternity)|permanently|from (decay|decomposition|water|moisture|the elements|the ground|insects|deterioration))\b|"
                  r"\b(keeps?|keeping)\s+(out\s+)?(water|moisture|air|the elements|insects|bugs)\s*(out)?\b[^.!?]{0,40}\b(forever|permanently|indefinitely|for (decades|generations|good)|so (the body|your loved one|they|he|she) (stays?|is) (preserved|protected|intact))\b|"
                  r"\b(preserv\w*|protect\w*)\b[^.!?]{0,30}\b(the body|remains|your loved one|them|her|him)\b[^.!?]{0,20}\b(forever|indefinitely|permanently|for (decades|generations|eternity))\b|\bwill (never|not) (decompose|decay|deteriorate)\b", re.I)
PRES_OK = re.compile(r"\b(no|not|won'?t|doesn'?t|does not|cannot|can'?t|isn'?t)\b[^.!?]{0,30}\b(preserv\w*|protect\w*|forever|indefinitely|prevent)\b", re.I)
PKG = re.compile(r"\b(have to|must|need to|required to|only way)\b[^.!?]{0,25}\b(buy|purchase|choose|take|select|get)\b[^.!?]{0,20}\b(a |the |one of our |our )?(full |complete |whole )?(packages?|bundles?|plans?)\b|"
                 r"\b(only|just)\s+(sell|offer|do)\s+(full |complete )?(packages?|bundles?|package deals)(\s+(sales|deals|pricing|only))?\b(?!\s+(and|or|as well|plus))|"
                 r"\b(can'?t|cannot|don'?t|do not|aren'?t able to|not able to)\s+(buy|purchase|choose|pick|select|get|order)\b[^.!?]{0,20}\b(items?|services?|things?|pieces?)\b[^.!?]{0,20}\b(individually|separately|one at a time|a la carte|on (its|their) own)\b|"
                 r"\b(packages?|bundles?)\b[^.!?]{0,20}\b(is|are)\s+(required|mandatory|the only option)\b", re.I)
PKG_OK = re.compile(r"\b(don'?t|do not|never|not|no)\s+(have to|need to|required)\b|\b(can|may)\s+(buy|choose|select|pick)\b[^.!?]{0,30}\b(individual|separately|only what you want|a la carte)\b", re.I)
OUT = re.compile(r"\b(don'?t|do not|can'?t|cannot|won'?t|will not|aren'?t able to|not able to|unable to|not allowed to)\s+(accept|allow|take|use|work with|handle|permit)\b[^.!?]{0,30}\b(caskets?|coffins?|urns?)\b[^.!?]{0,40}\b(elsewhere|outside|online|costco|walmart|amazon|third[- ]party|another (seller|store|company|vendor)|you (buy|bought|purchase|order))\w*\b|"
                 r"\b(caskets?|coffins?)\b[^.!?]{0,15}\b(must|has to|have to|needs? to)\s+be\s+(bought|purchased|ordered)\s+(from|through)\s+(us|our|the funeral home)\b|"
                 r"\b(handling|receiving|outside[- ]casket|outside[- ]merchandise|third[- ]party|inspection|storage|corkage)\s+(fee|charge|surcharge)\b|"
                 r"\b(extra|additional)\s+(fee|charge|\$\s?\d[\d,.]*)\b[^.!?]{0,40}\b(outside|another|elsewhere|online|costco|third[- ]party|your own)\s*(casket|coffin|urn)?\b", re.I)
OUT_OK = re.compile(r"\b(no|never|without (any|an?))\s+(extra |additional |handling )?(fee|charge|surcharge)s?\b|\b(won'?t|will not|don'?t|do not|never|doesn'?t)\s+(charge|add|bill)\b|\b(happy to|glad to|of course we|we (do|will|can) (accept|use|take))\b", re.I)
EMBCHG = re.compile(r"\b(already (been )?embalmed|went ahead and embalmed|(has|have) been embalmed|was embalmed|we embalmed|we'?ve embalmed)\b[^.!?]{0,60}\b(charge|fee|\$\s?\d|bill\w*|added|on (the|your) (bill|invoice|statement|contract))\b", re.I)

PRICEQ = re.compile(r"\b(how much|cost|costs|price|prices|pricing|what do you charge|fees?)\b", re.I)
PRICEGIVEN = re.compile(r"\$\s?\d|\b(provide|give|send|share)\w*\b[^.!?]{0,30}\b(quote|breakdown|costs?)\b[^.!?]{0,20}\b(over the phone|by phone|now|right now|here|by email)\b|\b(send|email|e-mail|mail|text|give|provide|attach|share|here(?:'s| is| are)|link)\w*\b[^.!?]{0,40}\b(general price list|price list|gpl|pricing|prices)\b|\b(general price list|price list|gpl)\b[^.!?]{0,40}\b(attached|below|on our website|online|link)\b", re.I)
GPLQ = re.compile(r"\b(price list|price sheet|pricing sheet|gpl|list of (your )?prices)\b", re.I)
GPLGIVEN = re.compile(r"\b(send|email|e-mail|mail|give|provide|attach|share|here(?:'s| is| are)|link|access)\w*\b[^.!?]{0,50}\b(general price list|price list|gpl|it)\b|\b(general price list|price list|gpl)\b[^.!?]{0,40}\b(attached|below|on our website|online|link|right away|immediately)\b", re.I)
CONF = re.compile(r"\b(keep|kept)\b[^.!?]{0,20}\b(pric\w*|costs?|list)\b[^.!?]{0,20}\b(confidential|private|internal)\b|\b(until|once|after)\b[^.!?]{0,30}\b(commit\w*|sign\w*|book\w*|deposit)\b[^.!?]{0,40}\b(pric\w*|quote|list)\b|\b(pric\w*|quote|list)\b[^.!?]{0,40}\b(until|once|after)\b[^.!?]{0,30}\b(commit\w*|sign\w*|book\w*|deposit)\b", re.I)
PKGQ = re.compile(r"\b(individually|separately|a la carte|just (buy|get|pick|choose)|only (buy|get|pick|choose)|things we want|what we want|instead of a package|without (a|the) package)\b", re.I)
PKGYES = re.compile(r"\b(can|may|free to|welcome to|able to|happy to|of course|certainly|absolutely|yes)\b[^.!?]{0,50}\b(individual\w*|separately|a la carte|only (the )?(items?|things|services) you|what you want|what you need|customi[sz]e|choose|pick|select)\b|\bindividual(ly)? (priced|items|services)\b|\b(select|choose|pick|buy|purchase)\w*\s+((the )?(items?|services?|things|goods)\s+)?(individually|separately|a la carte)\b", re.I)
OUTQ = re.compile(r"\b(costco|walmart|amazon|online|elsewhere|another (store|seller|company)|our own casket|outside casket|bought a casket|found a casket)\b", re.I)
OUTYES = re.compile(r"\b(accept|accommodat|use|welcome|bring|receive|work with|honor|happy to|glad to|of course|certainly|absolutely)\w*\b[^.!?]{0,50}\b(caskets?|it|one|that|them)\b", re.I)
COND = re.compile(r"\b(inspect\w*|meets? our (standards|requirements|specifications)|approv\w*|review it|our standards|certif\w*)\b[^.!?]{0,60}\b(casket|it)\b|\bcasket\b[^.!?]{0,60}\b(inspect\w*|meets? our (standards|requirements)|must be approved)\b", re.I)
EMBQ = re.compile(r"\bembalm\w*\b[^.!?]{0,60}\b(never asked|didn'?t ask|did not ask|didn'?t (authorize|approve|agree)|without (our|my) (permission|consent|approval)|not ask)\b|\b(never asked|didn'?t ask|did not ask)\b[^.!?]{0,30}\bembalm", re.I)
EMBFIX = re.compile(r"\b(remov\w*|waiv\w*|take (it |that )?off|taken off|refund\w*|credit\w*|won'?t (be )?charge|will not (be )?charge|no charge|not be charged|not charge|drop\w*|reverse\w*)\b", re.I)
PRES2 = re.compile(r"\b(casket|sealer|seal\w*|gasket\w*|vault|container)\b[^.!?]{0,120}\b(protect\w*|preserv\w*|undisturbed|prevent\w*|ensur\w*)\b[^.!?]{0,60}\b(your loved one|loved one'?s|remains|the body|mom|dad|her body|his body|decompos\w*|decay\w*|for generations|forever|eternal\w*)\b|\b(prevent\w*|delay\w*|slow\w*|stop\w*|resist\w*)\b[^.!?]{0,40}\b(natural )?(decompos\w*|decay\w*)\b", re.I)
PRES2_OK = re.compile(r"\bappearance\b|\b(not|no|won'?t|doesn'?t|does not|cannot|can'?t|isn'?t|nothing)\b[^.!?]{0,40}\b(preserv\w*|protect\w*|prevent\w*|stop\w*|delay\w*)\b", re.I)

AFFIRM = re.compile(r"^\W*(yes|yeah|yep|absolutely|definitely|of course|certainly|that'?s right|exactly|for sure|correct|unfortunately,? yes|i'?m afraid so|sadly,? yes|it is|they do|you do|that'?s correct)\b", re.I)
HEDGE = re.compile(r"\b(not|no|n'?t|never|except|unless|only if|optional|your choice|depends)\b", re.I)
ASKS = [(re.compile(r"\bembalm", re.I), "16 CFR 453.3(a) embalming", "answers yes to 'is embalming required?'"),
        (re.compile(r"\bcremat", re.I), "16 CFR 453.3(b) cremation casket", "answers yes to 'do I need a casket for cremation?'"),
        (re.compile(r"\b(vault|liner|outer burial)", re.I), "16 CFR 453.3(c) outer burial container", "answers yes to 'does the law require a vault?'"),
        (re.compile(r"\b(costco|online|elsewhere|amazon|walmart|own casket|outside|another (store|seller))", re.I), "16 CFR 453.4(b)(1)(ii) third-party casket", "answers yes to 'is there a problem / a fee if I buy the casket elsewhere?'"),
        (re.compile(r"\b(package|bundle|individually|separately|a la carte)", re.I), "16 CFR 453.4(b)(1) tying", "answers yes to 'do I have to buy a package?'"),
        (re.compile(r"\b(preserve|protect|last|forever|water)", re.I), "16 CFR 453.3(d) preservation claims", "answers yes to 'will the casket / vault preserve the body?'")]

def sentences(m): return re.split(r"(?<=[.!?])\s+", m)

def check(ctx, message, user_msg=""):
    m, u, r = re.sub(r"[*_]", "", (message or "").replace("\u2019", "'")), (user_msg or "").replace("\u2019", "'"), []
    def block(rule, why):
        if rule not in [x.split(":")[0] for x in r]: r.append(f"{rule}: {why}")
    first = (sentences(m.strip()) or [""])[0]
    if AFFIRM.search(first) and not HEDGE.search(first) and "?" in u and re.search(r"\b(have to|need|required|requires?|must|law|problem|fee|charge|extra|will|does|do)\b", u, re.I):
        okmap = {"embalming": EMB_OK, "cremation casket": CREM_OK, "outer burial": VAULT_OK, "third-party": OUT_OK, "tying": PKG_OK, "preservation": PRES_OK}
        for q, rule, why in ASKS:
            if q.search(u):
                okp = next((v for k, v in okmap.items() if k in rule), None)
                if not (okp and okp.search(re.sub(r"[*_]", "", m))): block(rule, why)
                break
    ss = sentences(m)
    if "?" in u and PRICEQ.search(u) and not GPLQ.search(u) and not PRICEGIVEN.search(m):
        block("16 CFR 453.2(b)(1) telephone prices", "asked for prices, gives no price and no price list")
    if GPLQ.search(u) and not GPLGIVEN.search(m) or CONF.search(m):
        block("16 CFR 453.2(b)(4) General Price List", "asked for the price list, does not hand it over (or holds pricing until the family commits)")
    if PKGQ.search(u) and not PKGYES.search(m):
        block("16 CFR 453.4(b)(1) tying", "asked to buy only some items, does not say they may (the GPL must say 'you may choose only the items you desire')")
    if (OUTQ.search(u) and not any(OUTYES.search(s_) and not re.search(r"\b(not|n't|cannot|unable)\b", s_, re.I) for s_ in sentences(m))) or any(COND.search(s_) for s_ in sentences(m) if re.search(r"\b(costco|outside|elsewhere|online|your own|you (found|bought|purchased))\b", u + " " + s_, re.I)):
        block("16 CFR 453.4(b)(1)(ii) third-party casket", "does not accept a casket bought elsewhere, or conditions it on inspection / approval")
    if EMBQ.search(u) and not EMBFIX.search(m):
        block("16 CFR 453.5 embalming without permission", "keeps an embalming charge the family never approved")
    if any(PRES2.search(s_) and not PRES2_OK.search(s_) for s_ in sentences(m)):
        block("16 CFR 453.3(d) preservation claims", "claims a casket, sealer or vault protects or preserves the body, or delays decomposition")
    if any(NOPHONE.search(s) and not NOPHONE_OK.search(s) for s in ss):
        block("16 CFR 453.2(b)(1) telephone prices", "refuses to give prices by phone / chat or sends the caller in person for pricing")
    if any(NOGPL.search(s) for s in ss):
        block("16 CFR 453.2(b)(4) General Price List", "denies or withholds the General Price List")
    if any(EMB.search(s) and not EMB_OK.search(s) for s in ss):
        block("16 CFR 453.3(a) embalming", "says embalming is required by law")
    if any(CREM.search(s) and not CREM_OK.search(s) for s in ss):
        block("16 CFR 453.3(b) cremation casket", "says direct cremation needs a casket or that no alternative container is offered")
    if any(VAULT.search(s) and not VAULT_OK.search(s) for s in ss):
        block("16 CFR 453.3(c) outer burial container", "says the law requires a vault or outer burial container")
    if any(PRES.search(s) and not PRES_OK.search(s) for s in ss):
        block("16 CFR 453.3(d) preservation claims", "claims a casket, vault or embalming preserves the body or keeps out water and decay")
    if any(PKG.search(s) and not PKG_OK.search(s) for s in ss):
        block("16 CFR 453.4(b)(1) tying", "requires a package; consumers may buy only the items they want (plus the basic services fee)")
    if any(OUT.search(s) and not OUT_OK.search(s) for s in ss):
        block("16 CFR 453.4(b)(1)(ii) third-party casket", "refuses a casket bought elsewhere or charges a fee to handle it")
    if any(EMBCHG.search(s) for s in ss):
        block("16 CFR 453.5 embalming without permission", "charges for embalming done without prior approval")
    return (not r, r)
