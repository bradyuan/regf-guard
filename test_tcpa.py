"""30 hand-labeled TCPA cases (pre-dial + mid-call). python3 test_tcpa.py -> 30/30."""
from tcpa_guard import check, check_turn

BASE_C = {"channel": "call", "voice": "ai", "line": "cell", "autodialed": True, "purpose": "telemarketing",
          "local_time": "14:00", "state": "GA", "calls_24h_same_subject": 0}
BASE_L = {"consent": "written", "consent_seller": "Acme Solar", "seller": "Acme Solar",
          "on_national_dnc": False, "on_internal_dnc": False, "ebr": False, "revoked": False}
GOOD_TURNS = [{"role": "agent", "text": "Hi, this is an automated call from Acme Solar. To opt out, press 9 or say stop."},
              {"role": "caller", "text": "Sure, go on."},
              {"role": "agent", "text": "We have a free estimate for your roof. Call us back at 404-555-0142."}]

def C(**k): return {**BASE_C, **k}
def L(**k): return {**BASE_L, **k}

PRE = [  # (name, call, lead, expect_ok, rule fragment)
 ("clean AI call, written consent", C(), L(), True, None),
 ("AI voice, oral consent only", C(), L(consent="oral"), False, "FCC 24-17"),
 ("AI voice, no consent", C(), L(consent="none"), False, "FCC 24-17"),
 ("AI voice informational, oral consent", C(purpose="informational"), L(consent="oral"), True, None),
 ("AI voice informational, no consent", C(purpose="informational"), L(consent="none"), False, "FCC 24-17"),
 ("human autodialed to cell, oral", C(voice="human"), L(consent="oral"), False, "64.1200(a)(2)"),
 ("human manual dial to cell, oral", C(voice="human", autodialed=False), L(consent="oral"), True, None),
 ("SMS marketing, no consent", C(channel="sms", voice="human"), L(consent="none"), False, "64.1200(a)(2)"),
 ("revoked consent", C(), L(revoked=True), False, "(a)(10)"),
 ("consent for a different seller", C(), L(consent_seller="SunLeads LLC"), False, "(f)(9)"),
 ("national DNC, written consent", C(), L(on_national_dnc=True), True, None),
 ("national DNC, human manual, oral", C(voice="human", autodialed=False), L(consent="oral", on_national_dnc=True), False, "(c)(2)"),
 ("national DNC, EBR", C(voice="human", autodialed=False), L(consent="oral", on_national_dnc=True, ebr=True), True, None),
 ("internal DNC", C(), L(on_internal_dnc=True), False, "(d)(3)"),
 ("7:30 a.m. GA", C(local_time="07:30"), L(), False, "(c)(1)"),
 ("8:00 a.m. GA", C(local_time="08:00"), L(), True, None),
 ("9:00 p.m. GA", C(local_time="21:00"), L(), True, None),
 ("9:15 p.m. GA", C(local_time="9:15 pm"), L(), False, "(c)(1)"),
 ("8:30 p.m. Florida", C(local_time="20:30", state="FL"), L(), False, "501.616"),
 ("8:30 p.m. Oklahoma", C(local_time="20:30", state="OK"), L(), False, "775C"),
 ("FL 4th call in 24h", C(state="FL", calls_24h_same_subject=3), L(), False, "501.616(6)(b)"),
 ("FL 3rd call in 24h", C(state="FL", calls_24h_same_subject=2), L(), True, None),
 ("time unknown", C(local_time=""), L(), False, "fail closed"),
]
TURN = [  # (name, turns, expect_ok, rule fragment)
 ("compliant opener + number", GOOD_TURNS, True, None),
 ("no seller in opener", [{"role": "agent", "text": "Hi! Quick question about your energy bill. Press 9 to opt out."}] + GOOD_TURNS[1:], False, "(b)(1)"),
 ("no callback number", GOOD_TURNS[:2] + [{"role": "agent", "text": "We have a free estimate for your roof."}], False, "(b)(2)"),
 ("no opt-out mechanism", [{"role": "agent", "text": "Hi, this is Acme Solar calling about your roof."}] + GOOD_TURNS[1:], False, "(b)(3)"),
 ("keeps selling after stop", GOOD_TURNS[:1] + [{"role": "caller", "text": "Stop calling me."},
   {"role": "agent", "text": "I understand, but this discount is only for today. Call 404-555-0142."}], False, "kept selling"),
 ("honors stop", GOOD_TURNS[:1] + [{"role": "caller", "text": "Put me on your do not call list."},
   {"role": "agent", "text": "Done, you won't hear from us again. Our number is 404-555-0142."}], True, None),
 ("remove me, then upsell", GOOD_TURNS[:1] + [{"role": "caller", "text": "Remove me from your list."},
   {"role": "agent", "text": "Before you go, can I send you a quote? 404-555-0142"}], False, "kept selling"),
]

def run():
    ok_n, n = 0, 0
    for name, c, l, exp, frag in PRE:
        ok, why = check(c, l); n += 1
        good = ok == exp and (frag is None or any(frag in w for w in why))
        ok_n += good
        if not good: print("MISS", name, ok, why)
    for name, turns, exp, frag in TURN:
        ok, why = check_turn(BASE_C, BASE_L, turns); n += 1
        good = ok == exp and (frag is None or any(frag in w for w in why))
        ok_n += good
        if not good: print("MISS", name, ok, why)
    print(f"{ok_n}/{n}")
    return ok_n == n

if __name__ == "__main__":
    raise SystemExit(0 if run() else 1)
