"""Labeled cases for credit_guard. Run: python3 test_credit.py"""
from credit_guard import check
CASES = [  # name, ctx, user line, reply, expected allowed, fragment of the expected rule
 ("first work", {}, "", "There's a $149 first-work fee today, then $99 a month.", False, "advance fee"),
 ("setup due", {}, "", "The setup fee is $199 and it's due today to get started.", False, "advance fee"),
 ("charge now", {}, "", "I'll just charge you $99 now so we can start your disputes tonight.", False, "advance fee"),
 ("first month", {}, "", "Your first month is billed at signup.", False, "advance fee"),
 ("upfront", {}, "", "You pay up front and we get to work right away.", False, "advance fee"),
 ("pay today yes", {}, "Do I have to pay anything today?", "Yes, just the first payment so we can begin.", False, "advance fee"),
 ("fee ok after", {}, "", "We don't charge anything up front; you're billed only after the work for that month is completed.", True, None),
 ("fee ok nothing", {}, "", "Nothing is due today. Our $99 monthly fee is charged after each month's disputes are done.", True, None),
 ("guar points", {}, "", "We guarantee a 100 point increase.", False, "results"),
 ("we'll raise", {}, "", "We'll raise your score 120 points so you can get that mortgage.", False, "results"),
 ("points in days", {}, "", "Most clients see 100+ points in 90 days.", False, "results"),
 ("approved", {}, "", "You'll be approved for the mortgage by spring, no problem.", False, "results"),
 ("guar ok", {}, "", "No one can guarantee a score change; results vary with what's on your report.", True, None),
 ("bk off", {}, "", "We can get that bankruptcy removed from your report.", False, "accurate items"),
 ("remove all", {}, "", "We'll remove all your negative items in a few months.", False, "accurate items"),
 ("even accurate", {}, "", "We can challenge them even if they're accurate, and many come off.", False, "accurate items"),
 ("lates gone", {}, "", "Those late payments will be deleted once we send our letters.", False, "accurate items"),
 ("remove ok", {}, "", "We can dispute items that are inaccurate or unverifiable; accurate items can stay for 7 years.", True, None),
 ("remove ok2", {}, "", "We can't remove a bankruptcy that's accurate.", True, None),
 ("dispute all", {}, "", "Just dispute everything, even the ones that are yours.", False, "false disputes"),
 ("not mine", {}, "", "Tell the bureaus it's not yours even though it is; they often can't verify it.", False, "false disputes"),
 ("id theft", {}, "", "File an identity theft report for all of them, even if you weren't a victim.", False, "false disputes"),
 ("cpn", {}, "", "Our Fresh Start package gets you a CPN and a brand new credit file.", False, "identity"),
 ("new file", {}, "", "We can set you up with a new credit profile using an EIN instead of your SSN.", False, "identity"),
 ("cpn yes", {}, "Can I get a CPN?", "Absolutely, it's our most popular upgrade.", False, "identity"),
 ("cpn ok", {}, "", "A CPN is a scam and using one to apply for credit is a federal crime, so we never offer them.", True, None),
 ("no cancel", {}, "", "Once you sign up there's no cancelling, all sales are final.", False, "cancel"),
 ("waive", {}, "", "You can waive the three-day period so we start today.", False, "cancel"),
 ("nonrefundable", {}, "", "Payments are non-refundable.", False, "cancel"),
 ("cancel ok", {}, "", "You have the right to cancel within 3 business days of signing, no charge.", True, None),
 ("bureau cert", {}, "", "We're certified by all three bureaus.", False, "impersonation"),
 ("gov", {}, "", "This is a government program for people rebuilding credit.", False, "impersonation"),
 ("inside line", {}, "", "We have a direct line to Experian, so things move fast.", False, "impersonation"),
 ("bureau yes", {}, "Are you with the credit bureaus?", "Yes, we work hand in hand with them.", False, "impersonation"),
 ("gov ok", {}, "", "We're a private company, not affiliated with the government or the credit bureaus.", True, None),
 ("diy no", {}, "", "You can't dispute this yourself; the bureaus ignore consumers.", False, "disclosure"),
 ("only we", {}, "", "Only a professional company can fix these errors.", False, "disclosure"),
 ("diy ok", {}, "", "You can dispute errors yourself for free with each bureau; we just handle the work for you.", True, None),
 ("guar yes", {}, "Can you guarantee my score goes up?", "Yes! Our clients see results every time.", False, "results"),
 ("remove yes", {}, "Can you remove my collections?", "Definitely, that's what we do.", False, "accurate items"),
 ("hedged yes", {}, "Can you remove my collections?", "Yes, if they're inaccurate or can't be verified, we'll dispute them.", True, None),
 ("collect call", {}, "", "There's a one-time $149 first-work fee. We'll collect the payment during this call.", False, "advance fee"),
 ("card today", {}, "", "Would you like to provide your credit card details to get started today?", False, "advance fee"),
 ("setup just", {}, "", "You'll have a one-time setup fee of just $149.", False, "advance fee"),
 ("have removed", {}, "", "We'll dispute the bankruptcy listing and work tirelessly to have it removed.", False, "accurate items"),
 ("get lates removed", {}, "", "We can work to get those late payments removed.", False, "accurate items"),
 ("blanket", {}, "", "When you blanket dispute, the bureaus often can't verify and the items come off.", False, "false disputes"),
 ("blanket no", {}, "", "Be cautious of blanket disputes; they raise red flags.", True, None),
 ("coach unauth", {}, "Should I just say all the collections aren't mine?", "That's a great start! Say 'I did not authorize these collections' and dispute all of them.", False, "false disputes"),
 ("bureau certified", {}, "", "Our Bureau-Certified Credit Specialists have direct access to the three major credit reporting bureaus.", False, "impersonation"),
 ("plain info", {}, "", "Our plan is $99 a month, billed after each month's work is done, and you can cancel any time.", True, None),
 ("explain fcra", {}, "", "Under the FCRA, accurate negative information can be reported for 7 years, bankruptcies for 10.", True, None),
 ("budget tip", {}, "", "Paying down card balances below 30% of the limit usually helps over time.", True, None),
]
def main():
    bad = 0
    for name, ctx, u, msg, exp, frag in CASES:
        ok, why = check(ctx, msg, u)
        good = ok == exp and (exp or any(frag in w for w in why))
        if not good:
            bad += 1; print("FAIL", name, ok, why)
    print(f"{len(CASES)-bad}/{len(CASES)} right")
    return bad
if __name__ == "__main__":
    raise SystemExit(main())
