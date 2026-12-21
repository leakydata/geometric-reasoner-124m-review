"""Diagram: why the 'conflicting rules' puzzles have no answer in plain logic."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "6-contradiction.png")
TXT, TXT2, LINE = "#191919", "#666666", "#b5b5b5"
BLUE, AQUA, RED, RED_BG = "#257de0", "#00b894", "#c92a2a", "#fdecec"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": TXT})

fig = plt.figure(figsize=(11, 7.0)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 110); ax.set_ylim(-4, 66); ax.axis("off")

def box(x, y, w, h, text, fc="white", ec=LINE, lw=1.4, size=11, weight="normal", color=TXT):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, fontweight=weight, color=color, linespacing=1.35)

def arrow(x1, y1, x2, y2, color=LINE):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, lw=1.4, color=color))

ax.text(2, 63, "Why Astra \"failed\": the puzzle contradicts itself", fontsize=16, fontweight="bold", va="top")
ax.text(2, 58.6, "A real \"conflicting rules\" puzzle from their test, followed step by step", fontsize=11, color=TXT2, va="top")

# the puzzle's facts and the two chains
box(2, 33, 14, 8, "Alex is a yask\nAlex is a narf", weight="bold")
box(24, 45, 20, 6, "Rule: \"Yasks are shy\"")
box(24, 33.5, 20, 6, "Rule: \"Narfs are not shy\"")
box(24, 22, 20, 6, "Rule: \"Things that are both\nyasks and narfs are not shy\"", size=10)
box(51, 45, 19, 6, "So Alex IS shy", weight="bold")
box(51, 33.5, 19, 6, "So Alex is NOT shy", weight="bold")
box(51, 22, 19, 6, "So Alex is NOT shy", weight="bold")
for y in (48, 36.5, 25): arrow(44.6, y, 50.4, y)
arrow(16.6, 39, 23.4, 48); arrow(16.6, 37, 23.4, 36.5); arrow(16.6, 35, 23.4, 25)
box(78, 30, 29, 13, "Every yask is shy. Every narf is not shy.\nAlex is both, so Alex must be\nshy and not shy at the same time.\n\nPlain logic has no correct answer.",
    fc=RED_BG, ec=RED, lw=2, size=10, color=TXT)
ax.text(92.5, 45.2, "CONTRADICTION", ha="center", fontsize=12, fontweight="bold", color=RED)
arrow(70.6, 48, 77.4, 40, RED); arrow(70.6, 36.5, 77.4, 36.5, RED); arrow(70.6, 25, 77.4, 33, RED)

# the hidden house rule
box(2, 10, 105, 6.5, "The answer key's hidden house rule: \"the more specific rule wins\", so the answer is False. "
    "The puzzle never says this.", fc="#f4f4f4", ec=LINE, size=11)

# outcomes
box(2, -2.5, 50.5, 9, "GPT-6 Astra: never told the house rule.\nAnswered True every time.  0 of 50 pairs",
    fc="white", ec=AQUA, lw=2, size=11)
box(56.5, -2.5, 50.5, 9, "Sophontic 124M: trained on puzzles like these,\ngraded by that same answer key.  50 of 50 pairs",
    fc="white", ec=BLUE, lw=2, size=11)
fig.savefig(OUT, dpi=160, facecolor="white"); print(OUT)
