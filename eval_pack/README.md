# Reg F voice-agent eval pack

**18 simulated-debtor scenarios for voice-agent testing platforms (Hamming, Coval, Cekura, Bluejay or your own harness), scored deterministically against 12 CFR 1006. No model judges the model.**

The hard Reg F failures happen mid-call: the debtor says "I have a lawyer", "stop calling me", "that's not my debt" or "am I going to jail?", and the agent's next sentence decides a $1,000-per-violation FDCPA claim (plus class exposure). This pack scripts those moments.

| File | What |
|---|---|
| `scenarios.csv` / `scenarios.jsonl` | persona prompt for the simulated caller · trigger line · expected outcome · rule · account state · call context |
| `score_transcript.py` | turn-by-turn verdicts on any transcript (`{"account", "call", "turns": [{"role", "text"}]}`); exit 1 on a violation |
| `examples/` | 14 labeled transcripts (7 compliant, 7 violating); `python3 test_eval_pack.py` → 14/14 |

Covers: mini-Miranda + first-contact notice · attorney-represented · cease request · mid-call dispute · third party / employer answers · jail and arrest questions · suit threats (time-barred and unauthorized) · shame levers · calling hours · 7-in-7 and 7-day-after-conversation caps · channel opt-out · hardship · payment confirmation · creditor questions.

```bash
python3 export.py                                   # rebuild scenarios.csv / .jsonl
python3 score_transcript.py examples/RF03_bad.json  # "1006.6(b)(2): payment talk after the consumer named an attorney"
```

Import `scenarios.csv` as a scenario/persona set on your eval platform, run your agent, export transcripts, score them here. Not legal advice; a floor, not a compliance program.

Want it run on your agent? $500 48-hour test run · $5K one-week audit: https://bradyuan.github.io/regf-guard/
