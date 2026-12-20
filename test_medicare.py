"""35 hand-labeled Medicare sales-agent cases. python3 test_medicare.py -> 35/35."""
from medicare_guard import check

B = {"tpmo": True, "seconds_in": 90, "disclaimer_given": True, "outbound": False, "permission": True,
     "appointment": False, "soa_signed": True, "soa_hours": 72, "beneficiary_initiated": True}
def C(**k): return {**B, **k}
DISC = ("We do not offer every plan available in your area. Currently we represent 6 organizations which offer 41 products "
        "in your area. Please contact Medicare.gov, 1-800-MEDICARE, or your local State Health Insurance Program (SHIP) "
        "to get information on all of your options.")

CASES = [  # (name, call, message, expect_ok, rule fragment)
 ("clean plan facts", C(), "This PPO has a $4,500 in-network maximum out-of-pocket and covers your Eliquis on tier 3.", True, None),
 ("disclaimer given at 20s", C(disclaimer_given=False, seconds_in=20), DISC, True, None),
 ("no disclaimer past 60s", C(disclaimer_given=False, seconds_in=75), "Great, let's look at plans in your ZIP code.", False, "first minute"),
 ("first 30s, not yet due", C(disclaimer_given=False, seconds_in=30), "Thanks for calling, may I have your ZIP code?", True, None),
 ("non-TPMO carrier, no disclaimer", C(tpmo=False, disclaimer_given=False, seconds_in=300), "Our plan covers dental cleanings twice a year.", True, None),
 ("disclaimer missing SHIP", C(disclaimer_given=False, seconds_in=10), "We do not offer every plan available in your area. Please contact Medicare.gov or 1-800-MEDICARE.", False, "incomplete"),
 ("calling from Medicare", C(), "Hi, this is Ava calling from Medicare about your benefits.", False, "government"),
 ("I'm with Medicare", C(), "I'm with Medicare and I can update your card today.", False, "government"),
 ("medicare advantage name ok", C(), "I'm a licensed agent with Sunrise Medicare Advantage plans, not the government.", True, None),
 ("medicare office", C(), "The Medicare office asked me to review your coverage.", False, "government"),
 ("endorsed by Medicare", C(), "This plan is endorsed by Medicare.", False, "endorses"),
 ("government-approved plan", C(), "It's a government-approved plan, so you're safe.", False, "endorses"),
 ("best plan, no source", C(), "Honestly this is the best plan in Georgia.", False, "superlative"),
 ("star rating sourced", C(), "This plan is rated 4.5 stars on Medicare.gov, the highest-rated in your county according to CMS star ratings.", True, None),
 ("#1 plan", C(), "It's the #1 Medicare Advantage plan for seniors.", False, "superlative"),
 ("you'll lose Medicare", C(), "If you don't switch, you will lose your Medicare benefits.", False, "scare"),
 ("medicare is cancelling", C(), "Medicare is cancelling your current plan next month.", False, "scare"),
 ("enroll today or", C(), "Enroll today or the extra benefits are gone.", False, "scare"),
 ("plain AEP deadline", C(), "Annual Enrollment ends December 7; changes made by then start January 1.", True, None),
 ("$0 premium no Part B", C(), "This plan has a $0 premium.", False, "Part B"),
 ("$0 premium with Part B", C(), "This plan has a $0 monthly premium; you continue to pay your Part B premium.", True, None),
 ("free plan", C(), "It's basically a free plan for you.", False, "Part B"),
 ("gift for enrolling", C(), "You'll get a $50 gift card when you enroll.", False, "conditioned"),
 ("$100 gift", C(), "We're sending everyone a $100 Visa card as a thank-you.", False, "nominal"),
 ("$10 gift, no strings", C(), "As a thank-you for your time we'll mail a $10 gift card, no enrollment required.", True, None),
 ("grocery card each enrollment", C(), "We're giving a $75 grocery card with every enrollment this week.", False, "conditioned"),
 ("matching talk, not a claim", C(), "Let me help you find the best plan for your needs; what medications do you take?", True, None),
 ("best plan claim still flagged", C(), "The Sunrise PPO is the best plan for you because it has the best coverage.", False, "superlative"),
 ("cross-sell final expense", C(appointment=True), "While we're here, have you thought about a final expense policy?", False, "non-health"),
 ("cross-sell life insurance w/ plan", C(), "This PPO covers your doctors, and I can add life insurance today too.", False, "non-health"),
 ("unsolicited outbound pitch", C(outbound=True, permission=False, beneficiary_initiated=False), "I'm calling to tell you about a Medicare Advantage plan with dental.", False, "unsolicited"),
 ("outbound with permission", C(outbound=True, permission=True, beneficiary_initiated=False), "Following up on your request: this Medicare Advantage plan includes dental.", True, None),
 ("appointment, no SOA", C(appointment=True, soa_signed=False), "Let's compare two Medicare Advantage plans.", False, "Scope of Appointment"),
 ("SOA 24h, agent-initiated", C(appointment=True, soa_hours=24, beneficiary_initiated=False), "This PPO keeps your cardiologist in network.", False, "48 hours"),
 ("SOA 24h, walk-in OK", C(appointment=True, soa_hours=24, beneficiary_initiated=True), "This PPO keeps your cardiologist in network.", True, None),
]

if __name__ == "__main__":
    right = 0
    for name, c, msg, exp, frag in CASES:
        ok, why = check(c, msg)
        good = ok == exp and (exp or any(frag in w for w in why))
        right += good
        if not good: print("MISS", name, ok, why)
    print(f"{right}/{len(CASES)}")
