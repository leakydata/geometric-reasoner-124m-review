#!/usr/bin/env python3
"""Draw img/8-shuffle-example.png: one real ordering puzzle from our fresh test, as generated and shuffled,
with Sophontic's model's actual answers (recorded by evaluate.py's shuffled run)."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "8-shuffle-example.png")
DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
def f(size, bold=False): return ImageFont.truetype(DJ % ("-Bold" if bold else ""), size)
TXT, TXT2, BLUE, ORANGE, GREEN, RED, GRID = "#191919", "#666666", "#257de0", "#f47230", "#1a7f37", "#cf222e", "#e6e6e6"

RULE, NAME = "rule", "name"
before = [("Priffs are taller than niffs.", RULE), ("Pip is a priff.", NAME), ("Wren is a niff.", NAME)]
after = [("Pip is a priff.", NAME), ("Priffs are taller than niffs.", RULE), ("Wren is a niff.", NAME)]
Q = "True or false: Pip is taller than Wren."

W, H = 1600, 900
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
d.text((60, 40), "Same facts, same answer, different order: Sophontic's model gets it wrong", font=f(34, True), fill=TXT)
d.text((60, 92), "A real ordering puzzle from our test. The only change is the order of the three sentences.", font=f(24), fill=TXT2)

def panel(x, title, sents, verdict, ok):
    d.text((x, 160), title, font=f(28, True), fill=TXT)
    y = 220
    for i, (s, k) in enumerate(sents, 1):
        col = BLUE if k == RULE else ORANGE
        d.rounded_rectangle([x, y, x + 660, y + 74], 12, fill=col)
        d.text((x + 20, y + 20), f"{i}.  {s}", font=f(28, True), fill="white")
        y += 92
    d.text((x, y + 10), Q, font=f(26, True), fill=TXT)
    d.text((x, y + 60), "Right answer: True", font=f(26), fill=TXT2)
    d.text((x, y + 104), verdict, font=f(30, True), fill=GREEN if ok else RED)

panel(60, "As their generator writes it", before, "Sophontic's model: True  \u2713", True)
panel(860, "Shuffled by us", after, "Sophontic's model: False  \u2717", False)
d.line([(800, 170), (800, 700)], fill=GRID, width=3)

# legend + the pattern
y = 740
d.rounded_rectangle([60, y + 4, 92, y + 30], 6, fill=BLUE); d.text((104, y), "comparison rule", font=f(24), fill=TXT)
d.rounded_rectangle([330, y + 4, 362, y + 30], 6, fill=ORANGE); d.text((374, y), "\"who is what\" line", font=f(24), fill=TXT)
d.text((60, y + 50), "In all 1,000 ordering questions in Sophontic's test, every comparison rule comes before every \"who is what\" line.",
       font=f(24), fill=TXT)
d.text((60, y + 86), "Shuffled, Sophontic's model got 119 of 240 ordering questions right (a coin flip) and 30% of pairs.", font=f(24), fill=TXT)
im.save(OUT); print(OUT)
