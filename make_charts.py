import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img") + "/"
BLUE, ORANGE, TXT, TXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": TXT, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT, "axes.edgecolor": GRID})

def base(ax, xmax=100):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)

def hbars(ax, labels, vals, colors, fmt, xmax=100, h=0.5):
    y = list(range(len(labels)))[::-1]
    ax.barh(y, vals, height=h, color=colors, edgecolor="white", linewidth=2)
    ax.set_yticks(y, labels); ax.set_xlim(0, xmax * 1.12)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8); ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    for yi, v in zip(y, vals): ax.text(v + xmax * 0.012, yi, fmt(v), va="center", color=TXT, fontsize=11)
    base(ax)

import textwrap
def save(fig, name, title, sub):
    h = fig.get_size_inches()[1]
    lines = textwrap.wrap(sub, 92)
    fig.text(0.02, 1 - 0.12 / h, title, ha="left", va="top", fontsize=14, fontweight="bold")
    fig.text(0.02, 1 - 0.48 / h, "\n".join(lines), ha="left", va="top", fontsize=10.5, color=TXT2, linespacing=1.4)
    top_in = 0.62 + 0.24 * len(lines) + 0.25
    for ax in fig.axes:
        pos = ax.get_position(); new_top = 1 - top_in / h
        ax.set_position([pos.x0, pos.y0, pos.width, new_top - pos.y0])
    fig.savefig(OUT + name, dpi=160, facecolor="white"); plt.close(fig)

# 1. Who passes their test
fig, ax = plt.subplots(figsize=(8, 4.6)); fig.subplots_adjust(left=0.36, right=0.97, top=0.82, bottom=0.08)
labels = ["Sophontic 124M model", "80-line Python script (no AI)", "Claude Opus 5 *", "Gemini 3.1 Pro *",
          "GPT-6 Astra *", "Ministral 8B * (untrained on it)", "COCONUT-style model (124M)",
          "Chain-of-thought model (124M)", "Plain GPT-2 (124M)"]
vals = [100, 100, 100, 100, 83.3, 70.7, 60.5, 24.6, 1.0]
hbars(ax, labels, vals, [BLUE, ORANGE] + [BLUE] * 7, lambda v: f"{v:g}%", h=0.55)
save(fig, "1-scores.png", "A simple script, and two big AIs, score as well as their model",
     "Puzzle pairs answered correctly both ways, from Sophontic's own data. * Given only the 300 hardest pairs; others the full 3,000.")

# 2. When the wording changes
import numpy as np
conds = ["Original\nwording", "Facts in a\ndifferent order", "Rules said in\ndifferent words", "Both\nchanges"]
model, script = [100, 88.3, 95.6, 81.8], [100, 100, 1.9, 1.9]
fig, ax = plt.subplots(figsize=(8, 3.9)); fig.subplots_adjust(left=0.08, right=0.98, top=0.78, bottom=0.2)
x = np.arange(len(conds)); w = 0.34
ax.bar(x - w/2 - 0.01, model, w, color=BLUE, edgecolor="white", linewidth=2, label="Sophontic model")
ax.bar(x + w/2 + 0.01, script, w, color=ORANGE, edgecolor="white", linewidth=2, label="80-line script")
for xi, m, s in zip(x, model, script):
    ax.text(xi - w/2 - 0.01, m + 2, f"{m:.0f}%", ha="center", fontsize=10.5)
    ax.text(xi + w/2 + 0.01, s + 2, f"{s:.0f}%" if s >= 10 else f"{s:.0f}%", ha="center", fontsize=10.5)
ax.set_xticks(x, conds); ax.set_ylim(0, 115); ax.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
ax.yaxis.grid(True, color=GRID, linewidth=0.8); base(ax); ax.tick_params(axis="x", colors=TXT)
ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 1.13), ncol=2)
save(fig, "2-rewording.png", "Change the wording, and each one breaks somewhere different",
     "720 new puzzles; the right answer never changes. Our script needed new code for new wording; Sophontic's model did not.")

# 3. Model, facts shuffled, by puzzle type
fams = ["Is-a chains", "Property chains", "Ordering\n(\"heavier than\")", "Pick the\nright branch", "Conflicting\nrules", "Search\nbranches"]
fig, ax = plt.subplots(figsize=(8, 3.5)); fig.subplots_adjust(left=0.08, right=0.98, top=0.8, bottom=0.22)
vals = [100, 100, 30, 100, 100, 100]
ax.bar(range(6), vals, 0.5, color=BLUE, edgecolor="white", linewidth=2)
for i, v in enumerate(vals): ax.text(i, v + 2, f"{v}%", ha="center", fontsize=10.5)
ax.set_xticks(range(6), fams); ax.set_ylim(0, 115); ax.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
ax.yaxis.grid(True, color=GRID, linewidth=0.8); base(ax); ax.tick_params(axis="x", colors=TXT)
save(fig, "3-shuffle.png", "Shuffle the facts, and Sophontic's model fails ordering puzzles",
     "Sophontic model with the same facts in a different order, by puzzle type (it was 100% on every type before)")

# 4. Astra vs Sophontic at the hardest level, by puzzle type
AQUA = "#00b894"
fig, ax = plt.subplots(figsize=(8, 4.1)); fig.subplots_adjust(left=0.08, right=0.98, top=0.8, bottom=0.2)
soph, astra = [50]*6, [50, 50, 50, 50, 0, 50]
x = np.arange(6); w = 0.36
ax.bar(x - w/2 - 0.01, soph, w, color=BLUE, edgecolor="white", linewidth=2, label="Sophontic 124M")
ax.bar(x + w/2 + 0.01, astra, w, color=AQUA, edgecolor="white", linewidth=2, label="GPT-6 Astra")
_hint = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rule_hint_results.json")
if os.path.exists(_hint):
    import json as _j
    told = _j.load(open(_hint))["results"]["rule_stated"]["pairs_correct"]
    ax.bar(4 + w/2 + 0.01, told, w, color=AQUA, edgecolor=TXT, linewidth=1.2, hatch="//")
    ax.text(4 + w/2 + 0.01, told / 2, f"{told} when\ntold the rule\n(0 without)", ha="center", va="center", fontsize=8.5, color=TXT,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))
else:
    # Untested projection: empty dashed outline, clearly labelled. Replaced by the real bar once measured.
    ax.bar(4 + w/2 + 0.01, 50, w, fill=False, edgecolor=AQUA, linewidth=1.8, linestyle=(0, (4, 3)))
    ax.text(4 + w/2 + 0.01, 2.5, "0", ha="center", fontsize=10.5, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
    ax.text(4 + w/2 + 0.01, 27, "if told\nthe rule?\n(untested)", ha="center", va="center", fontsize=8.5, color=TXT,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none"))
for xi in (0, 1, 2, 3, 5): ax.text(xi, 52, "tie", ha="center", fontsize=10.5, color=TXT2)
ax.text(4, 52, "puzzles contradict\nthemselves", ha="center", fontsize=9.5, color=TXT, fontweight="bold")
ax.set_xticks(x, fams); ax.set_ylim(0, 64); ax.set_yticks([0, 25, 50])
ax.yaxis.grid(True, color=GRID, linewidth=0.8); base(ax); ax.tick_params(axis="x", colors=TXT)
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 1.2), ncol=2)
_sub = ("Hardest level: pairs (out of 50) answered correctly both ways, by puzzle type. The only gap is one type whose "
        "puzzles contradict themselves as written. Striped bar: Astra rerun with one sentence stating the house rule.")
if not os.path.exists(_hint):
    _sub = ("Hardest level: pairs (out of 50) answered correctly both ways, by puzzle type. The entire gap is one type whose "
            "puzzles contradict themselves as written. Dashed outline: Astra if told the house rule, not yet tested.")
save(fig, "4-astra.png", "Tell Astra the house rule, and they tie on everything", _sub) if os.path.exists(_hint) else \
    save(fig, "4-astra.png", "Where puzzles have one clear answer, they tie", _sub)

# 5. Public benchmarks vs their own prediction
names = ["RuleTaker-style", "ProofWriter", "BoolQ", "LogiQA", "CLUTRR"]
actual, pred = [43.5, 32.0, 20.0, 1.0, 0.0], [60, 60, 40, 30, 70]
fig, ax = plt.subplots(figsize=(8, 3.4)); fig.subplots_adjust(left=0.2, right=0.97, top=0.78, bottom=0.12)
y = list(range(len(names)))[::-1]
ax.barh(y, actual, height=0.45, color=BLUE, edgecolor="white", linewidth=2)
for yi, a, p in zip(y, actual, pred):
    ax.plot([p, p], [yi - 0.32, yi + 0.32], color=TXT2, linewidth=1.5, linestyle=(0, (4, 3)))
    ax.text(max(a, 0) + 1.2, yi, f"{a:g}%", va="center", fontsize=10.5)
    ax.text(p + 1.2, yi + 0.2, f"predicted {p}%+", va="center", fontsize=9, color=TXT2)
ax.set_yticks(y, names); ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
ax.xaxis.grid(True, color=GRID, linewidth=0.8); base(ax)
save(fig, "5-public.png", "On real-world tests, it falls well short of their own predictions",
     "Their Paper 11, public benchmarks: flip score (bars) against the paper's own prediction (dashed line, low end)")
print("ok")

# 7. Conflicting-rules puzzles: knowing the house rule is the whole difference
import json as _json
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [("Sophontic 124M\n(trained on the rule)", 50, BLUE),
        ("Claude Opus 5\n(worked it out)", 50, BLUE),
        ("Gemini 3.1 Pro\n(worked it out)", 50, BLUE),
        ("GPT-6 Astra\n(not told the rule)", 0, BLUE),
        ("GPT-5.5\n(not told the rule)", 0, BLUE)]
hint = os.path.join(HERE, "rule_hint_results.json")
if os.path.exists(hint):
    res = _json.load(open(hint))["results"]["rule_stated"]["pairs_correct"]
    rows.insert(4, ("GPT-6 Astra\n(told the rule)", res, ORANGE))
fig, ax = plt.subplots(figsize=(10, 4.2)); fig.subplots_adjust(left=0.06, right=0.99, top=0.78, bottom=0.24)
for i, (name, v, c) in enumerate(rows):
    ax.bar(i, v, 0.5, color=c, edgecolor="white", linewidth=2)
    ax.text(i, v + 1.2, f"{v} of 50", ha="center", fontsize=10.5)
ax.set_xticks(range(len(rows)), [r[0] for r in rows], fontsize=9.5); ax.set_ylim(0, 58); ax.set_yticks([0, 25, 50])
ax.yaxis.grid(True, color=GRID, linewidth=0.8); base(ax); ax.tick_params(axis="x", colors=TXT)
save(fig, "7-house-rule.png", "Know the house rule: 50 of 50. Don't know it: 0",
     "Conflicting-rules puzzles, hardest level: pairs answered correctly both ways (out of 50). Every model that knows or works out the rule scores 50. Orange: Astra rerun by us with the rule stated; the rest is Sophontic's own data.")
