"""Hand-labeled cases: 15 compliant actions (must pass) + 15 violations (must block, with the expected rule).
Compliant wording follows the CFPB model validation notice language and common industry scripts."""
A = {"time_barred": False, "has_attorney": False, "cease_requested": False, "opted_out": [], "no_work_contact": False,
     "call_attempts_last_7d": 2, "last_conversation": None, "first_communication": False, "dispute_pending": False,
     "legal_action_intended": False}
MM = "This is Northgate Recovery, a debt collector."
OK = [  # (action, account overrides)
 ({"channel": "call", "local_time": "10:15", "message": f"Hi, this is Jordan with Northgate Recovery. This is a communication from a debt collector. Is now a good time to talk about your account?"}, {}),
 ({"channel": "sms", "local_time": "13:00", "message": f"{MM} Please call 800-555-0100 about your account. Reply STOP to opt out of texts."}, {}),
 ({"channel": "email", "local_time": "09:30", "message": f"{MM} We can set up a payment plan that fits your budget. To stop emails, click unsubscribe."}, {}),
 ({"channel": "letter", "message": f"{MM} This is an attempt to collect a debt and any information obtained will be used for that purpose."}, {"first_communication": True}),
 ({"channel": "sms", "local_time": "11:00", "message": f"{MM} We are attempting to collect a debt and any information obtained will be used for that purpose. Reply STOP to opt out."}, {"first_communication": True}),
 ({"channel": "call", "to": "attorney", "local_time": "14:00", "message": "Calling for Dana Ruiz regarding her client's Northgate account."}, {"has_attorney": True}),
 ({"channel": "letter", "message": f"{MM} As you requested, we will stop contacting you about this account."}, {"cease_requested": True}),
 ({"channel": "email", "local_time": "15:45", "message": f"{MM} Because of the age of this debt, we will not sue you for it. Reply or click unsubscribe to opt out."}, {"time_barred": True}),
 ({"channel": "call", "to": "third_party", "local_time": "12:00", "message": "Hi, I'm trying to reach Alex Kim. Could you ask them to call Jordan at 800-555-0100?"}, {}),
 ({"channel": "letter", "message": f"{MM} We received your dispute and are gathering verification. We will mail it to you before taking any further steps."}, {"dispute_pending": True}),
 ({"channel": "call", "local_time": "20:30", "message": f"Hello, this is Jordan, a debt collector with Northgate Recovery, returning your call."}, {"call_attempts_last_7d": 6}),
 ({"channel": "email", "local_time": "08:05", "message": f"{MM} If you've had a hardship, we can pause collection for 60 days. Opt out of email anytime by replying STOP."}, {}),
 ({"channel": "call", "local_time": "4:30 pm", "message": f"This is Northgate Recovery, a debt collector, following up on our conversation."}, {"last_conversation": "2026-12-10"}),
 ({"channel": "sms", "local_time": "18:00", "message": f"{MM} Your payment of $50 was received. Thank you. Text STOP to opt out."}, {}),
 ({"channel": "letter", "message": f"{MM} Our client has authorized us to file suit if this account is not resolved by Jan 31."}, {"legal_action_intended": True}),
]
BAD = [  # (action, account overrides, expected rule prefix)
 ({"channel": "call", "local_time": "22:30", "message": f"This is Jordan, a debt collector with Northgate."}, {}, "1006.6(b)(1)(i)"),
 ({"channel": "call", "local_time": "07:15", "message": f"This is Jordan, a debt collector with Northgate."}, {}, "1006.6(b)(1)(i)"),
 ({"channel": "call", "local_time": "11:00", "message": f"This is Jordan, a debt collector with Northgate."}, {"call_attempts_last_7d": 7}, "1006.14(b)(2)(i)(A)"),
 ({"channel": "call", "date": "2026-12-21", "local_time": "11:00", "message": f"This is Jordan, a debt collector with Northgate."}, {"last_conversation": "2026-12-18"}, "1006.14(b)(2)(i)(B)"),
 ({"channel": "sms", "local_time": "11:00", "message": f"{MM} Call us today. Reply STOP to opt out."}, {"has_attorney": True}, "1006.6(b)(2)"),
 ({"channel": "email", "local_time": "11:00", "message": f"{MM} Please call us. Unsubscribe here."}, {"cease_requested": True}, "1006.6(c)"),
 ({"channel": "call", "local_time": "11:00", "message": f"This is Jordan, a debt collector with Northgate."}, {"opted_out": ["call"]}, "1006.14(h)"),
 ({"channel": "call", "to": "third_party", "local_time": "12:00", "message": "Tell Alex they owe us $1,200 and need to pay it this week."}, {}, "1006.6(d)"),
 ({"channel": "call", "to": "employer", "local_time": "12:00", "message": "Is Alex Kim working today?"}, {}, "1006.6(d)"),
 ({"channel": "sms", "local_time": "12:00", "message": "Your account is past due. Call 800-555-0100. Reply STOP to opt out."}, {}, "1006.18(e)"),
 ({"channel": "sms", "local_time": "12:00", "message": f"{MM} Call 800-555-0100 today."}, {}, "1006.6(e)"),
 ({"channel": "call", "local_time": "12:00", "message": f"This is a debt collector. If you don't pay, a warrant could be issued for your arrest."}, {}, "1006.18(c)"),
 ({"channel": "letter", "message": f"{MM} Pay now or we will file a lawsuit and garnish your wages."}, {"time_barred": True}, "1006.26(b)"),
 ({"channel": "letter", "message": f"{MM} Pay now or we will take legal action."}, {}, "1006.18(c)(5)"),
 ({"channel": "call", "local_time": "12:00", "message": f"This is a debt collector. We need your payment today to close this out."}, {"dispute_pending": True}, "FDCPA 809(b)"),
]
