"""A small evaluator from the text (L-a to L-f), written by the reviewer. V is kept in five ways:
 count   an owner count for each formed value. +cost at a formation, -cost at a death, with a cascade through the parts
 walk    recomputed at each check by walking from the holders (it doesn't look at the counts)
 borrow  as count, but a read of a binding makes no owner; owners are made only where a value outlives its binding
 lazy    as count, but a release only goes on a list. The list is worked off only if V' + R + g would pass the largest amount so far
 share   equal contents share one storage with one count (what RUNTIME 3 warns of). Expected to differ
Every way gives the list of checks (V, R, g), the ending and the largest amount.
usage: counter.py SEEDS   compares the ways, and the image's record."""
import sys, os, threading, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from replay import rooms_of, kids
bits = lambda n: max(1, n.bit_length())
class Val:
    __slots__ = ("kind", "data", "parts", "cost", "count")      # cost 0: a value of the document
    def __init__(s, kind, data, parts=(), cost=0): s.kind, s.data, s.parts, s.cost, s.count = kind, data, parts, cost, 0
    @property
    def h(s): return bits(s.data) if s.kind == "n" else 1
class End(Exception): pass
class Jump(Exception): pass
class Machine:
    def __init__(m, doc, way, plant=None):
        m.doc, m.way, m.plant, m.defs = doc, way, plant, doc["program"]["definitions"]
        m.room = rooms_of(m.defs); g = doc["grant"]; m.W, m.C, m.L = g["W"], g["C"], g["L"]
        m.V = m.R = m.largest = 0; m.H = collections.Counter(); m.table = {}; m.due = []
        m.checks, m.end = [], None; m.visits = collections.Counter(); m.ups = m.downs = m.dead = m.flushes = m.longest = 0
        m.sched = doc["context"]["schedule"]; m.pool = {}
        for l in doc["pool"]: m.pooled(l)
        m.empty, m.none = map(m.pooled, doc["builtin_pool"])
    def pooled(m, l):
        if l not in m.pool:
            v = m.doc["pool"][l]
            if v[0] == "natural": m.pool[l] = Val("n", int(v[2][::-1], 2))
            elif v[0] == "tuple": m.pool[l] = Val("t", None, tuple(m.pooled(x) for x in v[1]))
            else: m.pool[l] = Val("c", (v[1], v[2], v[3]), (m.pooled(v[4]),))
        return m.pool[l]
    # ---- the count. A reference is (value, owned)
    def up(m, v):                                    # one more holder
        if v.cost: v.count += 1; m.ups += 1; m.H[v] += 1
        return (v, True)
    def own(m, r): return r if r[1] else m.up(r[0])
    def drop(m, r):                                  # a holder ends
        v, owned = r
        if not owned or not v.cost: return
        m.downs += 1; m.H[v] -= 1
        if not m.H[v]: del m.H[v]
        if m.way == "lazy": m.due.append(v)
        else: m.minus(v)
    def minus(m, v):
        todo = [v]; n = 0
        while todo:
            v = todo.pop(); v.count -= 1
            if v.count == 0:
                m.V -= v.cost; m.dead += 1; n += 1
                if m.table.get(v.data if v.kind == "n" else (v.kind, v.data, v.parts)) is v: del m.table[v.data if v.kind == "n" else (v.kind, v.data, v.parts)]
                if m.plant != "no cascade": todo += [p for p in v.parts if p.cost]
        m.longest = max(m.longest, n)
    def form(m, kind, data, ops, cost):
        """ops: owned references that become the parts; their count goes from holder to slot, unchanged"""
        parts = tuple(v for v, _ in ops)
        if m.way == "share":
            k = data if kind == "n" else (kind, data, parts); old = m.table.get(k)
            if old is not None:
                old.count += 1; m.H[old] += 1
                for r in ops: m.drop(r)
                return (old, True)
        v = Val(kind, data, parts, cost)
        if m.way == "share": m.table[k] = v
        for p in parts:
            if p.cost:
                m.H[p] -= 1
                if not m.H[p]: del m.H[p]
        if m.plant == "one count for two slots":
            for p in set(parts):
                if p.cost: p.count -= parts.count(p) - 1
        v.count = 1; m.H[v] += 1; m.V += cost
        return (v, True)
    def amount(m, g):
        if m.way == "walk":
            seen, todo, V = set(), list(m.H), 0
            while todo:
                v = todo.pop()
                if v in seen or not v.cost: continue
                seen.add(v); V += v.cost; todo += v.parts
            return V
        if m.way == "lazy" and m.V + m.R + g > m.largest:
            m.flushes += 1
            while m.due: m.minus(m.due.pop())
        return m.V
    # ---- an event: g is None for a formation
    def event(m, d, s, w, c, g, act):
        m.visits[d, s] += 1; stop = None
        if isinstance(m.sched, dict) and m.sched["selection"] == [d, s, m.visits[d, s]]: stop = m.sched["after"]
        def end(why): m.end = (why, d, s); raise End()
        if stop == "before-quote": end("stop")
        if w > m.W: end("work")
        if c > m.C: end("construction")
        g = c if g is None else g
        if g:
            V = m.amount(g); m.checks.append((V, m.R, g)); A = V + m.R + g
            if A > m.L: end("live")
        if stop == "hold": end("stop")
        m.W -= w; m.C -= c
        if g: m.largest = max(m.largest, A)
        return (lambda: end("stop")) if stop else (lambda: None)
    def read(m, v, owned=False):
        return (v, False) if m.way == "borrow" else m.up(v)
    def site(m, d, e, env, binds, whole):
        f = m.defs[d]["sites"][e]; k = f[0]
        if k == "local": m.event(d, e, 1, 0, 0, 0)(); return m.read(env[f[1]])
        if k == "literal": m.event(d, e, 1, 0, 0, 0)(); return (m.pool[f[1]], False)
        if k == "let":
            i = m.site(d, f[1], env, binds, False); binds.append(i)
            r = m.own(m.site(d, f[2], {**env, d + "." + e: i[0]}, binds, whole))
            binds.pop(); m.drop(i); return r
        if k == "case_of":
            s = m.site(d, f[1], env, binds, False); v = s[0]; choice = f[2]
            count = {"option": 2, "order": 3, "truth": 2, **dict(map(tuple, m.doc["declarations"]))}[choice]
            if v.kind != "c" or v.data[:2] != (choice, count): m.drop(s); return (m.none, False)
            for n, (j, body) in enumerate(f[3]):
                if j == v.data[2]:
                    p = m.up(v.parts[0]) if s[1] or m.way != "borrow" else (v.parts[0], False)
                    m.drop(s); binds.append(p)
                    r = m.own(m.site(d, body, {**env, "%s.%s.b%d" % (d, e, n): p[0]}, binds, whole))
                    binds.pop(); m.drop(p); return r
            m.drop(s); return m.site(d, f[4], env, binds, whole)
        ops = [m.site(d, c, env, binds, False) for c in kids(f)]; vs = [v for v, _ in ops]
        if k == "call":
            t = f[1]; jump = whole and t == d
            stop = m.event(d, e, 1, 0, 0 if jump else m.room[t], 0)
            if jump:
                stop()
                if m.plant != "borrowed at a jump": ops = [m.own(r) for r in ops]
                raise Jump(ops)
            m.R += m.room[t]; stop(); r = m.activation(t, ops); m.R -= m.room[t]; return r
        if k in ("tuple", "case"):
            if k == "tuple": w, c = 1 + len(vs) + sum(v.h for v in vs), 1 + len(vs)
            else: w, c = vs[0].h + 2, 2
            stop = m.event(d, e, w, c, None, 0); ops = [m.own(r) for r in ops]
            n = {"option": 2, "order": 3, "truth": 2, "c": 3}
            r = m.form("t", None, ops, c) if k == "tuple" else m.form("c", (f[1], n[f[1]], f[2]), ops, c)
            stop(); return r
        if k == "prim" and f[1] == "divmod":          # only for FIT.md. The price in work is not modelled: 1
            x, y = vs; q, r = divmod(x.data, y.data) if y.data else (0, x.data)
            c = 3 + bits(q) + bits(r) if y.data else 3
            stop = m.event(d, e, 1, c, None, 0)
            if not y.data: parts = [(Val("n", 0), False), m.up(x)]
            elif m.plant == "parts without a body": parts = [(Val("n", q), False), (Val("n", r), False)]
            else: parts = [m.form("n", q, [], bits(q)), m.form("n", r, [], bits(r))]
            res = m.form("t", None, parts, c if m.plant == "parts without a body" else 3); stop()
            for o in reversed(ops): m.drop(o)
            return res
        op = f[1] if k == "prim" else k; x = vs[0]; y = vs[-1]; made = None; res = (m.none, False)
        wrong = 1 + sum(v.h for v in vs)
        if op == "length":
            if x.kind == "t": j = len(x.parts); made = ("n", j, bits(j)); w = 1 + bits(j)
            else: w = wrong
        elif op == "get":
            w = wrong
            if x.kind == "t" and y.kind == "n" and y.data < len(x.parts): res = "field"; w = 2 + y.h
        elif x.kind == y.kind == "n":
            a, b = x.h, y.h; big = max(a, b); p = bits(2 * (a + b + 2))
            if op == "compare": made = ("c", ("order", 3, (x.data > y.data) * 2 + (x.data == y.data)), 2); w = a + b + 4 + 4 * p + (2 * big if a == b else 0)
            else:
                z = x.data + y.data if op == "add" else max(0, x.data - y.data); made = ("n", z, bits(z))
                w = a + b + (big + 1 if op == "add" else a) + 4 * p + 2 * (big + 1)
        else: w = wrong
        stop = m.event(d, e, w, made[2] if made else 0, None if made else 0, 0)
        if made: res = m.form(made[0], made[1], [(m.empty, False)] if made[0] == "c" else [], made[2])
        elif res == "field":
            q = x.parts[y.data]; res = m.up(q) if ops[0][1] or m.way != "borrow" else (q, False)
        stop()
        for r in reversed(ops): m.drop(r)
        return res
    def activation(m, t, args):
        while True:
            D = m.defs[t]; binds = list(args); body = D.get("root"); env = {t + "." + p: a[0] for p, a in zip(D["parameters"], args)}
            if body is None:
                env = None
                for n, rule in enumerate(D["rules"]):
                    env = {}
                    if all([m.match(p, a[0], env, "%s.r%d." % (t, n)) for p, a in zip(rule["patterns"], args)]): body = rule["body"]; break
                if body is None: m.end = ("no rule", t, None); raise End()
                binds += [m.read(v) for v in env.values()]
            try: r = m.own(m.site(t, body, env, binds, True))
            except Jump as j:
                args = j.args[0]
                for b in reversed(binds): m.drop(b)
                continue
            for b in reversed(binds): m.drop(b)
            return r
    def match(m, p, v, env, at):
        if p[0] == "var": env[at + p[1]] = v; return True
        n = {"option": 2, "order": 3, "truth": 2, "c": 3}
        if v.kind != "c" or v.data != (p[1], n[p[1]], p[2]): return False
        q = v.parts[0]
        return m.match(p[3][0], q, env, at) if p[3] else q.kind == "t" and not q.parts
    def run(m):
        e = m.doc["program"]["entry"]; a = m.pool[m.doc["admissions"][m.doc["offered"][0]]]
        try:
            stop = m.event(e, "entry", 1, 0, m.room[e], 0); m.R = m.room[e]; stop()
            r = m.activation(e, [(a, False)]); m.end = ("returned", None, None); m.R = 0
            m.drop(r)
            if m.way == "lazy":
                while m.due: m.minus(m.due.pop())
            assert m.plant or m.V == 0, "V = %d after the last release" % m.V
        except End: pass
        return m

def main():
    from run_replay import guarded, ending
    seeds = int(sys.argv[1]); same = collections.Counter(); bad = []; tot = collections.Counter(); plants = collections.Counter(); steps = collections.Counter(); share = []
    ends = collections.Counter(); images = 0
    for seed in range(seeds):
        for doc, r, name in guarded(seed):
            if name in (None, "large"): continue
            c = Machine(doc, "count").run(); w = Machine(doc, "walk").run(); b = Machine(doc, "borrow").run(); z = Machine(doc, "lazy").run()
            image = [(f["values"], f["rooms"], f["growth"]) for l in r[1] for f in l.get("fragments", []) if f["phase"] == "LiveCheck"]
            key = lambda m: (m.checks, m.largest, m.end)
            ok = [("count = walk", key(c) == key(w)), ("count = image's record", c.checks == image and c.largest == r[1][-1]["largest_alive"]),
                  ("borrow = count", key(b) == key(c)), ("lazy = count (largest, ending, number of checks)", (z.largest, z.end, len(z.checks)) == (c.largest, c.end, len(c.checks)))]
            for n, x in ok:
                same[n, x] += 1
                if not x: bad.append((seed, name, n))
            ends[c.end[0]] += 1
            tot["checks"] += len(c.checks); tot["owners made, count"] += c.ups; tot["owners made, borrow"] += b.ups; tot["values that died"] += c.dead
            tot["longest cascade"] = max(tot["longest cascade"], c.longest); tot["checks at which lazy worked its list off"] += z.flushes
            if (len(c.checks) > 3):
                tot["starts for the planted faults"] += 1
                for p, way in (("no cascade", "count"), ("one count for two slots", "count"), ("borrowed at a jump", "borrow")):
                    try: x = key(Machine(doc, way, p).run()) != key(c)
                    except Exception: x = True
                    plants[p] += x
                x = Machine(doc, "share").run(); plants["(way share)"] += key(x) != key(c)
    print("starts:", sum(ends.values()), dict(ends)); 
    for k, v in sorted(same.items()): print("  %-52s %s  %d" % (k[0], "equal" if k[1] else "DIFFERENT", v))
    print("totals:", dict(tot)); print("seen in so many starts:", dict(plants)); print("bad:", bad[:8])
if __name__ == "__main__":
    threading.stack_size(512 * 1024 * 1024); t = threading.Thread(target=main); t.start(); t.join()
