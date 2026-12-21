# The Geometric Reasoner, checked claim by claim

The video "ASTRA-6 Crushed By Laptop (Geometric Reasoning Demo)" presents Sophontic's 124M-parameter
"Geometric Reasoner" as a new paradigm in AI. This document lists the claims made in that video and checks
each one against the released repository
([SophonticAI/Geometric-Reasoner-124M](https://github.com/SophonticAI/Geometric-Reasoner-124M)), prior
published work, and experiments anyone can rerun with the code here.

Quotes are from an auto-generated transcript and may contain transcription errors. Each is attributed to
the host or to Julian Michels where the transcript makes that clear.

## Summary

- **The model works on its benchmark.** It scores 100% on the 3,000 recorded pairs and 100% on 720 fresh pairs
  we generated with their own generator. That part is real.
- **An 80-line Python script also scores 100% on both.** A perfect score on this benchmark does not
  distinguish a new kind of reasoning from a model that has learned the benchmark's format.
- **The video claims more than the repository does.** Their own papers say the scale claim is untested, say the
  forgetting explanation has not been established, and say the mechanisms remain proprietary. The video says the
  model crushes giants, demonstrates a fix for catastrophic forgetting, and that "the entire secret sauce" is
  open source.
- **The headline Astra loss rests on one task family with an unstated rule.** Astra scored 50/50 on five families
  and 0/50 on D2, where the correct answers depend on an override convention the prompts never state.
- **The model has a measurable blind spot.** Shuffle the premise order and its accuracy on ordering puzzles drops
  from 100% to 22-40%.
- **The training method is secret.** Their papers say the gradient, the quantities it acts on and the schedule
  are "proprietary and held under NDA". Their own Paper 14 reports a strong result from an existing published method
  without that gradient.
- **The larger claims are untested.** Geometry as the explanation, AI safety, ethics emerging from structure and
  the unity of language, mathematics and cognition are not measured by anything in the demo.

## The video against their own repository

These are the cases where the video's claim goes beyond what Sophontic's own documents say.

| The video says | Their repository says |
|---|---|
| "allowing a small laptop to crush the giants by up to three orders of magnitude" (host); "outperforming some of these giants by orders of magnitude" (host) | Paper 11: the central capability claim that the model beats conventional training at multiples of its size "has not been empirically vouched against actual standard-trained baselines at larger scales." The API comparison that followed sets a model trained on MiniBench against general models that were not. |
| Catastrophic forgetting: "this initial experiment ... is a first public demonstration [of] that fact" (Julian) | The CoT trajectory note in the demo data: "These checkpoints show when the scores changed. Identifying the cause would require an experiment that varies the proposed cause." |
| "we've decided to open source everything, the geometric reasoner, the weights, and the entire secret sauce of how this works" (host) | `docs/provenance.md`: "the mechanisms remain proprietary at this time." `docs/public_disclosure_boundary.md` excludes "proprietary corpus-shaping / naturalization search engines and internal training cluster runbooks". The release is inference-only. Julian in the same video: "I'm somewhat cagey about the mechanisms." |
| The model shows reasoning that the industry says is impossible at this size | Paper 11 reports the same model on public benchmarks (Run 1): CLUTRR 0.0% flip, LogiQA 1.0%, BoolQ 20.0%, ProofWriter 32.0%, RuleTaker-equivalent 43.5%, 19.3% overall. Every one is below the paper's own prediction. The video does not mention them. |
| Chain-of-thought control "getting a 38%" (host) | 38.00% is the step-250 CoT checkpoint. The repo's recorded comparison uses the step-1000 checkpoint, which scored 24.63%. Its best retained checkpoint scored 41.70%. |
| CoT and Sophontic "received the same amount of training on the same data set" (Julian) | Not documented. Paper 10 says the Sophontic checkpoint (Phase 4b step 1000) was launched from Phase 4a step 2500, which built on Phase 3a step 3500. The CoT checkpoint is described as "stage3 ... step 1000". The repo does not show the two budgets are equal. |

## How the model was trained is not disclosed

The papers describe the data, the curriculum stages, the step counts and the model layout (GPT-2 with four latent
positions and an MLP readout). They do not describe the part they say makes it work:

- Paper 11: the training intervention is "a novel training gradient that operates on the geometry of the latent
  residual stream ... Specific details of this mechanism are proprietary."
- Paper 11: "Specific implementation — the precise gradient form, the geometric quantities it operates on, and
  the training schedule — is proprietary and held under NDA."
- The release contains inference code and weights only. No training code is included.

So the central claim, that this training method produces reasoning other methods do not, cannot be reproduced or
checked by anyone outside Sophontic. The weights can be tested, which is what this repo does. The method cannot.

Their own later results point away from the secret gradient. Paper 14 (§5.1) reports that "the unmodified Hao
`coconut-official` staged-curriculum trainer ... (no MLP readout, no proprietary latent-geometry gradient); base
GPT-2-124M", trained on a symbolically generated RuleTaker curriculum, "reaches and holds a saturated strict-pair-flip
plateau where Run-1's answer-only training plateaued at ~19%." The paper calls the earlier ceiling "a
missed-mechanism artifact". In their own account, the jump came from the training data having proof steps, using an
existing published method. We have not compared every training arm in Paper 14, so we do not claim the gradient
adds nothing. The paper does not show that it adds something.

Paper 11 also lists an unmodified COCONUT baseline as future work, because it "would isolate the 124M latent
reasoner's specific contribution". The demo's COCONUT condition is a checkpoint named "stage1-L1-L2-resume01, step
3500". We could not find documentation of what that stage covered, so we make no claim about it.

## Conclusions

What the evidence above supports:

1. **The MiniBench result is not evidence of a new kind of reasoning.** A short symbolic script matches it, and small
   models were already known to learn this task type.
2. **The central claim cannot be checked.** The training method is "proprietary and held under NDA". A claimed new
   paradigm whose method is secret is not an established scientific result.
3. **The public presentation claims more than the papers do.** The scale, forgetting and "open source everything"
   claims are each contradicted by Sophontic's own documents, and the weak public-benchmark results are not mentioned.
4. **Their own later work credits the data, not the secret method.** Paper 14 reports the strong RuleTaker result
   from an existing published trainer without the proprietary gradient.
5. **The rhetoric about critics is not evidence.** It labels disagreement as bias in advance.

What it does not support:

- That the model does not work. On its own benchmark it does, including on fresh items.
- That the papers are careless throughout. They report negative results plainly ("substantially below prediction"),
  include preregistration material, and release their evaluation data with hashes.
- Anything about the authors' motives or knowledge. This review is about claims and evidence.

## Is it a real neural network, or a fine-tuned GPT-2?

Both. [`check_weights.py`](check_weights.py) shows:

- The inference code is short and readable. Each answer is the highest-scoring token from the network's output.
  The only regex in the path is in the tokenizer. There is no hidden solver.
- Every transformer layer differs from the original GPT-2 by about 16-17% (relative weight change). No tensor is
  unchanged. It is GPT-2 124M with all layers further trained, as their papers say.
- Damaging the weights damages the answers. Accuracy on 1,440 fresh prompts: 100% as released, 100% with small
  noise (5% of weight scale), about 98% with 20% (it varies with the random noise), 0% with 50%. Resetting the transformer layers to the original GPT-2
  also gives 0%. At 0% the model no longer outputs True/False at all.

What the weights cannot tell us is how they were trained. A model trained with the proprietary gradient and a model
fine-tuned in an ordinary way would look the same from here. That question can only be answered with the training
method, which is not released.

## What we measured

Pair-flip rate means both versions of a pair are answered correctly. All 720 pairs are fresh items from their
generator (seed 2026, levels L1/L3/L5). Every rewrite keeps the correct answer the same.

| Condition | 124M model | Solver v1 (unchanged) | Solver v2 (+2 regexes) |
|---|---|---|---|
| Original wording | 100% | 100% | 100% |
| Premises shuffled | 88% | 100% | 100% |
| Rules reworded | 96% | 1.9% | 100% |
| Shuffled + reworded | ~82% | 1.9% | 100% |

Under shuffling, five families stay at 100%. **C4 (ordering puzzles) drops to ~30%** (L1 28%, L3 40%, L5 22%).

Limits of our own work:
- `solver.py` was fixed against the 3,000 recorded items, including the D2 override rule, so its score there is
  tuned. The fresh 720 are the fairer test, but they share the generator's grammar.
- Solver v1 collapses on reworded rules. Solver v2 only recovers because we added two regexes after seeing the new
  phrasing. On rewording, the model is genuinely more flexible than a hand-written parser.
- We wrote the rewrites ourselves. Two phrasing changes are not a general robustness test.
- The C4 result shows the model depends on premise order. It does not show why. Paper 11 says training shuffled
  premises at L2-L4; we do not know whether that covered C4.

## Claims, checked

Verdicts: **True**, **False**, **Contradicted by their own repo**, **Overstated**, **Untested** (the demo does not
measure it), **Not testable** (no possible result would count against it).

| Claim | Verdict | Evidence |
|---|---|---|
| The 124M model scores 100% strict-flip on MiniBench | True | 3,000/3,000 recorded; we reproduced 120/120 archived events and 720/720 fresh pairs. |
| It beats GPT-6 Astra on flip rate at L10 | True, narrowly | 300/300 against 250/300. The whole gap is D2 (see below). |
| Small models cannot reason; "reasoning is not going to develop at all under 70 billion parameters"; "I've proven that wrong" | False for this task type | RuleTaker ([Clark et al., 2020](https://arxiv.org/pdf/2002.05867)) trained transformers to ~99% on synthetic rule reasoning. COCONUT ([Hao et al., 2024](https://arxiv.org/html/2412.06769)) trained GPT-2 124M on ProntoQA and ProsQA, the benchmarks MiniBench is based on. Our solver needs no parameters at all. |
| "Those industry standard benchmarks do not have flip rates"; the perturbation paradigm is something "Sophontic coined" | False as a claim of novelty | Minimal edits that flip the label, scored for consistency, are established: [contrast sets (Gardner et al., 2020)](https://aclanthology.org/2020.findings-emnlp.117/), [counterfactually-augmented data (Kaushik et al., 2020)](https://arxiv.org/abs/1909.12434), [CheckList (Ribeiro et al., 2020)](https://aclanthology.org/2020.acl-main.442/). The name is Sophontic's; the method is not new. ProntoQA itself has no flip pairs, which is true. |
| Crushes giants "by up to three orders of magnitude" | Contradicted by their own repo | See the table above. A trained specialist beating untrained generalists on the specialist's own task is the expected result. |
| Demonstrates a fix for catastrophic forgetting | Contradicted by their own repo | See the table above. No forgetting experiment appears in the video. |
| Everything is open source, including "the entire secret sauce" | Contradicted by their own repo | See the table above. |
| CoT and Sophontic had the same training | Not shown | See the table above. |
| The model absorbed reasoning "at 100% fidelity" | Overstated | 100% in the training format; ~82% with shuffle and rewording; ~30% on shuffled ordering puzzles. |
| Held-out items rule out overfitting | Overstated | The items are unseen but come from the same generator and templates. The C4 shuffle result shows format dependence. |
| Industry reasoning evaluations "are stupid"; the car-wash failure shows it | Not relevant | The car-wash example is a commonsense failure. MiniBench contains no commonsense questions, and the model failed both real-world questions we tried. |
| The test curriculum is "cryptographically secured" | True but beside the point | SHA-256 hashes prove the file was not altered. They say nothing about difficulty or novelty. |
| The result is explained by geometry in the latent space | Untested | The demo measures answers, not internal structure. We did not evaluate the geometry papers (2, 3, 7). |
| "The shape of the structures in the data and the shape of the structures in the model are ultimately one and the same" | Untested | No measurement in the video addresses it. |
| Geometric reasoning is "the final answer to the AI safety threat" (host); ethics emerges from learned reasoning structure (Julian) | Untested | Nothing in MiniBench measures safety. Julian calls the ethics point "a hypothesis". |
| Symbolism, mathematics, semantics, language and cognition "are all the same thing, the latent space" | Not testable as stated | No result is specified that would count against it. |

### D2: why Astra's zero is not what it looks like

D2 prompts contain a conflict, for example:

> Yasks are shy. Narfs are not shy. Things that are both yasks and narfs are not shy. ... Alex is a yask. Alex is a narf. True or false: Alex is shy.

Read as classical logic, these premises contradict each other. The gold answer requires that the more specific rule
wins, and the prompt never says so. Our solver only reached 100% on D2 after we hard-coded that rule. Astra answered
"True" on all 100 D2 answers. Because the gold answers are half True and half False, that scores 0 of 50 pairs.
Astra scored 50 of 50 on each of the other five families. This fits Astra not applying an unstated convention that
the 124M model was trained on. We cannot see Astra's reasoning.

## How the argument is protected from criticism

Several statements in the video are not claims about the model. They are claims about critics, and they work the
same way whatever the evidence shows:

- "Every significant breakthrough ... has started as something that 90% of the so-called expert community is going
  to dismiss as a hoax." Some breakthroughs were dismissed at first. So were many claims that turned out to be
  wrong. Being dismissed does not distinguish the two.
- Skeptics "will continue to say that until the machine exists in their grocery store," and they hold their view
  "because their entire careers and livelihoods are wrapped up in a paradigm that it threatens." This explains in
  advance why any criticism should be discounted, before hearing it.
- "The priesthood is in disbelief." "Reductionists ... are wrong. They're wrong." These are assertions with no
  evidence attached.

None of these is evidence for or against the model. The evidence is in the tables above, and it can be rerun.

## What we did not evaluate

- Papers 2-3, 5, 7-10, 12-14 (geometry, free energy, readout, QSD). We make no claim about their mathematics.
- The CoT and COCONUT comparison models, which run only on Apple MLX.
- The training data, which is not released.
- Claims in Sophontic's other videos.

## Reproduce

```bash
git clone https://github.com/SophonticAI/Geometric-Reasoner-124M && cd Geometric-Reasoner-124M
python3 demo/models/download.py sophontic
uv venv --python 3.12 .venv-pytorch && uv pip install --python .venv-pytorch/bin/python -r demo/models/pytorch/requirements-lock.txt
.venv-pytorch/bin/python /path/to/this/repo/evaluate.py --repo . --device cpu
```

`evaluate.py` imports their MiniBench generator directly, so the QSD package is not needed. `--device cuda` needs our
small patch to `sophontic_geometric_reasoning.py`; on an unmodified checkout use `--device cpu`. Expect about one
point of run-to-run variation.

## Notes

- Recorded MiniBench data is under Sophontic's data-reuse terms: evaluation and aggregate results are allowed with
  citation, and training use needs permission. This repo ships no recorded data. Cite: Michels, MiniBench.
- Corrections are welcome. If a verdict is wrong, open an issue with the evidence and it will be fixed.
