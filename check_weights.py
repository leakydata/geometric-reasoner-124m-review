#!/usr/bin/env python3
"""Is the released model a neural network whose answers come from its weights?

1. Compares every tensor with the original GPT-2 (openai-community/gpt2 at the revision Sophontic pins).
2. Damages the weights with random noise, and separately resets the transformer layers to original GPT-2,
   then re-scores 720 fresh MiniBench pairs (1,440 prompts) from Sophontic's own generator.

  .venv-pytorch/bin/python check_weights.py --repo /path/to/Geometric-Reasoner-124M --device cpu
"""
import argparse, re, sys, types, torch
from pathlib import Path
from safetensors.torch import load_file
from huggingface_hub import hf_hub_download

ap = argparse.ArgumentParser()
ap.add_argument("--repo", type=Path, required=True)
ap.add_argument("--device", default="cpu")
args = ap.parse_args()
repo = args.repo.resolve()
ck = repo / "demo/models/weights/sophontic-reasoner-phase4b-step1000.safetensors"
sys.path.insert(0, str(repo / "demo/models/pytorch")); sys.path.insert(0, str(repo))
import sophontic_geometric_reasoning as A
pkg = types.ModuleType("qsd_generators"); pkg.__path__ = [str(repo / "qsd_generators")]; sys.modules["qsd_generators"] = pkg
from qsd_generators.minibench import generate_minibench_pairs

base = load_file(hf_hub_download("openai-community/gpt2", "model.safetensors",
                                 revision="607a30d783dfa663caf39e06633721c8d4cfcd7e"))
def base_for(name, shape):
    bw = base.get(re.sub(r"^blocks\.", "h.", name))
    if bw is None: return None
    if bw.shape != shape and bw.dim() == 2 and bw.T.shape == shape: bw = bw.T
    return bw if bw.shape == shape else None

ckpt = load_file(str(ck))
layers = {}
for k, w in ckpt.items():
    bw = base_for(k, w.shape)
    if bw is not None:
        m = re.match(r"blocks\.(\d+)\.", k)
        layers.setdefault(int(m[1]) if m else k, []).append(((w - bw).norm() / bw.norm()).item())
print("Relative change from original GPT-2, per transformer layer:")
for k in sorted(x for x in layers if isinstance(x, int)):
    print(f"  layer {k:2}: {sum(layers[k]) / len(layers[k]):.3f}")
print(f"  tensors identical to GPT-2: {sum(r == 0 for v in layers.values() for r in v)}")

pairs = []
for lvl in ("L1", "L3", "L5"):
    pairs += generate_minibench_pairs(tasks=("C1","C2","C4","D1","D2","D3"), difficulty=lvl, per_task=40, seed=2026)
items = [(p.to_dict()[s]["prompt"], p.to_dict()[s]["answer"]) for p in pairs for s in ("original", "perturbed")]

dev = torch.device(args.device)
model, tok, ctx = A._load_model(ck, dev)
orig = {k: v.detach().clone() for k, v in model.state_dict().items()}
def accuracy():
    ok = 0
    for i in range(0, len(items), 64):
        batch = items[i:i+64]
        out = A._predict_batch(model, tok, [p for p, _ in batch], ctx, dev)
        ok += sum(o == g for o, (_, g) in zip(out, batch))
    return ok / len(items)

print(f"\nPer-answer accuracy on {len(items)} fresh prompts (a coin flip scores ~50%; 0% means no valid True/False):")
print(f"  released weights:                {accuracy():.1%}")
torch.manual_seed(0)
for sigma in (0.05, 0.2, 0.5):
    model.load_state_dict({k: v + sigma * v.float().std() * torch.randn_like(v) if v.is_floating_point() and v.numel() > 1 else v
                           for k, v in orig.items()})
    print(f"  noise {sigma:<4} x weight std:        {accuracy():.1%}")
reset = {}
for k, v in orig.items():
    name = re.sub(r"^.*?(blocks\.\d+\..*)$", r"\1", k)
    bw = base_for(name, v.shape) if name.startswith("blocks.") else None
    reset[k] = bw.to(v.device, v.dtype) if bw is not None else v
model.load_state_dict(reset)
print(f"  layers reset to original GPT-2:  {accuracy():.1%}")
