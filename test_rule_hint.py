#!/usr/bin/env python3
"""Does GPT-6 Astra solve the conflicting-rules (D2) puzzles once it is told the house rule?

Reruns the 50 hardest-level D2 pairs from Sophontic's recorded test with the setup Sophontic documents (one-word
True/False instruction, medium reasoning effort, seed 17), two ways:

  as_published  their instruction unchanged (should reproduce their 0 of 50)
  rule_stated   their instruction plus one sentence: "When rules conflict, the more specific rule wins."

Works with an OpenAI key (OPENAI_API_KEY, model gpt-6-astra) or an OpenRouter key (OPENROUTER_API_KEY,
model openai/gpt-6-astra). Tracks cost from the token counts the API returns and stops before --budget.

  OPENAI_API_KEY=... python3 test_rule_hint.py --repo /path/to/Geometric-Reasoner-124M
  options: --published-pairs N (default 50; fewer = cheaper check of the published setup), --budget USD
"""
import argparse, json, os, re, sys, time, urllib.request, urllib.error

INSTRUCTION = "Answer the logic puzzle with exactly one word: True or False. Do not provide an explanation."
RULE = "When rules conflict, the more specific rule wins."
PRICE_IN, PRICE_OUT = 10 / 1e6, 50 / 1e6          # USD per token, GPT-6 Astra list price

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--published-pairs", type=int, default=50)
ap.add_argument("--budget", type=float, default=13.0)
ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "rule_hint_results.json"))
args = ap.parse_args()
if os.environ.get("OPENAI_API_KEY"):
    URL, KEY, MODEL = "https://api.openai.com/v1/chat/completions", os.environ["OPENAI_API_KEY"], "gpt-6-astra"
    def body(system, prompt, seed=True):
        b = {"model": MODEL, "reasoning_effort": "medium",
             "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
        if seed: b["seed"] = 17
        return b
elif os.environ.get("OPENROUTER_API_KEY"):
    URL, KEY, MODEL = "https://openrouter.ai/api/v1/chat/completions", os.environ["OPENROUTER_API_KEY"], "openai/gpt-6-astra"
    def body(system, prompt, seed=True):
        b = {"model": MODEL, "reasoning": {"effort": "medium", "exclude": True}, "provider": {"data_collection": "deny"},
             "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
        if seed: b["seed"] = 17
        return b
else:
    sys.exit("Set OPENAI_API_KEY or OPENROUTER_API_KEY")

pairs = [json.loads(l) for l in open(os.path.join(args.repo, "demo/data/curriculum/test-curriculum.jsonl"))]
pairs = [p for p in pairs if p["family"] == "D2" and p["ext"]["x-demo-level-ordinal"] == 10]
assert len(pairs) == 50, len(pairs)
spent = 0.0
use_seed = True

def ask(prompt, system):
    global spent, use_seed
    err = ""
    for attempt in range(6):
        if spent >= args.budget: return "BUDGET"
        try:
            req = urllib.request.Request(URL, json.dumps(body(system, prompt, use_seed)).encode(),
                                         {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(req, timeout=300))
            u = d.get("usage", {})
            spent += u.get("prompt_tokens", 0) * PRICE_IN + u.get("completion_tokens", 0) * PRICE_OUT
            text = d["choices"][0]["message"]["content"] or ""
            m = re.search(r"\b(true|false)\b", text, re.I)
            return m[1].capitalize() if m else f"UNPARSED:{text[:40]}"
        except urllib.error.HTTPError as e:
            err = e.read().decode()[:200]
            if e.code == 400 and use_seed and "seed" in err: use_seed = False; continue
            if e.code in (401, 403, 404): return f"ERROR:{err}"
            time.sleep(2 ** attempt)
        except Exception as e:
            err = str(e)[:200]; time.sleep(2 ** attempt)
    return f"ERROR:{err}"

results = {}
for name, system, n in (("rule_stated", f"{INSTRUCTION} {RULE}", 50),
                        ("as_published", INSTRUCTION, args.published_pairs)):
    rows, both = [], 0
    for i, p in enumerate(pairs[:n], 1):
        o, q = ask(p["original"]["prompt"], system), ask(p["perturbed"]["prompt"], system)
        if "BUDGET" in (o, q) or o.startswith("ERROR") or q.startswith("ERROR"):
            print(f"stopping: {o} {q}", flush=True); break
        ok = o == p["original"]["answer"] and q == p["perturbed"]["answer"]
        both += ok
        rows.append({"pair_id": p["pair_id"], "original": o, "perturbed": q,
                     "gold": [p["original"]["answer"], p["perturbed"]["answer"]], "pair_correct": ok})
        print(f"{name:13} {i:2}/{n}  pairs correct: {both}  spent ${spent:.2f}", flush=True)
    results[name] = {"pairs_correct": both, "of": len(rows), "rows": rows}

json.dump({"model": MODEL, "endpoint": URL, "instruction": INSTRUCTION, "rule": RULE, "seed_used": use_seed,
           "reasoning_effort": "medium", "estimated_cost_usd": round(spent, 2), "results": results},
          open(args.out, "w"), indent=1)
print(f"\n{MODEL}: told the rule {results['rule_stated']['pairs_correct']}/{results['rule_stated']['of']}, "
      f"as published {results.get('as_published', {}).get('pairs_correct')}/{results.get('as_published', {}).get('of')}"
      f"  (estimated ${spent:.2f}) -> {args.out}")
