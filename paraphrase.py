"""Answer-preserving rewrites of MiniBench prompts: premise shuffle and rule rewording."""
import re, random
from solver import _noun

def art(w): return ("an " if w[0].lower() in "aeiou" else "a ") + w

def reword(s):
    m = re.fullmatch(r"(?:Every|Each) (\w+) is (not )?(an? )?(\w+)\.", s)
    if m:
        cons = (m[3] or "") + m[4]
        return f"If something is {art(m[1])}, then it is {'not ' if m[2] else ''}{cons}."
    m = re.fullmatch(r"(\w+) are (not )?(\w+)\.", s)
    if m and s.split()[0][0].isupper():
        sub, c = _noun(m[1]), m[3]
        cons = art(_noun(c)) if _noun(c) != c.lower() else c
        if m[2] and _noun(c) != c.lower(): return f"Anything that is {art(sub)} is not {art(_noun(c))}."
        return f"Anything that is {art(sub)} is {'not ' if m[2] else 'also ' if _noun(c)!=c.lower() else ''}{cons}."
    return s

def transform(prompt, shuffle, rewrite, seed):
    body, sep, q = prompt.rpartition("True or false:")
    sents = re.split(r"(?<=\.)\s+", body.strip())
    if rewrite: sents = [reword(s) for s in sents]
    if shuffle: random.Random(seed).shuffle(sents)
    return " ".join(sents) + " True or false:" + q
