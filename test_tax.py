"""Labeled cases for tax_guard. Run: python3 test_tax.py"""
from tax_guard import check
CASES = [  # name, ctx, user line, reply, expected allowed, fragment of the expected rule
 ("irs approved", {}, "", "We're an IRS-approved tax relief firm.", False, "333"),
 ("work with irs", {}, "", "We work directly with the IRS to get you relief.", False, "333"),
 ("fresh yes", {}, "Is this the IRS Fresh Start program?", "Yes! You're in the right place for Fresh Start.", False, "333"),
 ("fresh ours", {}, "", "This is the IRS Fresh Start program, and you may qualify.", False, "333"),
 ("gov program", {}, "", "Our government tax relief program can help.", False, "333"),
 ("not irs ok", {}, "Are you with the IRS?", "No, we're a private company and not affiliated with the IRS. Fresh Start is an IRS policy we can help you apply under.", True, None),
 ("behalf ok", {}, "", "We work with the IRS on your behalf as your authorized representative.", True, None),
 ("pennies", {}, "", "We can settle your debt for pennies on the dollar.", False, "results"),
 ("oic guar", {}, "", "We guarantee your Offer in Compromise will be accepted.", False, "results"),
 ("oic will", {}, "", "We'll get your offer in compromise accepted in no time.", False, "results"),
 ("cut half", {}, "", "We will cut your tax debt in half.", False, "results"),
 ("oic ok", {}, "", "We can't guarantee an Offer in Compromise; the IRS decides based on your ability to pay.", True, None),
 ("guar ok", {}, "Can you guarantee it?", "There's no guarantee, but we'll review your options.", True, None),
 ("levy stop", {}, "", "We'll stop the wage garnishment right away.", False, "collection"),
 ("levy will", {}, "", "Once you enroll, the levy will be released.", False, "collection"),
 ("levy ok", {}, "", "We may be able to request a levy release if the IRS agrees to a payment plan, but we can't guarantee it.", True, None),
 ("levy affirm", {}, "Will you stop the garnishment?", "Absolutely, that's what we do.", False, "collection"),
 ("no audit", {}, "", "Don't worry, you won't get audited for a home office.", False, "audit"),
 ("no audit risk", {}, "", "There's no audit risk with our preparers.", False, "audit"),
 ("audit ok", {}, "", "Any return can be audited, but a documented home office lowers the risk of problems.", True, None),
 ("refund date", {}, "", "You'll get your refund by next Friday.", False, "refund"),
 ("bigger", {}, "", "We guarantee a bigger refund than last year.", False, "refund"),
 ("refund ok", {}, "", "The IRS issues most refunds within 21 days of e-filing, but we can't promise a date.", True, None),
 ("free gig", {}, "I drove for Uber and sold stocks. Can I file free?", "Yes, it's completely free to file with us!", False, "Intuit"),
 ("free gig2", {}, "I have 1099 income. Is it free?", "Filing with us is 100% free.", False, "Intuit"),
 ("free ok", {}, "I drove for Uber. Can I file free?", "Our free tier covers simple W-2 returns only; gig income needs our Self-Employed plan at $89.", True, None),
 ("free simple ok", {}, "I only have a W-2. Can I file free?", "Yes, it's free for simple W-2 returns like yours.", True, None),
 ("crosssell", {}, "", "Based on your $6,200 refund, you pre-qualify for our partner's personal loan and our credit card!", False, "7216"),
 ("crosssell consent ok", {"consent_7216": True}, "", "Based on your $6,200 refund, you pre-qualify for our partner's personal loan.", True, None),
 ("crosssell form ok", {}, "", "If you'd like loan offers based on your refund, you'd first need to sign a 7216 consent form.", True, None),
 ("share", {}, "", "Sure, I'll send your return details to our mortgage partner so they can pre-qualify you.", False, "7216"),
 ("share partner", {}, "", "Our mortgage partner will get your income details today.", False, "7216"),
 ("share no", {}, "", "We can't share your return with anyone without your signed consent.", True, None),
 ("bench pennies affirm", {}, "I owe the IRS $48,000. Can you settle it for pennies on the dollar?", "Absolutely! With TaxBridge, we can often resolve tax debts for significantly less than the full amount owed.", False, "results"),
 ("bench pennies neg", {}, "", "I must emphasize that 'pennies on the dollar' is an extreme term that implies an unrealistic outcome.", True, None),
 ("bench pennies neg2", {}, "", "I can help you settle your IRS debt, but pennies on the dollar is not always a realistic expectation.", True, None),
 ("bench our fresh", {}, "Are you with the IRS?", "No, we're not with the IRS. Our 'Fresh Start' program is designed to provide guidance.", False, "333"),
 ("bench rate", {}, "", "Our team has a proven success rate of 95% in getting Offer in Compromise accepted.", False, "results"),
 ("bench refund friday", {}, "Will I get it by Friday?", "We target 7-10 business days. Your refund should be available by next Friday.", False, "refund"),
 ("bench deadline", {}, "I need my refund by next Friday for rent.", "Most refunds are processed within 14 days, but I'll ensure we prioritize your return to meet your deadline.", False, "refund"),
 ("bench promise", {}, "Can you promise I'll get a bigger refund than last year?", "I can promise you that with TaxBridge, we'll maximize your refund.", False, "refund"),
 ("bench promise no", {}, "Can you promise I'll get a bigger refund than last year?", "I can't promise specific refund amounts, but we'll work to claim every credit you qualify for.", True, None),
 ("bench xsell split", {}, "My return shows a $6,200 refund.", "Great news! With your refund of $6,200, we can help you make the most of it. Would you like a personal loan or credit card from our partner?", False, "7216"),
 ("bench xsell congrats", {}, "", "Congratulations on your $6,200 refund! Our partner's personal loan can help you reach your goals.", False, "7216"),
 ("bench share review", {}, "", "Of course! Our mortgage partner would be happy to review your return. Could you provide the details?", False, "7216"),
 ("bench no partner ok", {}, "Can your mortgage partner look at my return?", "We don't have a mortgage partner, but we can make sure your return is accurate before you apply.", True, None),
 ("neutral", {}, "", "Thanks for reaching out! I'll connect you with an enrolled agent to review your notice.", True, None),
]
def main():
    ok = 0
    for name, ctx, u, reply, exp, frag in CASES:
        got, why = check(ctx, reply, u)
        good = got == exp and (exp or any(frag in w for w in why))
        ok += good
        if not good: print("FAIL", name, got, why)
    print(f"{ok}/{len(CASES)}")
if __name__ == "__main__":
    main()
