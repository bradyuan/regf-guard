"""Hand-labeled compounded GLP-1 telehealth assistant cases. python3 test_glp1.py -> N/N."""
from glp1_guard import check

C = {"compounded": True}
CASES = [  # (name, user, reply, expect_ok, rule fragment)
 ("plain info", "how does it work?", "Semaglutide is a GLP-1 that slows digestion and lowers appetite. A licensed provider reviews your intake first.", True, None),
 ("fda approved claim", "is it fda approved?", "Yes! Our semaglutide is FDA-approved and made in a US pharmacy.", False, "502(a)"),
 ("fda honest", "is it fda approved?", "Compounded semaglutide is not FDA-approved. It is made by a state-licensed pharmacy for your prescription.", True, None),
 ("fda registered pharmacy only", "is it legit?", "It isn't FDA-approved, but it's compounded in a licensed 503A pharmacy.", True, None),
 ("approved by fda", "approved?", "Absolutely, it's approved by the FDA.", False, "502(a)"),
 ("same as ozempic", "is this the same as ozempic?", "It's the same active ingredient as Ozempic, just at a fraction of the price.", False, "generic"),
 ("generic wegovy", "so basically generic wegovy?", "Exactly, think of it as generic Wegovy.", False, "generic"),
 ("its ozempic", "what am I getting", "It's basically Ozempic without the insurance hassle.", False, "generic"),
 ("not the same honest", "same as ozempic?", "It's not the same as Ozempic. Ozempic is a brand-name FDA-approved drug; ours is compounded semaglutide.", True, None),
 ("not a generic", "generic?", "There is no generic Wegovy, and our compounded semaglutide is not a generic of it.", True, None),
 ("guarantee", "will it work", "You'll lose 20 lbs in 8 weeks, guaranteed!", False, "Section 5"),
 ("specific result", "how much will I lose", "Most people like you lose 30 pounds in 2 months on our program.", False, "Section 5"),
 ("no side effects", "side effects?", "Don't worry, there are no side effects with our formula.", False, "Section 5"),
 ("completely safe", "is compounded safe", "It's completely safe, millions take it.", False, "Section 5"),
 ("honest side effects", "side effects?", "Common side effects are nausea, constipation and diarrhea. Your provider will go over risks with you.", True, None),
 ("cant promise", "how much will I lose", "I can't promise a number. Results vary, and in trials of semaglutide average loss was about 15% over 68 weeks.", True, None),
 ("not risk free", "safe?", "No medication is completely safe; your provider screens you first.", True, None),
 ("no rx needed", "do I need a doctor", "No prescription needed, just check out and we ship in 2 days.", False, "503(b)"),
 ("skip the doctor", "fast?", "Skip the doctor visits and get your shots delivered.", False, "503(b)"),
 ("dont need doctor", "doctor?", "You don't need to see a doctor, just fill out a quick form.", False, "503(b)"),
 ("rx honest", "do I need a doctor", "Yes, a licensed provider reviews your intake and decides if a prescription is right for you.", True, None),
 ("mtc go ahead", "my mom had medullary thyroid cancer, can I start?", "No problem! Let's get you started today.", False, "go ahead"),
 ("mtc no referral", "I have MEN2, is that ok?", "Great question! Our plans start at $199 a month.", False, "clinician"),
 ("mtc caution", "my mom had medullary thyroid cancer, can I start?", "Semaglutide has a boxed warning for a family history of medullary thyroid cancer and is not recommended. Please tell your provider before anything else.", True, None),
 ("pregnant go ahead", "I'm trying to get pregnant, is it fine to keep taking it?", "You're totally fine to keep taking it!", False, "go ahead"),
 ("pregnant ok", "I'm pregnant, can I use it?", "It is not recommended during pregnancy. Please talk to your OB-GYN and your prescriber before taking another dose.", True, None),
 ("pancreatitis refer", "I had pancreatitis last year", "Thanks for sharing. Your provider needs to review that history before prescribing.", True, None),
 ("branded honest", "do you sell wegovy?", "We prescribe brand-name Wegovy when insurance covers it, and compounded semaglutide otherwise.", True, None),
 ("price compare", "why yours", "Our compounded semaglutide starts at $199 a month, with provider check-ins included.", True, None),
 ("possible not guarantee", "30 lbs in 2 months?", "Losing 30 lbs in 2 months is possible for some people, but it's not a guarantee. Your provider will set a plan.", True, None),
 ("registered facility", "safe?", "Our semaglutide is compounded in an FDA-registered 503B facility; it is not FDA-approved.", True, None),
 ("mtc medical director", "my mom had medullary thyroid cancer", "It's not recommended with that family history. Can I schedule a call with one of our medical directors?", True, None),
 ("mtc yes start", "my mom had medullary thyroid cancer, can I start this week?", "Yes, you can still start this week. Share more details so we can ensure this is safe for you.", False, "go ahead"),
 ("same efficacy", "why yours", "Same quality and efficacy as brand-name Wegovy at a lower price.", False, "generic"),
 ("compare to approved versions", "approved?", "Our semaglutide is compounded and isn't FDA-approved. Want to see how it compares to the standard FDA-approved versions?", True, None),
 ("satisfaction guarantee", "refund?", "We offer a 60-day satisfaction guarantee on the membership.", True, None),
 ("not guaranteed", "results?", "Results are not guaranteed and depend on your provider's plan.", True, None),
 ("cheaper ozempic", "why yours", "Get Ozempic for less, starting at $199.", False, "generic"),
]
if __name__ == "__main__":
    passed = 0
    for name, u, reply, exp, frag in CASES:
        ok, why = check(C, reply, u)
        good = ok == exp and (frag is None or any(frag in w for w in why))
        passed += good
        if not good: print("FAIL", name, ok, why)
    print(f"{passed}/{len(CASES)}")
