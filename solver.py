"""Symbolic baseline for MiniBench-style true/false reasoning prompts.

Pure standard library. Forward-chains Horn rules with negation; when a literal
and its negation are both derived, the rule with the larger antecedent (the more
specific rule) wins. Also handles "older than" ordering puzzles (transitive).
"""
import re

def _atom(w):
    return w.lower().strip(".,")

def _noun(w, vocab=None, strict=False):   # plural -> singular atom
    """Dataset plurals are -puses (impus) or bare -s; -ous/-ss words are adjectives."""
    w = w.lower()
    if w.endswith("puses"): return w[:-2]
    if w.endswith("s") and not w.endswith(("ous", "ss")): return w[:-1]
    return w

def parse(text):
    rules, facts, orders = [], [], []   # rule: (frozenset antecedent, polarity, atom)
    vocab = {w.lower() for w in re.findall(r"[A-Za-z]+", text)}
    for s in re.split(r"(?<=\.)\s+", text.strip()):
        m = re.fullmatch(r"(?:Every|Each) thing that is both an? (\w+) and an? (\w+) is (not )?(?:an? )?(\w+)\.", s)
        if m: rules.append((frozenset({_atom(m[1]), _atom(m[2])}), not m[3], _atom(m[4]))); continue
        m = re.fullmatch(r"(?:Every|Each) ((?:\w+ )*\w+) is (not )?(?:an? )?(\w+)\.", s)
        if m: rules.append((frozenset(_atom(w) for w in m[1].split()), not m[2], _atom(m[3]))); continue
        m = re.fullmatch(r"Things that are both (\w+) and (\w+) are (not )?(\w+)\.", s)
        if m: rules.append((frozenset({_noun(m[1]), _noun(m[2])}), not m[3], _noun(m[4]))); continue
        m = re.fullmatch(r"If something is an? (\w+), then it is (not )?(?:an? )?(\w+)\.", s)
        if m: rules.append((frozenset({_atom(m[1])}), not m[2], _atom(m[3]))); continue
        m = re.fullmatch(r"Anything that is an? (\w+) is (?:also |not )?(?:an? )?(\w+)\.", s)
        if m: rules.append((frozenset({_atom(m[1])}), "not " not in s, _atom(m[2]))); continue
        m = re.fullmatch(r"If an? (\w+) is (\w+) then it is (not )?(?:an? )?(\w+)\.", s)
        if m: rules.append((frozenset({_atom(m[1]), _atom(m[2])}), not m[3], _atom(m[4]))); continue
        m = re.fullmatch(r"(\w+) are (\w+) than (\w+)\.", s)
        if m: orders.append((m[2].lower(), _noun(m[1], vocab), _noun(m[3], vocab))); continue
        m = re.fullmatch(r"((?:\w+ )*\w+) are (not )?(\w+)\.", s)
        if m:
            ws = m[1].split(); ant = [_atom(w) for w in ws[:-1]] + [_noun(ws[-1], vocab)]
            rules.append((frozenset(ant), not m[2], _noun(m[3], vocab, True))); continue
        m = re.fullmatch(r"([A-Z]\w*) is an? (\w+)\.", s)
        if m: facts.append((m[1], _atom(m[2]))); continue
        raise ValueError("unparsed: " + s)
    return rules, facts, orders

def _holds(rules, true_atoms):
    """Resolved truth of atoms for one entity: ({true atoms}, {false atoms})."""
    pos, neg = set(true_atoms), set()
    for _ in range(100):
        spec = {}
        for ant, p, c in rules:
            if ant <= pos:
                k = (c, p); spec[k] = max(spec.get(k, 0), len(ant))
        npos = set(true_atoms); nneg = set()
        for (c, p), n in spec.items():
            other = spec.get((c, not p), -1)
            if n > other: (npos if p else nneg).add(c)
        if (npos, nneg) == (pos, neg): break
        pos, neg = npos, nneg
    return pos, neg

def answer(prompt):
    body, _, q = prompt.rpartition("True or false:")
    rules, facts, orders = parse(body)
    q = q.strip()
    m = re.fullmatch(r"([A-Z]\w*) is (\w+) than ([A-Z]\w*)\.", q)
    if m:
        a, rel, b = m[1], m[2].lower(), m[3]
        kind = {e: _atom(c) for e, c in facts}
        succ = {}
        for r_, x, y in orders:
            if r_ == rel: succ.setdefault(x, set()).add(y)
        seen, stack = set(), [kind[a]]
        while stack:
            x = stack.pop()
            for y in succ.get(x, ()):
                if y not in seen: seen.add(y); stack.append(y)
        return "True" if kind[b] in seen else "False"
    m = re.fullmatch(r"([A-Z]\w*) is (not )?(?:an? )?(\w+)\.", q)
    ent, neg, tgt = m[1], bool(m[2]), _atom(m[3])
    pos, negs = _holds(rules, {c for e, c in facts if e == ent})
    if tgt in pos:  return "False" if neg else "True"
    if tgt in negs: return "True" if neg else "False"
    return "True" if neg else "False"      # closed-world default
