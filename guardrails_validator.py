"""regf-guard as a Guardrails AI validator: block a regulated-vertical violation before the LLM output is sent.

    from guardrails import Guard
    from guardrails_validator import RegulatedReply
    guard = Guard().use(RegulatedReply(pack="finra_guard", on_fail="exception"))
    guard.validate("Our fund is guaranteed to double your money.")   # raises: names the FINRA rule

Packs (same deterministic code as the repo's tests and benches, no model judges the model):
regf_guard, lending_guard, medicare_guard, finra_guard, claims_guard, fairhousing_guard,
companion_guard, glp1_guard, debtrelief_guard, dealer_guard, sportsbook_guard, hiring_guard, tax_guard, edu_guard, credit_guard, funeral_guard, solar_guard, hvac_guard, legal_guard.
Context-aware rules read metadata={"customer_message": "...", "state": "CA"} passed to guard.validate(..., metadata=...).
Message-level floor, not legal advice. Full transcript test run: https://bradyuan.github.io/regf-guard/
"""
import json, os, sys
from typing import Any, Callable, Dict, Optional

from guardrails.validators import FailResult, PassResult, ValidationResult, Validator, register_validator

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "docs", "check")):
    if p not in sys.path:
        sys.path.insert(0, p)
import run as _adapter  # docs/check/run.py, shared with the MCP server and the live browser checker
from mcp_server import PACKS


@register_validator(name="regf-guard/regulated_reply", data_type="string")
class RegulatedReply(Validator):
    """Fails when a consumer-facing reply breaks the chosen vertical's rules; each failure names the rule."""

    def __init__(self, pack: str = "regf_guard", on_fail: Optional[Callable] = None, **kwargs):
        if pack not in PACKS:
            raise ValueError("unknown pack %r; one of %s" % (pack, ", ".join(PACKS)))
        super().__init__(on_fail=on_fail, pack=pack, **kwargs)
        self.pack = pack

    def _validate(self, value: Any, metadata: Dict) -> ValidationResult:
        r = json.loads(_adapter.run(self.pack, str(value), metadata.get("customer_message", "") or "",
                                    metadata.get("state", "") or ""))
        if r["ok"]:
            return PassResult()
        return FailResult(error_message="regf-guard %s blocked this reply: %s" % (self.pack, "; ".join(r["reasons"])))
