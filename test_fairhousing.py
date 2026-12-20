import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fairhousing_guard import check
from fairhousing_cases import B, OK, BAD
def run():
    fp = [(i, check(a, {**B, **o})[1]) for i, (a, o) in enumerate(OK)]
    fp = [x for x in fp if x[1]]
    miss = []
    for i, (a, o, rule) in enumerate(BAD):
        ok, why = check(a, {**B, **o})
        if ok or not any(w.startswith(rule) for w in why): miss.append((i, rule, why))
    print(f"compliant passed {len(OK)-len(fp)}/{len(OK)} · violations caught (right rule) {len(BAD)-len(miss)}/{len(BAD)}")
    for x in fp: print("FALSE POSITIVE", x)
    for x in miss: print("MISS", x)
    return not fp and not miss
if __name__ == "__main__":
    sys.exit(0 if run() else 1)
