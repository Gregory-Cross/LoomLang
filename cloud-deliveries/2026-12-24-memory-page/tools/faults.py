"""Planted faults: each changes one place of alive.py in memory. How many of the N starts of compare.py see it?"""
import json, sys, types
from concurrent.futures import ProcessPoolExecutor
import compare
SRC = open("alive.py").read()
F = [("a shared value counts at each place", "if v.cells and id(v) not in seen:", "if v.cells:"),
 ("parts of a value aren't followed", "todo.extend(v.slots)", "pass"),
 ("quotient and remainder count nothing", "V(\"nat\", n=q, cells=bits(q)), V(\"nat\", n=r, cells=bits(r))", "V(\"nat\", n=q), V(\"nat\", n=r)"),
 ("the zero of a division by zero is formed", "slots=(self.zero, got[0]), cells=3", "slots=(V(\"nat\", n=0, cells=1), got[0]), cells=3"),
 ("a division by zero lets go of the dividend", "slots=(self.zero, got[0]), cells=3", "slots=(self.zero, V(\"nat\", n=x)), cells=3"),
 ("last-place call of another definition asks for nothing", "g=0 if jump else 1 + depth", "g=0 if last else 1 + depth"),
 ("a jump asks for a call", "g=0 if jump else 1 + depth", "g=1 + depth"),
 ("the arguments count as kept", "g=0 if jump else 1 + depth", "g=0 if jump else 1 + depth + len(got)"),
 ("a waiting call counts 1 alone", "sum(1 + len(places) for places in self.calls[:-1])", "sum(1 for places in self.calls[:-1])"),
 ("rules drop their parameters", "body, env = rule[\"body\"], None\n", "body, env = rule[\"body\"], None; places.clear()\n"),
 ("a let's binder keeps no place", "places.append(first)\n", "pass\n"),
 ("a branch keeps its subject", "places.append(payload) ", "places.append(subject); places.append(payload) "),
 ("operands go before the result is held", "self.held = out  ", "pass  "),
 ("equal to L is refused", "asked <= self.L", "asked < self.L"),
 ("L is checked before construction", "if c > self.C - self.paid[1]:", "if c > self.C - self.paid[1] and (self.L is None or values + calls + g <= self.L):"),
 ("a stop at hold leaves no maximum", "self.largest = max(self.largest, asked)", "self.largest = max(self.largest, asked if stop != \"hold\" else 0)"),
 ("a refused request enters the maximum", "if not fits: raise", "if not fits: self.largest = max(self.largest, asked)\n            if not fits: raise"),
 ("equal parts are listed twice", "if key not in table:", "if True:")]
def mutant(k):
    _, old, new = F[k]; assert SRC.count(old) == 1, (k, SRC.count(old))
    m = types.ModuleType("m"); exec(compile(SRC.replace(old, new), "m", "exec"), m.__dict__); return m
def seen(job):
    k, lo, hi = job; m, n, first = mutant(k), 0, None
    for i in range(lo, hi):
        d = compare.make(i)
        try:
            r = m.Run(d).run(); x = dict(checks=compare.side.of(r.events, 0), events=[[e["site"], e["visit"], e["paid"]] for e in r.events], paid=list(r.paid), largest_alive=r.largest, end=r.end)
            bad = compare.norm(x) != compare.norm(compare.blind.run(d))
        except (AttributeError, IndexError, KeyError, TypeError) as e: bad = False; print("crash", k, i, e)
        if bad: n += 1; first = i if first is None else first
    return k, n, first
if __name__ == "__main__":
    N = int(sys.argv[1])
    with ProcessPoolExecutor(4) as pool:
        for k, n, first in pool.map(seen, [(k, 0, N) for k in range(len(F))]): print(f"{n:5} of {N}  first at {first}  {F[k][0]}" + ("" if n else "   NOT SEEN"))
