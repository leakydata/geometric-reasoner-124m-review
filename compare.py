"""Score the symbolic baseline on the repo's 3,000 MiniBench pairs vs the recorded model results."""
import json, sys, collections, time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from solver import answer
REPO = sys.argv[1]
rows = [json.loads(l) for l in open(f"{REPO}/demo/data/curriculum/test-curriculum.jsonl")]
t = time.perf_counter(); st = collections.defaultdict(lambda: [0, 0, 0, 0]); fails = []
for r in rows:
    o, p = answer(r["original"]["prompt"]), answer(r["perturbed"]["prompt"])
    ok_o, ok_p = o == r["original"]["answer"], p == r["perturbed"]["answer"]
    for key in (r["family"], f'L{r["ext"]["x-demo-level-ordinal"]}', "ALL"):
        s = st[key]; s[0] += 1; s[1] += ok_o; s[2] += ok_p; s[3] += ok_o and ok_p
    if not (ok_o and ok_p): fails.append((r["pair_id"], o, p))
print(f"solved {2*len(rows)} prompts in {time.perf_counter()-t:.2f}s")
for k in sorted(st, key=lambda k: (k == "ALL", str(k))):
    n, a, b, c = st[k]; print(f"{k:>4} n={n:<5} orig {a/n:6.1%}  pert {b/n:6.1%}  pair-flip {c/n:6.1%}")
print("failures:", len(fails)); print(*fails[:10], sep="\n")
