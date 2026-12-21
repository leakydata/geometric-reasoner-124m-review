# Video script: response to "ASTRA-6 Crushed By Laptop (Geometric Reasoning Demo)"

Working title: **I ran Sophontic's "Geometric Reasoner" myself. Here's what it actually shows.**
Alternative: **An 80-line Python script ties the AI that "crushed" GPT-6 Astra**
Alternative: **I told GPT-6 Astra one sentence. It went from 0 to 50 out of 50.**

Length: about 9-10 minutes at a normal speaking pace (~1,350 words of narration).
`[SCREEN: ...]` lines are what to show. `[QUOTE]` lines should play or display the original clip or transcript.
Every number here is in the review repo, so viewers can check it.

---

## 0. Cold open (0:00-0:40)

[SCREEN: their title card, "ASTRA-6 Crushed By Laptop"]

A few weeks ago, a video claimed that a tiny 124-million-parameter model, running on a laptop, beat GPT-6 Astra at
reasoning, and that it's a new paradigm in AI.

They released the model, the data and the papers. So I downloaded all of it and tested it.

[SCREEN: terminal, solver running, "3000/3000 pairs"]

Sophontic's model does score 100% on their benchmark. So does this: an 80-line Python script with no AI in it at all.

[SCREEN: chart 4, the striped Astra bar rising to 50]

And the "crush"? I reran Astra on the exact puzzles it lost, and added one sentence to the instructions. It went from
0 out of 50 to 50 out of 50. Sophontic's model never beat Astra. I'll show you exactly how.

Let's look at what that means, what Sophontic's model really does, and what their own papers say that the video doesn't.

## 1. Credit where it's due (0:40-1:40)

[SCREEN: README, "Is it a real neural network" section]

First, I want to be fair, because the video says critics are biased.

Sophontic's model is real. It's GPT-2, 124 million parameters, with every layer further trained. I checked the weights.
When I damage them, the answers fall apart, so the answers really come from the network. There's no hidden script.

And it works on its own benchmark. On the 3,000 recorded test pairs it scores 100%. I generated 720 brand-new pairs
with their own generator, ones Sophontic's model had never seen, and it scored 100% on those too.

So I'm not here to say it doesn't work. I'm here to ask what that 100% actually proves.

## 2. The 80-line script (1:40-3:00)

[SCREEN: a MiniBench puzzle, e.g. "Vorks are nurks. Nurks are opaque. Sam is a vork. True or false: Sam is opaque."]

Here's what the test questions look like. Made-up words, chains of rules, true or false. The "flip test" then changes
one rule, and the answer has to flip.

[SCREEN: solver.py scrolling]

This kind of puzzle can be solved exactly with ordinary logic. My script reads the rules, follows the chains and
answers. Eighty lines, standard Python, no GPU. It answers all 6,000 test prompts in about two seconds.

[SCREEN: results table, original row, model 100% / solver 100%]

Same score as Sophontic's model. And small models learning this kind of puzzle isn't new either. RuleTaker did it in 2020.
COCONUT trained the exact same GPT-2 124M on ProntoQA, the benchmark this one is based on.

[QUOTE: "That's why they normally say that reasoning is not going to develop at all under 70 billion parameters minimum."]

That's not true for this kind of task, and it hasn't been for years.

## 3. Where each one breaks (3:00-4:15)

To be honest about it, Sophontic's model isn't just a script either. I rewrote the rules in different words.
"Every vork is a bork" became "If something is a vork, then it is a bork."

[SCREEN: table, "reworded" row: model 96%, solver v1 1.9%]

My script collapsed to 2%. It only knows the sentence patterns I wrote it for. Sophontic's model kept 96%. That's a real
point in the Sophontic model's favour, and I'm putting it in.

Then I shuffled the order of the facts. Same facts, same answer, different order.

[SCREEN: table, "shuffled" row; then C4 column: ~30%]

The script didn't care: 100%. Sophontic's model held up on five task types, but on the ordering puzzles ("X is heavier than Y")
it dropped from 100% to about 30%.

So Sophontic's model learned the format of its training data very well, including the order things usually appear in.
That's what you'd expect from a well-trained specialist. It's not evidence of a new kind of reasoning.

## 4. The Astra result (4:15-5:45)

[SCREEN: their results chart, Astra 250/300]

The headline: Astra scored 250 out of 300, Sophontic's model 300 out of 300. So let's look at where Astra lost.

[SCREEN: README chart 4, "Where puzzles have one clear answer, they tie"]

On five of the six puzzle types, they tied. Fifty out of fifty each. Every single point of the gap comes from one
type: "conflicting rules".

[SCREEN: README diagram, "Why Astra failed: the puzzle contradicts itself"]

Here's one. Alex is a yask, and yasks are shy. Alex is also a narf, and narfs are not shy. So Alex is shy, and Alex is
not shy, at the same time. Read literally, the puzzle contradicts itself. In plain logic there is no right answer.

The answer key gets one by using a hidden house rule: the more specific rule wins. The puzzle never says that.

Sophontic's model was trained on puzzles like these, graded by that same answer key. Of course it knows the house
rule. Astra was never told it, and answered "True" every time.

That's not a fair fight. One side was trained on the rule. The other side was never given it. Every model got the
same instructions, and none of them mentioned the rule, but only one had studied the answer key.

[SCREEN: README chart 1, Claude Opus 5 and Gemini 3.1 Pro at 100%]

And here's what the video didn't show you. In Sophontic's own data, two other giants, Claude Opus 5 and Gemini 3.1 Pro,
worked the house rule out on their own and scored a perfect 300 out of 300. They tie Sophontic's model. The face-off
used Astra.

So I didn't guess. I tested it.

[SCREEN: terminal, test_rule_hint.py running]

Same 50 puzzles Astra lost. Same settings Sophontic says they used. I ran them against Astra twice.

First, exactly their way. Result: 0 out of 50. "True", every single time. That matches their published data exactly,
so nobody can say I set it up differently.

Then I added one sentence to the instructions. Just the house rule: "When rules conflict, the more specific rule
wins." No examples. No training. No new model. One sentence.

[SCREEN: README chart 4, the striped Astra bar rising to match Sophontic's blue bar. Hold on it.]

50 out of 50. Every pair right.

[SCREEN: chart 7, "Know the house rule: 50 of 50. Don't know it: 0"]

Put it all on one chart. Sophontic's model, which was trained on the rule: 50. Claude and Gemini, which worked it out:
50. Astra, told the rule: 50. Astra not told the rule: 0. The only thing that decides this score is whether you know
the house rule. Not size. Not geometry. Not a new paradigm.

[SCREEN: chart 4 full, six ties]

So here's the real face-off. Five puzzle types: tie. The sixth: tie, the moment Astra is told the rule. Sophontic's
model didn't beat Astra at anything. The "crush" was one unstated sentence. It cost me a dollar sixty to prove it,
and every answer Astra gave is in the repo for you to check.

## 5. What the video says vs. what their own papers say (5:30-7:15)

[SCREEN: README table, "The video against their own repository"]

This is the part that matters most. Their papers are often careful. The video is not.

[QUOTE: host: "crush the giants by up to three orders of magnitude"]

Their own Paper 11 says the central claim, that this beats models many times its size, "has not been empirically
vouched against actual standard-trained baselines at larger scales."

[QUOTE: Julian on catastrophic forgetting: "this initial experiment ... is a first public demonstration [of] that fact"]

Their own data notes say: "Identifying the cause would require an experiment that varies the proposed cause."

[QUOTE: host: "we've decided to open source everything ... and the entire secret sauce of how this works"]

Their own Paper 11: "the precise gradient form, the geometric quantities it operates on, and the training schedule
— is proprietary and held under NDA."

[SCREEN: Paper 11 quote, highlighted]

That's the core problem. The thing that's supposed to be the breakthrough, the training method, is secret.
Nobody outside the company can reproduce it or check it. You can test the finished model, like I did, but not the method.

And their own later paper points away from it. In Paper 14 the best result on a public logic benchmark came from an
existing, published training method, "no proprietary latent-geometry gradient", once it had better training data.

[SCREEN: public benchmark table from Paper 11: CLUTRR 0.0%, LogiQA 1.0%, BoolQ 20%, overall 19.3%]

On public benchmarks, their own Paper 11 reports the Sophontic model's flip scores: zero on CLUTRR, one percent on LogiQA,
19% overall. All below their own predictions. None of that is in the video.

## 6. "The critics are biased" (7:15-8:30)

[QUOTE: "The priesthood is in disbelief about these findings."]
[QUOTE: "Every significant breakthrough ... has started as something that 90% of the so-called expert community is going to dismiss"]

The video tells you in advance that anyone who disagrees is protecting their career.

But some breakthroughs were dismissed at first, and so were a lot of claims that turned out to be wrong. Being dismissed
doesn't tell you which one you're looking at. Evidence does.

So here's mine, and you don't have to trust me. Every test in this video is in a public repo. The script, the rewording
test, the weight checks. It runs on their own released model with their own generator. If I got something wrong, rerun
it and show me, and I'll fix it.

And to Sophontic: the way to settle this is simple. Release the training method, and let other people reproduce it.

## 7. Close (8:30-9:15)

[SCREEN: repo URL]

So, what does this show? A small model trained on a narrow synthetic puzzle learned that puzzle very well. That's real,
and it's not nothing. But a short script matches it, the strongest claims in the video are contradicted by their own
papers, and the part that's supposed to be new is secret.

And the headline win over GPT-6 Astra? Gone with one sentence. Tell Astra the rule, and it ties on every puzzle.

That's not a new paradigm. It's a well-trained specialist with very good marketing.

Everything's linked below: github.com/leakydata/geometric-reasoner-124m-review

---

## Description box

I tested Sophontic's 124M "Geometric Reasoner" from the "ASTRA-6 Crushed By Laptop" video using their released
model, data and papers.

- An 80-line Python script scores the same 100% on their benchmark
- Sophontic's model scores 96% when rules are reworded (the script needs rewriting), but ~30% on ordering puzzles when facts are shuffled
- **Sophontic's model did not beat GPT-6 Astra.** We reran Astra on the 50 puzzle pairs it lost: exactly as Sophontic
  ran it, 0/50. With one sentence stating the house rule ("When rules conflict, the more specific rule wins"): 50/50.
  With that sentence, they tie on all six puzzle types. Every answer is in the repo
- Astra's whole loss was one puzzle type whose puzzles contradict themselves as written
- In Sophontic's own data, Claude Opus 5 and Gemini 3.1 Pro score a perfect 300/300
- Their own Paper 11: the training method is "proprietary and held under NDA"; the scale claim "has not been empirically vouched"
- Their own Paper 11 public-benchmark flip scores: CLUTRR 0.0%, LogiQA 1.0%, 19.3% overall

Full review, sources and code to rerun everything: https://github.com/leakydata/geometric-reasoner-124m-review
Original video: https://www.youtube.com/watch?v=DiklpJYqHH8

## Recording notes

- Section 4's test result is the strongest moment: hold on the chart 4 striped bar, and put "0/50 -> 50/50, one sentence" on screen.
- Section 1 matters. It's what answers "critics are biased" before he can say it.
- Show quotes on screen with the paper name and section, so viewers can find them.
- Using short clips from his video for commentary is usually covered by fair use, but YouTube's Content ID can still flag
  them. Keep clips short and talk over them, or show the transcript text instead.
- The last line ("very good marketing") is the one opinion in the script. Everything before it is checkable.
- The Astra rerun in section 4 (0/50 as published, 50/50 with the rule stated) is in `rule_hint_results.json` in the repo.
