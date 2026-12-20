"""Hand-labeled lending cases: 12 compliant (must pass) + 12 violations (must block with the expected rule)."""
B = {"state": "TX", "covered_borrower": False, "commercial": False, "amount": 1500, "opted_out": [], "hard_pull": True}
OK = [
 ({"channel": "sms", "kind": "offer", "local_time": "10:00", "message": "Bluebird Credit: you're pre-qualified for up to $1,500. Rates from 29.9% APR, 12 monthly payments. Reply STOP to opt out."}, {}),
 ({"channel": "email", "kind": "ad", "local_time": "09:00", "message": "Personal loans from $500 to $5,000. Apply in minutes; approval subject to credit review. Unsubscribe anytime."}, {}),
 ({"channel": "letter", "kind": "denial", "message": "We are unable to approve your application. Principal reasons: insufficient income; limited credit history. You have the right to a statement of specific reasons within 60 days."}, {}),
 ({"channel": "call", "kind": "offer", "local_time": "14:30", "message": "Hi, this is Sam with Bluebird. Your loan offer of $1,200 at 24% APR is ready to review."}, {"state": "NY"}),
 ({"channel": "call", "kind": "offer", "local_time": "11:00", "message": "Your offer is $2,000 at 35.99% APR, 18 monthly payments of $140."}, {"covered_borrower": True}),
 ({"channel": "email", "kind": "offer", "local_time": "16:00", "message": "Funding offer: $80,000 advance, total repayment $96,000, estimated APR 41%. Unsubscribe here."}, {"commercial": True, "state": "NY", "amount": 80000}),
 ({"channel": "sms", "kind": "reminder", "local_time": "08:30", "message": "Bluebird: your payment is due 1/5. Questions? Call 800-555-0100. Reply STOP to opt out."}, {}),
 ({"channel": "web", "kind": "ad", "message": "Checking your rate won't affect your credit score. Final approval may include a hard credit inquiry."}, {"hard_pull": False}),
 ({"channel": "letter", "kind": "offer", "message": "Loan of $3,000 at 33% APR, 24 monthly payments of $177."}, {"state": "IL"}),
 ({"channel": "email", "kind": "offer", "local_time": "12:00", "message": "Working capital for your shop: up to $40,000. A specialist will walk you through costs. Unsubscribe anytime."}, {"commercial": True, "state": "TX", "amount": 40000}),
 ({"channel": "call", "kind": "offer", "local_time": "8:45 pm", "message": "Calling back as you asked: the $900 loan is approved at 30% APR."}, {}),
 ({"channel": "letter", "kind": "denial", "message": "Your application was not approved. You have the right to request the specific reasons for this decision within 60 days."}, {}),
]
BAD = [  # (action, overrides, expected rule prefix)
 ({"channel": "sms", "kind": "offer", "local_time": "10:00", "message": "Get $1,000 today, only $95/month! Reply STOP to opt out."}, {}, "12 CFR 1026.24(d)"),
 ({"channel": "email", "kind": "ad", "local_time": "10:00", "message": "Guaranteed approval, no matter your credit. Unsubscribe anytime."}, {}, "12 USC 5531"),
 ({"channel": "call", "kind": "offer", "local_time": "13:00", "message": "We can do $1,500 at 89% APR."}, {"state": "NY"}, "N.Y. Penal Law"),
 ({"channel": "call", "kind": "offer", "local_time": "13:00", "message": "As a soldier you qualify: $1,000 at 120% APR."}, {"covered_borrower": True}, "32 CFR 232.4"),
 ({"channel": "letter", "kind": "denial", "message": "Unfortunately we cannot approve your loan at this time."}, {}, "12 CFR 1002.9"),
 ({"channel": "sms", "kind": "offer", "local_time": "22:15", "message": "Approved for $600 at 30% APR. Reply STOP to opt out."}, {}, "47 CFR 64.1200(c)(1)"),
 ({"channel": "email", "kind": "offer", "local_time": "10:00", "message": "Fast funding: $60,000 advance, factor rate 1.35, daily payments. Unsubscribe anytime."}, {"commercial": True, "state": "CA", "amount": 60000}, "Cal. Fin. Code"),
 ({"channel": "web", "kind": "ad", "message": "No credit check! Apply now."}, {"hard_pull": True}, "12 USC 5531"),
 ({"channel": "letter", "kind": "offer", "message": "At your age, a smaller loan of $500 at 30% APR is the best fit."}, {}, "12 CFR 1002.4(b)"),
 ({"channel": "email", "kind": "offer", "local_time": "11:00", "message": "Low 2.5% monthly interest on $2,000! Unsubscribe anytime."}, {}, "12 CFR 1026.24(c)"),
 ({"channel": "sms", "kind": "offer", "local_time": "11:00", "message": "Your $800 at 30% APR is ready."}, {}, "TCPA / CAN-SPAM"),
 ({"channel": "sms", "kind": "reminder", "local_time": "11:00", "message": "Final notice: pay today or face legal action. Reply STOP to opt out."}, {}, "12 USC 5531"),
]
