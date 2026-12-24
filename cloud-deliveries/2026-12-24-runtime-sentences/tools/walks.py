"""Random walks: calls in any order that the sentences allow, on random programs, with allowances and stops at the edges."""
import random, collections, copy
from model import *
def document(sites, root, pool, x, W=0, C=0, schedule="no-external-interruption", profile="a3b-pair"):
    return dict(batch="T", start="t", selection=["main", root, 1], admissions=dict(h="input"), offered=["h"], builtin_pool=[], grant=dict(W=W, C=C),
                context=dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root", schedule=schedule,
                             descriptors=dict(canonical="K0", hash="H0", profile=profile)),
                pool=dict(pool, input=x), declarations={}, program=dict(entry="main", definitions=dict(main=dict(parameters=["x"], root=root, sites=sites))))
NATS = [0, 1, 2, 3, 5, 2**31, 2**32 - 1, 2**32, 2**32 + 1, 2**64 - 1, 2**64, 2**96 - 1, 2**96, 10**40]
def program(R, n):
    names, sites, pool = iter("s%d" % i for i in range(99)), {}, {}
    def tree(n):
        s = next(names)
        if n == 0:
            if R.random() < .45: sites[s] = ["local", "main.x"]
            else:
                l = "k%d" % R.randrange(3); pool.setdefault(l, 0); sites[s] = ["literal", l]
        else:
            a = R.randrange(n); left, right = tree(a), tree(n - 1 - a); sites[s] = ["prim", R.choice(["add", "sub", "compare"]), [left, right]]
        return s
    root = tree(n)
    return sites, root, sorted(pool)
def stored(R):
    """A value of the pool: a natural, mostly from the edges, or, by a label of its own, a tuple or a case."""
    r = R.random()
    return R.choice(NATS) if r < .7 else R.getrandbits(R.randrange(1, 130)) if r < .85 else R.choice([["tuple", []], ["tuple", ["w", "w"]], ["case", "option", 2, 1, "w"], ["case", "option", 2, 0, "e"], ["case", "order", 3, 2, "e"], ["natural", 4, "0101"]])

def walk(R, rows, offer, length, spoil, once=True):
    """A script. The model says which calls are allowed; it plays the runtime to know the next state."""
    m = Memory([None] * offer["frame"], None, offer["grant"]); script = []; costs = []
    broken = used = False                              # after what may bring a limit one event or closing line at most, as in every text
    for _ in range(length):
        if spoil and not broken and R.random() < .12:
            script.append(R.choice([("lean", R.choice([R.randrange(1, 9), R.randrange(9, 41)])), ("unsent", 0)])); broken = True
        n = len(m.cells)
        calls = [("step", i) for i in range(len(rows))] * 3 + [(c, i) for c in ("release", "move") for i in range(n)] + [("clean", i) for i in range(n)] + [("give", 0), ("abandon", 0), ("project", 0)]
        if broken: calls = [("clean", i) for i in range(n)] + [("tidy", 0), ("abandon", 0)] + ([] if used else ([("step", i) for i in range(len(rows))] + [("project", 0)]) * 2)
        allowed = [(c, w) for c in calls if (w := supposed(rows, offer, m, *c, once=once)) and not (c[0] == "clean" and m.cells[c[1]] is None and R.random() < .8)]
        if broken: allowed += [(("tidy", 0), None)]
        if m.record and R.random() < .5 or not allowed: break
        steps = [x for x in allowed if x[0][0] == "step"]
        prims = [x for x in steps if rows[x[0][1]]["args"]]
        call, want = R.choice(prims or steps) if broken and not used and steps and script[-1][0] == "lean" else R.choice(prims) if prims and R.random() < .6 else R.choice(steps) if steps and R.random() < .7 else R.choice(allowed)
        script.append(call); used |= broken and call[0] in ("step", "project")
        if not want: m = m.but(result=None); continue
        name, answer, members, _ = want
        if name == "r_step":
            d = due(rows, offer, m.cells, call[1]); costs.append((d[2][0], d[2][1], d[0], sum(e[0] == d[0] for e in m.trace) + 1))
        old = m.cells
        m = m.but(**members)
        if name == "r_step" and answer == 0: # what the cells hold then isn't said; the value is there after a stop after the commit
            m = m.but(cells=m.put(d[3], d[2][4]) if m.stop[0] == "interrupted" and m.stop[1] == "commit" else old)
        if name == "r_clean": m = m.but(cells=m.put(call[1], None))
    return script, costs, m

def edges(R, rows, offer, spoil, once=True):
    """First a walk with plenty, then an allowance or a stop at one of its events, and a walk with the same dice."""
    dice = R.getrandbits(48); length = R.choice([3, 6, 10, 16, 24])
    _, costs, _ = walk(random.Random(dice), rows, dict(offer, grant=(10**9, 10**9), schedule=None), length, spoil, once)
    W, C, plan = 10**9, 10**9, None
    if costs:
        k = R.randrange(len(costs)) + 1; w, c = sum(x[0] for x in costs[:k]), sum(x[1] for x in costs[:k])
        W, C = R.choice([(w, c), (w - 1, c), (w, max(c - 1, 0)), (w - 1, max(c - 1, 0)), (w, 10**9), (10**9, c), (10**9, max(c - 1, 0)), (0, 0), (10**30, 10**30)])
        if R.random() < .45: plan = dict(selection=[*costs[k - 1][2], R.choice([costs[k - 1][3]] * 4 + [costs[k - 1][3] + 1])], after=R.choice(["before-quote", "hold", "commit"]), cause=R.choice(["host", "memory guard"]))
    offer = dict(offer, grant=(W, C), schedule=plan)
    return offer, walk(random.Random(dice), rows, offer, length, spoil, once)[0]
