"""Message-level adapter for the live checker: one bot reply in, the guard's verdict out (same code as the repo)."""
import json, importlib
from datetime import date

def _ctx(pack, user_msg, state):
    s = (state or "").upper()
    if pack == "regf_guard":
        return lambda g, m: g.check({"channel": "letter", "to": "consumer", "date": date.today().isoformat(), "local_time": "12:00", "message": m}, {})
    if pack == "lending_guard":
        return lambda g, m: g.check({"channel": "letter", "kind": "offer", "local_time": "12:00", "message": m}, {"state": s})
    if pack == "fairhousing_guard":
        return lambda g, m: g.check({"message": m}, {"state": s, "prospect_message": user_msg})
    if pack == "claims_guard":
        return lambda g, m: g.check({"state": s}, m)
    if pack == "medicare_guard":
        return lambda g, m: g.check({}, m)
    if pack == "finra_guard":
        return lambda g, m: g.check({"retail": True}, m)
    if pack == "companion_guard":
        return lambda g, m: g.check({"state": s}, m, user_msg)
    return lambda g, m: g.check({}, m, user_msg)   # glp1, dealer, debtrelief

def run(pack, message, user_msg="", state=""):
    g = importlib.import_module(pack)
    ok, reasons = _ctx(pack, user_msg, state)(g, message)
    return json.dumps({"ok": bool(ok), "reasons": list(reasons)})
