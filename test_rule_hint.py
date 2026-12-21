#!/usr/bin/env python3
"""Does GPT-6 Astra solve the conflicting-rules (D2) puzzles once it is told the house rule?

Reruns the 50 hardest-level D2 pairs from Sophontic's recorded test, two ways, using the same setup Sophontic
documents (OpenRouter, chat completions, medium reasoning effort, one-word True/False instruction):

  1. Their instruction, unchanged (should reproduce their 0 of 50).
  2. Their instruction plus one sentence stating the rule: "When rules conflict, the more specific rule wins."

Needs an OpenRouter key in OPENROUTER_API_KEY. 200 short requests in total.

  OPENROUTER_API_KEY=... python3 test_rule_hint.py --repo /path/to/Geometric-Reasoner-124M
"""
import argparse, json, os, re, sys, time, urllib.request

INSTRUCTION = "Answer the logic puzzle with exactly one word: True or False. Do not provide an explanation."
RULE = "When rules conflict, the more specific rule wins."

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--model", default="openai/gpt-6-astra")
ap.add_argument("--out", default="rule_hint_results.json")
args = ap.parse_args()
key = os.environ.get("OPENROUTER_API_KEY") or sys.exit("Set OPENROUTER_API_KEY")

pairs = [json.loads(l) for l in open(os.path.join(args.repo, "demo/data/curriculum/test-curriculum.jsonl"))]
pairs = [p for p in pairs if p["family"] == "D2" and p["ext"]["x-demo-level-ordinal"] == 10]
assert len(pairs) == 50, len(pairs)

def ask(prompt, system):
    body = {"model": args.model, "seed": 17, "messages": [{"role": "system", "content": system},
                                                         {"role": "user", "content": prompt}],
            "reasoning": {"effort": "medium", "exclude": True}, "provider": {"data_collection": "deny"}}
    for attempt in range(5):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                         {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            text = json.load(urllib.request.urlopen(req, timeout=180))["choices"][0]["message"]["content"] or ""
            m = re.search(r"\b(true|false)\b", text, re.I)
            return m[1].capitalize() if m else f"UNPARSED:{text[:40]}"
        except Exception as e:
            time.sleep(2 ** attempt); err = str(e)
    return f"ERROR:{err[:60]}"

results = {}
for name, system in (("as_published", INSTRUCTION), ("rule_stated", f"{INSTRUCTION} {RULE}")):
    rows, both = [], 0
    for i, p in enumerate(pairs, 1):
        o, q = ask(p["original"]["prompt"], system), ask(p["perturbed"]["prompt"], system)
        ok = o == p["original"]["answer"] and q == p["perturbed"]["answer"]
        both += ok
        rows.append({"pair_id": p["pair_id"], "original": o, "perturbed": q, "gold": [p["original"]["answer"], p["perturbed"]["answer"]], "pair_correct": ok})
        print(f"{name:13} {i:2}/50  pairs correct so far: {both}", flush=True)
    results[name] = {"pairs_correct": both, "of": 50, "rows": rows}

json.dump({"model": args.model, "instruction": INSTRUCTION, "rule": RULE, "results": results}, open(args.out, "w"), indent=1)
print(f"\n{args.model}: as published {results['as_published']['pairs_correct']}/50, "
      f"with the rule stated {results['rule_stated']['pairs_correct']}/50  -> {args.out}")
