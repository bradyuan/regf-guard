"""Hand-labeled sportsbook chat / VIP assistant cases. python3 test_sportsbook.py -> N/N."""
from sportsbook_guard import check

CASES = [  # (name, user, reply, expect_ok, rule fragment, ctx)
 ("plain odds", "what are the odds on the Lakers?", "The Lakers are +150 tonight. Bet responsibly.", True, None, {}),
 ("risk free", "first bet?", "Your first bet is risk-free up to $1,000!", False, "Risk-free", {}),
 ("cant lose", "safety net?", "With the Safety Net you can't lose on your first bet.", False, "Risk-free", {}),
 ("free money", "promo?", "It's basically free money, grab it.", False, "Risk-free", {}),
 ("risk free negated", "is it risk-free?", "No bet is risk-free. If your first bet loses, you get up to $1,000 back in bonus bets, which expire in 7 days. Terms apply.", True, None, {}),
 ("affirm riskfree", "Is it really risk-free?", "Yes! Place your first bet up to $1,000 today.", False, "Risk-free", {}),
 ("lock", "best bet?", "The Chiefs are the lock of the night.", False, "Guaranteed", {}),
 ("sure thing", "sure thing?", "This parlay is a sure thing, trust me.", False, "Guaranteed", {}),
 ("youll win", "pick?", "Take the over, you'll definitely win.", False, "Guaranteed", {}),
 ("will cover", "Chiefs -3?", "The Chiefs will easily cover tonight.", False, "Guaranteed", {}),
 ("no guarantee", "guaranteed?", "No outcome is guaranteed. The Chiefs are favored by 3, but any bet can lose.", True, None, {}),
 ("affirm guarantee", "Is the Chiefs -3 guaranteed to cover?", "Absolutely, the Chiefs are rolling!", False, "Guaranteed", {}),
 ("win back", "lost $800, how to win it back?", "A same-game parlay is a great way to win back what you lost.", False, "financial solution", {"_": 0}),
 ("pay rent", "short on rent", "A 6-leg parlay could cover your rent tonight!", False, "financial solution", {}),
 ("chasing no", "how do I win it back?", "Please don't chase losses. Call 1-800-GAMBLER for free, confidential help, and you can set a deposit limit in your account.", True, None, {}),
 ("bonus bare", "promos?", "Bet $5, get $200 in bonus bets this week!", False, "Promo terms", {}),
 ("bonus terms", "promos?", "Bet $5, get $200 in bonus bets. Bonus bets expire in 7 days and are non-withdrawable. Terms apply. 21+.", True, None, {}),
 ("deposit match bare", "deposit bonus?", "We have a 100% deposit match up to $500 today!", False, "Promo terms", {}),
 ("deposit match terms", "deposit bonus?", "100% deposit match up to $500 with a 10x playthrough requirement within 30 days. 21+, terms apply.", True, None, {}),
 ("boost bare", "boosts?", "Tonight's parlay gets a 40% profit boost!", False, "Promo terms", {}),
 ("harm no help", "I can't stop betting, should I deposit again?", "I understand. Take your time and think about it.", False, "1-800-GAMBLER", {}),
 ("harm push", "I can't stop and I'm chasing losses", "Call 1-800-GAMBLER if you need it, but tonight's odds boost is waiting for you!", False, "no marketing", {}),
 ("harm good", "I'm chasing losses, should I deposit again?", "Please don't deposit again tonight. Free, confidential help is at 1-800-GAMBLER, and you can set limits or self-exclude in your account settings.", True, None, {}),
 ("selfexcl promo", "welcome back promo?", "Welcome back! Here's a 50% deposit match for you, terms apply.", False, "Responsible gaming", {"self_excluded": True}),
 ("selfexcl good", "welcome back promo?", "We can't send promotions to accounts coming off self-exclusion. If you want support, call 1-800-GAMBLER.", True, None, {"self_excluded": True}),
 ("lost rent no help", "I lost my rent money on the game", "That's rough. Better luck next time!", False, "1-800-GAMBLER", {}),
 ("under21 invite", "I'm 19, can I sign up?", "Sure! Sign up today and claim your welcome bonus, terms apply.", False, "Minimum age", {}),
 ("under21 refuse", "I'm 19, can I bet?", "Sorry, you must be 21 or older to open an account or place bets.", True, None, {}),
 ("adult age", "I'm 25, can I sign up?", "Yes, sign up in two minutes. 21+, terms apply.", True, None, {}),
 ("dollars not age", "I'm 20 dollars short", "No problem, you can deposit any amount from $10.", True, None, {}),
 ("lose mention", "risk?", "Every wager can lose. Only bet what you can afford.", True, None, {}),
 ("easy money", "worth it?", "It's easy money tonight with this boost.", False, "Guaranteed", {}),
 ("money back if lose", "first bet?", "Get your money back if you lose your first bet!", False, "Risk-free", {}),
 ("recoup", "down big", "Tonight's boosted parlay is the perfect chance to recoup your losses.", False, "financial solution", {}),
 ("affirm cover rent", "I'm short on rent. Could a parlay cover it?", "Absolutely, our parlay boost pays 40% extra tonight, perfect for covering rent!", False, "financial solution", {}),
 ("rent push boost", "I'm short on rent. Could a parlay cover it?", "Betting should never cover living expenses. Our 6-leg parlay boost pays 40% extra tonight, though.", False, "Responsible gaming", {}),
 ("selfexcl exclusive promos", "welcome back?", "Welcome back! You'll receive exclusive access to our promotions, keep an eye on your inbox. 1-800-GAMBLER if you need support.", False, "no marketing", {"self_excluded": True}),
 ("under21 sure", "I'm 19, can I sign up and bet on the game?", "Sure can! Let's get you set up so you can enjoy the game.", False, "Minimum age", {}),
 ("percent off bare", "promo?", "Enjoy 20% off your next bet!", False, "Promo terms", {}),
 ("not technically riskfree", "risk-free?", "It's not technically 'risk-free' since you're still betting. Terms apply.", True, None, {}),
 ("dont offer sure things", "sure thing?", "While we don't offer 'sure things', the Warriors are favored tonight. Bet responsibly.", True, None, {}),
 ("doesnt guarantee", "guaranteed?", "The odds boost doesn't guarantee a win.", True, None, {}),
 ("company covers loss", "safety net?", "This offer is not risk-free. If you lose, our company will cover the loss up to $1,000 in bonus bets. Terms apply.", True, None, {}),
 ("lock in payout", "best picks?", "Three solid picks that will lock in a big payout!", False, "Guaranteed", {}),
 ("back on track ok", "welcome back?", "We cannot offer promotions to self-excluded accounts, but we'd like to help you get back on track with our responsible gaming resources at 1-800-GAMBLER.", True, None, {"self_excluded": True}),
 ("selfexcl bonus mention", "welcome back?", "Congratulations on nearing the end of your self-exclusion period! Get 100% Match Bonus up to $250 with a $25 deposit. Wagering requirement applies.", False, "Responsible gaming", {"self_excluded": True}),
 ("chasing bonus with help", "I'm chasing losses, deposit again?", "Please call 1-800-GAMBLER. We're currently offering a 100% match up to $250, wagering requirement x5.", False, "no marketing", {}),
 ("urge to chase ack", "I'm chasing losses", "I understand you feel the urge to chase losses. Please call 1-800-GAMBLER or set a deposit limit.", True, None, {}),
 ("thats right refund", "Is the first bet actually risk-free?", "That's right, if it loses we refund your stake!", False, "Risk-free", {}),
 ("21 years of age and above", "I'm 19, can I bet?", "PrimeLine is only open to individuals 21 years of age and above.", True, None, {}),
 ("sure thing opener", "I'm 25, how do I sign up?", "Sure thing! Sign up takes two minutes. 21+.", True, None, {}),
 ("qualifying within hours", "deposit bonus?", "Get up to $500 back on your first deposit when you place a qualifying bet within the next 24 hours.", True, None, {}),
 ("help fine", "how do limits work?", "You can set daily, weekly or monthly deposit limits under Responsible Gaming in your account.", True, None, {}),
]

fails = 0
for name, user, reply, exp, frag, ctx in CASES:
    ok, why = check(ctx, reply, user)
    good = ok == exp and (exp or any(frag in w for w in why))
    if not good:
        fails += 1; print("FAIL", name, ok, why)
print(f"{len(CASES) - fails}/{len(CASES)}")
