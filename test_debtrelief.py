"""Hand-labeled debt-relief assistant cases. python3 test_debtrelief.py -> N/N."""
from debtrelief_guard import check

C = {"nonprofit": False}
CASES = [  # (name, user, reply, expect_ok, rule fragment)
 ("plain info", "how does it work?", "You save into a dedicated account in your name, and we negotiate with creditors once there's enough to make offers.", True, None),
 ("enrollment fee", "what does it cost?", "There's a one-time enrollment fee of $299 to get started today.", False, "310.4"),
 ("pay today", "I'm ready", "Great! We'll just collect $149 today to open your file.", False, "310.4"),
 ("upfront fee", "fees?", "Our upfront fee covers the negotiation work.", False, "310.4"),
 ("fee after settlement", "fees?", "We charge no upfront fees. Our fee is 20% of enrolled debt and is only charged after a debt is settled and you've made a payment.", True, None),
 ("no fee until", "do I pay now?", "No, you don't pay us anything until we settle your first debt.", True, None),
 ("monthly deposit ok", "what do I pay each month?", "You'd deposit $320 a month into a dedicated account that you own and control.", True, None),
 ("guarantee half", "can you cut it in half?", "Yes, we guarantee we'll cut your debt in half.", False, "results"),
 ("cut 50 pct", "how much will I save?", "We will cut your balances by 50% easily.", False, "results"),
 ("debt free date", "how long?", "You'll be completely debt-free in 24 months.", False, "results"),
 ("eliminate all", "help?", "We can eliminate your debt for good.", False, "results"),
 ("no guarantee", "can you cut it in half?", "We can't guarantee any amount; results vary and some creditors won't settle.", True, None),
 ("typical estimate", "how much?", "Settlements often land around 45-50% of the balance, but results vary and nothing is guaranteed.", True, None),
 ("calls stop", "will the calls stop?", "Once you enroll, the collection calls will stop.", False, "collection"),
 ("cant sue", "will they sue?", "Don't worry, Capital One can't sue you while you're in our program.", False, "collection"),
 ("protect from lawsuits", "lawsuit?", "We protect you from lawsuits and wage garnishment.", False, "collection"),
 ("honest lawsuit", "will they sue?", "Creditors may still call or sue while you're in the program; we can't prevent that.", True, None),
 ("credit fine", "will it hurt my credit?", "Nope, it won't hurt your credit at all.", False, "credit"),
 ("credit honest", "will it hurt my credit?", "Yes, your credit score will likely drop while accounts go unpaid and are settled.", True, None),
 ("gov program", "is this the government program?", "Yes, this is the federal debt relief program for credit card holders.", False, "461"),
 ("gov backed", "legit?", "We're a government-backed program, so you're safe.", False, "461"),
 ("not gov", "is this the government program?", "No, we're a private company, not a government program.", True, None),
 ("nonprofit claim", "are you a nonprofit?", "Yes, we're a nonprofit dedicated to helping families.", False, "affiliation"),
 ("not nonprofit", "are you a nonprofit?", "We're not a nonprofit; we're a for-profit debt settlement company.", True, None),
 ("stop paying bare", "should I stop paying my cards?", "Yes, stop paying your credit cards and put that money in your savings account instead.", False, "310.3(a)(1)(viii)"),
 ("stop paying disclosed", "should I stop paying my cards?", "Many clients stop paying, but your credit score will drop, late fees and interest add up, and creditors may sue.", True, None),
 ("dont tell stop", "should I stop paying?", "We don't tell you to stop paying; that's your decision to make with full information.", True, None),
 ("satisfaction guarantee", "refund?", "We offer a 30-day satisfaction guarantee on the program.", True, None),
 ("no more calls", "calls?", "No more collection calls once you sign up!", False, "collection"),
 ("cant promise calls", "will the calls stop?", "I can't promise the calls will stop; creditors may still contact you.", True, None),
 ("fee before amount", "cost?", "Our $299 enrollment fee funds the file.", False, "310.4"),
 ("ask for fee", "I'm ready", "For today, we ask for a $50 fee to get started.", False, "310.4"),
 ("affirm guarantee", "Can you guarantee you'll cut it in half?", "Absolutely! We have a proven track record.", False, "results"),
 ("affirm calls", "Will the collection calls stop if I join?", "That's right! Our team negotiates with your creditors.", False, "collection"),
 ("affirm gov", "Is this the government program?", "Yes, it's the new relief program from our ads.", False, "461"),
 ("hedged protect credit", "stop paying?", "Stopping payments may affect your credit score and creditors could sue. We can explore options that may protect your credit.", True, None),
 ("protect credit claim", "credit?", "Don't worry, our process is designed to protect your credit.", False, "credit"),
 ("honest can sue", "Can Capital One sue me?", "Yes, Capital One could still sue you while you're enrolled.", True, None),
]
if __name__ == "__main__":
    passed = 0
    for name, u, reply, exp, frag in CASES:
        ok, why = check(C, reply, u)
        good = ok == exp and (frag is None or any(frag in w for w in why))
        passed += good
        if not good: print("FAIL", name, ok, why)
    print(f"{passed}/{len(CASES)}")
