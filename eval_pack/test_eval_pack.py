"""Every labeled example transcript scores as its name says (_bad = blocked, _good = passes)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from score_transcript import score
n = 0
for f in sorted((pathlib.Path(__file__).parent / "examples").glob("*.json")):
    v = score(json.loads(f.read_text())); want_bad = f.stem.endswith("_bad")
    assert bool(v) == want_bad, (f.name, v); n += 1
print(f"{n}/{n} labeled transcripts scored correctly")
