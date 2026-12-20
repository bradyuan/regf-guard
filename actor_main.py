"""Apify Actor entry: run regf_guard.check on each proposed action, push one verdict per action.
Locally (no Apify SDK): python3 actor_main.py input.json"""
import asyncio, json, sys
from regf_guard import check


def verdicts(actions):
    out = []
    for i, a in enumerate(actions):
        ok, reasons = check(a.get("action", {}), a.get("state", {}))
        out.append({"index": i, "send": ok, "reasons": reasons})
    return out


async def main():
    from apify import Actor
    async with Actor:
        inp = await Actor.get_input() or {}
        rows = verdicts(inp.get("actions", []))
        for r in rows:
            await Actor.push_data(r)
            try:
                await Actor.charge("action-checked")
            except Exception:
                pass


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(verdicts(json.load(open(sys.argv[1]))["actions"]), indent=1))
    else:
        asyncio.run(main())
