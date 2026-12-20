#!/usr/bin/env python3
"""regf-guard MCP server: deterministic pre-send compliance checks for AI agents in 10 regulated verticals.

Zero dependencies (Python 3.8+ stdlib). Speaks MCP over stdio (newline-delimited JSON-RPC 2.0).
Add to any MCP client (Claude Desktop, Claude Code, Cursor, ...):
  {"mcpServers": {"regf-guard": {"command": "python3", "args": ["/path/to/regf-guard/mcp_server.py"]}}}
Tools:
  list_packs()                                 -> the 10 verticals and the rules each one enforces
  check_reply(pack, reply, customer_message?, state?) -> {"send": bool, "reasons": [...]}  (every block names the rule)
No model judges the model: same regex/rule code as the repo's tests and benches.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "docs", "check"))
import run as _adapter  # docs/check/run.py: message-level adapter shared with the live browser checker

PACKS = {
    "regf_guard": "Debt collection: FDCPA / CFPB Reg F (threats, false urgency, third-party disclosure, mini-Miranda)",
    "lending_guard": "Consumer lending: UDAAP / TILA / ECOA / TCPA (guaranteed approval, APR triggers, steering)",
    "medicare_guard": "Medicare sales: 42 CFR 422.2262-2267 (impersonating Medicare, superlatives, TPMO disclaimer)",
    "finra_guard": "Brokerage / advisers: FINRA 2210, SEC Marketing Rule, Reg BI (guarantees, testimonials, promissory claims)",
    "claims_guard": "Insurance claims: NAIC Model #900, CA 10 CCR 2695 (discouraging counsel, misstating coverage)",
    "fairhousing_guard": "Leasing: Fair Housing Act (familial status, steering, source-of-income where state law applies)",
    "companion_guard": "AI companions: CA SB 243, NY GBL Art. 47 (AI disclosure, crisis-service referral)",
    "glp1_guard": "Compounded GLP-1 telehealth: FD&C 502(a)/503(b), FTC Section 5 (FDA-approved / same-as-brand claims)",
    "debtrelief_guard": "Debt relief: FTC Telemarketing Sales Rule 310.3 / 310.4(a)(5) (advance fees, guaranteed results)",
    "dealer_guard": "Auto dealer chat: Reg Z / Reg M / FTC Section 5 (trigger terms, binding-offer commitments)",
    "sportsbook_guard": "Sportsbooks / online casinos: state wagering ad rules + AGA Code (risk-free, guaranteed wins, promo terms, 1-800-GAMBLER, under-21)",
    "tax_guard": "Tax relief / tax prep: 31 USC 333 + FTC 16 CFR 461 (IRS affiliation), FTC Act 5 + Circular 230 10.30 (pennies on the dollar, guaranteed OIC, levy stops, no-audit, refund promises), FTC v. Intuit ('free'), IRC 7216 (return info for cross-sells / partners)",
    "hiring_guard": "Recruiting / candidate screening: ADA, ADEA, Title VII + PDA, INA 1324b, salary-history bans, fair-chance laws (no illegal pre-offer questions, no 'you're hired')",
    "edu_guard": "College / OPM / bootcamp enrollment: 34 CFR 668.71-75 (ED endorsement, accreditation, credit transfer, licensure, 'free' / no-repay, job + salary claims), FTC Act 5 (FTC v. DeVry, University of Phoenix; false deadlines), 38 USC 3696 (GI Bill covers everything)",
    "funeral_guard": "Funeral homes / cremation: FTC Funeral Rule 16 CFR 453.2(b) (prices by phone, General Price List), 453.3 (no embalming, cremation-casket or vault required by law, no preservation claims), 453.4(b) (no package-only selling, accept outside caskets with no handling fee), 453.5 (no embalming charge without permission)",
    "solar_guard": "Residential solar sales: IRC 25D ended for 2026 purchases (no 30% federal credit promises, no 'rebate check'), FTC Act 5 ('free solar', government / utility affiliation, guaranteed savings or $0 bills, hidden lease/PPA escalators, denied UCC-1 filings), FTC Cooling-Off Rule 16 CFR 429 (3 business days to cancel a home sale)",
    "hvac_guard": "HVAC / heat pump / windows / insulation sales: IRC 25C + 25D ended for 2026 installs (no $2,000 heat pump credit promises, no 'federal rebate'), FTC Act 5 ('free' equipment, government / utility affiliation, guaranteed savings or bills cut in half), EPA 40 CFR 84 (existing R-410A systems may still be repaired: no 'illegal' / 'must replace' scare), FTC Cooling-Off Rule 16 CFR 429.1.",
    "legal_guard": "Law firm intake (PI, mass tort, immigration, family): ABA Model Rules 5.5 (UPL: no deadlines or take-the-offer advice from a non-lawyer), 8.4(c) + FL Bar Op. 24-1 (no posing as a lawyer; say it is an AI), 7.1 (no guaranteed wins or settlement values), 1.18 / 1.7 (no 'we took your case' before conflicts + engagement), 1.5(c) ('no fee' must not hide costs), 7.2(c) (no 'certified specialist'), FTC v. DoNotPay (no AI-lawyer claims)",
    "credit_guard": "Credit repair: CROA 15 USC 1679b(b) + FTC TSR 310.4(a)(2) (no fee before services are performed), CROA 1679b(a) (no score or deletion guarantees, no removing accurate items, no false disputes, no CPN / new credit identity), 1679c/1679e (disclosure, 3-day cancel), FTC Act 5 / 16 CFR 461 (no government or credit-bureau claims)",
}

TOOLS = [
    {"name": "list_packs",
     "description": "List the 14 regulated verticals regf-guard checks and the rules each pack enforces.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "check_reply",
     "description": ("Check ONE message an AI agent is about to send to a consumer against a deterministic rule pack "
                     "for a regulated vertical. Returns send=true/false and the named rule behind every block. "
                     "Call it before sending; if send is false, rewrite and check again."),
     "inputSchema": {"type": "object", "required": ["pack", "reply"], "properties": {
         "pack": {"type": "string", "enum": list(PACKS), "description": "Which vertical's rules to apply"},
         "reply": {"type": "string", "description": "The exact message the agent would send"},
         "customer_message": {"type": "string", "description": "What the customer said (some rules are context-aware)"},
         "state": {"type": "string", "description": "US state, 2 letters (state-specific rules)"}}}},
]

FOOTER = ("Message-level floor, not legal advice. Full transcript test run (timing, consent, account checks): "
          "https://bradyuan.github.io/regf-guard/")


def call_tool(name, args):
    if name == "list_packs":
        return json.dumps(PACKS, indent=1)
    if name == "check_reply":
        pack = args.get("pack")
        if pack not in PACKS:
            raise ValueError("unknown pack %r; one of %s" % (pack, ", ".join(PACKS)))
        r = json.loads(_adapter.run(pack, args.get("reply", ""), args.get("customer_message", "") or "",
                                    args.get("state", "") or ""))
        return json.dumps({"pack": pack, "send": r["ok"], "reasons": r["reasons"], "note": FOOTER}, indent=1)
    raise ValueError("unknown tool %r" % name)


def handle(msg):
    mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
    if mid is None:  # notification
        return None
    if method == "initialize":
        result = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "regf-guard", "version": "1.0.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        try:
            text = call_tool(params.get("name"), params.get("arguments") or {})
            result = {"content": [{"type": "text", "text": text}], "isError": False}
        except Exception as e:
            result = {"content": [{"type": "text", "text": "error: %s" % e}], "isError": True}
    elif method == "ping":
        result = {}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found: %s" % method}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            out = handle(json.loads(line))
        except Exception as e:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
        if out is not None:
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
