"""Find a refutation by trying both values, and write it as clauses with the numbers of the earlier clauses behind each. Small formulas only."""
import sys
sys.setrecursionlimit(10000)
def propagate(cls, true):
    """(clause in conflict or None, literals in order with their clause)"""
    true = set(true); why = {}; order = []; go = True
    while go:
        go = False
        for i, c in enumerate(cls):
            if any(l in true for l in c): continue
            free = {l for l in c if -l not in true}
            if not free: return i, why, order
            if len(free) == 1: l = free.pop(); true.add(l); why[l] = i; order.append(l); go = True
    return None, why, order
def hints(cls, assumed):
    """The clauses that a conflict under the assumed literals needs, in order, and the assumptions used."""
    i, why, order = propagate(cls, assumed)
    if i is None: return None
    need = {-l for l in cls[i]}; used = [i]
    for l in reversed(order):
        if l in need: used.append(why[l]); need |= {-x for x in cls[why[l]] if x != l}; need.discard(l)
    return used[::-1], need
def refute(formula, pick=None):
    cls = [list(c) for c in formula]; steps = []
    def close(dec):
        got = hints(cls, dec)
        if got:
            hs, need = got; c = sorted((-l for l in dec if l in need), key=abs)
            if len(hs) == 1 and set(cls[hs[0]]) == set(c) and hs[0] >= 0 and c: return hs[0]
            cls.append(c); steps.append((c, hs)); return len(cls) - 1
        true = set(dec) | set(propagate(cls, dec)[2])
        open_ = [[l for l in c if -l not in true] for c in cls if not any(l in true for l in c)]
        if not open_: raise ValueError("has a solution: " + str(sorted(true, key=abs)))
        short = min(map(len, open_)); cnt = {}
        for c in open_:
            if len(c) == short:
                for l in c: cnt[l] = cnt.get(l, 0) + 1
        x = max(cnt, key=lambda l: (cnt[l], -abs(l)))
        i = close(dec + [x])
        if x not in {-l for l in cls[i]}: return i
        j = close(dec + [-x])
        if -x not in {-l for l in cls[j]}: return j
        return close(dec)
    close([])
    keep, need = [], {len(cls) - 1}; n = len(formula)
    for i in range(len(cls) - 1, n - 1, -1):
        if i in need: keep.append(i); need |= set(steps[i - n][1])
    keep = keep[::-1]; new = {i: i for i in range(n)}; new.update({i: n + k for k, i in enumerate(keep)})
    return [(steps[i - n][0], [new[h] for h in steps[i - n][1]]) for i in keep]
def check(formula, steps):
    """An independent judge, with sets of literals: None if right, else the number of the first wrong step."""
    cls = [set(c) for c in formula]; n = len(formula)
    for k, (c, hs) in enumerate(steps):
        true = {-l for l in c}; ok = False
        for h in hs:
            if not (type(h) is int and 0 <= h < n + k): break
            free = {l for l in cls[h] if -l not in true}
            if not free: ok = True; break
            if len(free) > 1: break
            true |= free
        if not ok: return n + k
        if not c: return None
        cls.append(set(c))
    return n + len(steps)
def solvable(formula):
    try: refute(formula); return False
    except ValueError: return True
