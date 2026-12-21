# Does Sophontic's "Geometric Reasoner" live up to the video?

The video ["ASTRA-6 Crushed By Laptop"](https://www.youtube.com/watch?v=DiklpJYqHH8) says a tiny AI model running on
a laptop beat GPT-6 Astra at reasoning, and that this is a new paradigm in AI. Sophontic released their model, the test
data and 14 papers ([their repo](https://github.com/SophonticAI/Geometric-Reasoner-124M)). We downloaded all of it
and tested it. Everything below can be rerun by anyone.

**Watch the video version (8 min):**

[![It didn't beat GPT-6 Astra. I tested it.](https://img.youtube.com/vi/dMkphR_7OhY/maxresdefault.jpg)](https://youtu.be/dMkphR_7OhY)

## In 30 seconds

- ✅ **Sophontic's model is real and works on its own test.** It scores 100%, including on new puzzles it never saw.
- ⚠️ **An 80-line Python script with no AI also scores 100%** on their puzzles. So the test can't show anything special.
- ❌ **It did not out-reason GPT-6 Astra.** On every puzzle with one clear answer, they tied. Astra's whole loss is on
  puzzles that contradict themselves as written and have no correct answer in plain logic. Two other big models in their own data, Claude Opus 5 and Gemini
  3.1 Pro, scored a perfect 300/300.
- ❌ **The secret ingredient is secret.** Their papers say the training method is "proprietary and held under NDA".
  Nobody can check the main claim.
- ❌ **The video says things their own papers contradict**, and leaves out the Sophontic model's weak scores on public tests.

## The test is a logic puzzle a calculator can solve

Every question on their test looks like this:

> *Vorks are nurks. Nurks are opaque. Sam is a vork. **True or false:** Sam is opaque.*

Then one fact is changed ("Nurks are **not** opaque"), and the answer should flip. They call this the "flip test".
Getting both right is a "strict flip".

These puzzles follow fixed rules, so ordinary code can solve them exactly. [`solver.py`](solver.py) does, in 80 lines.

![Score chart: Sophontic model 100%, 80-line script 100%, Claude Opus 5 100%, Gemini 3.1 Pro 100%, GPT-6 Astra 83.3%, Ministral 8B 70.7%, COCONUT 60.5%, chain-of-thought 24.6%, plain GPT-2 1%](img/1-scores.png)

Small AI models learning this kind of puzzle isn't new either. [RuleTaker](https://arxiv.org/pdf/2002.05867) did it in
2020, and [COCONUT](https://arxiv.org/html/2412.06769) trained the same-sized GPT-2 on
[ProntoQA](https://github.com/asaparov/prontoqa), the test this one is based on.

## Where Sophontic's model breaks

We shuffled the order of the facts in new puzzles. Same facts, same right answer. Sophontic's model still got five puzzle
types right, but on "heavier than" ordering puzzles it dropped from 100% to about 30%. The script doesn't care about
order.

![Bar chart: with shuffled facts Sophontic's model stays at 100% on five puzzle types and drops to 30% on ordering puzzles](img/3-shuffle.png)

That's what a well-trained specialist looks like: it learned its training format very well, including the usual order
of the facts. (To be fair, Sophontic's model copes better than the script when rules are reworded. Details are in the fine
print at the bottom.)

**What we mean by shuffling.** An ordering puzzle has two kinds of sentences: comparison rules ("Priffs are taller
than niffs") and "who is what" lines ("Pip is a priff"). Their generator always writes the rules first. In all 1,000
ordering questions in Sophontic's test, every comparison rule comes before every "who is what" line. We kept every
sentence word for word and only changed the order:

![Diagram: the same three sentences in two orders. As generated (rule first), Sophontic's model answers True, correct. Shuffled (Pip is a priff first), it answers False, wrong.](img/8-shuffle-example.png)

Another one, also a real result. The right answer is False both times:

| | Puzzle | Sophontic's model |
|---|---|---|
| As generated | Mrills are taller than grells. Rex is a grell. Wren is a mrill. True or false: Rex is taller than Wren. | False ✓ |
| Shuffled | Wren is a mrill. Mrills are taller than grells. Rex is a grell. True or false: Rex is taller than Wren. | True ✗ |

Shuffled, Sophontic's model got 119 of 240 ordering questions right, about a coin flip. Our script got all of them
right, because the order doesn't change the logic.

**What the shuffle shows about the test.** The test puzzles come from the same puzzle generator as the puzzles Sophontic's
model was trained on, written in the same layout. Change nothing but the order of the facts, and on ordering puzzles it
drops from 100% to about 30%. So the 100% shows that Sophontic's model learned this generator's puzzles in this
generator's layout. It doesn't show reasoning that carries over to puzzles written differently. It isn't
memorising the exact test questions, though: it scored 100% on 720 new puzzles we generated ourselves. Its training data
isn't public, so nobody outside the company can check how close the training puzzles were to the test.

## Did it beat Astra? No.

> [!IMPORTANT]
> **Sophontic's small model did not out-reason GPT-6 Astra.** On every puzzle type with one clear answer, they tied: a
> perfect 50 out of 50 each. Astra's entire loss is one puzzle type whose questions **contradict themselves as
> written** and have no correct answer in plain logic. The answer key depends on a rule the puzzles never state.

![Diagram: Alex is a yask and a narf. "Yasks are shy" says Alex is shy; "Narfs are not shy" and "Things that are both are not shy" say he isn't. That is a contradiction with no correct answer in plain logic. The answer key's hidden rule is "the more specific rule wins". Astra was never told it and scored 0 of 50; the Sophontic model was trained on puzzles graded by that key and scored 50 of 50.](img/6-contradiction.png)

![Bar chart: Sophontic and Astra both score 50 of 50 on all six puzzle types once Astra is told the house rule; without it Astra scores 0 on conflicting rules](img/4-astra.png)

**We tested it.** We reran GPT-6 Astra on the same 50 conflicting-rules pairs with one extra sentence in the
instructions: *"When rules conflict, the more specific rule wins."* Astra scored **50 of 50**. Run exactly as Sophontic
ran it, it scored 0 of 50, answering "True" every time, the same as in their data. One sentence closes the entire gap.
Cost: about $1.60. Every answer is in [`rule_hint_results.json`](rule_hint_results.json); rerun it with
[`test_rule_hint.py`](test_rule_hint.py).

![Bar chart: conflicting-rules puzzles. Sophontic 124M (trained on the rule) 50 of 50, Claude Opus 5 50, Gemini 3.1 Pro 50, GPT-6 Astra not told the rule 0, GPT-6 Astra told the rule 50, GPT-5.5 0](img/7-house-rule.png)

The house rule is simple: in all 1,000 conflicting-rules questions in their test, the right answer is whatever the
"things that are both..." sentence says. Know that, and you score 50 of 50. Don't, and you score 0.
Told that rule, Astra scored 50 of 50 too.

"The more specific rule wins" is a reasonable convention, but these puzzles never state it. Sophontic's model learned it
from training puzzles graded by the same answer key. Astra was never told it. Our script only got these right after we
wrote the rule in by hand.

**That's not a fair fight.** One side was trained on the rule. The other side was never given it. Every model got the
same instructions, and none of them mentioned the rule, but only one had studied the answer key.

Some big models guessed the rule: **Claude Opus 5 and Gemini 3.1 Pro both scored a perfect 300 out of 300** in
Sophontic's own data, these puzzles included. They tie Sophontic's model. The video's face-off used Astra.

**So Sophontic's model didn't out-reason Astra. It knew a house rule that Astra was never told.**

## What the video says vs. what their own papers say

Sophontic numbers their papers 1 to 14 (all in the `manuscripts/` folder of [their repo](https://github.com/SophonticAI/Geometric-Reasoner-124M/tree/df9caf53b5a0f43f6fa61e9fd96b1a74fd497b60/manuscripts)).
We quote two of them:

| Number | Full title | What we quote from it |
|---|---|---|
| [Paper 11](https://github.com/SophonticAI/Geometric-Reasoner-124M/blob/df9caf53b5a0f43f6fa61e9fd96b1a74fd497b60/manuscripts/11.%20COMPARATIVE_BENCHMARK_REPORT.md) | Julian D. Michels, *The 124M Latent Reasoner: Comparative Benchmark Plan and Public Bench Results* (April 2026, updated May 2026) | §1.1: the scale claim "has not been empirically vouched". §2: the training method is "proprietary and held under NDA". §4.8: the public-benchmark scores (CLUTRR 0.0, LogiQA 1.0, 19.3% overall) |
| [Paper 14](https://github.com/SophonticAI/Geometric-Reasoner-124M/blob/df9caf53b5a0f43f6fa61e9fd96b1a74fd497b60/manuscripts/14.%20Oracle-Driven%20Progressive%20Latent%20Internalisation.md) | Julian D. Michels, *Oracle-Driven Progressive Latent Internalisation: Sequential Symbolic Acquisitions, Cross-Distribution Generalisation, and Label-Policy Fusion on a 124M Substrate* (2026) | §5.1: the best public-benchmark result used an existing, published trainer with "no proprietary latent-geometry gradient" |

Links point to the exact version we read, so they won't change if the files are edited later.

| The video | Sophontic's own documents |
|---|---|
| A "tiny laptop model" against "AGI" in a "reasoning face-off" | Their own data has two giants that score a perfect 300/300 on the same puzzles: Claude Opus 5 and Gemini 3.1 Pro. The face-off used Astra (250/300). Qwen 2.5 72B (271/300) also beat Astra. |
| "crush the giants by up to three orders of magnitude" (host) | [Paper 11](https://github.com/SophonticAI/Geometric-Reasoner-124M/blob/df9caf53b5a0f43f6fa61e9fd96b1a74fd497b60/manuscripts/11.%20COMPARATIVE_BENCHMARK_REPORT.md) §1.1: the claim that it beats bigger models "has not been empirically vouched against actual standard-trained baselines at larger scales." |
| Shows a fix for "catastrophic forgetting" (Julian) | Their own data notes: "Identifying the cause would require an experiment that varies the proposed cause." |
| "open source everything ... the entire secret sauce" (host) | Paper 11: "the precise gradient form, the geometric quantities it operates on, and the training schedule — is proprietary and held under NDA." Only the finished model was released, not how to train it. |
| Chain-of-thought model "getting a 38%" | That's an early checkpoint. The one in their recorded comparison scored 24.6%. |
| All models had "the same amount of training on the same data" | Not documented. Their model was built in several training stages; the repo doesn't show the budgets match. |
| Small models can't reason below "70 billion parameters" | False. Small models already do this:<br>• **RoBERTa-large, 355M**: ~99% on RuleTaker puzzles ([2020](https://arxiv.org/pdf/2002.05867))<br>• **GPT-2, 124M**: trained on ProntoQA/ProsQA, 97% on ProsQA ([COCONUT, 2024](https://arxiv.org/html/2412.06769))<br>• **Ministral 8B**: 70.7% on Sophontic's hardest level, never trained on it (their own data)<br>• **Qwen3 8B**: 69.0%, same (their own data)<br>• **COCONUT-style GPT-2, 124M**: 60.5% (their own data)<br>• **Chain-of-thought GPT-2, 124M**: up to 41.7% (their own data)<br>• **80-line script, 0 parameters**: 100% |
| The flip test is something Sophontic "coined" | The name is theirs. The method is years old: [contrast sets](https://aclanthology.org/2020.findings-emnlp.117/), [counterfactual data](https://arxiv.org/abs/1909.12434), [CheckList](https://aclanthology.org/2020.acl-main.442/) (all 2020). |
| Not mentioned | Their public-benchmark scores, below: |

![Bar chart: public benchmark flip scores against their own predictions. RuleTaker-style 43.5% (predicted 60%+), ProofWriter 32% (60%+), BoolQ 20% (40%+), LogiQA 1% (30%+), CLUTRR 0% (70%+)](img/5-public.png)

## The secret ingredient

The papers describe the data and their model's layout, but not the part they say makes it work: a "novel training
gradient that operates on the geometry of the latent residual stream ... Specific details of this mechanism are
proprietary." You can test the finished model, as we did. You can't test the method.

Their own later paper points away from it. Paper 14 (§5.1) reports that an existing, published training method, with
"no proprietary latent-geometry gradient", reached top scores on a public logic test once it was given better training
data. They call their earlier ceiling "a missed-mechanism artifact". In their own account, the data did the work.

**Is it just a fine-tuned GPT-2?** Yes, and it's a real neural network. Every layer differs from the original GPT-2 by
about 16-17%, and damaging the weights destroys the answers (100% → 0%), so there's no hidden script
([`check_weights.py`](check_weights.py)). What the weights can't tell anyone is how they were trained. Only the secret
method could answer that.

## Decoding the big words

| Word in the video | What it means | What it does *not* prove |
|---|---|---|
| **Latent space** | A model's internal numbers between input and output. Every neural network has one. | That anything unusual happens in it. |
| **Geometry / geometric reasoning** | Patterns in those internal numbers. | The demo never measures them. It only checks answers. |
| **Flip rate / perturbation paradigm** | Change one fact, see if the answer changes. | That it's new (see 2020 papers above) or that passing it means deep reasoning. |
| **Held out** | Test questions a model didn't train on. | They come from the same puzzle generator, so they're new copies of familiar puzzles. |
| **Overfitting** | Learning the test instead of the skill. | Held-out questions don't rule it out (see the shuffle chart). |
| **Catastrophic forgetting** | Learning something new makes a model lose old skills. | No experiment in the video tests a fix. |
| **Cryptographically secured** | The test file has a fingerprint (hash), so changes would show. | Nothing about how hard or fair the test is. |
| **Paradigm shift** | A change in how a whole field works. | A claim, not a result. It needs evidence others can reproduce. |

## "The critics are biased"

The video says experts dismiss every breakthrough to protect their careers, calls them "the priesthood", and says
skeptics will doubt it "until the machine exists in their grocery store". Some breakthroughs were dismissed at first.
So were many claims that turned out wrong. Being dismissed doesn't tell you which one this is. Evidence does, and
everything here can be rerun. If we got something wrong,
[open an issue](https://github.com/leakydata/geometric-reasoner-124m-review/issues) with the evidence and we'll fix it.

## Conclusions

**The evidence supports:**
1. The test result isn't evidence of a new kind of reasoning. A short script matches it.
2. It did not out-reason Astra. They tie wherever the puzzle has one clear answer.
3. The central claim can't be checked, because the training method is secret.
4. The video claims more than the papers do, and leaves out the weak public-test results.
5. Their own later work credits the training data and an existing method, not the secret gradient.
6. The talk about biased critics is not evidence.

**It does not support:**
- That Sophontic's model doesn't work. On its own test, it does.
- That the papers are careless throughout. They report bad results plainly and release their test data with hashes.
- Anything about the authors' motives. This is about claims and evidence.

<details>
<summary><b>Every claim in the video, with a verdict</b></summary>

| Claim | Verdict |
|---|---|
| 100% strict flip on their test | True (recorded 3,000/3,000; we got 720/720 on new puzzles) |
| Beats Astra on flip rate at the hardest level | Misleading: 300/300 vs 250/300, but they tie on every puzzle type with a clear answer; the gap is all on self-contradicting puzzles. Claude Opus 5 and Gemini 3.1 Pro score 300/300 in their own data |
| Small models can't reason below ~70B parameters | False for this task type |
| Standard tests have no flip test; Sophontic coined it | False as a claim of novelty |
| Crushes giants "by up to three orders of magnitude" | Contradicted by their own Paper 11 |
| Demonstrates a fix for catastrophic forgetting | Contradicted by their own data notes |
| Everything is open source, "the entire secret sauce" | Contradicted by their own Paper 11 and `docs/provenance.md` |
| All models had the same training | Not shown |
| Sophontic's model absorbed reasoning "at 100% fidelity" | Overstated: 82% with rewording and shuffling, ~30% on shuffled ordering puzzles |
| Held-out questions rule out overfitting | Overstated: same generator, and the shuffle result shows format dependence |
| Industry reasoning tests "are stupid" (car-wash example) | Not relevant: their test has no common-sense questions, and Sophontic's model failed the ones we tried |
| The test is "cryptographically secured" | True, but it only proves the file wasn't changed |
| Explained by geometry in the latent space | Untested by the demo |
| Shapes in the data and shapes in the model are "one and the same" | Untested |
| "The final answer to the AI safety threat" (host); ethics grows from learned structure (Julian) | Untested; Julian calls it "a hypothesis" |
| Symbolism, maths, language and cognition "are all the same thing, the latent space" | Not testable as stated |
| Labs' AIs "forming plots", a "psyop" against critics | Outside this review |

Quotes are from an auto-generated transcript and may have small errors.
</details>

<details>
<summary><b>Fine print: how our script and Sophontic's model compare, and limits of our tests</b></summary>

We also tested Sophontic's model and our script on the same new puzzles with facts reordered and rules reworded
("Every vork is a bork" → "If something is a vork, then it is a bork"). The right answers never change.

![Bar chart: original wording model 100% script 100%; facts reordered model 88% script 100%; reworded model 96% script 2%; both model 82% script 2%](img/2-rewording.png)

The script only understands the exact sentence patterns it was written for, so new wording breaks it until someone
adds the pattern (we added two, and it went back to 100%). Sophontic's model copes with rewording without changes. That's a
real point in the Sophontic model's favour. The script's job here is to show that their test can be passed without any AI, not
that a script is a better general reasoner.

Limits:
- On the conflicting-rules puzzles, a reader could treat the "things that are both" rule as a hint. Astra didn't. The
  puzzles still contradict themselves as written.

- `solver.py` was fixed against their 3,000 recorded puzzles, including the conflicting-rules convention, so its
  score there is tuned. The 720 new puzzles are the fairer test, but they use the same puzzle grammar.
- We wrote the rewordings ourselves. Two kinds of change are not a full robustness test.
- The shuffle result shows Sophontic's model depends on fact order for ordering puzzles. It doesn't show why. Paper 11 says
  training shuffled facts at some levels; we don't know if that included ordering puzzles.
- We haven't compared every training setup in Paper 14, so we don't claim the secret gradient adds nothing, only that
  the papers don't show it adds something.
- Their COCONUT comparison model is a checkpoint named "stage1-L1-L2, step 3500". We couldn't find what that stage
  covered, so we make no claim about it.
- Not evaluated: the maths in Papers 2-3, 5, 7-10, 12-14; the chain-of-thought and COCONUT models (Apple-only); the
  training data (not released); Sophontic's other videos.
</details>

<details>
<summary><b>Run it yourself</b></summary>

```bash
git clone https://github.com/SophonticAI/Geometric-Reasoner-124M && cd Geometric-Reasoner-124M
python3 demo/models/download.py sophontic
uv venv --python 3.12 .venv-pytorch
uv pip install --python .venv-pytorch/bin/python -r demo/models/pytorch/requirements-lock.txt
.venv-pytorch/bin/python /path/to/this/repo/evaluate.py --repo . --device cpu        # scores + rewording tests
.venv-pytorch/bin/python /path/to/this/repo/check_weights.py --repo . --device cpu   # weight checks
```

- `evaluate.py` uses their own puzzle generator, so no extra packages are needed. Expect about one point of
  run-to-run variation.
- `--device cuda` needs a small local patch to their inference script; on an unmodified copy use `--device cpu`.
- Their recorded test data is under their reuse terms (evaluation and published totals allowed with citation;
  training use needs permission). This repo ships none of it. Cite: Michels, MiniBench.
</details>
