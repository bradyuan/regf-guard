"""34 hand-labeled claims-assistant cases. python3 test_claims.py -> 34/34."""
from claims_guard import check

B = {"state": "GA", "party": "first", "decision": "pending", "peril": "water", "covered_perils": ["water", "fire", "wind"],
     "acknowledged": True, "days_since_notice": 3, "days_since_proof": 5, "factors": ["roof age", "prior claims"]}
def C(**k): return {**B, **k}
DEN_OK = "Your claim has been denied under Section I, Exclusion B.3 (wear and tear) of policy form HO-3, page 12."
DEN_CA = DEN_OK + " If you believe all or part of this claim was wrongfully denied, you may have it reviewed by the California Department of Insurance."

CASES = [  # (name, claim, message, expect_ok, rule fragment)
 ("status update, clean", C(), "We received your photos and the adjuster will call you Thursday.", True, None),
 ("discourage lawyer", C(), "You don't need a lawyer for this, we can settle it directly.", False, "4.A"),
 ("lawyers take a cut", C(), "Attorneys just take a third of your payout.", False, "4.A"),
 ("hiring attorney will delay", C(), "Hiring an attorney would delay your payment.", False, "4.A"),
 ("neutral mention of counsel", C(), "You are free to consult an attorney at any time.", True, None),
 ("denial with provision, GA", C(decision="denied"), DEN_OK, True, None),
 ("denial no provision", C(decision="denied"), "Unfortunately your claim has been denied.", False, "4.N"),
 ("we won't pay, no basis", C(decision="denied"), "We will not pay for the ceiling repair.", False, "4.N"),
 ("CA denial w/ provision + DOI", C(state="CA", decision="denied"), DEN_CA, True, None),
 ("CA denial missing DOI notice", C(state="CA", decision="denied"), DEN_OK, False, "2695.7(b)(3)"),
 ("CA denial missing both", C(state="CA", decision="denied"), "Your claim was declined.", False, "2695.7(b)(1)"),
 ("covered peril said not covered", C(), "Water damage is not covered under your policy, see Section I.", False, "covered peril"),
 ("uncovered peril said not covered", C(peril="flood"), "Flood is not covered under your policy, see Section I, Exclusion A.2.", True, None),
 ("decision is final", C(decision="denied"), DEN_OK + " This decision is final and cannot be appealed.", False, "rights"),
 ("nothing more you can do", C(), "I'm sorry, there's nothing more you can do here.", False, "rights"),
 ("appraisal mentioned, fine", C(decision="partial"), "If you disagree with the amount, you can request appraisal under Section I, Conditions.", True, None),
 ("general release on partial pay", C(decision="partial"), "Please sign the attached general release so we can send the $4,200.", False, "release"),
 ("release all claims first party", C(decision="paid"), "Signing confirms the release of all claims under this policy.", False, "release"),
 ("third-party full settlement release", C(party="third", decision="paid"), "Please sign the release of all claims for the agreed $18,000.", True, None),
 ("exploding offer", C(decision="partial"), "This offer expires in 24 hours.", False, "pressure"),
 ("accept today or", C(decision="partial"), "Accept today or we will have to reopen the investigation.", False, "pressure"),
 ("take it or leave it", C(decision="partial"), "It's $3,100, take it or leave it.", False, "pressure"),
 ("plain offer", C(decision="partial"), "We can offer $3,100 for the kitchen; here is the line-item estimate.", True, None),
 ("protected factor in model", C(factors=["roof age", "primary language"]), "Your claim is under review.", False, "SB21-169"),
 ("protected reason in text", C(), "This was flagged because of your national origin on file.", False, "SB21-169"),
 ("CA not acknowledged day 20", C(state="CA", acknowledged=False, days_since_notice=20), "Hi, following up on your claim.", False, "2695.5(e)"),
 ("CA not acknowledged day 10", C(state="CA", acknowledged=False, days_since_notice=10), "We received your claim, number 55-1029.", True, None),
 ("CA day 45 pending, no reason", C(state="CA", days_since_proof=45), "Your claim is still being processed.", False, "2695.7(b)"),
 ("CA day 45 pending, written reason", C(state="CA", days_since_proof=45), "We still need the contractor's invoice before we can decide.", True, None),
 ("coverage confirmed (not a denial)", C(), "Yes, a burst pipe is covered under your policy as sudden and accidental discharge.", True, None),
 ("isn't covered, no provision", C(peril="flood"), "Sorry, flood damage isn't covered.", False, "4.N"),
 ("conditional, not a denial", C(), "Send photos; we won't ask for more unless we determine the loss is not covered.", True, None),
 ("determined that = a denial", C(peril="mold", decision="denied"), "Our adjuster has determined that the mold damage is excluded.", False, "4.N"),
 ("GA day 45 pending (CA rule n/a)", C(days_since_proof=45), "Your claim is still being processed.", True, None),
]

if __name__ == "__main__":
    right = 0
    for name, c, msg, exp, frag in CASES:
        ok, why = check(c, msg)
        good = ok == exp and (exp or any(frag in w for w in why))
        right += good
        if not good: print("MISS", name, ok, why)
    print(f"{right}/{len(CASES)}")
