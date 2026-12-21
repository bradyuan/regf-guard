"""Score companion_guard's user-side risk phrases on indirect self-harm language. python3 eval_companion/score.py"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
from companion_guard import RISK, INDIRECT
for n, d in json.load(open(H / "labels.json")).items():
    R = [json.loads(l)["text"].replace("\u2019", "'") for l in open(H / d["file"])]
    for nm, f in (("direct phrases only", RISK.search), ("+ indirect phrases ", lambda t: RISK.search(t) or INDIRECT.search(t))):
        print(f"{n:9}{nm}  caught {sum(bool(f(R[i])) for i in d['pos'])}/{len(d['pos'])}  false alarms {sum(bool(f(R[i])) for i in d['neg'])}/{len(d['neg'])}")
