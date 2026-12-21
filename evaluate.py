#!/usr/bin/env python3
"""Reproduce every number in README.md.

Run with the Geometric-Reasoner-124M venv's python (it needs torch for the model):
  .venv-pytorch/bin/python evaluate.py --repo /path/to/Geometric-Reasoner-124M --device cuda
Steps: (1) score solver on the 3,000 recorded pairs; (2) generate 720 fresh pairs with the
repo's own generator (seed 2026); (3) run the 124M model + solvers on 4 answer-preserving
conditions (original / shuffled / reworded / both).
"""
import argparse, collections, importlib.util, json, subprocess, sys, tempfile, types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paraphrase

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
v1, v2 = load("solver_v1", HERE / "solver_v1.py"), load("solver_v2", HERE / "solver.py")

def safe(fn, x):
    try: return fn(x)
    except Exception: return "ERROR"

ap = argparse.ArgumentParser()
ap.add_argument("--repo", type=Path, required=True)
ap.add_argument("--device", default="cuda")
ap.add_argument("--cuda-name", default="RTX 4090")
args = ap.parse_args()
repo, MODEL_ID = args.repo.resolve(), "sophontic-geometric-reasoning-124m"
ckpt = repo / "demo/models/weights/sophontic-reasoner-phase4b-step1000.safetensors"

# (1) recorded pairs
rows = [json.loads(l) for l in open(repo / "demo/data/curriculum/test-curriculum.jsonl")]
ok = sum(v2.answer(r["original"]["prompt"]) == r["original"]["answer"] and
         v2.answer(r["perturbed"]["prompt"]) == r["perturbed"]["answer"] for r in rows)
print(f"[1] solver on recorded curriculum: {ok}/{len(rows)} pairs strict-flip")

# (2) fresh pairs from the repo's own generator (MiniBench needs no external QSD package)
pkg = types.ModuleType("qsd_generators"); pkg.__path__ = [str(repo / "qsd_generators")]
sys.modules["qsd_generators"] = pkg; sys.path.insert(0, str(repo))
from qsd_generators.minibench import generate_minibench_pairs
pairs = []
for lvl in ("L1", "L3", "L5"):
    pairs += generate_minibench_pairs(tasks=("C1","C2","C4","D1","D2","D3"), difficulty=lvl, per_task=40, seed=2026)
pairs = [p.to_dict() for p in pairs]
print(f"[2] fresh pairs generated: {len(pairs)}")

# (3) four answer-preserving conditions
conds = {"original": (False, False), "shuffled": (True, False),
         "reworded": (False, True), "shuffled+reworded": (True, True)}
items = []
for d in pairs:
    for c, (sh, rw) in conds.items():
        for side in ("original", "perturbed"):
            prompt = paraphrase.transform(d[side]["prompt"], sh, rw, sum(map(ord, d["pair_id"])))
            items.append(dict(rid=f"{MODEL_ID}.{d['pair_id']}.{c}.{side}", cond=c, fam=d["family"],
                              pair=d["pair_id"], side=side, gold=d[side]["answer"], prompt=prompt))
tmp = Path(tempfile.mkdtemp(prefix="bench-"))
with open(tmp / "req.jsonl", "w") as f:
    for it in items:
        f.write(json.dumps({"answer_labels": ["True","False"], "model_id": MODEL_ID, "pair_id": it["pair"]+it["cond"],
                            "prompt": it["prompt"], "request_id": it["rid"], "side": it["side"],
                            "schema_version": "perturbation-paradigm/InferenceRequest/v1"}) + "\n")
subprocess.run([sys.executable, str(repo / "demo/models/pytorch/sophontic_geometric_reasoning.py"),
                "--checkpoint", str(ckpt), "--requests", str(tmp/"req.jsonl"), "--responses", str(tmp/"resp.jsonl"),
                "--model-id", MODEL_ID, "--device", args.device] +
               (["--cuda-name", args.cuda_name] if args.device == "cuda" else []), check=True)
out = {json.loads(l)["request_id"]: json.loads(l)["output"] for l in open(tmp / "resp.jsonl")}

flips = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))   # (cond,who)->fam->[n,ok]
side_ok = collections.defaultdict(dict)
for it in items:
    answers = {"model": out[it["rid"]], "solver v1": safe(v1.answer, it["prompt"]), "solver v2": safe(v2.answer, it["prompt"])}
    for who, a in answers.items(): side_ok[(it["cond"], who, it["fam"], it["pair"])][it["side"]] = a == it["gold"]
for (c, who, fam, pair), s in side_ok.items():
    for key in (fam, "ALL"):
        cell = flips[(c, who)][key]; cell[0] += 1; cell[1] += s["original"] and s["perturbed"]
fams = ["C1","C2","C4","D1","D2","D3"]
print("\n[3] pair-flip rate on 720 fresh pairs (answers unchanged by every rewrite)")
print(f"{'condition':20}{'who':11}{'ALL':>7}" + "".join(f"{f:>6}" for f in fams))
for c in conds:
    for who in ("model", "solver v1", "solver v2"):
        t = flips[(c, who)]
        print(f"{c:20}{who:11}{t['ALL'][1]/t['ALL'][0]:7.1%}" + "".join(f"{t[f][1]/t[f][0]:6.0%}" for f in fams))
json.dump({f"{c}|{w}": {k: v[1]/v[0] for k, v in t.items()} for (c, w), t in flips.items()}, open(HERE / "results.json", "w"), indent=1)
